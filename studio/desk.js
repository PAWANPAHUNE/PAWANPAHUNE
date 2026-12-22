// the audit desk: claims ride in on a belt, a stamp comes down on each one
import {THREE,C,studio,mesh,mat,glow,wallMat,box,print,mod,lerp,cl,io,out,ss,TAU} from './engine.js';
import {OB,WALL} from './hero.js';
const V={SAFE:'#0b9a63',EDIT:'#2459e8',BLOCK:'#d3203f',HUMAN:'#d97706'},CARDS=[['Won AiroThon','2025','SAFE'],['Did five','internships','EDIT'],['Best engineer','alive','BLOCK'],['Would fit','my team','HUMAN']];
const ink=(v,w,h)=>print(w,h,150,(g,W,H)=>{g.translate(W/2,H/2);g.rotate(-.09);g.strokeStyle=g.fillStyle=V[v];g.lineWidth=.1;const a=v==='HUMAN'?2.75:2.3;g.beginPath();g.roundRect(-a/2,-.5,a,1,.16);g.stroke();g.font=v==='HUMAN'?'.64px BC':'.78px BC';g.textAlign='center';g.textBaseline='middle';g.fillText(v,0,.04)});
export default async({phone})=>{const w=phone?900:1692,h=phone?1040:800,vw=w/100,vh=h/100,DUR=8,B=DUR/4;
 const S=studio({w,h,view:vw,ob:null,center:[0,0,0],az:0,el:.8,key:[-5,10,3],reach:11,dome:'y',N:20,keyI:2.3,domeI:1.0,ambI:.35,bloom:.45}),{scene}=S;
 const fl=mesh(new THREE.PlaneGeometry(90,90),wallMat(WALL));fl.rotation.x=-Math.PI/2;scene.add(fl);
 const cz=phone?3.4:2.15,cx=phone?0:3.2,gap=5.3;
 scene.add(mesh(box(60,.3,3.7,.1),mat('#2443ff',{roughness:.35}),0,.15,cz));const slats=Array.from({length:44},(_,i)=>{const m=mesh(box(.07,.03,3.5,.01),mat('#1a30c4'),0,.305,cz);scene.add(m);return m});
 for(const z of[-1.9,1.9])scene.add(mesh(box(60,.42,.16,.06),mat(C.yellow,{roughness:.3}),0,.21,cz+z));
 const cards=CARDS.map(([a,b,v])=>{const g=new THREE.Group();g.add(mesh(box(4.5,.12,2.75,.05),mat('#ffffff',{roughness:.5,clearcoat:.2})));const t=print(4.5,2.75,150,(c,W,H)=>{c.fillStyle='#0b1440';c.textBaseline='top';c.scale(1,1.38);c.font='.56px BC';c.fillText(a,.3,.17);c.fillText(b,.3,.72)});t.rotation.x=-Math.PI/2;t.position.y=.065;g.add(t);const k=ink(v,4.4,1.9);k.scale.y=1.2;k.rotation.x=-Math.PI/2;k.position.set(v==='HUMAN'?.6:.85,.07,.72);g.add(k);g.k=k;scene.add(g);return g});
 const pr=[[0,.42],[1.15,.42],[1.2,.5],[1.2,.8],[1.1,.92],[.55,1.02],[.34,1.3],[.3,1.9],[.42,2.35],[.62,2.75],[.6,3.15],[.36,3.45],[0,3.52]].map(p=>new THREE.Vector2(...p)),st=new THREE.Group(),bd=mat(C.yellow,{roughness:.25,clearcoat:1});
 st.add(mesh(new THREE.LatheGeometry(pr.slice(0,5).concat(new THREE.SplineCurve(pr.slice(5)).getPoints(50)),96),(bd.side=2,bd)),mesh(box(3.3,.42,1.6,.12),mat('#2443ff',{roughness:.3}),0,.27,0),mesh(box(3.0,.12,1.35,.04),mat('#0a1030'),0,.03,0));scene.add(st);
 const q=S.cam.quaternion,vv=(x,y,z)=>new THREE.Vector3(x,y,z).applyQuaternion(q),X0=phone?.52:.7,tw=9.5,th=3;
 const hud=print(tw,th,phone?150:170,(g)=>{g.textBaseline='top';g.fillStyle='#fff';g.font=`${phone?.86:1.05}px BC`;g.fillText('Now audit me',0,0);g.fillStyle='#b4c5ff';g.font=`500 ${phone?.38:.42}px Geist`;(phone?['Pick a claim below. A program','checks it and replies.']:['Pick a claim below. A program checks','it against my work and replies.']).forEach((l,i)=>g.fillText(l,0,(phone?1.12:1.38)+i*.54))});
 hud.material.depthTest=false;hud.renderOrder=99;hud.quaternion.copy(q);hud.position.copy(vv(-vw/2+X0+tw/2,vh/2-(phone?.5:.6)-th/2,30));scene.add(hud);
 return{dur:DUR,size:[w,h],still:1.05,seek(t){t=mod(t,DUR);const n=Math.floor(t/B),u=(t-n*B)/B,sh=n+io((u-.62)/.38);
  slats.forEach((m,i)=>m.position.x=mod(i*.6-sh*gap,26.5)-13.25+0);
  cards.forEach((g,i)=>{const d=mod(i-sh+1.5,4)-1.5;g.position.set(cx+d*gap,.36,cz);g.visible=Math.abs(d*gap)<14;const hit=(d<-.001)||(Math.abs(d)<.001&&u>=.3);g.k.visible=hit&&d>-1.49;const j=Math.abs(d)<.001?Math.exp(-(((u-.31)/.03)**2)):0;g.position.y-=.03*j});
  const down=u<.3?Math.pow(cl((u-.14)/.16),3):1-out((u-.36)/.3),lift=.18*Math.sin(cl(u/.14)*Math.PI);st.position.set(cx+.7+(1-down)*.5,.42+(1-down)*2.1+lift,cz+.55-(1-down)*1.1);st.rotation.set(-.16*(1-down),0,-.14*(1-down)-.09*0);st.rotation.y=.09*down;S.render()}}}
