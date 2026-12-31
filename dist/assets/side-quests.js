// /side-quests/ only: the record, the postcards, the filmstrip and the enlarged photo.
(() => {
 const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
 const calm=matchMedia('(prefers-reduced-motion: reduce)'),two=n=>String(n).padStart(2,'0'),wait=ms=>new Promise(r=>setTimeout(r,calm.matches?0:ms));
 const count=(kind,n,of)=>{$(`[data-count=${kind}]`).textContent=two(n+1)+' / '+two(of)};
 const onPress=(kind,f)=>$$(`[data-${kind}]`).forEach(b=>b.addEventListener('click',()=>f(+b.dataset[kind])));

 // ---- Record: back into the sleeve, the cover changes, out again. Quick presses skip ahead to the last one asked for.
 const player=$('#player'),sleeves=$$('.sleeve',player);let album=0,shown=0,busy=false;
 async function play(){
  if(busy)return;busy=true;
  while(shown!==album){
   player.classList.add('away');await wait(560);
   shown=album;sleeves.forEach((s,i)=>s.classList.toggle('on',i===shown));
   const {title,artist}=sleeves[shown].dataset;
   $('.label span').textContent=$('#album-link span').textContent=title;$('#album-link').href=sleeves[shown].href;$('.label small').textContent=$('.album>span').textContent=artist;
   await wait(200);player.classList.remove('away');await wait(600);
  }
  busy=false;
 }
 onPress('album',d=>{album=(album+d+sleeves.length)%sleeves.length;count('album',album,sleeves.length);play()});
 new IntersectionObserver(es=>player.classList.toggle('rest',!es.at(-1).isIntersecting)).observe(player);

 // ---- Postcards: the top one is lifted off and goes to the bottom of the pile, or comes back from it.
 const cards=$$('.card'),N=cards.length;let place=0,moving=null;
 const flip=(c,on)=>c.setAttribute('aria-pressed',on);
 const settle=()=>{cards.forEach((c,i)=>{const p=(i-place+N)%N;c.classList.remove('lift');c.dataset.pos=p;c.inert=p!==0;if(p)flip(c,false)})};
 cards.forEach(c=>c.addEventListener('click',()=>flip(c,c.getAttribute('aria-pressed')!=='true')));
 onPress('place',async d=>{
  if(moving){clearTimeout(moving);moving=null;settle()}
  const old=place;place=(place+d+N)%N;count('place',place,N);
  $('#place-now').textContent=cards[place].getAttribute('aria-label').split('. flip')[0];
  if(calm.matches)return settle();
  cards[d>0?old:place].classList.add('lift');moving=setTimeout(()=>{moving=null;settle()},d>0?290:170);
 });

 // ---- Filmstrip: one long loop, drawn twice so the join is never seen. It drifts, and stops for a pointer, a focus or a drag.
 const film=$('#film'),reel=$('.reel',film),originals=$$('.frame',reel),viewer=$('#viewer');
 for(const f of originals){const c=f.cloneNode(true);c.setAttribute('aria-hidden','true');$('button',c).tabIndex=-1;reel.append(c)}
 const shots=$$('.shot',reel),K=originals.length;film.classList.add('live');
 let x=0,speed=0,push=0,goal=null,over=false,focus=false,held=null,quiet=0,near=false,raf=0,last=0,len=1;
 const measure=()=>{const was=len;len=originals[0].offsetWidth*K;x*=len/was;if(goal!==null)goal*=len/was;place_()};
 const place_=()=>{const w=((x%len)+len)%len;reel.style.transform=`translate3d(${(-w).toFixed(2)}px,0,0)`};
 const frame=ms=>{
  raf=0;const dt=last?Math.min((ms-last)/1000,.05):0;last=ms;
  const drift=!(over||focus||held||viewer.open||calm.matches)&&quiet<=0&&goal===null;quiet=Math.max(0,quiet-dt);
  speed+=((drift?26:0)-speed)*(1-Math.exp(-dt*(drift?1.4:6)));
  if(goal!==null){const k=1-Math.exp(-dt*7);x+=(goal-x)*k;if(Math.abs(goal-x)<.4){x=goal;goal=null}}
  else if(!held){x+=(speed+push)*dt;push*=Math.exp(-dt*3.2);if(Math.abs(push)<4)push=0}
  place_();
  if(near&&!document.hidden&&(goal!==null||push||held||speed>.05||(!calm.matches&&!over&&!focus&&!viewer.open)))raf=requestAnimationFrame(frame);else last=0;
 };
 const wake=()=>{if(!raf&&near)raf=requestAnimationFrame(frame)};
 const glide=to=>{push=0;quiet=2.5;if(calm.matches){x=to;goal=null;place_()}else{goal=to;wake()}};
 onPress('film',d=>{const w=len/K,from=goal??x;glide((d>0?Math.floor(from/w+.02)+1:Math.ceil(from/w-.02)-1)*w)});
 film.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')over=true});
 film.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){over=false;wake()}});
 film.addEventListener('focusin',e=>{
  if(!e.target.matches(':focus-visible'))return;focus=true;push=0;
  // Keyboard: bring the focused frame fully into view, by the shortest way round.
  const b=e.target.closest('.frame').getBoundingClientRect(),room=Math.min(24,innerWidth*.05);
  let to=b.left<room?x+b.left-room:b.right>innerWidth-room?x+b.right-innerWidth+room:null;
  if(to!==null){if(to-x>len/2)to-=len;else if(x-to>len/2)to+=len;glide(to)}
 });
 film.addEventListener('focusout',()=>{focus=false;wake()});
 // Drag and swipe. A press that hardly moves is still a click.
 let moved=0;
 film.addEventListener('pointerdown',e=>{if(e.button)return;held={id:e.pointerId,at:e.clientX,x,t:e.timeStamp,v:0};moved=0;goal=null;push=0;speed=0;wake()});
 addEventListener('pointermove',e=>{
  if(!held||e.pointerId!==held.id)return;const d=e.clientX-held.at;moved=Math.max(moved,Math.abs(d));if(moved<6)return;
  if(!film.classList.contains('held')){film.classList.add('held');film.setPointerCapture(e.pointerId)}
  const to=held.x-d,dt=(e.timeStamp-held.t)/1000;if(dt>0)held.v=held.v*.6+(to-x)/dt*.4;held.t=e.timeStamp;x=to;place_();
 });
 const drop=e=>{if(!held||e.pointerId!==held.id)return;if(!calm.matches&&moved>=6&&e.timeStamp-held.t<80)push=Math.max(-1800,Math.min(1800,held.v));held=null;film.classList.remove('held');quiet=e.pointerType==='mouse'?.6:2.5;wake()};
 addEventListener('pointerup',drop);addEventListener('pointercancel',drop);
 film.addEventListener('click',e=>{if(moved>=6&&e.detail){e.stopPropagation();e.preventDefault()}},true);
 film.addEventListener('dragstart',e=>e.preventDefault());
 // A sideways trackpad scroll moves the film; an ordinary one still scrolls the page.
 film.addEventListener('wheel',e=>{if(Math.abs(e.deltaX)<=Math.abs(e.deltaY))return;e.preventDefault();goal=null;push=0;x+=e.deltaX;quiet=1.5;place_();wake()},{passive:false});
 new IntersectionObserver(es=>{near=es.at(-1).isIntersecting;wake()},{rootMargin:'80px'}).observe(film);
 new ResizeObserver(measure).observe(originals[0]);document.addEventListener('visibilitychange',wake);calm.addEventListener('change',wake);
 // Pictures just off screen load before they arrive.
 const load=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){shots.forEach(s=>$('img',s).loading='eager');load.disconnect()}}),{rootMargin:'500px'});load.observe(film);

 // ---- Enlarged photo: a native dialog, so focus stays inside, Escape closes it, and focus returns to the frame.
 const print=$('.print',viewer),words=$('figcaption',viewer);let open=0;
 const view=i=>{
  open=(i+K)%K;const from=$('img',shots[open]),img=new Image();img.alt=from.alt;img.className=from.className;img.style.cssText=from.style.cssText;img.src=from.src;
  const full=new Image();full.onload=()=>{if(print.contains(img))img.src=full.src};full.src=shots[open].dataset.full; // the small one shows at once, the sharp one follows
  print.replaceChildren(img);const said=document.createElement('div');said.append(Object.assign(document.createElement('span'),{className:'cafe',textContent:shots[open].dataset.cafe}),$('.caption em',shots[open].closest('.frame')).cloneNode(true));words.replaceChildren(said,Object.assign(document.createElement('span'),{textContent:two(open+1)+' / '+two(K)}));
 };
 shots.forEach((s,i)=>s.addEventListener('click',()=>{view(i%K);viewer.showModal();document.documentElement.style.overflow='hidden'}));
 $$('.step',viewer).forEach(b=>b.addEventListener('click',()=>view(open+ +b.dataset.step)));
 $('.close',viewer).addEventListener('click',()=>viewer.close());
 viewer.addEventListener('click',e=>{if(e.target===viewer)viewer.close()});
 viewer.addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();view(open+d)}});
 viewer.addEventListener('close',()=>{document.documentElement.style.overflow='';quiet=1.5;wake()});
 measure();
})();
