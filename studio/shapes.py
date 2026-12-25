"""Builds every sculpture as exactly 84,128 points: position, light colour (dark theme), ink colour (light theme)."""
import numpy as np, sys
from PIL import Image,ImageDraw,ImageFont
N=84128; rng=np.random.default_rng(3); pi=np.pi
HEX=dict(bone=('#efe6d2','#23262b'),cyan=('#74b3cf','#1d6c8c'),red=('#ff4320','#dc2c0c'),blue=('#4c80ff','#2456d0'),gold=('#ffb03a','#c07a00'),dim=('#5d6b7c','#8b95a1'))
def lin(h): c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<.04,c/12.92,((c+.055)/1.055)**2.4)
C={k:(lin(a)*1.0,-np.log(np.clip(lin(b)**(1/2.2),.03,1))*.5) for k,(a,b) in HEX.items()}
class S:
    def __init__(s): s.p=[];s.c=[];s.w=[]
    def add(s,p,col,n=None,gain=1.):
        """p: function(n)->n×3 ; n is a share weight, resolved in out()."""
        s.p.append(p);s.c.append((col,gain));s.w.append(n);return s
    def out(s,name):
        w=np.array(s.w,float);n=np.floor(w/w.sum()*N).astype(int);n[np.argmax(n)]+=N-n.sum()
        P=np.concatenate([f(k) for f,k in zip(s.p,n)]).astype('f4')
        D=np.concatenate([np.tile(C[c][0]*g,(k,1)) for (c,g),k in zip(s.c,n)]);L=np.concatenate([np.tile(C[c][1]*g,(k,1)) for (c,g),k in zip(s.c,n)])
        save(name,P,D,L)
KB=np.load('labels.npy') # knowledge base of every point: 0 meetings 1 support 2 toxic 3 azure 4 hr
KC=['bone','cyan','red','blue','gold']
def order(P):
    """Morton-ish order so points travel in coherent streams rather than crossing at random."""
    q=((P-P.min(0))/(np.ptp(P,0)+1e-6)*31).astype(int); k=np.zeros(len(P),int)
    for b in range(5):
        for a in range(3): k|=((q[:,a]>>b)&1)<<(3*b+a)
    return np.argsort(k+rng.random(len(P))*40)
def save(name,P,D,L):
    assert P.shape==(N,3),P.shape
    if name not in('embed','name'):
        o=order(P);r=np.empty(N,int);r[EO]=np.arange(N);P,D,L=P[o][r],D[o][r],L[o][r]
    np.concatenate([P.astype('f4').ravel(),D.astype('f4').ravel(),L.astype('f4').ravel()]).tofile(f'shapes/{name}.bin');print(name,P.min(0).round(2),P.max(0).round(2))
U=lambda n,a=0,b=1:rng.uniform(a,b,n)
G=lambda n,s=1:rng.normal(0,s,n)
col=lambda *a:np.stack(np.broadcast_arrays(*a),1)
# ---------- real embedding
Y=np.load('cloud.npy').astype('f4');Y=Y-np.median(Y,0);Y=Y/np.percentile(np.linalg.norm(Y,axis=1),97)*1.0
r=np.linalg.norm(Y,axis=1,keepdims=True);Y=Y/r*np.where(r>1.0,1.0+.25*np.tanh((r-1.0)/.25),r)
w,v=np.linalg.eigh(np.cov(Y.T));Y=Y@v[:,::-1];Y*=[1.25,1.0,1.0];EO=order(Y)
kd=np.array([C[k][0] for k in KC])[KB];kl=np.array([C[k][1] for k in KC])[KB]
def embed(): save('embed',Y,kd,kl)
# ---------- name
def name():
    f=ImageFont.truetype('../fonts/Archivo.ttf',620);f.set_variation_by_axes([850,125])
    im=Image.new('L',(3000,1300));d=ImageDraw.Draw(im);d.text((20,-120),'Pawan',font=f,fill=255);d.text((20,400),'Pahune',font=f,fill=255)
    m=np.array(im)>127;ys,xs=np.nonzero(m);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();sc=2.86/(x1-x0)
    e=m&~(np.roll(m,5,0)&np.roll(m,-5,0)&np.roll(m,5,1)&np.roll(m,-5,1));ey,ex=np.nonzero(e)
    ne=int(N*.34);nf=N-ne;i=rng.integers(0,len(xs),nf);j=rng.integers(0,len(ex),ne)
    px=np.r_[xs[i],ex[j]]+U(N)-.5;py=np.r_[ys[i],ey[j]]+U(N)-.5
    z=np.r_[np.where(U(nf)<.8,G(nf,.004),-U(nf)*.16),-U(ne)*.16]
    P=col((px-(x0+x1)/2)*sc,-(py-(y0+y1)/2)*sc,z)
    # spread the five knowledge bases across the letters as bands of colour, keeping real counts
    key=P[:,0]*.9+P[:,1]*.55+.22*np.sin(P[:,0]*3.1+P[:,1]*4)+G(N,.10);tgt=np.argsort(key)
    rank={3:0,1:1,0:2,4:3,2:4};src=np.lexsort((Y[:,0],np.vectorize(rank.get)(KB)));Q=np.empty((N,3));Q[src]=P[tgt]
    save('name',Q,kd,kl)
# ---------- helpers
def cyl(x,z,r,y0,y1): return lambda n:(lambda t:col(x+r*np.cos(t),U(n,y0,y1),z+r*np.sin(t)))(U(n,0,2*pi))
def ring(x,z,r,y,j=.004): return lambda n:(lambda t:col(x+r*np.cos(t)+G(n,j),y+G(n,j),z+r*np.sin(t)+G(n,j)))(U(n,0,2*pi))
def solid(x,z,r,y0,y1): return lambda n:(lambda t,q:col(x+q*np.cos(t),U(n,y0,y1),z+q*np.sin(t)))(U(n,0,2*pi),r*np.sqrt(U(n)))
def disc(x,z,r,y): return lambda n:(lambda t,q:col(x+q*np.cos(t),y+G(n,.004),z+q*np.sin(t)))(U(n,0,2*pi),r*np.sqrt(U(n)))
def box(c,s,edge=.55):
    c,s=np.array(c),np.array(s)/2
    def f(n):
        p=U((n,3),-1,1);a=rng.integers(0,3,n);p[np.arange(n),a]=np.sign(p[np.arange(n),a])
        e=U(n)<edge;b=(a+1+rng.integers(0,2,n))%3;p[e,b[e]]=np.sign(p[e,b[e]]);return c+p*s+G((n,3),.002)
    return f
def line(a,b,j=.004): a,b=np.array(a,float),np.array(b,float);return lambda n:a+(b-a)*U((n,1))+G((n,3),j)
def wheel(x,y,z,r,w): return lambda n:(lambda t,q:col(x+q*np.cos(t),y+q*np.sin(t),z+U(n,-w,w)))(U(n,0,2*pi),np.where(U(n)<.7,r,r*.45))
def tree(start,dir,L,rad,depth,spread,ratio,gr,seed,kids=(2,3)):
    """Recursive branching; returns segments (a,b,r0,r1,depth)."""
    q=np.random.default_rng(seed);out=[]
    def go(p,d,l,r,k):
        steps=4;a=p
        for i in range(steps):
            d=d+q.normal(0,.16,3)+np.array(gr)*.10;d/=np.linalg.norm(d);b=a+d*l/steps;out.append((a,b,r*(1-i/steps*.3),r*(1-(i+1)/steps*.3),k));a=b
        if k==0:return
        for _ in range(q.integers(kids[0],kids[1]+1)):
            e=d+q.normal(0,spread,3);e/=np.linalg.norm(e);go(a,e,l*ratio*q.uniform(.8,1.15),r*.66,k-1)
    go(np.array(start,float),np.array(dir,float),L,rad,depth);return out
def segs(T,flt=lambda k:True):
    T=[t for t in T if flt(t[4])];A=np.array([t[0] for t in T]);Bb=np.array([t[1] for t in T]);r0=np.array([t[2] for t in T]);r1=np.array([t[3] for t in T]);ln=np.linalg.norm(Bb-A,axis=1);w=ln*(r0+.012);w/=w.sum()
    def f(n):
        i=rng.choice(len(T),n,p=w);u=U((n,1));d=G((n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);return A[i]+(Bb-A)[i]*u+d*(r0[i,None]*(1-u)+r1[i,None]*u)
    return f
# ---------- FOLIOX: a tanker and five tanks at different levels
def foliox():
    s=S();lv=[.82,.62,.74,.12,.5]
    for i,l in enumerate(lv):
        x=-1.12+i*.56;z=-.42;r=.215;y0,y1=-.42,.62;h=y0+(y1-y0)*l;k='red' if l<.2 else 'cyan'
        s.add(cyl(x,z,r,y0,y1),'bone',2.2,.55).add(ring(x,z,r,y1),'bone',1).add(ring(x,z,r,y0),'bone',.7).add(solid(x,z,r*.95,y0,h),k,7*l+.5,.75).add(disc(x,z,r*.95,h),k,1.6,1.6)
    X=-.62;s.add(lambda n:(lambda t,u:col(X+u*.62,-.13+.15*np.sin(t),.42+.15*np.cos(t)))(U(n,0,2*pi),U(n,-1,1)*.72),'bone',6,1)
    for u in(-.44,-.15,.15,.44): s.add((lambda u:lambda n:(lambda t:col(X+u+G(n,.003),-.13+.155*np.sin(t),.42+.155*np.cos(t)))(U(n,0,2*pi)))(u),'gold',.7,1.3)
    s.add(box((X+.63,-.15,.42),(.24,.32,.30)),'gold',3.4,1).add(box((X+.72,-.09,.42),(.05,.11,.26)),'bone',.6,1.4).add(box((X+.1,-.31,.42),(1.26,.04,.24)),'bone',1.2,.7)
    for u in(-.42,-.27,.2,.66):
        for z in(.30,.54): s.add(wheel(X+u,-.36,z,.075,.025),'bone',.55,1)
    s.add(lambda n:col(U(n,-1.75,1.75),np.full(n,-.44)+G(n,.003),U(n,-.8,.85)),'dim',3,.6)
    for z in(.14,.72): s.add(line((-1.75,-.437,z),(1.75,-.437,z)),'bone',.6,.9)
    s.out('foliox')
# ---------- CIAT: plant, roots, microbes
def ciat():
    s=S();T=tree((0,.0,0),(0,-1,0),.26,.024,6,.85,.86,(0,-.25,0),14,(2,3));s.add(segs(T,lambda k:k>=3),'bone',4.0,1.1).add(segs(T,lambda k:k<3),'bone',4.5,.8)
    st=tree((0,.0,0),(0,1,0),.42,.02,0,.1,.8,(0,.6,0),2);s.add(segs(st),'cyan',.8,1.2)
    for i in range(11):
        a=i*2.4+.4;h=.08+i*.062;L=.78-.045*i;tilt=.40+.085*i
        def leaf(n,a=a,h=h,L=L,tilt=tilt):
            u=U(n)**.8;w=.27*L*np.sin(pi*u**.85)*(1-.25*u);e=U(n)<.35;v=np.where(e,np.sign(U(n,-1,1)),U(n,-1,1));vein=(U(n)<.18);v=np.where(vein,0,v)
            rr=L*u*np.cos(tilt*(1-u*.8));y=h+L*u*np.sin(tilt)-.42*L*u**2.4+.30*np.abs(v)*w;return col(rr*np.cos(a)-v*w*np.sin(a),y,rr*np.sin(a)+v*w*np.cos(a))
        s.add(leaf,'cyan',1.35,1.0)
    E=np.array([t[1] for t in T if t[4]<=2]);
    def mic(c,sz): 
        K=E[rng.integers(0,len(E),70)]+G((70,3),.05)
        return lambda n:(lambda d:K[rng.integers(0,70,n)]+d/np.linalg.norm(d,axis=1,keepdims=True)*sz)(G((n,3)))
    s.add(mic('red',.020),'red',1.3,1.3).add(mic('gold',.017),'gold',1.1,1.2).add(mic('blue',.017),'blue',1.0,1.6)
    s.add(lambda n:(lambda t,q:col(q*np.cos(t),.0+.02*np.sin(q*9+t*3)+G(n,.004),q*np.sin(t)))(U(n,0,2*pi),1.15*np.sqrt(U(n))),'dim',2.2,.6);s.out('ciat')
# ---------- Courser Park: 700 filings as ridges of a market, one found
def courser():
    s=S();K=27;q=np.random.default_rng(5)
    def ridge(k):
        x=np.linspace(-1.45,1.45,400);w=np.cumsum(q.normal(0,1,400));w=w-np.linspace(w[0],w[-1],400);w=np.convolve(w,np.ones(9)/9,'same');env=np.exp(-(x/.8)**2);y=np.maximum(0,(w-w.min())/np.ptp(w))**1.5*env*.62+.03*np.abs(np.convolve(q.normal(0,1,400),np.ones(5)/5,'same'));return x,y
    for k in range(K):
        x,y=ridge(k);z=-1.0+2.0*k/(K-1);hot=k==21
        if hot:y=y*1.35
        def f(n,x=x,y=y,z=z):
            u=U(n,0,399);v=np.interp(u,np.arange(400),x);h=np.interp(u,np.arange(400),y);below=U(n)<.3;return col(v+G(n,.002),np.where(below,h*U(n),h)+G(n,.0035)-.32,z+G(n,.003))
        s.add(f,'red' if hot else ('cyan' if k%7==3 else 'bone'),2.6 if hot else 1,2.0 if hot else .85)
    s.out('courser')
# ---------- Deakin: three entangled qubits
def deakin():
    s=S()
    for i,(x,th,ph,c) in enumerate([(-1.02,.9,.5,'red'),(0,1.9,2.2,'gold'),(1.02,.5,4.2,'cyan')]):
        R=.42;o=np.array([x,0,0])
        def lat(n,o=o):
            t=U(n,0,2*pi);k=rng.integers(1,8,n)*pi/8;return o+R*col(np.sin(k)*np.cos(t),np.cos(k),np.sin(k)*np.sin(t))+G((n,3),.002)
        def lon(n,o=o):
            t=U(n,0,2*pi);k=rng.integers(0,8,n)*pi/8;return o+R*col(np.sin(t)*np.cos(k),np.cos(t),np.sin(t)*np.sin(k))+G((n,3),.002)
        d=np.array([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)]);tip=o+d*R
        s.add(lat,'bone',5,.7).add(lon,'bone',5,.7).add(ring(x,0,R,0,.005),'blue',1.6,1.8).add(line(o,tip,.008),c,1.3,1.8)
        s.add(lambda n,tip=tip:tip+(lambda g:g/np.linalg.norm(g,axis=1,keepdims=True))(G((n,3)))*.05*U((n,1))**.33,c,2.0,1.5)
        def orb(n,o=o,d=d):
            g=G((n,3));g/=np.linalg.norm(g,axis=1,keepdims=True);a=np.abs(g@d);return o+g*(R*.78*a**2)[:,None]
        s.add(orb,c,4,.45)
    for a,b in((-1.02,0),(0,1.02)):
        for sg in(1,-1):
            for q in range(3): s.add(lambda n,a=a,b=b,sg=sg,q=q:(lambda u:col(a+(b-a)*u,sg*.30*np.sin(pi*u)*np.cos(q*1.05)+.02*np.sin(u*50),.30*np.sin(pi*u)*np.sin(q*1.05)*sg+G(n,.004)))(U(n)),'dim',.5,1.2)
    s.out('deakin')
# ---------- projects
def finbuzz():
    s=S();q=np.random.default_rng(12);p=0;K=26;ma=[]
    for i in range(K):
        o=p;c=p+q.normal(.022,.125);p=c;hi=max(o,c)+q.uniform(.02,.09);lo=min(o,c)-q.uniform(.02,.09);x=-1.4+i*2.8/(K-1);k='cyan' if c>=o else 'red';y=lambda v:v*.85-.42;ma.append((x,y((o+c)/2)))
        s.add(box((x,y((o+c)/2),0),(.07,max(abs(o-c)*.85,.02),.07),.5),k,1+abs(o-c)*8,1).add(line((x,y(lo),0),(x,y(hi),0),.003),k,.35,1.2)
        s.add(box((x,-.72,.0),(.07,.05+q.uniform(0,.13),.07),.6),'dim',.5,.8)
    ma=np.array(ma);s.add(lambda n:(lambda u:col(np.interp(u,np.arange(K),ma[:,0]),np.interp(u,np.arange(K),np.convolve(np.pad(ma[:,1],2,'edge'),np.ones(5)/5,'valid'))+.0,.16+G(n,.004)))(U(n,0,K-1)),'gold',2.6,1.6);s.out('finbuzz')
def vlm():
    """A dahlia: the picture that comes out of the noise."""
    s=S();
    M=260
    def petals(lo,hi):
        def f(n):
            i=rng.integers(lo,hi,n);t=i*2.39996;rad=.045*np.sqrt(i);el=1.25*(1-i/M)**.8;L=.10+.26*(i/M)
            u=U(n);w=(.035+.055*i/M)*np.sin(pi*np.clip(u,.02,.98)**.7);e=U(n)<.45;v=np.where(e,np.sign(U(n,-1,1)),U(n,-1,1))
            out=rad*.62+L*u*np.cos(el);up=L*u*np.sin(el)+.30*(1-(i/M))**1.2-.10*u*(i/M)+.35*np.abs(v)*w;return col(out*np.cos(t)-v*w*np.sin(t),out*np.sin(t)+v*w*np.cos(t),up)
        return f
    s.add(petals(150,260),'red',6,.8).add(petals(60,150),'gold',4,.9).add(petals(4,60),'bone',2,1);s.out('vlm')
def speech():
    s=S();q=np.random.default_rng(4);x=np.linspace(-1.5,1.5,600);env=sum(a*np.exp(-((x-c)/w)**2) for a,c,w in[(.55,-1.1,.13),(.38,-.72,.09),(.68,-.30,.16),(.30,.05,.07),(.60,.42,.13),(.42,.78,.10),(.55,1.12,.12)])+.03
    def f(n):
        u=U(n,-1.5,1.5);t=U(n,0,2*pi);e=np.interp(u,x,env);k=np.round(u*46)/46;r=e*(.72+.28*np.cos(t*5+u*30))*(.9+.1*np.sin(u*90));return col(k+G(n,.0016),r*np.sin(t),r*np.cos(t))
    hot=lambda n:(lambda p:p)(np.concatenate([q_ for q_ in [f(n*9)] ]))
    def word(lo,hi):
        def h(n):
            p=f(n*14);p=p[(p[:,0]>lo)&(p[:,0]<hi)];return p[rng.integers(0,len(p),n)]
        return h
    s.add(word(-1.5,.18),'bone',5,.8).add(word(.18,.62),'red',2,1.1).add(word(.62,1.5),'cyan',3,.9);s.out('speech')
def medical():
    s=S()
    for sg in(-1,1):
        def lobe(n,sg=sg):
            g=G((n,3));g/=np.linalg.norm(g,axis=1,keepdims=True);y=g[:,1];w=.36*(1-.38*(y*.5+.5)**1.6);inn=np.clip(-g[:,0]*sg,0,1);X=sg*.44+g[:,0]*w*(1-.35*inn);yy=y*.72-.03
            return col(X,np.maximum(yy,-.56-.30*(np.abs(X)-.30)+.05*np.sin(g[:,2]*3)),g[:,2]*.30*(1-.25*(y*.5+.5)))
        s.add(lobe,'cyan',6.5,.42)
        T=tree((sg*.10,.22,0),(sg*.75,-.45,0),.23,.022,6,.55,.80,(sg*.25,-.35,0),21+sg,(2,3));T=[t for t in T if ((t[1][0]-sg*.44)/.33)**2+((t[1][1]+.05)/.66)**2+(t[1][2]/.27)**2<1];s.add(segs(T),'bone',5,.95)
    s.add(lambda n:(lambda t,u:col(.045*np.cos(t),.22+u*.62,.045*np.sin(t)))(U(n,0,2*pi),np.where(U(n)<.6,np.round(U(n)*11)/11,U(n))),'bone',1.5,1.2)
    for sg in(-1,1): s.add(line((0,.24,0),(sg*.12,.20,0),.022),'bone',.4,1)
    c=np.array([.56,.02,.12]);s.add(lambda n:c+(lambda g:g/np.linalg.norm(g,axis=1,keepdims=True)*(.075+.02*np.sin(g[:,:1]*9)))(G((n,3))),'red',2.6,1.8).add(lambda n:(lambda t:c+col(.15*np.cos(t),.15*np.sin(t),0*t)+G((n,3),.002))(U(n,0,2*pi)),'red',.6,1.6);s.out('medical')
def arxiv():
    s=S();q=np.random.default_rng(9)
    for i in range(15):
        a=i/14;th=-1.15+a*2.3;R=1.25;c=np.array([R*np.sin(th)*1.02,-.62+.30*np.sin(a*pi)*1.7+.10*np.sin(i*2.1),R*np.cos(th)*.55-.45]);ry=th*.8+.2*np.sin(i*1.7);rx=-.25+.18*np.sin(i*1.3);rz=.10*np.sin(i*2.7)
        Ry=np.array([[np.cos(ry),0,np.sin(ry)],[0,1,0],[-np.sin(ry),0,np.cos(ry)]]);Rx=np.array([[1,0,0],[0,np.cos(rx),-np.sin(rx)],[0,np.sin(rx),np.cos(rx)]]);Rz=np.array([[np.cos(rz),-np.sin(rz),0],[np.sin(rz),np.cos(rz),0],[0,0,1]]);M=Ry@Rx@Rz;hot=i in(6,)
        wid=q.uniform(.55,1,(18,))
        def pg(n,M=M,c=c,wid=wid):
            k=U(n);r=rng.integers(0,18,n);tx=U(n)*wid[r];X=np.where(k<.55,-.21+.42*tx,U(n,-.26,.26));Yy=np.where(k<.55,.29-r*.036-np.where(r>2,.03,0),U(n,-.36,.36));e=k>.80;sd=rng.integers(0,4,n)
            X=np.where(e&(sd==0),-.26,np.where(e&(sd==1),.26,X));Yy=np.where(e&(sd==2),-.36,np.where(e&(sd==3),.36,Yy));z=.05*np.sin(X*5)*1.0;return c+col(X,Yy,z)@M.T+[0,.42,0]+G((n,3),.0015)
        s.add(pg,'gold' if hot else 'bone',1.7 if hot else 1,1.7 if hot else .8)
    s.out('arxiv')
def truck():
    s=S();q=np.random.default_rng(2);ph=q.uniform(0,6.28,(6,2))
    road=lambda x:.34*np.sin(x*2.1+.4)+.10
    def hgt(x,z):
        d=np.abs(z-road(x));m=1-np.exp(-(d/.22)**2);h=.30*np.abs(np.sin(x*1.9+ph[0,0])*np.cos(z*2.3+ph[0,1]))+.16*np.abs(np.sin(x*4.1+z*2.2))+.05*np.sin(x*11+z*7);return h*m
    def land(n):
        x=U(n,-1.6,1.6);z=U(n,-1,1);k=U(n)<.75;h=hgt(x,z);lv=np.round(h*26)/26
        for _ in range(4): # settle onto contour lines
            g=(hgt(x+.004,z)-hgt(x-.004,z))/.008;gz=(hgt(x,z+.004)-hgt(x,z-.004))/.008;m=g*g+gz*gz+.05;e=(lv-hgt(x,z))*k;x=x+np.clip(e*g/m,-.03,.03);z=z+np.clip(e*gz/m,-.03,.03)
        return col(x,hgt(x,z)-.55,z)
    s.add(land,'bone',9,.7)
    for o in(-.035,.035): s.add(lambda n,o=o:(lambda x:col(x,G(n,.003)-.535,road(x)+o))(U(n,-1.6,1.6)),'gold',1.1,1.5)
    s.add(lambda n:(lambda x:col(x,G(n,.004)-.53,road(x)+G(n,.012)))(-1.6+1.35*U(n)**.5),'cyan',1.0,1.8)
    B=[(.55,.55,-.1,.26),(.82,.62,-.15,.30),(1.08,.52,-.1,.22),(.72,.72,-.2,.22),(.95,.72,-.05,.2)]
    def cloud(n):
        b=np.array(B)[rng.integers(0,5,n)];g=G((n,3));g/=np.linalg.norm(g,axis=1,keepdims=True);p=b[:,:3]+g*b[:,3:]*(.85+.2*U((n,1)));p[:,1]=np.maximum(p[:,1],.42+.02*np.sin(p[:,0]*20));return p
    s.add(cloud,'blue',3.2,.9)
    def rain(n):
        k=rng.integers(0,150,n);z=np.random.default_rng(8);bx,bz,by=z.uniform(.36,1.24,150),z.uniform(-.34,.2,150),z.uniform(-.4,.36,150);u=U(n)*.11;return col(bx[k]-u*.16,by[k]-u,bz[k])
    s.add(rain,'cyan',1.2,1.1);s.out('truck')
if __name__=='__main__':
    for n in(sys.argv[1:] or['embed','name','foliox','ciat','courser','deakin','finbuzz','vlm','speech','medical','arxiv','truck']): globals()[n]()
