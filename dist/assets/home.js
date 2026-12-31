// Homepage only: the hero wireframe, project cards, navigation, progress line and section reveals.
// Runs before site.js, which still handles the clips, card and divider reveals, and the About wireframe.
(() => {
 const $$=(s,r=document)=>[...r.querySelectorAll(s)],$=(s,r=document)=>r.querySelector(s),root=document.documentElement;
 const calm=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover:hover) and (pointer:fine)');
 const ease=(from,to,dt,rate)=>to+(from-to)*Math.exp(-dt*rate),clamp=(v,m)=>Math.max(-m,Math.min(m,v)),TAU=Math.PI*2;
 const make=(tag,cls)=>{const e=document.createElement(tag);e.className=cls;e.setAttribute('aria-hidden','true');return e};

 // One loop, asleep unless something on screen is moving.
 const jobs=new Set();let raf=0,last=0;
 const frame=ms=>{raf=0;const dt=last?Math.min((ms-last)/1000,.05):0;last=ms;for(const j of jobs)j(dt);if(jobs.size)raf=requestAnimationFrame(frame);else last=0};
 const run=(j,on)=>{on?jobs.add(j):jobs.delete(j);if(jobs.size&&!raf){last=0;raf=requestAnimationFrame(frame)}};

 // Turning things in space, shared by the hero and the Strategy wireframes: x is right, y down, z toward the viewer.
 const mul=(a,b)=>[0,1,2].flatMap(r=>[0,1,2].map(c=>a[r*3]*b[c]+a[r*3+1]*b[3+c]+a[r*3+2]*b[6+c]));
 const rx=a=>[1,0,0,0,Math.cos(a),Math.sin(a),0,-Math.sin(a),Math.cos(a)],ry=a=>[Math.cos(a),0,Math.sin(a),0,1,0,-Math.sin(a),0,Math.cos(a)],rz=a=>[Math.cos(a),-Math.sin(a),0,Math.sin(a),Math.cos(a),0,0,0,1];
 const unit=v=>{const l=Math.hypot(...v)||1;return v.map(q=>q/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

 // ---- Hero. At rest it is the Figma drawing exactly, with its slow turn along the surface.
 // The cursor leans it, a drag rotates it, and it settles back to the design when left alone.
 // Each word beside it has its own form, drawn with the same lines: every point has a place in all four, and they blend.
 const hero=$('.hero'),canvas=$('canvas[data-wireframe=hero]'),data=window.WIREFRAMES?.hero;let morph=()=>{};
 if(canvas&&data?.layers.every(l=>l.depth)){
  delete window.WIREFRAMES.hero; // claimed here, so site.js does not draw it too
  const layers=data.layers.map(l=>{
   const ks=[...new Set([...l.terms,...l.depth].map(t=>t[1]))],n=l.samples,pick=ts=>ks.map(k=>ts.filter(t=>t[1]===k));
   return {...l,ks,P:pick(l.terms),Z:pick(l.depth),trig:ks.map(k=>Float32Array.from({length:n*2},(_,j)=>(j&1?Math.sin:Math.cos)(TAU*k*(j>>1)/n)))};
  });
  const mid=data.layers[0].terms.find(t=>!t[0]&&!t[1]),cx=mid?mid[2]:data.w/2,cy=mid?mid[3]:data.h/2,ox=data.w/2-data.frame[0],oy=data.h/2-data.frame[1];
  const sum=(ts,a)=>{let x=0,y=0;for(const [m,,re,im] of ts){const p=Math.cos(m*a),q=Math.sin(m*a);x+=re*p-im*q;y+=re*q+im*p}return [x,y]};

  // The first set of lines are rings around a closed tube and the second run along it, so a point is (u along, v around).
  // x is right, y down, z toward the viewer. Points are worked out once; each frame only turns them.
  // Product: one tube, woven through itself.
  const knot=u=>{const a=u*TAU;return [Math.sin(a)+2*Math.sin(2*a),Math.cos(a)-2*Math.cos(2*a),-Math.sin(3*a)*1.15]};
  const weave=(u,v)=>{const p=knot(u),q=knot(u+1e-4),T=unit(q.map((k,i)=>k-p[i])),N=unit(cross(T,[0,0,1])),B=cross(T,N),r=.6;return p.map((k,i)=>k+r*(N[i]*Math.cos(v*TAU)+B[i]*Math.sin(v*TAU)))};
  // Strategy: a sheet of data. Each closed line runs out across the sheet and back along itself.
  const fold=q=>1-Math.abs(1-2*q),hill=(x,z,a,b,w)=>Math.exp(-((x-a)**2+(z-b)**2)/(2*w*w));
  const land=(x,z)=>{const e=Math.min(1,(1-Math.abs(x))*4)*Math.min(1,(1-Math.abs(z))*5);return [e*(235*hill(x,z,.28,-.5,.25)+120*hill(x,z,-.5,-.3,.2)+90*hill(x,z,-.3,.22,.22)+150*hill(x,z,.34,.62,.2)-40*hill(x,z,-.5,.7,.2)),e*12*Math.sin(3.1*x+2*z),e*12*Math.cos(2.2*x-4.2*z)]};
  // Engineering: a turned part. Its outline steps down the outside and returns up the bore: [radius, height, lines, teeth].
  const part=[[56,-270,1,0],[92,-270,12,0],[92,-150,1,0],[150,-150,7,0],[150,-90,1,0],[70,-90,14,0],[70,70,2,0],[144,70,1,0],[172,70,6,1],[172,145,1,1],[144,145,1,0],[92,145,12,0],[92,270,1,0],[56,270,6,0]];
  const lathe=(u,v)=>{let q=(u%1)*66,k=0;while(q>=part[k][2]){q-=part[k][2];k++}const a=part[k],b=part[(k+1)%part.length],f=q/a[2],m=i=>a[i]+(b[i]-a[i])*f,r=m(0)-m(3)*((v*16+.25)%1<.5?0:28);return [r*Math.cos(v*TAU),m(1),r*Math.sin(v*TAU)]};
  const forms=[
   {at:weave,turn:t=>mul([56,0,0,0,80,0,0,0,56],mul(mul(ry(.32*Math.sin(t*.33)),rx(.22*Math.sin(t*.27))),rz(t*.16)))},
   {at:(u,v,l,i,n,j,m)=>{const a=i/(n-1)*2-1,b=fold(j/m)*2-1,x=l?a:b,z=l?b:a,h=land(x,z);return [x*158,55-h[0],z*300,h[1],h[2]]},turn:t=>mul(rx(.8),ry(.2*Math.sin(t*.3)-.06)),tide:t=>[-Math.cos(t*.8),-Math.sin(t*.8)]},
   {at:lathe,turn:t=>mul(mul(rz(.12),rx(.38)),ry(t*.3))}
  ].map(f=>({...f,mesh:null}));
  const mesh=f=>f.mesh||=layers.map((l,k)=>{const s=f.tide?5:3,o=new Float32Array(l.curves*l.samples*s);for(let i=0;i<l.curves;i++)for(let j=0;j<l.samples;j++)o.set(f.at(k?j/l.samples:i/l.curves,k?i/l.curves:j/l.samples,k,i,l.curves,j,l.samples),(i*l.samples+j)*s);return o});

  let t=0,speed=1,lean=[0,0],aim=[0,0],turn=[0,0],goal=[0,0],vel=[0,0],still=99,quiet=0,grip=null,seen=false,ctx=canvas.getContext('2d');
  let want=0,lead=[1,0,0,0],mix=[1,0,0,0];const pick=()=>[0,1,2,3].map(i=>+(i===want));
  function draw(){
   const w=canvas.clientWidth*2,h=canvas.clientHeight*2;if(!w||!h)return; // always 2x: the hairlines break up at 1x
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   const pitch=turn[0]+lean[0],yaw=turn[1]+lean[1]*(.55+.45*mix[0]),off=Math.hypot(pitch,2*Math.sin(yaw/2)),flat=off<.0005,own=mix[0];
   const c1=Math.cos(yaw),s1=Math.sin(yaw),c2=Math.cos(pitch),s2=Math.sin(pitch),[fx,fy,fw,fh]=data.frame,o=Math.min(Math.max(off/.06,(1-own)*4),1);
   const px=cx*own+ox*(1-own),py=cy*own+oy*(1-own),on=forms.map((f,i)=>({w:mix[i+1],m:mix[i+1]&&f.turn(t),g:mix[i+1]&&mesh(f),d:mix[i+1]&&f.tide?.(t)})).filter(f=>f.w);
   ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,w,h);ctx.save();ctx.setTransform(w/data.w,0,0,h/data.h,0,0);ctx.globalAlpha=data.alpha;
   // Figma crops the curves to their frame. The crop opens to the whole panel as the shape turns or changes.
   ctx.beginPath();ctx.rect(fx*(1-o),fy*(1-o),fw+(data.w-fw)*o,fh+(data.h-fh)*o);ctx.clip();ctx.translate(fx,fy);
   layers.forEach((l,layer)=>{
    ctx.strokeStyle=l.color;ctx.lineWidth=l.width;ctx.beginPath();
    for(let i=0;i<l.curves;i++){
     const a=TAU*(i+t*l.speed)/l.period,c=own&&l.P.map(q=>sum(q,a)),d=own&&!flat&&l.Z.map(q=>sum(q,a));
     for(let j=0;j<l.samples;j++){
      let x=0,y=0,z=0;
      if(own)for(let k=0;k<l.ks.length;k++){const p=l.trig[k][2*j],q=l.trig[k][2*j+1],u=c[k][0],v=c[k][1];x+=u*p-v*q;y+=u*q+v*p;if(d)z+=d[k][0]*p-d[k][1]*q}
      if(on.length){
       x*=own;y*=own;z*=own;
       for(const f of on){
        const g=f.g[layer],n=(i*l.samples+j)*(f.d?5:3),X=g[n],Y=f.d?g[n+1]+g[n+3]*f.d[0]+g[n+4]*f.d[1]:g[n+1],Z=g[n+2],m=f.m;
        x+=f.w*(ox+m[0]*X+m[1]*Y+m[2]*Z);y+=f.w*(oy+m[3]*X+m[4]*Y+m[5]*Z);z+=f.w*(m[6]*X+m[7]*Y+m[8]*Z);
       }
      }
      if(!flat){const X=x-px,Y=y-py,Z=z*c1-X*s1;x=px+X*c1+z*s1;y=py+Y*c2-Z*s2}
      j?ctx.lineTo(x,y):ctx.moveTo(x,y);
     }
     ctx.closePath();
    }
    ctx.stroke();
   });
   ctx.restore();
  }
  const tick=dt=>{
   speed=ease(speed,grip?0:1,dt,3);t+=dt*speed;quiet+=dt;
   const to=pick();lead=lead.map((v,i)=>ease(v,to[i],dt,10));mix=mix.map((v,i)=>ease(v,lead[i],dt,10)); // eased twice, so it starts as softly as it lands
   if(mix[want]>.9995)lead=[...to],mix=[...to];
   if(quiet>3)aim=[0,0];                                   // a cursor that has stopped counts as idle
   lean=lean.map((v,i)=>ease(v,grip?0:aim[i],dt,3.2));
   if(!grip){
    still+=dt;const back=Math.min(Math.max(still-.9,0)/1.6,1)*2.2,home=[0,Math.round(goal[1]/TAU)*TAU]; // glide, then ease home the short way
    goal=goal.map((v,i)=>ease(v+vel[i]*dt,home[i],dt,back));vel=vel.map(v=>v*Math.exp(-dt*2.6));goal[0]=clamp(goal[0],1.25);
   }
   turn=turn.map((v,i)=>ease(v,goal[i],dt,16));draw();
  };
  const awake=()=>{if(calm.matches){t=0;lean=[0,0];aim=[0,0];turn=[0,0];goal=[0,0];vel=[0,0];grip=null;lead=pick();mix=pick()}draw();run(tick,seen&&!calm.matches)};
  morph=i=>{if(i===want)return;want=i;if(calm.matches)awake()};
  new IntersectionObserver(es=>{seen=es.at(-1).isIntersecting;awake()}).observe(canvas);
  new ResizeObserver(awake).observe(canvas);calm.addEventListener('change',awake);

  const over=e=>{const r=canvas.getBoundingClientRect();return e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom&&!e.target.closest?.('a,button,.interest')};
  hero.addEventListener('pointermove',e=>{
   if(calm.matches)return;
   if(grip){
    if(e.pointerId!==grip.id)return;
    const dx=e.clientX-grip.x,dy=e.clientY-grip.y,dt=Math.max((e.timeStamp-grip.t)/1000,.004),k=Math.PI/canvas.clientWidth*.8;
    const step=[-dy*k*.8,dx*k];goal=[clamp(goal[0]+step[0],1.25),goal[1]+step[1]];
    vel=vel.map((v,i)=>clamp(v*.6+step[i]/dt*.4,5));Object.assign(grip,{x:e.clientX,y:e.clientY,t:e.timeStamp});return;
   }
   if(e.pointerType!=='mouse'||!fine.matches)return;
   const r=canvas.getBoundingClientRect();quiet=0;
   aim=[-clamp((e.clientY-r.top-r.height/2)/(innerHeight*.5),1)*.24,clamp((e.clientX-r.left-r.width/2)/(innerWidth*.5),1)*.34];
  });
  hero.addEventListener('pointerleave',()=>{if(!grip)aim=[0,0]});
  hero.addEventListener('pointerdown',e=>{
   if(calm.matches||grip||e.button||!over(e))return;
   grip={id:e.pointerId,x:e.clientX,y:e.clientY,t:e.timeStamp};goal=[...turn];vel=[0,0];hero.setPointerCapture(e.pointerId);
  });
  const drop=e=>{if(!grip||e.pointerId!==grip.id)return;if(e.timeStamp-grip.t>80||e.type!=='pointerup')vel=[0,0];grip=null;still=0;quiet=0};
  ['pointerup','pointercancel','lostpointercapture'].forEach(n=>hero.addEventListener(n,drop));
  hero.addEventListener('mousedown',e=>{if(!calm.matches&&!e.button&&over(e))e.preventDefault()}); // a drag should not select the name
 }

 // ---- Hero words: pointing at one, or focusing it, shows its form. Clicking one opens its description and holds the form.
 const about=$('.interest'),roles=$$('.role');
 if(about&&roles.length){
  const top=$('.hero'),box=$('.hero-roles'),name=$('.hero-name'),arrow=$('.scroll-arrow'),social=$('.hero-social'),texts=$$('p',about);
  const small=matchMedia('(max-width:760px)'),rule=$$('.hero .shape').find(e=>e.offsetHeight>e.offsetWidth*5&&Math.abs(e.offsetTop-box.offsetTop)<3);
  let hot=null,quietly=false,open=null,press=[0,0],mouse=[0,0],left=null,spot=null;
  const sync=()=>{roles.forEach(r=>r.classList.toggle('hot',r===hot));morph(1+roles.indexOf(open||hot))},far=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  const move=(drop,grow,tight)=>{
   [box,rule].forEach(e=>e&&(e.style.translate=drop?`0 ${drop}px`:''));top.style.marginBottom=grow?grow+'px':'';top.classList.toggle('tight',tight);
  };
  // Finds room for the longest description, so switching words moves nothing. All positions are measured from the top of the hero.
  const place=()=>{
   const h=top.getBoundingClientRect(),H=top.offsetHeight,y=box.offsetTop,end=y+box.offsetHeight,x=roles[0].getBoundingClientRect().left-h.left;
   const a={l:arrow.offsetLeft,t:arrow.offsetTop,r:arrow.offsetLeft+arrow.offsetWidth,b:arrow.offsetTop+arrow.offsetHeight};
   const size=(l,w)=>{about.style.left=h.left+l+'px';about.style.width=w+'px';return about.offsetHeight};
   const at=t=>{about.style.top=h.top+scrollY+t+'px'};
   const clear=()=>texts.every(p=>{ // no line of text touches the arrow
    const r=document.createRange();r.selectNodeContents(p);
    return [...r.getClientRects()].every(c=>c.right-h.left<a.l-12||c.bottom-h.top<a.t-6||c.top-h.top>a.b+6);
   });
   about.style.setProperty('--cut','0px');about.style.setProperty('--deep','0px');about.classList.remove('above');
   if(small.matches){
    const m=social.offsetLeft,T=size(m,Math.min(360,h.width-2*m)),t=end+10,tight=t+T>Math.min(social.offsetTop,a.t)-8;
    at(t);return move(0,Math.max(0,Math.ceil(t+T+20-H)),tight);
   }
   const full=Math.min(360,a.r-x),widths=[full,Math.min(full,a.l-16-x)].filter(w=>w>=240),low=name.offsetTop+name.offsetHeight*.963; // where the name's letters end
   for(const w of widths){const T=size(x,w);at(end+14);if(end+14+T<=H-20&&clear())return move(0,0,false)} // under the words
   about.classList.add('above');
   for(const w of widths){ // over the words, which ease down until the text clears the name
    const T=size(x,w),drop=Math.max(0,Math.ceil(low+10+T+10-y));at(y+drop-10-T);
    if(end+drop<=H-6&&clear())return move(drop,0,false);
   }
   about.classList.remove('above'); // small windows: under the words and around the arrow, with the page below making room
   const t=end+14;size(x,full);if(x+full>a.l-14){about.style.setProperty('--cut',x+full-a.l+14+'px');about.style.setProperty('--deep',Math.max(0,a.b-t+2)+'px')}
   at(t);move(0,Math.max(0,Math.ceil(t+about.offsetHeight+28-H)),false);
  };
  const mark=()=>{
   roles.forEach(r=>r.setAttribute('aria-expanded',r===open));texts.forEach(p=>p.classList.toggle('on',!!open&&p.id==='interest-'+open.dataset.interest));
   about.classList.toggle('open',!!open);box.classList.toggle('open',!!open);sync();
  };
  const close=back=>{
   if(!open)return;const was=open;open=spot=null;
   quietly=true;if(back)was.focus({preventScroll:true});quietly=false;hot=null;left=mouse;move(0,0,false);mark(); // back to the original drawing, even if the cursor is still on the word
  };
  roles.forEach(role=>{
   role.addEventListener('pointerenter',e=>{ // browsers can repeat this for a cursor that has not moved since the description closed
    mouse=[e.clientX,e.clientY];if(e.pointerType!=='mouse'||left&&far(left,mouse)<3)return;left=null;hot=role;sync();
   });
   role.addEventListener('pointerleave',()=>{if(hot===role){hot=null;sync()}});
   role.addEventListener('focus',()=>{if(!quietly&&role.matches(':focus-visible')){hot=role;sync()}});
   role.addEventListener('blur',()=>{if(hot===role&&!role.matches(':hover')){hot=null;sync()}});
   role.addEventListener('click',e=>{
    if(role===open)return close(true);
    if(!open)place();open=role;spot=e.detail?[e.clientX,e.clientY]:null;mark();
   });
  });
  addEventListener('resize',()=>{if(open)place()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&open){e.preventDefault();close(true)}});
  document.addEventListener('pointermove',e=>{mouse=[e.clientX,e.clientY];if(spot&&far(spot,mouse)>8)spot=null;
   if(left&&far(left,mouse)>=3){left=null;const role=e.pointerType==='mouse'&&e.target.closest?.('.role');if(role){hot=role;sync()}} // moving again counts as pointing
  },{passive:true});
  document.addEventListener('pointerdown',e=>{press=[e.clientX,e.clientY]},{passive:true});
  document.addEventListener('click',e=>{
   if(!open||!e.detail)return;const p=[e.clientX,e.clientY];
   if(spot&&far(spot,p)<=8){e.stopPropagation();e.preventDefault();mouse=p;close(true)} // a second click without moving, even if the word has eased away
   else if(!e.target.closest('.interest,.hero-roles,a,button')&&far(press,p)<8)close(false); // anywhere else, unless it ends a drag of the wireframe
  },true);
 }

 // ---- Strategy: three sculptures, each a set of lines on a mathematical surface, drawn like the hero with one thin colour.
 // Lines further away are drawn fainter, so the depth reads without shading. They only run while on screen.
 const lines=(n,m,at)=>Array.from({length:n},(_,i)=>Array.from({length:m+1},(_,j)=>at(i/n,j/m)));
 // mercor: one skin that forms two rings, set at right angles, and passes through itself where they meet.
 const loop=u=>{const a=u*TAU,x=Math.sin(a),y=Math.sin(a)*Math.cos(a)*1.3,q=.62*Math.tanh(x*2.4);return [x*1.08,y*Math.cos(q),y*Math.sin(q)]};
 const rings=(u,v)=>{const p=loop(u),q=loop(u+1e-3),T=unit(q.map((k,i)=>k-p[i])),N=unit(cross(T,[.2,.25,1])),B=cross(T,N),r=.13+.15*Math.sin(u*TAU)**2;return p.map((k,i)=>k+r*(N[i]*Math.cos(v*TAU)+B[i]*Math.sin(v*TAU)))};
 // airbnb: a waisted surface with three soft lobes; its lengthwise lines wind up and unwind a little.
 const waist=(h,v,t)=>{const a=v*TAU+h*(1.15+.3*Math.sin(t*.45)),r=Math.sqrt(.05+.62*h*h)*(1+.13*Math.cos(3*v*TAU));return [r*.95*Math.cos(a),h*.95,r*.95*Math.sin(a)]};
 // sierra: five woven sheets, widest in the middle, held together by lines that run through all of them.
 const sheet=(k,x,z,t)=>{const e=k-2,s=[.6,.84,1,.84,.6][k]*.8,a=e*.1+.07*Math.sin(t*.5+k*1.1),X=x*s,Z=z*s;return [X*Math.cos(a)-Z*Math.sin(a),e*.46+.035*Math.sin(t*.7+k*1.7)+.035*(x*x-z*z),X*Math.sin(a)+Z*Math.cos(a)]};
 const sculptures={
  mercor:{lines:[...lines(64,28,rings),...lines(12,128,(v,u)=>rings(u,v))],turn:t=>mul(rz(-.62),mul(ry(.35*Math.sin(t*.21)),rx(.5+t*.24)))},
  airbnb:{at:t=>[...lines(25,72,(i,v)=>waist(i*25/24*2-1,v,t)),...lines(36,40,(v,h)=>waist(h*2-1,v,t))],turn:t=>mul(rz(.2),mul(rx(-.42),ry(t*.22)))},
  sierra:{at:t=>[0,1,2,3,4].flatMap(k=>[0,1,2,3,4,5].flatMap(i=>{const q=i/2.5-1;return [Array.from({length:13},(_,j)=>sheet(k,q,j/6-1,t)),Array.from({length:13},(_,j)=>sheet(k,j/6-1,q,t))]}))
   .concat([-1,0,1].flatMap(x=>[-1,0,1].map(z=>[0,1,2,3,4].map(k=>sheet(k,x,z,t))))),turn:t=>mul(rz(.12),mul(rx(-.3),ry(.5+t*.2)))}
 };
 $$('canvas.sculpture').forEach(canvas=>{
  const form=sculptures[canvas.dataset.form],ctx=canvas.getContext('2d');if(!form)return;let t=0,seen=false;
  const draw=()=>{
   // Always 2x, like the hero, at the size it is shown: hairlines break into dots if the browser shrinks them for a summary.
   const shown=parseFloat(getComputedStyle(canvas).scale)||1,size=Math.round(canvas.clientWidth*2*(shown<.95?Math.ceil(shown*20)/20:1));if(!size)return;if(canvas.width!==size)canvas.width=canvas.height=size;
   const m=form.turn(t),k=size*.29,bands=[[],[],[],[]];
   for(const line of form.lines||form.at(t)){
    let px,py,pz,was=-1;
    for(const [X,Y,Z] of line){
     const x=(m[0]*X+m[1]*Y+m[2]*Z)*k,y=(m[3]*X+m[4]*Y+m[5]*Z)*k,z=m[6]*X+m[7]*Y+m[8]*Z;
     if(px!==undefined){const b=Math.max(0,Math.min(3,Math.floor(((z+pz)/2+1.1)/2.2*4)));if(b!==was)bands[b].push(0,px,py);bands[b].push(1,x,y);was=b}
     px=x;py=y;pz=z;
    }
   }
   ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,size,size);ctx.translate(size/2,size/2);ctx.strokeStyle=canvas.dataset.color;ctx.lineWidth=Math.max(1.3,size/480);ctx.lineJoin='round';
   bands.forEach((b,i)=>{ctx.globalAlpha=[.34,.52,.74,.95][i];ctx.beginPath();for(let j=0;j<b.length;j+=3)b[j]?ctx.lineTo(b[j+1],b[j+2]):ctx.moveTo(b[j+1],b[j+2]);ctx.stroke()});
  };
  const tick=dt=>{t+=dt;draw()},wake=()=>{if(calm.matches)t=0;draw();run(tick,seen&&!calm.matches)};
  new IntersectionObserver(es=>{seen=es.at(-1).isIntersecting;wake()}).observe(canvas);new ResizeObserver(draw).observe(canvas);
  canvas.addEventListener('fit',()=>calm.matches&&requestAnimationFrame(draw));
  calm.addEventListener('change',wake);addEventListener('pagehide',()=>run(tick,false));addEventListener('pageshow',wake);
 });

 // ---- Project cards: the artwork leans toward the cursor. Only transforms change; the clips keep playing at their own speed.
 const cards=$$('.project-card .media').filter(m=>$('img,canvas',m)).map(media=>{
  const img=$('img,canvas',media);let on=false,at=[0,0],x=0,y=0;
  const tick=dt=>{
   const r=media.getBoundingClientRect();
   x=ease(x,on?clamp((at[0]-r.left)/r.width*2-1,1):0,dt,7);y=ease(y,on?clamp((at[1]-r.top)/r.height*2-1,1):0,dt,7);
   img.style.transform=`perspective(1100px) translate(${(x*.9).toFixed(3)}%,${(y*.9).toFixed(3)}%) rotateX(${(-y*2.4).toFixed(3)}deg) rotateY(${(x*2.4).toFixed(3)}deg)`;
   if(!on&&Math.abs(x)+Math.abs(y)<.002){x=y=0;img.style.transform='';run(tick,false)}
  };
  const off=()=>{on=false};
  media.addEventListener('pointerenter',e=>{if(e.pointerType!=='mouse'||!fine.matches||calm.matches)return;on=true;at=[e.clientX,e.clientY];run(tick,true)});
  media.addEventListener('pointermove',e=>{at=[e.clientX,e.clientY]},{passive:true});
  media.addEventListener('pointerleave',off);
  return off;
 });
 addEventListener('pagehide',()=>cards.forEach(off=>off()));calm.addEventListener('change',()=>cards.forEach(off=>off()));

 // ---- Project cards, summaries: the artwork makes way for a short summary. One card at a time, for mouse, keyboard and touch alike.
 const briefs=$$('.brief').map(b=>b.closest('.project-card'));
 if(briefs.length){
  let shown=null,touch=false;
  // Sizes and centres the artwork in whatever space the text leaves, so one rule serves every card shape.
  const fit=card=>{
   const media=$('.media',card),img=$('img,canvas',media);if(!img)return; // a plain card has no artwork to move
   const free=media.clientHeight-$('.brief',card).offsetHeight,h=img.offsetHeight;
   media.style.setProperty('--fit',Math.max(.42,Math.min(.72,free/h*(media.clientWidth>media.clientHeight*1.3?1.1:1.3))).toFixed(3));media.style.setProperty('--lift',(free/2+3-img.offsetTop-h/2).toFixed(1)+'px');
  };
  const show=card=>{
   if(card===shown)return;shown=card;if(card)fit(card);
   briefs.forEach(c=>{c.classList.toggle('open',c===card);$('.peek',c)?.setAttribute('aria-expanded',c===card);$('canvas',c)?.dispatchEvent(new Event('fit'))});
  };
  const inside=(card,e)=>{const r=$('.media',card).getBoundingClientRect();return e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom};
  document.addEventListener('pointerdown',e=>{touch=e.pointerType!=='mouse'},{capture:true,passive:true});
  briefs.forEach(card=>{
   const peek=$('.peek',card),hide=()=>{if(shown===card)show(null)};
   card.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')show(card)});
   card.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse')hide()});
   card.addEventListener('focusin',e=>{if(e.target.matches(':focus-visible'))show(card)});
   card.addEventListener('focusout',hide);
   card.addEventListener('click',e=>{
    if(peek){if(touch||!e.detail)show(shown===card?null:card)}
    else if(e.detail&&touch&&shown!==card&&inside(card,e)){e.preventDefault();show(card)} // first tap shows the summary, the next one opens the case study; the title always opens it
   });
  });
  document.addEventListener('click',e=>{if(touch&&shown&&!shown.contains(e.target))show(null)});
  document.addEventListener('keydown',e=>{touch=false;if(e.key==='Escape')show(null)});
  addEventListener('resize',()=>{if(shown)fit(shown)});
  addEventListener('pagehide',()=>show(null));
 }

 // Cards and rows are placed layer by layer, so the link itself has no box for the browser to scroll to.
 // The browser starts scrolling to the wrong place, so take over once it has begun, and check again after it ends.
 $$('a.project-card,a.publication,a.contact-row').forEach(a=>a.addEventListener('focus',()=>{
  if(!a.matches(':focus-visible'))return;const h=$('.hit',a),box=h&&h.offsetHeight?h:a;
  const centre=()=>document.activeElement===a&&box.scrollIntoView({block:'center'});
  setTimeout(centre,80);setTimeout(()=>{const r=box.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)centre()},700);
 }));

 // ---- Reading progress, and the section being read in the navigation.
 const secs=$$('.home-section'),links=$$('.hero nav a'),bar=make('div','read');document.body.append(bar);
 let tops=[],due=0,now,held=null,timer=0;
 const mark=id=>{if(id===now)return;now=id;links.forEach(a=>a.hash==='#'+id?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'))};
 const under=y=>secs.findLast?.((_,i)=>tops[i]<=y)||[...secs].reverse().find((_,i)=>tops[secs.length-1-i]<=y);
 const paint=()=>{
  due=0;const max=root.scrollHeight-innerHeight,y=scrollY;
  bar.style.transform=`scaleX(${max>0?Math.max(0,Math.min(y/max,1)):0})`;bar.classList.toggle('on-olive',under(y+1)?.id==='research');
  mark((held||(y>=max-2&&y>0?secs.at(-1):under(y+innerHeight*.4)))?.id);
 };
 const measure=()=>{tops=secs.map(s=>s.getBoundingClientRect().top+scrollY);paint()};
 const release=()=>{held=null;clearTimeout(timer);paint()};
 links.forEach(a=>a.addEventListener('click',()=>{held=$(a.hash);clearTimeout(timer);timer=setTimeout(release,1500);paint()}));
 addEventListener('scrollend',()=>held&&release());
 addEventListener('scroll',()=>{if(!due)due=requestAnimationFrame(paint)},{passive:true});
 new ResizeObserver(measure).observe(document.body);addEventListener('resize',measure);measure();

 // ---- Reveals, once each. site.js covers the cards and dividers; these are the headings and the text sections.
 if(root.classList.contains('motion')){
  // A heading starts below its own mask, so its label, just above and never moving, is what gets watched.
  const pairs=new Map($$('.display').map(d=>[d.previousElementSibling||d,d]));
  const items=$$('.about-copy>*,.experience [data-n],.publication [data-n],.contact-row>[data-n]');
  $$('.experience strong').forEach((n,i)=>n.style.setProperty('--s',i*.06+'s'));$$('.about-copy>*').forEach((n,i)=>n.style.setProperty('--s',i*.08+'s'));
  $$('.contact-row').forEach((r,i)=>$$('[data-n]',r).forEach(n=>n.style.setProperty('--s',i*.08+'s')));
  let first=true;const settle=()=>setTimeout(()=>first=false,250);document.readyState==='complete'?settle():addEventListener('load',settle);
  const io=new IntersectionObserver(es=>es.forEach(e=>{
   const past=e.boundingClientRect.bottom<0;if(!e.isIntersecting&&!past)return;
   const n=pairs.get(e.target)||e.target;if(first||past)n.classList.add('still');n.classList.add('in');io.unobserve(e.target);
  }),{rootMargin:'0px 0px -8% 0px'});
  [...pairs.keys(),...items].forEach(n=>io.observe(n));
 }
})();
