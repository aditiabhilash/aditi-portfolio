// Homepage, About: one set of closed lines that becomes a record, a coffee cup, a camera and a globe in turn, then a record again.
// Nothing is swapped or faded: every line travels to its place in the next shape. Colour, line weight and size are the Figma wireframe's.
(() => {
 const canvas=document.querySelector('canvas[data-wireframe=about]'),data=window.WIREFRAMES?.about;
 if(!canvas||data?.layers.length!==1)return;
 delete window.WIREFRAMES.about;
 const TAU=Math.PI*2,L=data.layers[0],S=L.samples,N=L.curves*2,HOLD=3.6,MOVE=2.6,STEP=HOLD+MOVE,CX=281,CY=266,BACK=.36;
 const calm=matchMedia('(prefers-reduced-motion: reduce)');

 // ---- Space: x right, y down, z toward the viewer.
 const mul=(a,b)=>[0,1,2].flatMap(r=>[0,1,2].map(c=>a[r*3]*b[c]+a[r*3+1]*b[3+c]+a[r*3+2]*b[6+c]));
 const rx=a=>[1,0,0,0,Math.cos(a),Math.sin(a),0,-Math.sin(a),Math.cos(a)],ry=a=>[Math.cos(a),0,Math.sin(a),0,1,0,-Math.sin(a),0,Math.cos(a)],rz=a=>[Math.cos(a),-Math.sin(a),0,Math.sin(a),Math.cos(a),0,0,0,1];
 // Lines: rings lie flat (around y) or face the viewer (around z). An open line runs out and back, so it closes too.
 const span=(a,b,n)=>Array.from({length:n},(_,i)=>n>1?a+(b-a)*i/(n-1):a),turnAround=f=>span(0,1,97).slice(0,96).map(q=>f(q*TAU));
 const flat=(r,y,x=0,z=0)=>turnAround(a=>[x+r*Math.cos(a),y,z+r*Math.sin(a)]),face=(r,z,x=0,y=0)=>turnAround(a=>[x+r*Math.cos(a),y+r*Math.sin(a),z]);
 const open=(f,n=40)=>{const p=span(0,1,n+1).map(f);return [...p,...p.slice(1,-1).reverse()]},line=(a,b)=>open(q=>a.map((v,i)=>v+(b[i]-v)*q),2);
 const box=(w,h,r,z,x=0,y=0)=>[[1,1,0],[-1,1,1],[-1,-1,2],[1,-1,3]].flatMap(([a,b,k])=>span(0,1,7).map(q=>[x+a*(w/2-r)+r*Math.cos((k+q)*TAU/4),y+b*(h/2-r)+r*Math.sin((k+q)*TAU/4),z]));

 const record=()=>[
  flat(240,0),flat(236,-3),flat(240,8),...span(226,186,9).map(r=>flat(r,-3)),...span(174,136,9).map(r=>flat(r,-3)),...span(124,100,6).map(r=>flat(r,-3)),
  flat(82,-3),flat(77,-3),flat(9,-3),flat(6,8),
  line([-34,-3,-48],[34,-3,-48]),line([-22,-3,-37],[22,-3,-37]),line([-52,-3,34],[-20,-3,34]),line([-48,-3,43],[-24,-3,43]),line([22,-3,34],[50,-3,34])];
 const cup=()=>{
  const r=y=>84+62*Math.pow((92-y)/184,.5),rim=-92,bow=(q,o=0)=>{const a=(q-.5)*2.7;return [126-26*q**4+(76+o)*Math.cos(a),-22+(54+o)*Math.sin(a),0]};
  return [...span(rim,92,12).map(y=>flat(r(y),y)),flat(139,rim),flat(133,-70),flat(66,100),
   ...span(0,TAU,17).slice(0,16).map(a=>open(q=>{const y=rim+184*q;return [r(y)*Math.cos(a),y,r(y)*Math.sin(a)]})),
   turnAround(a=>[62*Math.pow(Math.sin(a),3)*1.05,-70,-5*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))*-.82]), // a heart in the foam
   ...[[11,0],[-11,0],[0,9],[0,-9]].map(([o,z])=>open(q=>{const p=bow(q,o);return [p[0],p[1],z]})),
   ...span(.06,.94,8).map(q=>turnAround(a=>{const p=bow(q,11*Math.cos(a));return [p[0],p[1],9*Math.sin(a)]})),
   flat(212,96),flat(206,97),flat(158,107),flat(104,112),
   ...[-48,0,48].map((x,k)=>open(q=>[x+13*Math.sin(q*6.5+k*1.1),-122-q*86,0]))].map(l=>l.map(([x,y,z])=>[x,y+50,z]))};
 const camera=()=>{
  const w=410,h=252,X=34,Y=14;
  return [box(w-14,h-14,30,54),box(w,h,36,44),box(w,h,36,15),box(w,h,36,-15),box(w,h,36,-44),box(w-14,h-14,30,-54),
   ...[[104,54],[104,62],[98,64],[98,82],[92,84],[92,112],[84,114],[74,112],[60,104],[46,98],[30,96],[14,98]].map(([r,z])=>face(r,z,X,Y)),
   ...span(0,TAU,17).slice(0,16).map(a=>line([X+98*Math.cos(a),Y+98*Math.sin(a),64],[X+92*Math.cos(a),Y+92*Math.sin(a),112])),
   box(74,32,7,55,-142,-84),box(62,20,4,55,-142,-84),face(9,55,166,-86),face(5,55,166,-86),
   flat(27,-126,-138),flat(27,-139,-138),flat(19,-141,-138),flat(36,-126,-62),flat(36,-136,-62),
   ...span(-184,-156,4).map(x=>line([x,-36,55],[x,82,55])),box(230,168,8,-55,-40,6),
   ...[0,6].map(o=>turnAround(a=>[w/2+4+(27-o)*(1-Math.cos(a))+8*Math.sin(a),-52+(1-Math.cos(a))*(74-o)-(26-o)*Math.sin(a),16*Math.sin(a)]))]};
 // Rough coastlines, longitude then latitude.
 const LAND=[
  [-168,66,-156,71,-125,70,-95,69,-82,72,-81,62,-93,58,-82,52,-76,61,-65,60,-56,52,-66,45,-75,38,-81,31,-80,25,-84,30,-97,27,-95,18,-88,21,-87,16,-78,8,-85,10,-95,16,-106,23,-113,31,-118,34,-124,42,-125,49,-135,58,-152,59,-162,55,-165,61],
  [-78,8,-72,12,-60,8,-50,1,-35,-6,-39,-17,-48,-27,-58,-38,-66,-48,-69,-55,-75,-48,-72,-32,-70,-18,-81,-6,-79,1],
  [-6,35,10,37,20,32,32,31,37,21,43,12,51,12,41,-2,40,-15,33,-26,26,-34,18,-34,12,-17,13,-5,9,4,-8,5,-17,14,-16,24,-10,31],
  [-9,37,-9,43,-2,44,-2,49,5,53,9,57,6,62,18,69,28,71,42,67,60,69,73,72,100,77,130,72,160,70,180,67,163,60,157,52,155,59,140,54,130,42,127,35,121,40,122,30,110,21,106,10,103,2,99,9,98,16,91,22,80,14,77,8,73,18,67,25,57,26,59,22,52,16,44,13,35,28,35,36,27,37,22,38,14,45,9,44,0,39,-5,36],
  [114,-22,122,-18,131,-12,137,-15,142,-11,146,-19,153,-27,150,-37,140,-38,131,-32,116,-35],[-55,81,-25,82,-20,72,-43,60,-53,67,-68,77]];
 const globe=()=>{
  const R=178,at=(lon,lat,r=R)=>{const a=lon*TAU/360,b=lat*TAU/360;return [r*Math.cos(b)*Math.sin(a),-r*Math.sin(b),r*Math.cos(b)*Math.cos(a)]};
  const coast=c=>{const o=[];for(let i=0;i<c.length;i+=2){const n=(i+2)%c.length;for(let q=0;q<1;q+=.125)o.push(at(c[i]+(c[n]-c[i])*q,c[i+1]+(c[n+1]-c[i+1])*q,R+1))}return o};
  const arm=(r,z)=>open(q=>{const a=(q-.5)*Math.PI;return [r*Math.cos(a),r*Math.sin(a),z]},60);
  return {spin:[...LAND.map(coast),...span(-60,60,5).map(b=>flat(R*Math.cos(b*TAU/360),-R*Math.sin(b*TAU/360))),...span(0,150,6).map(l=>turnAround(a=>at(l,a*360/TAU)))],
   lean:[arm(199,7),arm(199,-7),arm(191,7),arm(191,-7),flat(6,-191),flat(6,-R),flat(6,191),flat(6,R)],
   stay:[flat(84,216),flat(84,224),flat(76,212),flat(40,205),flat(15,198),...span(0,TAU,7).slice(0,6).map(a=>line([15*Math.cos(a),198,15*Math.sin(a)],[76*Math.cos(a),212,76*Math.sin(a)]))]}};

 // Each shape turns on its own clock, which starts as its lines begin to gather. Parts can turn separately.
 const same=(f,turn,more)=>({...more,make:()=>({spin:f()}),turn:t=>({spin:turn(t)})});
 const forms=[
  same(record,t=>mul(mul(rz(-.16),rx(.92+.07*Math.sin(t*.6))),ry(t*.42)),{back:1,lift:0}), // a flat disc has no far side to dim
  same(cup,t=>mul(rx(.46),ry(-.42+.34*Math.sin(t*.36))),{lift:-22}),
  same(camera,t=>mul(rx(.3),ry(.66-.42*(.5-.5*Math.cos(t*.36)))).map(v=>v*1.1),{lift:18}),
  {make:globe,turn:t=>{const tip=rx(.16),lean=mul(tip,rz(.36));return {spin:mul(lean,ry(.31*t-.1)),lean,stay:tip}},lift:-16}];

 // ---- Every line as S evenly spaced points.
 const even=p=>{
  const n=p.length,at=[0];for(let i=0;i<n;i++){const a=p[i],b=p[(i+1)%n];at.push(at[i]+Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]))}
  const o=new Float32Array(S*3);let k=0;
  for(let j=0;j<S;j++){const d=at[n]*j/S;while(k<n-1&&at[k+1]<=d)k++;const f=(d-at[k])/((at[k+1]-at[k])||1),a=p[k],b=p[(k+1)%n];for(let c=0;c<3;c++)o[j*3+c]=a[c]+(b[c]-a[c])*f}
  return o;
 };
 const load=f=>{const m=f.make(),o=[];for(const part in m)for(const l of m[part])o.push({part,p:even(l)});const n=o.length;while(o.length<N)o.push(o[(o.length-n)*7%n]);return o.slice(0,N)};
 // Turned, with a little perspective, on the canvas.
 const place=(l,M,lift,o)=>{const m=M[l.part],p=l.p;for(let j=0;j<S*3;j+=3){const x=p[j],y=p[j+1],z=p[j+2],Z=m[6]*x+m[7]*y+m[8]*z,k=1700/(1700-Z);o[j]=CX+(m[0]*x+m[1]*y+m[2]*z)*k;o[j+1]=CY+lift+(m[3]*x+m[4]*y+m[5]*z)*k;o[j+2]=Z}return o};

 // ---- Which line becomes which: the pairing, starting point and direction that move everything the least.
 const pair=(A,B)=>{
  const near=new Float32Array(N*N),how=new Int16Array(N*N),G=8,hop=S/16,step=S/G;
  for(let a=0;a<N;a++)for(let b=0;b<N;b++){
   let best=1e9,h=0;
   for(const way of [1,-1])for(let s=0;s<S;s+=hop){let d=0;for(let g=0;g<G&&d<best;g++){const i=g*step*3,j=((s+way*g*step)%S+S)%S*3;d+=(A[a][i]-B[b][j])**2+(A[a][i+1]-B[b][j+1])**2+.4*(A[a][i+2]-B[b][j+2])**2}if(d<best){best=d;h=way*(s+1)}}
   near[a*N+b]=best;how[a*N+b]=h;
  }
  const to=[...Array(N).keys()];
  for(let pass=0;pass<12;pass++){let moved=false;for(let a=0;a<N;a++)for(let b=a+1;b<N;b++)if(near[a*N+to[b]]+near[b*N+to[a]]<near[a*N+to[a]]+near[b*N+to[b]]-1){[to[a],to[b]]=[to[b],to[a]];moved=true}if(!moved)break}
  return to.map((b,a)=>({b,way:Math.sign(how[a*N+b]),from:Math.abs(how[a*N+b])-1}));
 };
 const reorder=(set,map)=>map.map(({b,way,from})=>{const p=new Float32Array(S*3);for(let j=0;j<S;j++){const k=((from+way*j)%S+S)%S*3;p[j*3]=set[b].p[k];p[j*3+1]=set[b].p[k+1];p[j*3+2]=set[b].p[k+2]}return {part:set[b].part,p}});
 const show=(k,set,t)=>set.map(l=>place(l,forms[k].turn(t),forms[k].lift,new Float32Array(S*3)));
 // moves[k]: the lines of shape k and of the next one, in matching order. Worked out one at a time, while shape k is held.
 const sets=[],moves=[],mesh=k=>sets[k]||=load(forms[k]);
 const plan=k=>{if(!moves[k]){const n=(k+1)%forms.length,a=mesh(k),b=mesh(n);moves[k]={a,b:reorder(b,pair(show(k,a,STEP+MOVE/2),show(n,b,MOVE/2)))}}return moves[k]};

 // ---- Drawing. The far side of a solid shape is fainter, so it reads as solid.
 const ctx=canvas.getContext('2d'),P=new Float32Array(S*3),Q=new Float32Array(S*3),smooth=q=>q*q*q*(q*(q*6-15)+10);let t=0;
 function draw(){
  const w=canvas.clientWidth*2,h=canvas.clientHeight*2;if(!w||!h)return; // always 2x: the hairlines break up at 1x
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  const k=Math.floor(t/STEP)%forms.length,s=t%STEP,n=(k+1)%forms.length,q=Math.max(0,(s-HOLD)/MOVE),still=q===0;
  const m=still?(moves[k]||{a:mesh(k)}):plan(k),M=forms[k].turn(MOVE+s),V=still?null:forms[n].turn(s-HOLD);
  const tone=f=>f.back||BACK,back=tone(forms[k])+(tone(forms[n])-tone(forms[k]))*q,far=new Path2D(),near=new Path2D();
  for(let i=0;i<N;i++){
   place(m.a[i],M,forms[k].lift,P);
   if(!still){
    place(m.b[i],V,forms[n].lift,Q);
    const e=smooth(Math.min(1,Math.max(0,q*1.22-.22*(i%L.curves)/L.curves)));for(let j=0;j<S*3;j++)P[j]+=(Q[j]-P[j])*e;
   }
   let path=null;
   for(let j=0;j<=S;j++){
    const a=j%S*3,b=(j+1)%S*3,to=P[a+2]+P[b+2]<-1?far:near;
    if(path)path.lineTo(P[a],P[a+1]);if(j<S&&to!==path){to.moveTo(P[a],P[a+1]);path=to}
   }
  }
  ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,w,h);ctx.setTransform(w/data.w,0,0,h/data.h,0,0);ctx.translate(data.frame[0],data.frame[1]);
  ctx.strokeStyle=L.color;ctx.lineWidth=L.width;ctx.lineJoin='round';
  ctx.globalAlpha=data.alpha*back;ctx.stroke(far);ctx.globalAlpha=data.alpha;ctx.stroke(near);
 }

 let raf=0,last=0,seen=false,ahead=0;
 const frame=ms=>{
  raf=0;const dt=last?Math.min((ms-last)/1000,.05):0;last=ms;t=(t+dt)%(STEP*forms.length);draw();
  const k=Math.floor(t/STEP);if(!moves[k]&&t%STEP<HOLD-.6&&!ahead)ahead=(window.requestIdleCallback||setTimeout)(()=>{ahead=0;plan(k)});
  wake();
 };
 const wake=()=>{if(seen&&!calm.matches&&!document.hidden){if(!raf)raf=requestAnimationFrame(frame)}else{cancelAnimationFrame(raf);raf=last=0}};
 const settle=()=>{if(calm.matches)t=0;draw();wake()}; // reduced motion: the record, still
 new IntersectionObserver(es=>{seen=es.at(-1).isIntersecting;wake()}).observe(canvas);
 new ResizeObserver(settle).observe(canvas);calm.addEventListener('change',settle);document.addEventListener('visibilitychange',wake);
})();
