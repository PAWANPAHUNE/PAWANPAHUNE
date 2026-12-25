const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*x*(x*(x*6-15)+10)},mix=(a,b,k)=>a+(b-a)*k,TAU=6.28318;
const orb=(d,a,e)=>[d*Math.sin(a),e,d*Math.cos(a)];
// base look per sculpture: distance, height, angle, target, dark and light exposure
const V={name:{d:3.72,e:.12,a:0},embed:{d:3.35,e:.9,a:0,x:.62,xl:.8},
 foliox:{d:5.3,e:1.45,a:.38,at:[0,.02,0]},ciat:{d:4.7,e:.9,a:0,at:[0,-.02,0]},courser:{d:5.0,e:1.5,a:.0,at:[0,.0,0]},deakin:{d:5.5,e:.8,a:0},
 finbuzz:{d:5.2,e:.45,a:-.35,at:[0,-.05,0]},vlm:{d:4.2,e:-.9,a:.35},speech:{d:5.2,e:.6,a:.35},medical:{d:4.2,e:.2,a:.28,at:[0,.06,0]},arxiv:{d:5.0,e:.8,a:0,at:[0,.0,0]},truck:{d:5.2,e:1.9,a:-.1,at:[0,.08,0]}};
const X=(v,l)=>l?(v.xl??1)*1.1:(v.x??1)*1.5;
const intern=n=>({w:900,h:660,dur:6,shapes:[n],at:(t,l)=>{const v=V[n],a=v.a+.30*Math.sin(t/6*TAU);return{a:n,b:n,u:1,eye:orb(v.d*({foliox:.90,ciat:.84,courser:.90,deakin:.86}[n]),a,v.e),at:v.at,fov:30,aper:.009,size:.0040,expo:X(v,l),time:0,drift:0,edge:[.03,.03]}}});
const REEL=['finbuzz','vlm','speech','medical','arxiv','truck'],NAMES=['FinBuzz.AI','NanoVLM + Diffusion','Speech to text','Medical imaging','arXiv curator','Weather routing'],D=2.7;
const ink=l=>l?'#1f2328':'#efe6d2',dim=l=>l?'#59636e':'#9198a1',hot=l=>l?'#d92a10':'#ff5a38';
const HIT=[{"p": [1.0836, -0.1076, 0.2657], "t": "“how could I receive a refund?”", "s": "85%"}, {"p": [1.0841, -0.0995, 0.2595], "t": "“I don't know how I can obtain a refund”", "s": "81%"}, {"p": [1.0797, -0.1068, 0.2527], "t": "“i dont know how to request a refund”", "s": "77%"}],Q=[1.0825, -0.1046, 0.2593];
const plane=(w,h,ph)=>({w,h,dur:11,shapes:['embed'],at:(t,l)=>{const k=ss(.8,4.2,t)*(1-ss(8.7,11,t)),a=.35+.5*Math.sin((t/11)*TAU)*.6;
  const d=mix(ph?5.6:4.3,ph?2.0:1.6,k),off=mix(ph?0:.52,ph?0:.24,k),oy=mix(ph?-.05:0,ph?-.02:0,k);const at=[0,1,2].map(i=>mix(0,Q[i],k));const r=[Math.cos(a),0,-Math.sin(a)];at[0]-=r[0]*off;at[2]-=r[2]*off;at[1]-=oy;
  const e=orb(d,a,mix(.9,.35,k));const eye=[at[0]+e[0],at[1]+e[1],at[2]+e[2]];
  return{a:'embed',b:'embed',u:1,eye,at,fov:28,focus:Math.hypot(e[0],e[1],e[2]),aper:mix(.008,.016,k),size:.0034,expo:X(V.embed,l)*mix(1,1.15,k),drift:0,edge:[.06,.12],pulse:[...Q,t>1.6&&t<6?ss(1.6,6,t)*1.6:0],pulseCol:l?[.7,.7,.7]:[1.3,1.2,1.0],mask:ph?[.25,.33,0,1]:[.33,.50,1,0]}},
 over:(x,t,l,P)=>{const f=ph?1.25:1,L=ph?48:0,fade=1-ss(10,10.8,t);x.textBaseline='alphabetic';x.fillStyle=ink(l);
  const q=ph?['How do I get a refund','for an order I never','received?']:['How do I get','a refund for an','order I never','received?'];x.font=`800 ${ph?62:66}px Ar`;x.fontStretch='semi-expanded';x.globalAlpha=1;
  const y0=ph?90:150;q.forEach((s,i)=>x.fillText(s,L,y0+i*(ph?68:74)));
  let y=ph?h-250:590;HIT.forEach((c,i)=>{const o=ss(4.0+i*.45,4.7+i*.45,t)*(1-ss(8.5,9.0,t));if(o<=0)return;const p=P(c.p),yy=y+i*(ph?92:104);x.globalAlpha=o;x.strokeStyle=hot(l);x.lineWidth=2.5;x.beginPath();x.arc(p[0],p[1],15,0,TAU);x.stroke();
   if(ph){if(i==0){x.beginPath();x.moveTo(p[0],p[1]+15);x.lineTo(p[0],mix(p[1]+15,yy-52,o));x.stroke()}}else{const tx=L+x_w(x,c,ph);x.beginPath();x.moveTo(p[0]-15,p[1]);x.lineTo(mix(p[0],tx+20,o),mix(p[1],yy-11,o));x.stroke();}
   x.font=`600 ${ph?40:38}px Ho`;x.fillStyle=ink(l);x.fillText(c.t,L,yy);x.font=`400 ${ph?30:28}px Ho`;x.fillStyle=dim(l);x.fillText(`0.${c.s.slice(0,2)} cosine similarity`,L,yy+(ph?36:36))});
  x.globalAlpha=1}});
const x_w=(x,c,ph)=>{x.font=`600 ${ph?40:38}px Ho`;return x.measureText(c.t).width};
export const scenes={
 hero:{w:1692,h:1000,dur:10,shapes:['name','embed'],at:(t,l)=>{const u=ss(2.0,4.7,t)*(1-ss(6.5,9.3,t)),a=.10*Math.sin(t/10*TAU*2)*(1-u)+TAU*ss(1.8,9.4,t),n=V.name,m=V.embed;
  return{a:'name',b:'embed',u,eye:orb(mix(n.d,m.d,u),a,mix(n.e,m.e,u)),aper:mix(.004,.012,u),size:mix(.0031,.0034,u),expo:mix(X(n,l)*1.0,X(m,l),u),swirl:1.5,spread:1.0,drift:0,time:0,edge:[mix(.005,.12,u),mix(.04,.2,u)],fov:27}}},
 plane:plane(1692,1000,false),planephone:plane(900,1180,true),
 foliox:intern('foliox'),ciat:intern('ciat'),courser:intern('courser'),deakin:intern('deakin'),
 reel:{w:1692,h:900,dur:D*6,shapes:REEL,at:(t,l)=>{const i=Math.floor(t/D)%6,j=(i+1)%6,f=t-Math.floor(t/D)*D,u=ss(1.55,D,f),A=V[REEL[i]],B=V[REEL[j]],k=u;const at=[0,1,2].map(q=>mix((A.at??[0,0,0])[q],(B.at??[0,0,0])[q],k));
  const sw=(v,p)=>v.a+.22*(p);const a=mix(sw(A,f/D*2-.5),sw(B,f/D*2-2.5),k);return{a:REEL[i],b:REEL[j],u,eye:orb(mix(A.d,B.d,k)*.98,a,mix(A.e,B.e,k)),at:[at[0]-.0,at[1]-.05,at[2]],aper:.006,size:.0034,expo:mix(X(A,l),X(B,l),k),swirl:1.8,spread:.7,drift:0,time:i,fov:26,edge:[mix(.02,.12,Math.sin(u*3.14159)),mix(.03,.2,Math.sin(u*3.14159))]}},
  over:(x,t,l)=>{const i=Math.floor(t/D)%6,f=t-Math.floor(t/D)*D;const o=1-ss(1.75,2.05,f),n=ss(2.25,2.6,f);x.fillStyle=ink(l);x.font='800 62px Ar';x.fontStretch='semi-expanded';x.globalAlpha=o;x.fillText(NAMES[i],0,66);x.globalAlpha=n;x.fillText(NAMES[(i+1)%6],0,66);x.globalAlpha=1}}
};
