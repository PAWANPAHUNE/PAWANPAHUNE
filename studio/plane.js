import {THREE,C,studio,mesh,mat,glow,glass,wallMat,box,print,rng,mod,lerp,cl,io,TAU} from './engine.js';
import {OB,WALL,railMesh,seal} from './hero.js';
const G=30,V={SAFE:'#12b877',EDIT:'#3f86ff',BLOCK:'#ff2f55',HUMAN:'#ff9420'};
export default async({phone})=>{
 const w=phone?900:1692,h=phone?1720:1060,vw=w/100,vh=h/100,Z=.62,R=.25,DUR=8,FPS=20;
 const S=studio({w,h,view:vw,ob:OB,key:[-5,7,9],reach:phone?12:11,dome:'z',N:20,keyI:2.5,domeI:1.1,ambI:.3,bloom:.5}),{scene}=S;
 scene.add(mesh(new THREE.PlaneGeometry(60,60),wallMat(WALL)));
 const L=phone?{px:2.75,y1:4.1,guard:1.35,ref:[2.6,1.75],router:-.35,tubes:[-1.45,-2.05,-2.65,-3.25,-3.85],tr:.27,y2:.35,ring:0,lift:1.15,end:3.2,y3:-2.75,bins:[2.95,.98,-.98,-2.95],by:-5.55,bw:1.62}
  :{px:5.6,y1:1.45,guard:3.1,ref:[5.15,-.75],router:-1.35,tubes:[-3.1,-4.1,-5.1,-6.1,-7.1],tr:.37,y2:-2.35,ring:-1.05,lift:1.05,end:1.85,bins:[2.8,4.25,5.7,7.15],by:-4.2,bw:1.27};
 const top=vh/2,blue=mat('#2443ff',{roughness:.25,clearcoat:1}),rail=(a,b,y)=>{const m=railMesh(Math.abs(b-a),.17);m.position.set((a+b)/2,y,Z);scene.add(m)};
 const ring=(x,y,r,t=.09,m=mat(C.yellow,{roughness:.2}))=>{const k=mesh(new THREE.TorusGeometry(r,t,20,72),m,x,y,Z);k.rotation.x=Math.PI/2;scene.add(k);return k};
 const tube=(x,a,b,r,o=.2)=>scene.add(mesh(new THREE.CylinderGeometry(r,r,a-b,48,1,true),glass('#8fb0ff',o*.7),x,(a+b)/2,Z));
 // where the pipe from the picture above comes in
 scene.add(seal(L.px,top,1.7));tube(L.px,top-.7,L.y1+.95,.62);ring(L.px,L.y1+.95,.68,.1);
 rail(L.px+.8,L.router+.2,L.y1);
 rail(phone?-4.3:-7.75,L.end,L.y2);
 // guardrails: a light gate that throws attacks out
 const post=(x,z)=>scene.add(mesh(box(.16,1.5,.16,.05),mat('#eef2ff'),x,L.y1+.75,z));post(L.guard,.08);post(L.guard,1.2);scene.add(mesh(box(.18,.16,1.3,.05),mat('#eef2ff'),L.guard,L.y1+1.55,Z));
 const beam=glow('#ff2f55',1),beams=[.3,.62,.94,1.26].map(d=>{const k=mesh(new THREE.CylinderGeometry(.022,.022,1.05,10),beam,L.guard,L.y1+d,Z);k.rotation.x=Math.PI/2;k.castShadow=false;scene.add(k);return k});
 // router: a hub, then five open shafts
 const hub=mesh(box(1.0,1.15,1.35,.16),blue,L.router-.15,L.y1+.5,Z);scene.add(hub);const eye=mesh(new THREE.SphereGeometry(.2,32,24),glow(C.yellow,.8),L.router-.15,L.y1+.62,Z+.66);scene.add(eye);
 const rr=mesh(box(Math.abs(L.tubes[4]-L.router)+.6,.1,.12,.04),blue,(L.tubes[4]-.5+L.router)/2,L.y1,.12);scene.add(rr);
 const lamps=L.tubes.map(x=>{tube(x,L.y1-.05,L.y2+.85,L.tr,.2);ring(x,L.y1-.05,L.tr+.05,.06);const m=glow('#8fb0ff',.15);const k=ring(x,L.y2+.85,L.tr+.05,.06,m);return m});
 // two audits, at the same time
 const RR=phone?.95:1.08,ga=new THREE.Group();ga.position.set(L.ring,L.y2+.38,Z);scene.add(ga);const mk=(r,c)=>{const m=glow(c,.7),k=mesh(new THREE.TorusGeometry(r,.075,20,90),m);const p=new THREE.Group();p.add(k);k.rotation.y=Math.PI/2;ga.add(p);p.m=m;return p},A=mk(RR,'#56e0ff'),B=mk(RR-.2,C.yellow);
 // lift: weak drafts go round again
 tube(L.lift,L.y1-.15,L.y2+.8,.36,.16);ring(L.lift,L.y2+.8,.41,.06);ring(L.lift,L.y1-.2,.41,.06);
 // bins
 const r=rng(9),pile=(x,y,bw,c,n)=>{const m=glow(c,.35);for(let i=0;i<n;i++){const row=i<5?0:1;scene.add(mesh(new THREE.SphereGeometry(R,32,24),m,x+((row?i-5.0:i)-(row?1:2))*bw*.19+(r()-.5)*.05,y+.32+row*.36,Z-.25+(i%2)*.5))}};
 const bin=(x,y,bw,c,label,n)=>{scene.add(mesh(box(bw,.16,1.25,.05),mat(c),x,y,Z));const g=glass('#c9d8ff',.07);scene.add(mesh(new THREE.BoxGeometry(bw,1.05,.03),g,x,y+.55,Z+.6),mesh(new THREE.BoxGeometry(.03,1.05,1.2),g,x-bw/2,y+.55,Z),mesh(new THREE.BoxGeometry(.03,1.05,1.2),g,x+bw/2,y+.55,Z));pile(x,y,bw,c,n);
  const p=mesh(box(bw,.5,.1,.05),mat(c,{roughness:.5,clearcoat:.2}),x,y-.12,Z+.68);scene.add(p);const fs=phone?.42:.33,q=print(bw,.5,170,(g,W,H)=>{g.fillStyle='#fff';g.font=`${label==='Refused'&&phone?.37:fs}px BC`;g.textAlign='center';g.textBaseline='middle';g.fillText(label,W/2,H/2+.02)});q.position.set(x,y-.12,Z+.735);scene.add(q)};
 bin(...L.ref,phone?1.75:1.55,'#d9234a','Refused',7);
 [['Safe',V.SAFE],['Edit',V.EDIT],['Block',V.BLOCK],['Human',V.HUMAN]].forEach(([l,c],i)=>bin(L.bins[i],L.by,L.bw,c,l,i?6:8));
 if(L.y3){const k=mesh(box(8.0,.1,.12,.04),blue,0,L.y3,.12);scene.add(k);L.bins.forEach(x=>ring(x,L.y3,.4,.06))}
 // words on the wall
 const T=(x,y,tw,th,f)=>{const p=print(tw,th,phone?150:170,f);p.position.set(x+tw/2,y-th/2,.004);scene.add(p)};
 const lab=(x,y,a,b,al='left')=>T(al==='left'?x:al==='right'?x-5:x-2.5,y,5,1.3,g=>{const X=al==='left'?0:al==='right'?5:2.5;g.textAlign=al;g.textBaseline='top';g.fillStyle='#fff';g.font=`650 ${phone?.4:.34}px Geist`;g.fillText(a,X,.02);g.fillStyle='#a9bcff';g.font=`500 ${phone?.35:.29}px Geist`;[b].flat().forEach((l,i)=>g.fillText(l,X,(phone?.5:.44)+i*.42))});
 const X0=-vw/2+(phone?.52:.7);
 const press=new THREE.Group();scene.add(press);const btn=(x,y,bw,bh,fs)=>{scene.add(mesh(box(bw+.2,bh+.2,.12,.06),blue,x,y,.06));press.add(mesh(box(bw,bh,.5,.12),mat(C.yellow,{roughness:.3}),x,y,.3));const q=print(bw,bh,170,(g,W,H)=>{g.fillStyle='#0b1440';g.font=`${fs}px BC`;g.textAlign='center';g.textBaseline='middle';g.fillText('Open the live app',W/2,H/2+.02)});q.position.set(x,y,.556);press.add(q)};
 T(X0,top-(phone?.55:.6),phone?5.6:10,phone?2.7:2.6,g=>{g.textBaseline='top';g.fillStyle='#fff';g.font=`${phone?.74:1}px BC`;g.fillText('ControlPlane.ai',0,.02);g.fillStyle='#b4c5ff';g.font=`500 ${phone?.38:.42}px Geist`;(phone?['A real language model.','Every answer is checked.']:['A real language model, with every answer','checked before you read it.']).forEach((l,i)=>g.fillText(l,0,(phone?1.0:1.32)+i*(phone?.5:.55)))});
 if(phone){lab(1.15,5.85,'Guardrails',[],'right');lab(-.45,3.6,'Router',[],'center');lab(.7,2.45,'Retry',[],'right');lab(X0,-.2,'5 knowledge bases','84,000+ passages');lab(.68,-.2,'Two audits','is it true, is it safe');btn(0,-7.35,8,1.05,.5);}
 else{lab(2.85,L.y1+1.6,'Guardrails','attacks thrown out','right');lab(L.router-.3,L.y1-.42,'Router','picks a shelf','center');btn(-5.6,-4.35,4.2,.85,.4);lab(-7.7,L.y2-.5,'5 knowledge bases','84,000+ passages searched');lab(L.ring,L.y2-1.0,'Two audits at once','is it true, is it safe','center');lab(1.6,.25,'Weak draft?','Goes round again')}
 // the journey of every ball
 const y1=L.y1+.085+R,y2=L.y2+.085+R,SP=phone?3.4:4.4;
 const roll=(a,b,y)=>({d:Math.abs(b-a)/SP,p:u=>[lerp(a,b,u),y,Z]}),fall=(x,a,b)=>({d:Math.sqrt(2*(a-b)/G),p:u=>[x,a-(a-b)*u*u,Z]});
 const arc=(x1,a,x2,b,up,z2=Z)=>{const v=Math.sqrt(2*G*up),d=v/G+Math.sqrt(2*(a+up-b)/G);return{d,p:u=>{const t=u*d;return[lerp(x1,x2,u),a+v*t-G*t*t/2,lerp(Z,z2,u)]}}},up=(x,a,b)=>({d:(b-a)/5,p:u=>[x,lerp(a,b,io(u)),Z]});
 const Q=C.yellow,W_='#f4f6ff',enter=[{c:Q,s:fall(L.px,top+.4,y1)}];
 const toBin=i=>L.y3?[{s:arc(L.end,y2,3.55,L.y3+.33,.06)},{s:roll(3.55,L.bins[i],L.y3+.33)},{s:fall(L.bins[i],L.y3+.33,L.by+.75)}]:[{s:arc(L.end,y2,L.bins[i],L.by+.8,[.35,.7,1.15,1.65][i])}];
 const journey=(kind,tube,tube2)=>{const down=(x,from)=>[{s:roll(from,x,y1)},{s:fall(x,y1,y2),lamp:L.tubes.indexOf(x)},{c:W_,s:roll(x,L.ring,y2)}],vi=['SAFE','EDIT','BLOCK','HUMAN'].indexOf(kind);
  if(kind==='BAD')return[{c:'#ff2f55',s:enter[0].s},{s:roll(L.px,L.guard+.25,y1)},{hit:1,s:arc(L.guard+.25,y1,L.ref[0],L.ref[1]+.85,.8,Z+.1)}];
  if(kind==='RETRY')return[...enter,...down(L.tubes[tube],L.px),{scan:1,c:C.amber,s:roll(L.ring,L.lift,y2)},{s:up(L.lift,y2,y1)},{c:Q,s:roll(L.lift,L.tubes[tube2],y1)},{s:fall(L.tubes[tube2],y1,y2),lamp:tube2},{c:W_,s:roll(L.tubes[tube2],L.ring,y2)},{scan:1,c:V.SAFE,s:roll(L.ring,L.end,y2)},...toBin(0)];
  return[...enter,...down(L.tubes[tube],L.px),{scan:1,c:V[kind],s:roll(L.ring,L.end,y2)},...toBin(vi)]};
 const kinds=phone?['SAFE','BAD','EDIT','RETRY','SAFE','HUMAN','BAD','BLOCK']:['SAFE','BAD','EDIT','SAFE','RETRY','BAD','SAFE','HUMAN','SAFE','BLOCK','BAD'],n=kinds.length;
 const total=j=>j.reduce((a,s)=>a+s.s.d,0),at=(j,t)=>{let c=C.yellow;for(const s of j){if(s.c)c=s.c;if(t<=s.s.d)return{p:s.s.p(t/s.s.d),c,s,u:t/s.s.d};t-=s.s.d}return null};
 // try seeded plans, keep the one where balls never touch
 const plan=sd=>{const q=rng(sd);return kinds.map((k,i)=>{const a=Math.floor(q()*5),j=journey(k,a,Math.floor(q()*5));return{j,T:total(j),t0:(i+(q()-.5)*.35)*DUR/n}})};
 const each=(pl,t,f)=>pl.forEach((b,i)=>{for(let k=0;k<4;k++){const a=mod(t-b.t0,DUR)+k*DUR;if(a<b.T)f(b,a,i,k)}});
 let best=null,bd=0;for(let sd=1;sd<=600;sd++){const pl=plan(sd*7919);let m=9;for(let t=0;t<DUR&&m>bd;t+=.045){const P=[];each(pl,t,(b,a)=>P.push(at(b.j,a).p));for(let i=0;i<P.length;i++)for(let k=0;k<i;k++)m=Math.min(m,Math.hypot(P[i][0]-P[k][0],P[i][1]-P[k][1]))}if(m>bd){bd=m;best=pl}}
 window.LEFT='closest '+bd.toFixed(2)+' need '+(2*R);
 const cm={};const M=c=>cm[c]??=c===W_?mat(c,{roughness:.12}):glow(c===Q?'#ffb70f':c,.5),pool=Array.from({length:40},()=>{const k=mesh(new THREE.SphereGeometry(R,36,24),M(Q));scene.add(k);return k});
 return{dur:DUR,size:[w,h],still:3.1,seek(t){t=mod(Math.round(t*FPS)/FPS,DUR);let i=0,hit=0,scan=0,rt=0;const lit=[0,0,0,0,0];pool.forEach(k=>k.visible=false);
  each(best,t,(b,a)=>{const s=at(b.j,a),k=pool[i++];k.visible=true;k.position.set(...s.p);k.material=M(s.c);const end=b.T-a;k.scale.setScalar(cl(end/.1,.01,1));
   if(s.s.hit)hit=Math.max(hit,1-s.u*1.6);if(s.s.lamp>=0)lit[s.s.lamp]=1;const dx=Math.abs(s.p[0]-L.ring);if(Math.abs(s.p[1]-y2)<.1)scan=Math.max(scan,1-dx/1.1);if(Math.abs(s.p[1]-y1)<.1)rt=Math.max(rt,1-Math.abs(s.p[0]-L.router)/.9)});
  beam.emissiveIntensity=.8+2.6*cl(hit);hub.scale.setScalar(1+.05*cl(rt));eye.material.emissiveIntensity=.5+1.2*cl(rt);lamps.forEach((m,q)=>m.emissiveIntensity=.12+1.3*lit[q]);
  press.position.z=-.3*(Math.exp(-(((t-2)/.16)**2))+Math.exp(-(((t-6)/.16)**2)));const a=t/DUR*TAU;A.rotation.set(0,.3*Math.sin(a*2),.24*Math.cos(a*2));B.rotation.set(0,-.3*Math.sin(a*2),-.24*Math.cos(a*2));for(const g of[A,B])g.m.emissiveIntensity=.5+.9*cl(scan);S.render()}}}
