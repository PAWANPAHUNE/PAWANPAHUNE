// Offline studio renderer: every frame is the average of many renders with moved lights,
// so shadows and corners are soft like a real photo set. Same samples each frame = stable pixels.
import * as THREE from 'three';
import {SVGLoader} from 'three/addons/loaders/SVGLoader.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE,RoundedBoxGeometry};
export const C={navy:'#0a1336',deep:'#060c26',cobalt:'#1d3bff',sky:'#6f9bff',yellow:'#ffc81a',white:'#f3f6ff',red:'#ff3d5e',green:'#23d98b',amber:'#ff9d2e',ink:'#0b0e17'};
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,x)=>a+(b-a)*x,out=x=>1-Math.pow(1-cl(x),4),
 io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},
 mod=(a,n)=>((a%n)+n)%n,TAU=Math.PI*2;
export const rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
export const mat=(color,o={})=>new THREE.MeshPhysicalMaterial({color,roughness:.42,clearcoat:.55,clearcoatRoughness:.25,...o});
export const wallMat=(c='#0b1440')=>new THREE.MeshPhysicalMaterial({color:c,roughness:1,specularIntensity:.15,envMapIntensity:.12});
export const chrome=(c='#dfe7ff',r=.12)=>new THREE.MeshPhysicalMaterial({color:c,metalness:1,roughness:r,envMapIntensity:1.6});
export const glow=(color,k=1.6)=>new THREE.MeshStandardMaterial({color,emissive:color,emissiveIntensity:k,roughness:.35});
export const glass=(color='#bcd0ff',opacity=.16)=>new THREE.MeshPhysicalMaterial({color,transparent:true,opacity,roughness:.06,clearcoat:1,clearcoatRoughness:.03,depthWrite:false,side:THREE.DoubleSide,envMapIntensity:2.2});
export const mesh=(g,m,x=0,y=0,z=0,o={})=>{const k=new THREE.Mesh(g,m);k.position.set(x,y,z);const tr=[m].flat()[0].transparent;k.castShadow=!tr;k.receiveShadow=!tr;Object.assign(k,o);return k};
export const box=(w,h,d,r=.08)=>new RoundedBoxGeometry(w,h,d,4,Math.min(r,w/2.01,h/2.01,d/2.01));
let G;export async function assets(){G??=await (await fetch('glyphs.json')).json();await Promise.all(['100px BC','500 40px Geist','650 40px Geist'].map(f=>document.fonts.load(f)))}
const L=new SVGLoader();
export function word(s,size,depth,m,{track=0,bevel=.03}={}){const g=new THREE.Group(),k=size/G.upem;let x=0;g.letters=[];
 for(const c of s){const [d,w]=G.g[c];if(d){const sh=L.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`).paths.flatMap(p=>SVGLoader.createShapes(p));
  // font outlines have y up already, SVGLoader keeps coordinates as written
  const geo=new THREE.ExtrudeGeometry(sh,{depth:depth/k,bevelEnabled:bevel>0,bevelSize:bevel/k,bevelThickness:bevel/k,bevelSegments:4,curveSegments:10});geo.scale(k,k,k);
  const q=mesh(geo,m,x,0,0);q.char=c;g.add(q);g.letters.push(q)}x+=w*k+track*size}
 g.width=x-track*size;return g}
// flat text printed on a surface
export function print(w,h,px,draw){const c=document.createElement('canvas');c.width=Math.round(w*px);c.height=Math.round(h*px);const g=c.getContext('2d');g.scale(px,px);draw(g,w,h);
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=16;t.generateMipmaps=true;
 const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,toneMapped:false}));m.userData.redraw=f=>{g.clearRect(0,0,w,h);f(g,w,h);t.needsUpdate=true};return m}
function envMap(R){const s=new THREE.Scene();s.background=new THREE.Color('#1a2550');const add=(w,h,x,y,z,c,k)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(k),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};
 add(7,3,-4,7,5,'#fff',9);add(1.2,9,8,2,3,'#cfe0ff',7);add(9,1,0,-6,6,'#4a6bff',3);add(3,3,-8,0,2,'#6f8cff',3);
 const p=new THREE.PMREMGenerator(R);return p.fromScene(s,.02).texture}
export function studio({w,h,view,center=[0,0,0],az=0,el=0,N=20,key=[-5,9,8],keyI=2.1,domeI=1.5,ambI=.25,reach=14,bg=C.navy,bloom=.55,up=[0,1,0],dome='y',soft=.16,ob=null}){
 document.body.style.cssText=`margin:0;width:${w}px;height:${h}px;overflow:hidden;background:${bg}`;
 const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(w,h);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;document.body.append(R.domElement);R.domElement.style.display='block';
 const scene=new THREE.Scene();scene.background=new THREE.Color(bg);scene.environment=envMap(R);scene.environmentIntensity=.55;
 const vw=view,vh=view*h/w,cam=new THREE.OrthographicCamera(-vw/2,vw/2,vh/2,-vh/2,.1,200),c=new THREE.Vector3(...center);
 // oblique view: the wall and every front face stay undistorted, depth slides down and right
 // tell the shaders where the oblique viewer really is, or surfaces facing up go black
 if(ob){const v=new THREE.Vector3(-ob[0],ob[1],1).normalize(),g=`isOrthographic ) ? vec3( ${v.toArray().map(x=>x.toFixed(4)).join(', ')} )`;for(const k in THREE.ShaderChunk)THREE.ShaderChunk[k]=THREE.ShaderChunk[k].replaceAll('isOrthographic ) ? vec3( 0, 0, 1 )',g)}
 const SH=new THREE.Matrix4();if(ob){const zc=60-0;SH.set(1,0,ob[0],ob[0]*zc,0,1,-ob[1],-ob[1]*zc,0,0,1,0,0,0,0,1)}
 const D=60;cam.position.set(c.x+D*Math.sin(az)*Math.cos(el),c.y+D*Math.sin(el),c.z+D*Math.cos(az)*Math.cos(el));cam.up.set(...up);cam.lookAt(c);
 const mk=()=>{const l=new THREE.DirectionalLight('#fff',1);l.castShadow=true;Object.assign(l.shadow.camera,{left:-reach,right:reach,top:reach,bottom:-reach,near:1,far:90});l.shadow.mapSize.set(2048,2048);l.shadow.bias=-.0004;l.shadow.normalBias=.02;l.target.position.copy(c);scene.add(l,l.target);return l};
 const K=mk(),A=mk();A.color.set('#c9d6ff');scene.add(new THREE.AmbientLight('#5c78ff',ambI));
 const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
 const kd=new THREE.Vector3(...key).normalize(),S=[];for(let i=1;i<=N;i++){const a=halton(i,2),b=halton(i,3),e=halton(i,5),f=halton(i,7);
  const r=Math.sqrt(a)*soft,th=b*TAU,kv=kd.clone().add(new THREE.Vector3(r*Math.cos(th),r*Math.sin(th)*.6,r*Math.sin(th)*.6)).normalize();
  const z=Math.sqrt(1-e*.92),s=Math.sqrt(1-z*z),p=f*TAU,dv=dome==='y'?new THREE.Vector3(s*Math.cos(p),z,s*Math.sin(p)):new THREE.Vector3(s*Math.cos(p),s*Math.sin(p)*.8+.25,z).normalize();
  S.push([halton(i,2)-.5,halton(i,3)-.5,kv,dv])}
 const o={type:THREE.HalfFloatType,colorSpace:THREE.LinearSRGBColorSpace},rt=new THREE.WebGLRenderTarget(w,h,o),acc=new THREE.WebGLRenderTarget(w,h,{...o,type:THREE.FloatType,depthBuffer:false}),bw=w>>2,bh=h>>2,b1=new THREE.WebGLRenderTarget(bw,bh,o),b2=new THREE.WebGLRenderTarget(bw,bh,o);
 R.getContext().getExtension('EXT_float_blend');
 const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));q.frustumCulled=false;qs.add(q);
 const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',sh=(f,u,x={})=>new THREE.ShaderMaterial({vertexShader:vs,fragmentShader:'varying vec2 v;'+f,uniforms:u,depthTest:false,depthWrite:false,...x});
 const add=sh('uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(6.))*k,1.);}',{t:{value:rt.texture},k:{value:1/N}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,transparent:true});
 const bright=sh('uniform sampler2D t;void main(){vec3 c=texture2D(t,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.12,1.9,l),1.);}',{t:{value:acc.texture}});
 const blur=sh('uniform sampler2D t;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float g=exp(-float(i*i)/40.);s+=texture2D(t,v+d*float(i)).rgb*g;w+=g;}gl_FragColor=vec4(s/w,1.);}',{t:{value:null},d:{value:new THREE.Vector2()}});
 const fin=sh('uniform sampler2D t,b;uniform float k;vec3 o(vec3 c){return mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,c));}void main(){vec3 c=texture2D(t,v).rgb+max(texture2D(b,v).rgb*k-.022,0.);c=mix(c,.82+.18*(1.-exp(-(c-.82)/.18*.7)),step(.82,c));gl_FragColor=vec4(o(clamp(c,0.,1.)),1.);}',{t:{value:acc.texture},b:{value:b1.texture},k:{value:bloom}});
 const pass=(m,t)=>{q.material=m;R.setRenderTarget(t);R.render(qs,qc)};
 const render=()=>{R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();
  for(const [jx,jy,kv,dv] of S){cam.setViewOffset(w,h,jx,jy,w,h);if(ob){cam.projectionMatrix.multiply(SH);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}K.position.copy(c).addScaledVector(kv,40);A.position.copy(c).addScaledVector(dv,40);K.intensity=keyI;A.intensity=domeI;
   R.autoClear=true;R.setRenderTarget(rt);R.render(scene,cam);R.autoClear=false;pass(add,acc)}
  R.autoClear=true;pass(bright,b1);for(const r of [.8,1.3]){blur.uniforms.t.value=b1.texture;blur.uniforms.d.value.set(r/bw,0);pass(blur,b2);blur.uniforms.t.value=b2.texture;blur.uniforms.d.value.set(0,r/bh);pass(blur,b1)}
  pass(fin,null)};
 return {scene,cam,R,render,vw,vh}}
