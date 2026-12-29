"""what a real scaffold collects: a rubble chute into its container, a hoist, tarpaulins and jackets over the rails, bricks, bags, buckets, mortar tubs, boards, rope, plates of the scaffold firm.
build(fine) -> [(material, V, T, colour)];  web() for the page's model;  put() / gone() in the scene.  Keeps clear of every mascot, ladder and net."""
import numpy as np,math,json
LIFT=2.2;pi=math.pi
def hx(h):return np.array([x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in[int(h[i:i+2],16)/255 for i in(0,2,4)]])
# inner lower corner, direction, length, lifts, ladder bay, nets (bay from, bay to, lift from, lift to), items per ten metres of deck
SC=[dict(n='nave',p=(-64.6,-24.6),u=(1,0),L=34.5,k=11,lad=3,net=[(0,3,5,10),(10,13,1,6)],d=2.9),
    dict(n='right',p=(25.0,-30.6),u=(1,0),L=11.5,k=13,lad=1,net=[(3,5,6,12)],d=2.7),
    dict(n='rightside',p=(36.5,-30.6),u=(0,1),L=9.2,k=13,lad=None,net=[],d=1.3),
    dict(n='portal',p=(-19.2,-39.4),u=(1,0),L=9.2,k=9,lad=2,net=[],d=2.3),
    dict(n='portalside',p=(-19.2,-34.8),u=(0,-1),L=4.6,k=9,lad=None,net=[],d=1.2),
    dict(n='corner',p=(-80.5,-23.4),u=(1,0),L=18.,k=10,lad=2,net=[(0,3,3,9)],d=2.0)]
TARP=[hx(c) for c in('3C6CA6','3C6CA6','A8A293','A29C8E','99938A','5E7F68','85898A','8F8770')];CLOTHES=[hx(c) for c in('C9D23A','C9D23A','D8702C','3D4A5C','4A4540','8A8F93')]
BUCK=[hx(c) for c in('23211F','23211F','2B2A29','C8762B','D8D5CC','35618F')];BRICK=[hx(c) for c in('A9593B','B4654A','9C4F35','C07A58')];BOX=[hx(c) for c in('A5332A','2E5E94','D0A02C','4B4F52')];DUST=hx('B9AB90')
class Kit:
    def __init__(s,fine):s.f=fine;s.q={}
    def add(s,m,V,T,col):V=np.asarray(V,float).reshape(-1,3);C=np.broadcast_to(np.asarray(col,float),(len(V),3)).copy();d=s.q.setdefault(m,[[],[],[],0]);d[0].append(V);d[1].append(np.asarray(T,int).reshape(-1,3)+d[3]);d[2].append(C);d[3]+=len(V)
    def box(s,m,c,sz,yaw,col,roll=0.,pitch=0.,taper=0.):
        h=np.array(sz)/2;Q=np.array([(x*h[0]*(1-taper*(z>0)),y*h[1]*(1-taper*(z>0)),z*h[2]) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],float)
        cr,sr,cp,sp,k,n=math.cos(roll),math.sin(roll),math.cos(pitch),math.sin(pitch),math.cos(yaw),math.sin(yaw);Q=Q@np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]]).T@np.array([[cp,0,sp],[0,1,0],[-sp,0,cp]]).T@np.array([[k,-n,0],[n,k,0],[0,0,1]]).T+np.array(c)
        V=[];T=[]
        for f in((4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):o=len(V);V+=[Q[i] for i in f];T+=[(o,o+1,o+2),(o,o+2,o+3)]
        s.add(m,V,T,col)
    def turn(s,m,c,prof,n,col,sx=1.,sy=1.,yaw=0.,axis=None):
        """turned piece: prof=[(radius,height)…] from below; axis bends it: function of height -> (dx,dy)"""
        a=np.arange(n)*2*pi/n;k,q=math.cos(yaw),math.sin(yaw);V=[]
        for r,z in prof:x,y=np.cos(a)*r*sx,np.sin(a)*r*sy;o=axis(z) if axis else(0,0);V.append(np.c_[c[0]+k*x-q*y+o[0],c[1]+q*x+k*y+o[1],np.full(n,c[2]+z)])
        T=[]
        for i in range(len(prof)-1):
            for j in range(n):l=(j+1)%n;a_,b,d,e=i*n+j,i*n+l,(i+1)*n+l,(i+1)*n+j;T+=[(a_,b,d),(a_,d,e)]
        s.add(m,np.vstack(V),T,col)
    def disc(s,m,c,r,n,col,sx=1.,sy=1.,yaw=0.):a=np.arange(n)*2*pi/n;k,q=math.cos(yaw),math.sin(yaw);x,y=np.cos(a)*r*sx,np.sin(a)*r*sy;s.add(m,np.c_[c[0]+k*x-q*y,c[1]+q*x+k*y,np.full(n,c[2])],[(0,j,j+1) for j in range(1,n-1)],col)
    def tube(s,m,P,r,n,col,closed=False):
        P=np.asarray(P,float);N=len(P);t=np.roll(P,-1,0)-np.roll(P,1,0) if closed else np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;up=np.array([0,0,1.]) if abs(t[:,2]).mean()<.8 else np.array([1.,0,0]);a=np.cross(t,up);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(t,a);w=np.arange(n)*2*pi/n
        V=(P[:,None]+r*(np.cos(w)[None,:,None]*a[:,None]+np.sin(w)[None,:,None]*b[:,None])).reshape(-1,3);T=[]
        for i in range(N if closed else N-1):
            for j in range(n):l=(j+1)%n;i2=(i+1)%N;A,B,C_,D_=i*n+j,i*n+l,i2*n+l,i2*n+j;T+=[(A,C_,B),(A,D_,C_)]
        s.add(m,V,T,col)
    def sheet(s,m,G,col):
        """grid of points; colour per point or one for all"""
        nu,nv=G.shape[:2];I=np.arange(nu*nv).reshape(nu,nv);a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];s.add(m,G.reshape(-1,3),np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]),np.asarray(col).reshape(-1,3) if np.ndim(col)>1 else col)
class Deck:
    def __init__(s,q):s.__dict__.update(q);s.o=np.array([s.u[1],-s.u[0]],float);s.U=np.array(s.u,float);s.p=np.array(s.p,float);s.yaw=math.atan2(s.u[1],s.u[0]);s.b=s.L/max(1,int(round(s.L/2.3)));s.wd=1.35;s.busy={}
    def P(s,a,d,z):return np.array([*(s.p+s.U*a+s.o*d),z])
    def take(s,j,a0,a1):s.busy.setdefault(j,[]).append((a0,a1))
    def free(s,j,a0,a1):return a0>.12 and a1<s.L-.12 and all(a1<x or a0>y for x,y in s.busy.get(j,[]))
    def netted(s,j,a0,a1):return any(j0<=j<=j1+.5 and a1>k0*s.b-.05 and a0<k1*s.b+.05 for k0,k1,j0,j1 in s.net)
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def wob(x,g,k=4):return sum(np.sin(x*f+p)*a for f,p,a in zip(g.uniform(1.5,9,k),g.uniform(0,7,k),g.uniform(.3,1,k)))/k
def hung(K,D,j,a0,w,drop,inn,col,g,stiff=1.):
    """a sheet thrown over the top rail"""
    zr=j*LIFT+1.078;nu=max(3,int(w/(.045 if K.f else .22))+1);nv=26 if K.f else 7;S=np.linspace(0,1,nu);T=np.linspace(-inn,drop,nv);seed=int(g.integers(1e9));h=np.random.default_rng(seed);lam=h.uniform(.16,.30)*stiff;ph=h.uniform(0,7,5);e0,e1=wob(S*w*2,h)*.16*drop,wob(S*w*2+3,h)*.09;wn=h.uniform(6,31,5);wa=h.uniform(.25,1.,5);wp=h.uniform(0,7,5);crease=lambda a,y:sum(k_*math.sin(a*n_*(1-.25*y)+p_+.8*math.sin(a*1.9+p_)) for n_,k_,p_ in zip(wn,wa,wp))/wa.sum()
    G=np.zeros((nu,nv,3));C=np.zeros((nu,nv,3));skew=h.uniform(-.06,.06)
    for i,s_ in enumerate(S):
        a=a0+s_*w
        for k,t in enumerate(T):
            f=(t-0)/drop if t>0 else -t/inn;tt=t*(1+(e0[i]/drop if t>0 else e1[i]));y=abs(t);amp=.055*sm(y/.45);cr=crease(a,y);fold=amp*(.5+.5*cr)*1.5+.035*sm(y/.5)*math.sin(a*1.7+ph[2]+t*2.);narrow=(s_-.5)*w*(-.10*sm(y/.8))
            d=D.wd+.05+(.030*min(1,t/.05)+.075*sm(t/.9)+fold if t>0 else -.030*min(1,-t/.05)-fold*.6);z=zr-abs(tt)-(0 if abs(t)>.03 else 0)
            G[i,k]=D.P(a+narrow+skew*tt,d,z);dirt=.20*sm(f)*(.6+.4*math.sin(a*3.1+ph[3]))+.10*(.5+.5*math.sin(a*7+t*5+ph[4]));C[i,k]=(col*(1-dirt)+DUST*dirt)*(1-.12*(.5-.5*cr)*sm(y/.45))
    K.sheet('awning',G,C)
def drape(w,h_,ne,seed,res=22):
    """a tarpaulin held at its eyelets: bellied by the wind (a skin, solved), drag lines that run out from the eyelets, the faint squares it was folded into in its packet. (nu,nv): out, sideways, and how much darker or lighter"""
    from scipy.sparse import coo_matrix,diags;from scipy.sparse.linalg import spsolve;from scipy.ndimage import map_coordinates
    r=np.random.default_rng(seed);nu,nv=max(4,int(w*res)+1),max(4,int(h_*res)+1);x,y=np.linspace(0,w,nu),np.linspace(0,h_,nv);X,Y=np.meshgrid(x,y,indexing='ij');I=np.arange(nu*nv).reshape(nu,nv)
    t=[(w*i/ne,0.) for i in range(ne+1)]+[(q,h_*k/max(1,round(h_/1.))) for q in(0,w) for k in range(1,int(max(1,round(h_/1.)))+1) if r.random()<.86]+[(w*i/ne,h_) for i in range(1,ne) if r.random()<.45];t=np.array(t);held=np.zeros(nu*nv,bool);held[I[np.round(t[:,0]/w*(nu-1)).astype(int),np.round(t[:,1]/h_*(nv-1)).astype(int)]]=True
    E=np.vstack([np.c_[I[:-1].ravel(),I[1:].ravel()],np.c_[I[:,:-1].ravel(),I[:,1:].ravel()]]);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(nu*nv,)*2).tocsr();L=diags(np.asarray(A.sum(1)).ravel())-A;F=lambda k,l:map_coordinates(r.normal(size=(int(w/l)+4,int(h_/l)+4)),[X/l+.8,Y/l+.8],order=3,mode='nearest')
    fr=np.where(~held)[0];d=np.zeros(nu*nv);d[fr]=spsolve(L[fr][:,fr].tocsc(),(1+.5*F(0,1.1)).ravel()[fr]);d=d.reshape(nu,nv);d*=r.uniform(.11,.19)/max(d.max(),1e-9)
    c=np.zeros_like(d)
    for k,(a,b) in enumerate(t):
        for _ in range(3 if k in(0,ne) else 2): # a drag line: from the eyelet towards the slack middle
            e=np.array([w*r.uniform(.15,.85),h_*r.uniform(.45,1.)]) if b<h_*.5 else np.array([w*r.uniform(.2,.8),h_*r.uniform(0,.5)]);v=e-[a,b];l=np.hypot(*v);v/=l;p=(X-a)*v[0]+(Y-b)*v[1];o=(X-a)*-v[1]+(Y-b)*v[0]+.03*np.sin(p*3+k);wd=.018+.05*np.clip(p/l,0,1);c+=r.uniform(.5,1.)*np.exp(-(o/wd)**2)*np.where(p>0,np.minimum(p/.06,1)*np.exp(-p/(l*.55)),0)*r.choice([1,1,-1])
    pk=np.zeros_like(d)
    for u,n_,q in((X/w,max(2,round(w/.62)),0),(Y/h_,max(2,round(h_/.55)),1)):m=np.abs((u*n_+.5)%1-.5)/n_*(w if q==0 else h_);pk+=np.exp(-m/.03)*((np.floor(u*n_)%2)*2-1)
    sag=.055*np.abs(np.sin(np.pi*X/w*ne))**.8*np.exp(-Y/.16);d=d+.014*c+.0045*pk+.010*F(1,.45);side=(.5-X/w)*.11*np.abs(np.sin(np.pi*Y/h_*max(1,round(h_/1.))))*np.exp(-np.minimum(X,w-X)/.35)*2;return d,side,sag,1+.05*np.clip(c,-1,1)+.04*pk
def wall(K,D,j,a0,w,h_,col,g):
    """a sheet tied across a bay against wind and dust: held at eyelets, it bellies out between them and sags along its edges"""
    z1=j*LIFT+1.09;q=g.uniform(0,7,8);ne=max(2,int(round(w/.75)));d,side,sag,sh=drape(w,h_,ne,int(q[7]*1e6));nu,nv=d.shape
    iu,iv=(np.arange(nu),np.arange(nv)) if K.f else(np.unique(np.round(np.linspace(0,nu-1,max(4,int(w/.45)+1))).astype(int)),np.unique(np.round(np.linspace(0,nv-1,max(4,int(h_/.45)+1))).astype(int)));G=np.zeros((len(iu),len(iv),3));C=np.zeros((len(iu),len(iv),3))
    for i,n in enumerate(iu):
        x=n/(nu-1);a=a0+x*w
        for k,m in enumerate(iv):y=m/(nv-1);G[i,k]=D.P(a+side[n,m],D.wd+.085+d[n,m],z1-sag[n,m]-y*h_*(1+.012*math.sin(a*3+q[4])));dirt=.08+.20*y*(.6+.4*math.sin(a*2.7+q[5]))+.05*math.sin(a*2.3+y*4+q[6])+.22*(.25+.75*y)*max(0.,math.sin(a*17.3+q[0]+.6*y)*math.sin(a*6.1+q[1]))**1.5;C[i,k]=(col*(1-dirt)+DUST*dirt)*sh[n,m]
    K.sheet('awning',G,C)
    if K.f:
        for i in range(ne+1):x=i/ne;p=D.P(a0+x*w,D.wd+.09,z1);K.tube('rope',[p+[0,0,-.01],p+[0,0,.035]],.006,5,(1,1,1))
def bricks(K,D,j,a,g):
    n=int(g.integers(3,6));z=j*LIFT+.034;yaw=D.yaw+g.uniform(-.12,.12);d=g.uniform(.28,.42);col=BRICK[int(g.integers(4))]*g.uniform(.85,1.1);k,q=math.cos(yaw-D.yaw),math.sin(yaw-D.yaw);W=(3,4)
    if not K.f:h=.065*n;K.box('plastic',D.P(a,d,z+h/2),(.76,.50,h),yaw,col);K.box('plastic',D.P(a+.14,d,z+h+.032),(.44,.38,.064),yaw,col);return
    for l in range(n+1):
        for x in range(W[0]):
            for y in range(W[1]):
                if l==n and (x==0 or g.random()<.35):continue
                u,v=(x-1)*.253+g.normal()*.006,(y-1.5)*.125+g.normal()*.004;K.box('concrete',D.P(a+u*k-v*q,d+u*q+v*k,z+(l+.5)*.0655),(.243,.115,.062),yaw+g.normal()*.02,col*g.uniform(.78,1.2)*1.6)
def bags(K,D,j,a,g):
    n=int(g.integers(2,6));z=j*LIFT+.034;d=g.uniform(.30,.45);c0=hx(('C9C3B4','B8A583','D4D0C6')[int(g.integers(3))])
    for l in range(n):
        yaw=D.yaw+g.uniform(-.10,.10);c=D.P(a+g.uniform(-.03,.03),d+g.uniform(-.03,.03),z+.065+.118*l);L,W,H=.62,.40,.135
        if not K.f:K.box('plastic',c,(L*.94,W*.92,.118),yaw,c0*(1-.06*(l%2)));continue
        u,v=np.linspace(-1,1,13),np.linspace(-1,1,9);X,Y=np.meshgrid(u,v,indexing='ij');b=((1-np.abs(X)**5)*(1-np.abs(Y)**4)).clip(0)**.42;q=g.uniform(0,7,3);r=.012*np.sin(X*5+q[0])*np.sin(Y*4+q[1])
        for sg in(1,-1):
            x,y,h=X*L/2,Y*W/2,sg*(b*H/2)+r;k_,n_=math.cos(yaw),math.sin(yaw);G=np.stack([c[0]+k_*x-n_*y,c[1]+n_*x+k_*y,c[2]+h],-1);K.sheet('concrete',G if sg>0 else G[:,::-1],c0*1.5*(1-.08*(l%2)))
def bucket(K,D,j,a,d,g,z=None,col=None):
    c=D.P(a,d,j*LIFT+.034 if z is None else z);r,h=.150,.29;col=BUCK[int(g.integers(len(BUCK)))]*1. if col is None else col;n=20 if K.f else 7;K.turn('plastic',c,[(r*.80,0),(r,h),(r*1.05,h),(r*1.05,h-.03)] if K.f else [(r*.8,0),(r,h)],n,col*.9+DUST*.1)
    if K.f:K.turn('plastic',c,[(r*.98,h),(r*.86,h*.55)][::-1][::-1],n,col*.8+DUST*.2)
    K.disc('concrete' if K.f else 'plastic',(c[0],c[1],c[2]+h*(.60 if K.f else .97)),r*.88,n,hx('8F8A80')*(1.4 if K.f else .8))
    if K.f:t=np.linspace(0,pi,15);w=g.uniform(0,pi);lay=g.uniform(-1.2,1.2);x=np.cos(t)*r*1.04;y=np.sin(t)*r*1.15;P=np.c_[c[0]+math.cos(w)*x-math.sin(w)*y*math.sin(lay),c[1]+math.sin(w)*x+math.cos(w)*y*math.sin(lay),c[2]+h-.01+y*math.cos(lay)];K.tube('galv',P,.0035,5,(1,1,1))
def tub(K,D,j,a,g):
    c=D.P(a,g.uniform(.40,.75),j*LIFT+.034);y=D.yaw+g.uniform(-.4,.4);n=28 if K.f else 9;col=BUCK[int(g.integers(3))];K.turn('plastic',c,[(.25,0),(.335,.27),(.36,.275),(.36,.255)] if K.f else [(.25,0),(.345,.27)],n,col*.8+DUST*.16,1.,.70,y)
    if K.f:K.turn('plastic',c,[(.29,.13),(.33,.27)],n,col*.7+DUST*.25,1.,.70,y);K.disc('concrete',(c[0],c[1],c[2]+.15),.292,n,hx('9A958A')*1.5,1.,.70,y);p=D.P(a+.05,.55,j*LIFT+.30);K.tube('timber',[p,p+np.r_[D.U*.42+D.o*.1,.62]],.014,7,(1,1,1))
    else:K.disc('plastic',(c[0],c[1],c[2]+.24),.33,n,hx('8B867B')*.8,1.,.70,y)
def boards(K,D,j,a0,w,g):
    n=int(g.integers(3,8));z=j*LIFT+.036;d=.16
    if not K.f:h=.048*max(1,n//2);K.box('woodnew',D.P(a0+w/2,.27,z+h/2),(w*.96,.40,h),D.yaw,(1,1,1));return
    for i in range(n):l=w*g.uniform(.80,1.);K.box('woodnew' if g.random()<.6 else 'timber',D.P(a0+w/2+g.uniform(-.5,.5)*(w-l),d+.205*(i%2)+g.uniform(-.012,.012),z+.024+.0485*(i//2)),(l,.195,.045),D.yaw+g.normal()*.012,np.ones(3)*g.uniform(.8,1.12))
def coil(K,D,j,a,g):
    """rope or hose over the middle rail post"""
    col,m=((1,1,1),'rope') if g.random()<.55 else(hx('C98A2C') if g.random()<.4 else hx('2A2A2C'),'plastic');R=g.uniform(.17,.23);n=5 if K.f else 1
    for i in range(n):
        t=np.arange(36 if K.f else 10)*2*pi/(36 if K.f else 10);r=R*(1+.05*g.normal()) if K.f else R;e=1.35;x=np.sin(t)*r;zz=j*LIFT+1.07-r*e+np.cos(t)*r*e;K.tube(m,np.array([D.P(a+x_+.012*i,D.wd+.09+.016*(i%3)+.012*math.cos(2*q),z_) for x_,z_,q in zip(x,zz,t)]),.011 if K.f else .035,7 if K.f else 4,col,True)
def chest(K,D,j,a,g):
    col=BOX[int(g.integers(4))];L,W,H=(.52,.26,.24) if g.random()<.6 else(.78,.42,.36);c=D.P(a,g.uniform(.25,.5),j*LIFT+.034+H/2);y=D.yaw+g.uniform(-.25,.25);K.box('plastic',c,(L,W,H),y,col*.9+DUST*.10)
    if K.f:K.box('plastic',c+[0,0,H*.32],(L+.012,W+.012,.016),y,col*.45);K.box('galv',c+[0,0,H/2+.03],(L*.35,.025,.02),y,(1,1,1));[K.box('galv',c+[math.cos(y)*L*.16*q,math.sin(y)*L*.16*q,H/2+.012],(.015,.02,.03),y,(1,1,1)) for q in(-1,1)]
def plate(K,D,j,a,g):
    """the scaffold firm's plate on the rails: white, a blue band, a red corner"""
    y=D.yaw;d=D.wd+.082;z=j*LIFT+.80;K.box('plastic',D.P(a,d,z),(1.10,.012,.46),y,hx('E4E2DB')*.92);K.box('plastic',D.P(a,d+.0075,z-.13),(1.06,.006,.13),y,hx('27508C'));K.box('plastic',D.P(a-.36,d+.0075,z+.06),(.24,.006,.17),y,hx('B3352B'))
    if K.f:[K.box('plastic',D.P(a+.02+.11*i,d+.0075,z+.085),(.075,.006,.10*(.7+.3*((i*7)%3)/2)),y,hx('3A3C40')) for i in range(4)];[K.box('plastic',D.P(a+.18,d+.0075,z-.005-.028*i),(.44-.1*i,.006,.010),y,hx('5A5C60')) for i in range(2)]
def sign(K,D,j,a,g):
    y=D.yaw;d=D.wd+.082;z=j*LIFT+.78;K.box('plastic',D.P(a,d,z),(.62,.008,.44),y,hx('E9E7E0')*.93);e=d+.0055
    def shape(da,dz,r,n,rot,col,o=0.):t=rot+np.arange(n)*2*pi/n;V=np.array([D.P(a+da+r*math.cos(q),e+o,z+dz+r*math.sin(q)) for q in t]);T=np.array([(0,i,i+1) for i in range(1,n-1)]);N=np.cross(V[1]-V[0],V[2]-V[0]);K.add('plastic',V,T if N[:2]@D.o>0 else T[:,::-1],col)
    n=20 if K.f else 8;shape(-.18,.07,.085,n,0,hx('1F5AA0'));shape(0.02,.055,.105,3,pi/2,hx('1B1B1B'));shape(.02,.055,.088,3,pi/2,hx('E3B423'),.001);shape(.20,.07,.085,n,0,hx('B3282A'));shape(.20,.07,.062,n,0,hx('EDEBE5'),.001)
    if K.f:[shape(-.18,.055,.034,4,pi/4,hx('EDEBE5'),.001)];[K.box('plastic',D.P(a,e+.001,z-.10-.045*i),(.46-.10*i,.002,.016),y,hx('2A2C30')) for i in range(2)]
CH=dict(s=18.6,top=11) # rubble chute on the nave scaffold
def chute(K,D,g):
    c=D.P(CH['s'],D.wd+.52,0);zt=CH['top']*LIFT+.62;zb=1.75;n=int(round((zt-zb)/.90));l=(zt-zb)/n;ax=lambda z:(.05*math.sin(z*.55)+.03*math.sin(z*1.3+1),-.05-.10*math.sin((z-zb)/(zt-zb)*pi)+.03*math.sin(z*.8+2));m=26 if K.f else 9;blue=hx('2F5F9C')
    for i in range(n):
        z0=zb+i*l;dd=g.uniform(.06,.34)*(1.15-.5*i/n);col=(blue*(1-dd)+DUST*dd)*g.uniform(.86,1.08);A=lambda z,o=ax(z0+l*.5),t=g.uniform(-.018,.018,2):(o[0]+t[0]*(z-l/2)/l,o[1]+t[1]*(z-l/2)/l)
        K.turn('plastic',(c[0],c[1],z0),[(.200,-.10),(.262,l-.02),(.285,l-.015),(.285,l+.035),(.262,l+.035)] if K.f else [(.200,-.10),(.275,l+.03)],m,col,axis=A)
        if K.f:
            for q in(-1,1):o=ax(z0+l*.5);o1=ax(z0+l*1.5) if i<n-1 else o;K.tube('galv',[(c[0]+o[0]+q*.292,c[1]+o[1],z0+l+.01),(c[0]+(o[0]+o1[0])/2+q*.283,c[1]+(o[1]+o1[1])/2,z0+l*1.45),(c[0]+o1[0]+q*.292,c[1]+o1[1],z0+2*l+.01)] if i<n-1 else [(c[0]+o[0]+q*.292,c[1]+o[1],z0+l+.01),(c[0]+o[0]+q*.292,c[1]+o[1]+.3,z0+l+.45)],.007,5,(1,1,1))
    o=ax(zt);K.turn('plastic',(c[0]+o[0],c[1]+o[1],zt),[(.27,.0),(.46,.42),(.48,.42),(.48,.39)] if K.f else [(.27,0),(.47,.42)],m,blue*.8+DUST*.2)
    # what has fallen: container of painted steel, half full
    cx,cy=c[0]+.15,c[1]-.10;z=.17;green=hx('3E5A45')*.92;Lb,Lt,W,H=2.7,3.6,1.75,1.28;q=[(-Lb/2,z+.10),(Lb/2,z+.10),(Lt/2,z+H),(-Lt/2,z+H)]
    for sg in(-1,1):
        V=[(cx+a,cy+sg*W/2,h) for a,h in q];K.add('plastic',V,[(0,1,2),(0,2,3)] if sg<0 else [(0,2,1),(0,3,2)],green);V=[(cx+a*.985,cy+sg*(W/2-.02),h) for a,h in q];K.add('plastic',V,[(0,2,1),(0,3,2)] if sg<0 else [(0,1,2),(0,2,3)],green*.55)
        for u in(-1.05,-.35,.35,1.05):K.box('plastic',(cx+u,cy+sg*(W/2+.03),z+.70),(.07,.06,1.12),0,green*.93)
        K.box('plastic',(cx,cy+sg*(W/2+.02),z+H),(Lt+.04,.10,.08),0,green*1.05);e=[(cx+sg*Lb/2,cy-W/2,z+.10),(cx+sg*Lb/2,cy+W/2,z+.10),(cx+sg*Lt/2,cy+W/2,z+H),(cx+sg*Lt/2,cy-W/2,z+H)];K.add('plastic',e,[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],green);K.add('plastic',np.array(e)-[sg*.02,0,0],[(0,2,1),(0,3,2)] if sg>0 else [(0,1,2),(0,2,3)],green*.55);K.box('plastic',(cx+sg*(Lt/2),cy,z+H),(.10,W+.1,.08),0,green*1.05);K.box('steelK',(cx+sg*1.0,cy,z+.05),(.2,W*.9,.10),0,(.6,.6,.6))
    nx,ny=(40,22) if K.f else(9,5);X,Y=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny),indexing='ij');h=z+.62+.62*np.exp(-((X*1.6)**2+(Y*1.05)**2)*1.1)+.05*np.sin(X*9+Y*4)*np.sin(Y*7+1);K.sheet('concrete',np.stack([cx+X*1.55,cy+Y*(W/2-.02),h],-1),hx('A79A84')*1.4)
    for i in range(150 if K.f else 10):
        x,y=g.normal()*.62,g.normal()*.36
        if abs(x)>1.4 or abs(y)>.78:continue
        hh=z+.62+.62*math.exp(-((x/1.55*1.6)**2+(y/.855*1.05)**2)*1.1);s_=g.uniform(.05,.20) if K.f else .2;K.box(('concrete','stonemid','concrete','stonenew')[int(g.integers(4))] if K.f else 'concrete',(cx+x,cy+y,hh+s_*.2),(s_*g.uniform(.8,1.6),s_*g.uniform(.6,1.1),s_*g.uniform(.4,.9)),g.uniform(0,pi),(BRICK[int(g.integers(4))]*1.6 if g.random()<.3 else np.array([1.,.97,.9])*g.uniform(.8,1.15)),g.uniform(-.6,.6),g.uniform(-.6,.6),.2)
def hoist(K,D,s,j,g):
    """small electric hoist on the top lift, a bucket half way up"""
    z=j*LIFT;b=D.P(s,D.wd+.06,0);y=(1.,.86,.30);t=lambda P,r,n=9:K.tube('galv',P,r,n if K.f else 4,(1,1,1));t([(b[0],b[1],z+.05),(b[0],b[1],z+2.35)],.030);o=np.r_[D.o,0];a=b+o*1.15+[0,0,z+2.25];t([b+[0,0,z+2.25],a],.028);t([b+[0,0,z+1.45],b+o*.8+[0,0,z+2.24]],.020);K.box('plastic',b+o*.32+[0,0,z+2.02],(.26,.42,.26),D.yaw,hx('C9402E')*.9)
    zl=9.3;e=b+o*1.12;K.tube('cable' if K.f else 'plastic',[(e[0],e[1],z+2.22),(e[0]+.02,e[1],zl+.62)],.006 if K.f else .012,5 if K.f else 3,(.35,.35,.36) if not K.f else(1,1,1));K.box('steelK' if K.f else 'plastic',(e[0]+.02,e[1],zl+.58),(.05,.05,.12),.4,(.3,.3,.3));r=.19
    c=(e[0]+.02,e[1],zl);K.turn('plastic',c,[(r*.8,0),(r,.36),(r*1.05,.36),(r*1.05,.33)] if K.f else [(r*.8,0),(r,.36)],22 if K.f else 7,hx('23211F')*.85+DUST*.15);K.disc('concrete' if K.f else 'plastic',(c[0],c[1],zl+.33),r*.93,22 if K.f else 7,hx('A79A84'))
    if K.f:t_=np.linspace(0,pi,15);K.tube('galv',np.c_[c[0]+np.cos(t_)*r*1.02,np.full(15,c[1]),zl+.34+np.sin(t_)*r*1.1],.005,5,(1,1,1))
def ties(K):
    """the tall mast is held to the bell tower beside it at three heights: a collar round the lattice, three struts, brackets on the stone"""
    M_=np.array([30.,-38.]);T_=np.array([18.6,-30.]);n=12 if K.f else 5;w=np.ones(3)
    for z,R in((44.2,3.80),(62.2,2.80),(80.2,1.93)):
        h=1.42
        for sg in(-1,1):K.box('steelY',(M_[0]+sg*h,M_[1],z),(.16,2*h+.16,.30),0,w);K.box('steelY',(M_[0],M_[1]+sg*h,z),(2*h-.16,.16,.30),0,w)
        if K.f:
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):K.box('steelY',(M_[0]+a*1.27,M_[1]+b*1.27,z),(.16,.16,.22),0,w);K.box('steelK',(M_[0]+a*h,M_[1]+b*h,z+.17),(.24,.24,.03),0,w)
        A=[T_+R*np.array([math.cos(q),math.sin(q)]) for q in(math.radians(12),math.radians(-78))];C=[M_+[-h-.05,h],M_+[-h-.05,-h]]
        for p,q in((C[0],A[0]),(C[1],A[1]),(C[0],A[1])):
            v=(q-p)/np.linalg.norm(q-p);K.tube('steelY',[(*(p+v*.05),z),(*((p+q)/2),z-.03),(*(q-v*.12),z)],.085,n,w)
            if K.f:K.tube('galv',[(*(q-v*1.6),z),(*(q-v*1.15),z)],.11,n,w);K.tube('steelK',[(p[0]+v[0]*.12,p[1]+v[1]*.12,z-.16),(p[0]+v[0]*.12,p[1]+v[1]*.12,z+.16)],.035,8,w)
        for q,a in zip(A,(12,-78)):
            y=math.radians(a);K.box('steelY',(q[0]+math.cos(y)*.03,q[1]+math.sin(y)*.03,z),(.07,.62,.80),y,w);K.box('steelY',(q[0]+math.cos(y)*.12,q[1]+math.sin(y)*.12,z),(.26,.34,.34),y,w)
            if K.f:[K.box('steelK',(q[0]+math.cos(y)*.075-math.sin(y)*u,q[1]+math.sin(y)*.075+math.cos(y)*u,z+k),(.03,.05,.05),y,w) for u in(-.24,.24) for k in(-.32,.32)]
CRANES=((30.,-38.,190),(-94.,-34.,104),(-44.,40.,92))
def landings(K):
    """steel gratings with a hatch for the ladder, every twelve metres in the masts, instead of solid plates"""
    w=np.ones(3)
    for x,y,h in CRANES:
        for z in np.arange(12,h,12):
            c=(x,y+.2);lx,ly=2.1,1.6;b=lambda dx,dy,sx,sy,sz,o=0.:K.box('galv',(c[0]+dx,c[1]+dy,z+o),(sx,sy,sz),0,w)
            for sg in(-1,1):b(0,sg*(ly/2-.025),lx,.05,.06);b(sg*(lx/2-.025),0,.05,ly-.1,.06)
            hatch=lambda dy:.18<dy<.82 # the ladder comes up at y + .7 of the mast
            for dy in np.linspace(-ly/2+.07,ly/2-.07,24 if K.f else 6):
                t=.0045 if K.f else .03
                if hatch(dy):q=(lx/2-.05-.42)/1;b(-(lx/2-.05-q/2),dy,q,t,.03);b(lx/2-.05-q/2,dy,q,t,.03)
                else:b(0,dy,lx-.1,t,.03)
            for dx in np.linspace(-lx/2+.2,lx/2-.2,7 if K.f else 2):
                if abs(dx)<.42:b(dx,-.31,.008 if K.f else .03,.94,.012,.01)
                else:b(dx,0,.008 if K.f else .03,ly-.1,.012,.01)
            for sg in(-1,1):b(sg*.44,.48,.035,.62,.05)
            b(0,.17,.9,.035,.05)
def old(A):
    """the faces of the solid plates"""
    A=np.asarray(A);k=np.zeros(len(A),bool)
    for x,y,h in CRANES:zz=A[...,2];k|=((np.abs(A[...,0]-x)<1.06)&(np.abs(A[...,1]-y-.2)<.81)&(zz>11)&(zz<h)&(np.abs(zz-np.round(zz/12)*12)<.0275)).all(1)
    return k
def crew():
    import os
    f=next(q for q in('crew.json','web/out/scene.json') if os.path.exists(q));J=json.load(open(f));J=J['crew'] if isinstance(J,dict) else J;return np.array([[*c['p'],c['s']] for c in J],float)
def build(fine=True,seed=77):
    K=Kit(fine);A=crew();CR=A
    for q in SC:
        D=Deck(q);g=np.random.default_rng(seed+len(D.n)*7+int(D.L*10)) # the same dice for both models
        for p in CR:
            r=p[:2]-D.p;a,d=r@D.U,r@D.o;j=round((p[2]-.03)/LIFT)
            if -.8<d<D.wd+.8 and -1<a<D.L+1 and 0<j<=D.k and abs(p[2]-j*LIFT)<.4:D.take(j,a-1.02,a+1.02)
        if D.lad is not None:
            for j in range(D.k+1):e=D.lad*D.b+(.5 if j%2 else 1.4);D.take(j,e-.75,e+.65);e=D.lad*D.b+(1.4 if j%2 else .5);D.take(j,e-.4,e+.7)
        if D.n=='nave':
            for j in range(D.k+1):D.take(j,CH['s']-.45,CH['s']+.45)
            D.take(D.k,33.0-.5,33.0+.5)
        G=lambda:np.random.default_rng(int(g.integers(1<<31))) # every item its own dice, so that both models stay in step
        for j in range(1,D.k+1):
            n=max(1,int(D.d*D.L/10+g.random()))
            for _ in range(n):
                kind=str(g.choice(['bricks','bags','bucket','bucket','tub','boards','chest','stone'],p=[.17,.12,.14,.13,.12,.14,.10,.08]));w=dict(bricks=.9,bags=.8,bucket=.9,tub=.9,boards=g.uniform(1.6,2.8),chest=.9,stone=1.)[kind];e=G()
                for _t in range(14):
                    a=g.uniform(.2,D.L-w-.2)
                    if D.free(j,a,a+w):break
                else:continue
                D.take(j,a,a+w);m=a+w/2
                if kind=='bricks':bricks(K,D,j,m,e)
                elif kind=='bags':bags(K,D,j,m,e)
                elif kind=='tub':tub(K,D,j,m,e)
                elif kind=='boards':boards(K,D,j,a,w,e)
                elif kind=='chest':chest(K,D,j,m,e)
                elif kind=='stone':s=e.uniform(.28,.42,3)*[1.5,1.,1.];K.box('stonenew',D.P(m,.45,j*LIFT+.036+s[2]/2),s,D.yaw+e.uniform(-.2,.2),(1,1,1) if K.f else(.62,.53,.37))
                else:
                    for i in range(int(e.integers(1,4))):bucket(K,D,j,m-.32+.33*i,e.uniform(.22,.40)+.18*(i%2),e)
            for _ in range(2 if D.L>15 else 1): # over the rails
                kind=str(g.choice(['tarp','cloth','coil','none'],p=[.30,.18,.20,.32]));e=G();w=dict(tarp=g.uniform(1.0,2.3),cloth=g.uniform(.45,.60),coil=.5,none=0)[kind];a=g.uniform(.3,D.L-w-.3)
                if kind=='none' or D.netted(j,a,a+w) or (D.n=='nave' and abs(a+w/2-CH['s'])<w/2+.5):continue
                if kind=='tarp':hung(K,D,j,a,w,e.uniform(.8,1.45),e.uniform(.25,.5),TARP[int(e.integers(len(TARP)))],e)
                elif kind=='cloth':hung(K,D,j,a,w,e.uniform(.50,.68),e.uniform(.35,.5),CLOTHES[int(e.integers(len(CLOTHES)))],e,.8)
                else:coil(K,D,j,a,e)
        if D.n in('nave','right','corner','portal'):
            for j,a in dict(nave=((2,8.05),(7,27.6)),right=((3,5.75),),corner=((2,10.35),),portal=((3,4.6),))[D.n]:plate(K,D,j,a,G())
            for j,a in dict(nave=((1,15.4),),right=((1,2.4),),corner=(),portal=((1,6.6),))[D.n]:sign(K,D,j,a,G())
        for j,a,w,h_,q in dict(nave=((9,20.75,4.5,2.05,2),(3,13.9,2.2,1.95,0),(10,9.3,2.2,1.6,5)),right=((9,.1,2.2,2.0,2),(2,4.7,4.5,2.0,0)),corner=((8,11.6,4.5,2.05,4),),portal=((6,4.7,4.4,1.7,2),))[D.n] if D.n in('nave','right','corner','portal') else():wall(K,D,j,a,w,h_,TARP[q],G())
        if D.n=='nave':chute(K,D,G());hoist(K,D,33.0,11,G())
    ties(K);landings(K)
    import os
    if os.path.exists('./yard.on'): # the stone yard in front of the church, stocked
        import yard;yard.build(K)
    return [(m,np.vstack(v),np.vstack(t),np.vstack(c)) for m,(v,t,c,_) in K.q.items()]
FLAT=dict(steelY=(.70,.36,.05),woodnew=(.52,.36,.20),timber=(.40,.29,.18),galv=(.42,.43,.44),stonenew=(1,1,1),stonemid=(.50,.42,.30),rope=(.42,.34,.22),cable=(.05,.05,.05),steelK=(.05,.05,.05),concrete=(.62,.60,.56),carg=(.03,.035,.04),lampw=(.8,.8,.8),lampr=(.5,.05,.04),rubberc=(.03,.03,.03),galvp=(.4,.4,.4))
def web():
    from web7 import vn
    V,T,C,N,M=[],[],[],[],[];o=0
    import cabinend
    for m,v,t,c in build(False)+cabinend.build(False): # with the end walls of the site cabins
        q=v[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);k=(c*np.array(FLAT.get(m,(1,1,1))))[t].reshape(-1,3).clip(.01,.9);n=vn(v,t)[t].reshape(-1,3) if m=='awning' else vn(q,f);V.append(q);T.append(f+o);C.append(k);N.append(n);M+=['cl_'+m]*len(q);o+=len(q)
    V,T,C,N=(np.vstack(x) for x in(V,T,C,N));return V,T,C,N,np.zeros(len(V)),np.array(M)
def uvs(V,T):
    """metres on the face's own plane"""
    X=V[T];n=np.abs(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]));k=n.argmax(1);I=np.array([(1,2),(0,2),(0,1)])[k];return np.take_along_axis(X,np.repeat(I[:,None],3,1),2)
def gone():
    import bpy
    for o in [o for o in bpy.data.objects if o.name.startswith('site|clutter|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
def plates():
    """takes the solid plates out of the scene"""
    import bpy
    from mats import mk,link
    from wallwin import arrays
    col=bpy.data.collections['site'];n=0
    for o in list(col.objects):
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or o.data.materials[0].name.split('.')[0]!='galv' or o.name.startswith('site|clutter|'):continue
        me=o.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);t=np.empty(len(me.polygons)*3,'i4');me.loops.foreach_get('vertex_index',t);kill=old(v.reshape(-1,3)[t.reshape(-1,3)])
        if not kill.any():continue
        V,T,U,C_,oc,s_=arrays(o);nm,mt=o.name,me.materials[0];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill];n+=int(kill.sum())
        if len(Q):w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C_[w],mt,s_,oc[w]),col=col)
    return n
def put():
    import bpy
    from mats import mk,link
    gone();n={};print('solid plates out of the masts, faces:',plates())
    import os
    if os.path.exists('./yard.on'):import yard;print('crane base, corners moved:',yard.slabput())
    for m,v,t,c in build(True):link(mk('site|clutter|'+m,v.astype('f4'),t.astype('i4'),uvs(v,t),c.clip(0,1.7).astype('f4'),m,1 if m in('plastic','awning','rope','galv','cable','concrete') else 0,None,35),col=bpy.data.collections['site']);n[m]=len(t)
    print('clutter on the scaffolds, faces:',n)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    for f in(True,False):G=build(f);print('fine' if f else 'page',sum(len(t) for _,_,t,_ in G),{m:len(t) for m,_,t,_ in G},'invalid',sum(int((~np.isfinite(v)).sum()) for _,v,_,_ in G))
