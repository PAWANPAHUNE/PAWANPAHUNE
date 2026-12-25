// One cloud of points, rendered as light (dark theme) or ink (light theme).
const V=`#version 300 es
precision highp float;
layout(location=0) in vec3 a; layout(location=1) in vec3 b; layout(location=2) in vec3 ca; layout(location=3) in vec3 cb; layout(location=4) in vec4 s;
uniform mat4 view; uniform vec2 proj; uniform float u,time,focus,aper,px,spread,swirl,drift,size; uniform vec3 sweep; uniform vec4 pulse; uniform vec3 pulseCol;
out vec3 col; out float w;
vec3 h(vec3 p){return vec3(sin(p.y*1.7+time*.5)+cos(p.z*1.3),sin(p.z*1.5+time*.4)+cos(p.x*1.9),sin(p.x*1.6+time*.6)+cos(p.y*1.4));}
void main(){
  float along=clamp(dot(b,sweep)*.5+.5,0.,1.);
  float d=mix(s.x,along,length(sweep)>0.?.72:0.);
  float k=clamp(u*(1.+spread)-d*spread,0.,1.); k=k*k*k*(k*(k*6.-15.)+10.);
  vec3 p=mix(a,b,k); float mid=sin(3.14159*k);
  vec3 q=p*1.6+s.yzw*.6; vec3 c=cross(h(q),h(q.yzx*1.3+2.));
  p+=c*mid*swirl*(.35+s.y)*.16; p+=h(p*2.5+s.yzw*6.)*drift;
  vec4 v=view*vec4(p,1.); float z=max(-v.z,.05);
  gl_Position=vec4(v.x*proj.x,v.y*proj.y,(z-10.)/10.*z*.1,z);
  float r=size*px*(.7+.6*s.z)/z; float coc=abs(z-focus)/z*aper*px; float R=sqrt(r*r+coc*coc);
  float RR=clamp(R,.85,60.); gl_PointSize=RR*2.*1.6;
  w=r*r/(RR*RR); col=mix(ca,cb,k);
  float pd=abs(length(p-pulse.xyz)-pulse.w); col+=pulseCol*exp(-pd*pd*260.)*step(.001,pulse.w);
}`;
const F=`#version 300 es
precision highp float; in vec3 col; in float w; out vec4 o;
void main(){vec2 q=(gl_PointCoord-.5)*3.2; float r=dot(q,q); if(r>2.56)discard; o=vec4(col*w*exp(-r*1.8),1.);}`;
const Q=`#version 300 es
in vec2 p; out vec2 uv; void main(){uv=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
const B=`#version 300 es
precision highp float; in vec2 uv; uniform sampler2D t; uniform vec2 d; out vec4 o;
void main(){vec3 c=vec3(0.);float n=0.;for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/28.);c+=texture(t,uv+d*float(i)).rgb*g;n+=g;}o=vec4(c/n,1.);}`;
const R=`#version 300 es
precision highp float; in vec2 uv; uniform sampler2D t,b1,b2; uniform vec3 bg; uniform float light,expo,bloom; uniform vec2 edge; uniform vec4 mask; out vec4 o;
void main(){vec3 c=texture(t,uv).rgb+bloom*(texture(b1,uv).rgb*.6+texture(b2,uv).rgb*.7); c*=expo;
 vec2 e=smoothstep(vec2(0.),edge,uv)*smoothstep(vec2(0.),edge,1.-uv); c*=e.x*e.y; c*=mix(1.,smoothstep(mask.x,mask.y,uv.x),mask.z); c*=mix(1.,smoothstep(mask.x,mask.y,uv.y)*(1.-smoothstep(.72,.84,uv.y)),mask.w);
 vec3 x; if(light>.5){x=bg*exp(-c);} else {float l=max(c.r,max(c.g,c.b)); vec3 h=c+max(l-2.6,0.)*.10; vec3 m=1.-exp(-h); x=1.-(1.-bg)*(1.-m);} o=vec4(x,1.);}`;
const M={
 look(e,c,up=[0,1,0]){const n=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},x=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const f=n([e[0]-c[0],e[1]-c[1],e[2]-c[2]]),s=n(x(up,f)),u=x(f,s);return new Float32Array([s[0],u[0],f[0],0,s[1],u[1],f[1],0,s[2],u[2],f[2],0,-d(s,e),-d(u,e),-d(f,e),1])}};
export async function boot(cv,W,H,light){
 cv.width=W;cv.height=H;const g=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});
 if(!g.getExtension('EXT_color_buffer_float'))throw'no float';g.getExtension('EXT_float_blend');g.getExtension('OES_texture_float_linear');
 const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))throw g.getShaderInfoLog(x);return x};
 const pr=(a,b)=>{const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,a));g.attachShader(p,sh(g.FRAGMENT_SHADER,b));if(a===Q)g.bindAttribLocation(p,0,'p');g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw g.getProgramInfoLog(p);const c={};return{p,u:n=>c[n]??=g.getUniformLocation(p,n)}};
 const P=pr(V,F),BL=pr(Q,B),RS=pr(Q,R);
 const tex=(w,h)=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,w,h,0,g.RGBA,g.HALF_FLOAT,null);for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);return{t,f,w,h}};
 const main=tex(W,H),q=[0,1].map(()=>tex(W>>2,H>>2)),e=[0,1].map(()=>tex(W>>4,H>>4));
 const vq=g.createVertexArray();g.bindVertexArray(vq);const bq=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,bq);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
 const vp=g.createVertexArray(),bufs={};let N=0;
 const load=async n=>{const d=new Float32Array(await(await fetch(`shapes/${n}.bin`)).arrayBuffer());N=d.length/9;const mk=x=>{const b=g.createBuffer();g.bindVertexArray(null);g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,x,g.STATIC_DRAW);return b};const pos=d.subarray(0,N*3),dk=d.subarray(N*3,N*6),lt=d.subarray(N*6);bufs[n]={p:mk(pos),c:mk(light?lt:dk)}};
 let sb;const seed=()=>{let x=7;const r=()=>(x=(x*1664525+1013904223)>>>0)/4294967296;const s=new Float32Array(N*4).map(r);g.bindVertexArray(null);sb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,sb);g.bufferData(g.ARRAY_BUFFER,s,g.STATIC_DRAW)};
 const at=(i,b,n)=>{g.bindBuffer(g.ARRAY_BUFFER,b);g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,0,0)};
 const quad=(pg,dst,tx)=>{g.bindFramebuffer(g.FRAMEBUFFER,dst?dst.f:null);g.viewport(0,0,dst?dst.w:W,dst?dst.h:H);g.disable(g.BLEND);tx.forEach((t,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t.t)});g.bindVertexArray(vq);g.drawArrays(g.TRIANGLES,0,3)};
 return{load,seed,frame(fn,t,dt,sub){
  g.bindFramebuffer(g.FRAMEBUFFER,main.f);g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.useProgram(P.p);
  let S;for(let i=0;i<sub;i++){S=fn(t+dt*(i/sub-.5)*.8);g.bindVertexArray(vp);const A=bufs[S.a],Bb=bufs[S.b];at(0,A.p,3);at(1,Bb.p,3);at(2,A.c,3);at(3,Bb.c,3);at(4,sb,4);
   const f=1/Math.tan((S.fov??30)*Math.PI/360);g.uniform2f(P.u('proj'),f*H/W,f);g.uniformMatrix4fv(P.u('view'),false,M.look(S.eye,S.at??[0,0,0]));
   const U={u:S.u,time:S.time??0,focus:S.focus??Math.hypot(...S.eye),aper:S.aper??0,px:H*f/2,spread:S.spread??.8,swirl:S.swirl??1,drift:S.drift??.002,size:S.size??.0032};for(const k in U)g.uniform1f(P.u(k),U[k]);
   g.uniform3fv(P.u('sweep'),S.sweep??[0,0,0]);g.uniform4fv(P.u('pulse'),S.pulse??[0,0,0,0]);g.uniform3fv(P.u('pulseCol'),S.pulseCol??[0,0,0]);g.drawArrays(g.POINTS,0,N)}
  const bl=(src,dst,dx,dy)=>{g.useProgram(BL.p);g.uniform2f(BL.u('d'),dx,dy);quad(BL,dst,[src])};
  bl(main,q[0],1.4/W*4,0);bl(q[0],q[1],0,1.4/H*4);bl(q[1],e[0],1.4/W*16,0);bl(e[0],e[1],0,1.4/H*16);
  g.useProgram(RS.p);['t','b1','b2'].forEach((n,i)=>g.uniform1i(RS.u(n),i));g.uniform3fv(RS.u('bg'),light?[1,1,1]:[13/255,17/255,23/255]);g.uniform1f(RS.u('light'),light?1:0);g.uniform1f(RS.u('expo'),(S.expo??1)/sub);g.uniform1f(RS.u('bloom'),light?.0:(S.bloom??.10));g.uniform4fv(RS.u('mask'),S.mask??[0,1,0,0]);g.uniform2fv(RS.u('edge'),S.edge??[.06,.09]);
  quad(RS,null,[main,q[1],e[1]]);return S},
  read(){const b=new Uint8Array(W*H*4);g.bindFramebuffer(g.FRAMEBUFFER,null);g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,b);return b}}}

export const cam=(S,W,H)=>{const v=M.look(S.eye,S.at??[0,0,0]),f=1/Math.tan((S.fov??30)*Math.PI/360);return p=>{const q=[0,1,2].map(i=>v[i]*p[0]+v[4+i]*p[1]+v[8+i]*p[2]+v[12+i]);return[W/2+q[0]*f*H/W/-q[2]*W/2,H/2-q[1]*f/-q[2]*H/2]}};
