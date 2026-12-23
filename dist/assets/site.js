// Interactions. No libraries. Everything here is an enhancement: without it the pages still read and link.
(() => {
 const $$=(s,r=document)=>[...r.querySelectorAll(s)],root=document.documentElement;
 const calm=matchMedia('(prefers-reduced-motion: reduce)'),mouse=matchMedia('(hover:hover) and (pointer:fine)');
 const ease=(from,to,dt,rate)=>to+(from-to)*Math.exp(-dt*rate);
 const TAU=Math.PI*2;

 // Smooth scrolling is for clicks. Arriving on a page at #section should be immediate (see motion.css).
 const ready=()=>setTimeout(()=>root.classList.add('ready'),250);document.readyState==='complete'?ready():addEventListener('load',ready);

 // One loop for everything that moves; it sleeps when nothing on screen needs it.
 const jobs=new Set();let raf=0,last=0;
 function frame(ms){raf=0;const dt=last?Math.min((ms-last)/1000,.1):0;last=ms;for(const j of jobs)j(dt);if(jobs.size)raf=requestAnimationFrame(frame);else last=0}
 function run(j,on){on?jobs.add(j):jobs.delete(j);if(jobs.size&&!raf){last=0;raf=requestAnimationFrame(frame)}}

 // ---- Reveals, once each. Whatever is on screen at load is simply there.
 const targets=$$('.display,.case-heading,.project-card .media,.rule,.case-wrap>.node.row,.case-wrap>.case-photo');
 const owner=t=>t.closest('.project-card')||t;
 if(root.classList.contains('motion')){
  $$('.side,.even-grid').forEach(g=>$$(':scope>.project-card',g).forEach((c,i)=>c.style.setProperty('--d',i*.08+'s')));
  let first=true; // until the page has settled, including a jump to #section or a restored scroll position
  const settle=()=>setTimeout(()=>first=false,250);document.readyState==='complete'?settle():addEventListener('load',settle);
  const io=new IntersectionObserver(es=>{
   for(const e of es){
    const past=e.boundingClientRect.bottom<0;if(!e.isIntersecting&&!past)continue;
    const o=owner(e.target);if(first||past){[o,...$$('*',o)].forEach(n=>n.classList.add('now'));requestAnimationFrame(()=>requestAnimationFrame(()=>[o,...$$('*',o)].forEach(n=>n.classList.remove('now'))))}
    o.classList.add('in');io.unobserve(e.target);if(!past)$$('.metric',o).forEach(count);
   }
  },{rootMargin:'0px 0px -8% 0px'});
  targets.forEach(t=>io.observe(t));
  calm.addEventListener('change',()=>{if(calm.matches)root.classList.remove('motion')});
 }

 // ---- Metrics count up to exactly the text already in the page.
 function count(el){
  const text=el.textContent;if(el.childElementCount||!/\d/.test(text)||el.closest('.case-intro'))return;
  const parts=text.split(/(\d+(?:\.\d+)?)/),box=document.createElement('span'),live=document.createElement('span'),sr=document.createElement('span');
  box.className='count';box.setAttribute('aria-hidden','true');box.append(Object.assign(document.createElement('span'),{textContent:text}),live);
  sr.className='sr';sr.textContent=text;el.replaceChildren(sr,box);let t=0;
  const step=dt=>{
   t+=dt;const k=1-Math.pow(1-Math.min(t/1.1,1),4);
   live.textContent=parts.map((p,i)=>i%2?(+p*k).toFixed((p.split('.')[1]||'').length):p).join('');
   if(t>=1.1){run(step,false);el.textContent=text}
  };
  step(0);run(step,true);
 }

 // ---- Project clips play exactly as designed, at their own speed. The cursor and touch never affect them.
 const clips=$$('img[data-loop]').map(img=>({img,still:img.getAttribute('src')}));
 if(clips.length){
  const show=c=>{const s=c.near&&!calm.matches?c.img.dataset.loop:c.still;if(c.img.getAttribute('src')!==s)c.img.src=s};
  const near=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){near.unobserve(e.target);const c=clips.find(c=>c.img.closest('.media')===e.target);c.near=true;show(c)}}),{rootMargin:'250px'});
  clips.forEach(c=>near.observe(c.img.closest('.media')));
  calm.addEventListener('change',()=>clips.forEach(show));
 }

 // ---- Wireframes: the Figma curves, resampled. At rest they equal the design exactly.
 // Advancing the phase slides each curve along the surface; "depth" lets the hero turn in 3D.
 function family(l){
  const ks=[...new Set([...l.terms,...(l.depth||[])].map(t=>t[1]))],n=l.samples;
  const pick=ts=>ks.map(k=>(ts||[]).filter(t=>t[1]===k)),P=pick(l.terms),Z=pick(l.depth);
  const trig=ks.map(k=>Float32Array.from({length:n*2},(_,j)=>(j&1?Math.sin:Math.cos)(TAU*k*(j>>1)/n)));
  const sum=(ts,a)=>{let x=0,y=0;for(const [m,,re,im] of ts){const p=Math.cos(m*a),q=Math.sin(m*a);x+=re*p-im*q;y+=re*q+im*p}return [x,y]};
  return (ctx,phase,T)=>{
   ctx.beginPath();
   for(let i=0;i<l.curves;i++){
    const a=TAU*(i+phase)/l.period,c=P.map(t=>sum(t,a)),d=T&&Z.map(t=>sum(t,a));
    for(let j=0;j<n;j++){
     let x=0,y=0,z=0;
     for(let k=0;k<ks.length;k++){const p=trig[k][2*j],q=trig[k][2*j+1],[u,v]=c[k];x+=u*p-v*q;y+=u*q+v*p;if(d)z+=d[k][0]*p-d[k][1]*q}
     if(T){const X=x-T.cx,Y=y-T.cy,z1=z*T.c1-X*T.s1;x=T.cx+X*T.c1+z*T.s1;y=T.cy+Y*T.c2-z1*T.s2}
     j?ctx.lineTo(x,y):ctx.moveTo(x,y);
    }
    ctx.closePath();
   }
   ctx.stroke();
  };
 }
 class Wire{
  constructor(canvas,s){
   Object.assign(this,{canvas,s,t:0,rx:0,ry:0,gx:0,gy:0});this.layers=s.layers.map(l=>({...l,draw:family(l)}));this.job=dt=>this.tick(dt);
   const c=s.layers[0].terms.find(t=>!t[0]&&!t[1]);this.cx=c?c[2]:s.w/2;this.cy=c?c[3]:s.h/2;this.turns=s.layers.every(l=>l.depth);
  }
  tick(dt){this.t+=dt;this.rx=ease(this.rx,this.gx,dt,3.2);this.ry=ease(this.ry,this.gy,dt,3.2);this.draw()}
  draw(){
   const {canvas,s}=this,w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
   const cw=w*2,ch=h*2;if(canvas.width!==cw||canvas.height!==ch){canvas.width=cw;canvas.height=ch} // always 2x: the hairlines break up at 1x
   const ctx=canvas.getContext('2d'),[fx,fy,fw,fh]=s.frame,a=Math.hypot(this.rx,this.ry),T=a>.0005?{cx:this.cx,cy:this.cy,c1:Math.cos(this.ry),s1:Math.sin(this.ry),c2:Math.cos(this.rx),s2:Math.sin(this.rx)}:null;
   ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,cw,ch);ctx.save();ctx.setTransform(cw/s.w,0,0,ch/s.h,0,0);ctx.globalAlpha=s.alpha;
   // Figma crops the hero curves to their frame. The crop opens to the whole panel as the shape turns.
   const o=Math.min(a/.06,1);ctx.beginPath();ctx.rect(fx*(1-o),fy*(1-o),fw+(s.w-fw)*o,fh+(s.h-fh)*o);if(this.turns)ctx.clip();
   ctx.translate(fx,fy);for(const l of this.layers){ctx.strokeStyle=l.color;ctx.lineWidth=l.width;l.draw(ctx,this.t*l.speed,T)}
   ctx.restore();
  }
 }
 const wires=new Map($$('canvas[data-wireframe]').filter(c=>window.WIREFRAMES?.[c.dataset.wireframe]).map(c=>[c,new Wire(c,window.WIREFRAMES[c.dataset.wireframe])]));
 if(wires.size){
  const seen=new IntersectionObserver(es=>es.forEach(e=>{const w=wires.get(e.target);w.seen=e.isIntersecting;run(w.job,w.seen&&!calm.matches)}));
  const still=()=>wires.forEach(w=>{if(calm.matches)w.t=w.rx=w.ry=w.gx=w.gy=0;w.draw();run(w.job,w.seen&&!calm.matches)});
  wires.forEach((w,c)=>seen.observe(c));new ResizeObserver(still).observe(root);calm.addEventListener('change',still);
  const hero=[...wires.values()].find(w=>w.turns);
  if(hero){
   addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||!mouse.matches||calm.matches||!hero.seen)return;
    const r=hero.canvas.getBoundingClientRect(),lim=v=>Math.max(-1,Math.min(1,v));
    hero.gy=lim((e.clientX-r.left-r.width/2)/(innerWidth*.5))*.27;hero.gx=-lim((e.clientY-r.top-r.height/2)/(innerHeight*.5))*.2;
   },{passive:true});
   root.addEventListener('pointerleave',()=>{hero.gx=hero.gy=0});
  }
 }

 // ---- Case studies: progress line and section links.
 const bar=document.querySelector('.progress');
 if(bar){
  const secs=$$('.case-section'),ticks=$$('.ticks a'),rows=$$('.toc li a'),toc=document.querySelector('.toc'),box=toc.querySelector('details'),at=toc.querySelector('.at');
  let tops=[],mids=[],now=-1,due=0;
  const under=y=>{let i=0;while(i<tops.length-1&&tops[i+1]<=y)i++;return i},dark=i=>secs[i].classList.contains('is-dark');
  const measure=()=>{tops=secs.map(s=>s.getBoundingClientRect().top+scrollY);mids=ticks.map(t=>{const r=t.getBoundingClientRect();return r.height?r.top+r.height/2:0});paint()};
  function paint(){
   due=0;const max=root.scrollHeight-innerHeight,y=scrollY,end=y>=max-2,i=end?secs.length-1:under(y+innerHeight*.4);
   bar.style.transform=`scaleX(${max>0?Math.min(y/max,1):0})`;bar.classList.toggle('on-dark',dark(under(y+1)));
   const foot=tops.at(-1)+secs.at(-1).offsetHeight;
   ticks.forEach((t,k)=>t.classList.toggle('on-dark',y+mids[k]<foot&&dark(under(y+mids[k]))));
   toc.classList.toggle('shown',y>innerHeight*.5);if(y<=innerHeight*.5)box.open=false;
   if(i!==now){now=i;at.textContent=i+1;[ticks,rows].forEach(g=>g.forEach((a,k)=>k===i?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')))}
  }
  addEventListener('scroll',()=>{if(!due)due=requestAnimationFrame(paint)},{passive:true});
  new ResizeObserver(measure).observe(document.body);addEventListener('resize',measure);measure();
  rows.forEach(a=>a.addEventListener('click',()=>box.open=false));
  document.addEventListener('click',e=>{if(!box.contains(e.target))box.open=false});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&box.open){box.open=false;box.querySelector('summary').focus()}});
 }
})();
