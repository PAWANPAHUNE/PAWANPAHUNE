import {THREE,C,studio,word,mesh,mat,glow,glass,chrome,wallMat,box,print,rng,mod,lerp,cl,io,out,TAU} from './engine.js';
import RAPIER from 'rapier';
export const OB=[.2,.34],WALL='#0b1546';
const POUR=2.1,DROP=3.3,POP=7.9;                          // seconds: balls in, letters retract, letters return
// a rail: dark metal body with a lit edge
export const railMesh=(L,t,d=1.2)=>{const g=new THREE.Group();g.add(mesh(box(L,t,d,.07),mat('#2747ff',{roughness:.22,clearcoat:1})));const e=mesh(box(L-.16,.055,.05,.02),glow('#9fbcff',1.25),0,t*.0,d/2);g.add(e);return g};
export const seal=(x,y,h,z=.62)=>{const g=new THREE.Group();g.add(mesh(new THREE.CylinderGeometry(.74,.74,h,64),mat('#2747ff',{roughness:.16,metalness:.35,clearcoat:1})));g.position.set(x,y,z);return g};
export default async({phone})=>{await RAPIER.init();
 const w=phone?900:1692,h=phone?1240:980,vw=w/100,vh=h/100;
 const S=studio({w,h,view:vw,ob:OB,key:[-5,7,9],reach:11,dome:'z',N:20,keyI:2.5,domeI:1.1,ambI:.3,bloom:.5}),{scene}=S;
 scene.add(mesh(new THREE.PlaneGeometry(60,40),wallMat(WALL)));
 const white=[mat('#ffffff',{roughness:.34,clearcoat:.3}),mat('#2443ff',{roughness:.4,clearcoat:.4})],D=1.0,letters=[],W0=vw-(phone?1.1:1.5),X0=-vw/2+(phone?.5:.7);
 const lines=phone?[['Pawan',2.75],['Pahune',.1]]:[['Pawan Pahune',1.45]],unit=word(phone?'Pahune':'Pawan Pahune',1,D,white,{track:-.012}).width;
 for(const [s,y] of lines){const g=word(s,W0/unit,D,white,{track:-.012,bevel:.045});g.position.set(X0,y,0);scene.add(g);g.updateMatrixWorld(true);letters.push(...g.letters)}
 const tw=phone?6.2:9.6,th=phone?3.6:3.2,txt=print(tw,th,phone?150:170,g=>{g.fillStyle='#fff';g.textBaseline='top';const a=phone?.62:.86;g.font=`${a}px BC`;
  const T=phone?['AI/ML engineer,','IIT Kharagpur']:['AI/ML engineer,','IIT Kharagpur'];T.forEach((l,i)=>g.fillText(l,0,.02+i*a*1.04));g.fillStyle='#b4c5ff';g.font=`500 ${phone?.38:.42}px Geist`;
  (phone?['I build AI agents, and the','evaluation that keeps','them honest.']:['I build AI agents, and the evaluation','that keeps them honest.']).forEach((l,i)=>g.fillText(l,0,a*2.08+.22+i*(phone?.5:.55)))});
 txt.position.set(X0+.04+tw/2,(phone?-2.45:-1.35)-th/2,.004);scene.add(txt);
 const W=new RAPIER.World({x:0,y:-27,z:0});W.timestep=1/240;const F0=RAPIER.RigidBodyDesc;
 const rail=(x1,y1,x2,y2,t=.17)=>{const L=Math.hypot(x2-x1,y2-y1),a=Math.atan2(y2-y1,x2-x1),m=railMesh(L,t);m.position.set((x1+x2)/2,(y1+y2)/2,.62);m.rotation.z=a;scene.add(m);const q=m.quaternion;
  W.createCollider(RAPIER.ColliderDesc.cuboid(L/2,t/2,.62).setTranslation(m.position.x,m.position.y,.62).setRotation({x:q.x,y:q.y,z:q.z,w:q.w}).setRestitution(.25).setFriction(.08))};
 const px=phone?2.75:5.6,top=phone?-3.35:-2.75;             // pipe mouth
 if(phone){rail(-4.55,-.95,px-1.0,-2.05);rail(4.6,-1.15,px+.72,top+.12)}
 else{rail(-8.55,.85,px-1.2,-1.1);rail(8.6,.35,px+.74,top+.12);rail(px-1.35,-1.75,px-.74,top+.12)}
 const bot=-vh/2,pl=top-bot;
 scene.add(mesh(new THREE.CylinderGeometry(.62,.62,pl+2,64,1,true),glass('#8fb0ff',.2),px,top-(pl+2)/2,.62));
 for(const y of [top,(top+bot)/2+.1]){const r=mesh(new THREE.TorusGeometry(.68,.1,24,80),mat(C.yellow,{roughness:.2}),px,y,.62);r.rotation.x=Math.PI/2;scene.add(r)}
 scene.add(seal(px,bot,1.7));                               // solid sleeve: the next image continues the pipe
 for(const l of letters){const g=l.geometry,p=g.attributes.position,v=new Float32Array(p.count*3),o=new THREE.Vector3().setFromMatrixPosition(l.matrixWorld);for(let i=0;i<p.count;i++)v.set([p.getX(i),p.getY(i),p.getZ(i)],i*3);
  l.home=o;l.body=W.createRigidBody(F0.kinematicPositionBased().setTranslation(o.x,o.y,o.z));l.u=(o.x+vw/2)/vw;
  W.createCollider(RAPIER.ColliderDesc.trimesh(v,g.index?new Uint32Array(g.index.array):Uint32Array.from({length:p.count},(_,i)=>i)).setRestitution(.42).setFriction(.2),l.body)}
 const back=x=>{x=cl(x)-1;return 1+2.2*x*x*x+1.2*x*x};
 const zAt=(l,t)=>t<POP?-(D-.02)*io((t-DROP-l.u*.55)/.42):-(D-.02)*(1-back((t-POP-l.u*.45)/.5));
 const slab=(x,y,z,a,b,c)=>W.createCollider(RAPIER.ColliderDesc.cuboid(a,b,c).setTranslation(x,y,z).setFriction(0).setRestitution(.2));
 slab(0,0,-.5,30,30,.5);slab(0,0,1.76,30,30,.5);slab(-vw/2-.5,0,.6,.5,40,2);slab(vw/2+.5,0,.6,.5,40,2);slab(px-.72,top-4,.6,.1,4,.6);slab(px+.72,top-4,.6,.1,4,.6);
 const DUR=9,FPS=20,r=rng(phone?11:5),n=phone?70:98,balls=[],kinds=[C.yellow,C.yellow,C.sky,C.yellow,C.white,C.yellow,C.red,C.yellow];
 const ms={[C.yellow]:glow('#ffb70f',.52),[C.red]:glow('#ff2450',.55),[C.sky]:glow('#3f74ff',.5),[C.white]:mat('#ffffff',{roughness:.12})};
 for(let i=0;i<n;i++){const R=lerp(.17,.28,r()),b=W.createRigidBody(F0.dynamic().setTranslation((r()-.5)*(vw-1.2),vh/2+.5+r(),.35+r()*.5).setCcdEnabled(true).setEnabled(false));
  W.createCollider(RAPIER.ColliderDesc.ball(R).setRestitution(.45).setFriction(.15),b);
  const m=mesh(new THREE.SphereGeometry(R,40,28),ms[kinds[i%kinds.length]]);m.visible=false;scene.add(m);balls.push({b,m,at:.08+(POUR-.08)*i/n,tr:[]})}
 const steps=240/FPS,F=DUR*FPS;for(let f=0;f<F;f++){for(let s=0;s<steps;s++){const t=(f+s/steps)/FPS;for(const l of letters)l.body.setNextKinematicTranslation({x:l.home.x,y:l.home.y,z:zAt(l,t)});
   for(const q of balls)if(!q.on&&t>=q.at){q.on=1;q.b.setEnabled(true);q.b.setLinvel({x:(q.at*37%2-1)*1.5,y:-4,z:0},true)}W.step()}
  for(const q of balls){const p=q.b.translation();q.tr.push(q.on?[p.x,p.y,p.z]:null)}}
 const low=bot-.3;window.LEFT=balls.filter(q=>q.tr.at(-1)[1]>low).map(q=>q.tr.at(-1).map(v=>+v.toFixed(1)).join(','));window.LAST=Math.max(...balls.map(q=>q.tr.findIndex(p=>p&&p[1]<low)))/FPS;
 return{dur:DUR,size:[w,h],still:2.7,seek(t){t=mod(t,DUR);const f=Math.round(t*FPS)%F;for(const l of letters)l.position.z=zAt(l,t);for(const q of balls){const p=q.tr[f];q.m.visible=!!p&&p[1]>bot-1;if(p)q.m.position.set(...p)}S.render()}}}
