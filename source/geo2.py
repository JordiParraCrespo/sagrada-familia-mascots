# geometry buffers: positions, triangles, per-corner UVs in metres, per-vertex tint
import numpy as np, math
pi=math.pi
rng=np.random.default_rng(7)
BUF={};GROUP=['static'];UVM=[('box',)];TINT=[None]
def reset(seed=7):
    global rng
    BUF.clear();GROUP[0]='static';UVM[0]=('box',);TINT[0]=None;rng=np.random.default_rng(seed)
def corner_uv(P,mode):
    if mode[0]=='box':
        n=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));k=n.argmax(1)[:,None]
        return np.stack([np.where(k==0,P[...,1],P[...,0]),np.where(k==2,P[...,1],P[...,2])],-1)
    if mode[0]=='cyl':
        cx,cy,R=mode[1:4];x=P[...,0]-cx;y=P[...,1]-cy;r=np.hypot(x,y);th=np.arctan2(x,-y)
        d=th-th[:,:1];th=th-2*pi*np.round(d/(2*pi));bad=r<1e-3;m=np.where(bad,0,th).sum(1)/np.maximum((~bad).sum(1),1);th=np.where(bad,m[:,None],th)
        return np.stack([th*R+r,P[...,2]+.7*r],-1)
    if mode[0]=='plane':
        ox,oy,yaw=mode[1:4];c,s=math.cos(yaw),math.sin(yaw);x=P[...,0]-ox;y=P[...,1]-oy;a=x*c+y*s;d=x*s-y*c
        return np.stack([a+.8*d,P[...,2]+.6*d],-1)
def add(mat,V,T,uv=None,col=None,sm=0):
    """uv: per corner (nt*3,2) or None -> from current mode; col: (3,) or (nv,3)"""
    V=np.asarray(V,'f8').reshape(-1,3);T=np.asarray(T,'i8').reshape(-1,3)
    if not len(T):return
    if uv is None:uv=corner_uv(V[T],UVM[0])
    c=col if col is not None else TINT[0]
    C=np.ones((len(V),3),'f4') if c is None else np.broadcast_to(np.asarray(c,'f4').reshape(-1,3) if np.ndim(c)>1 else np.asarray(c,'f4'),(len(V),3))
    b=BUF.setdefault((GROUP[0],mat,sm),dict(V=[],T=[],U=[],C=[],n=0))
    b['V'].append(V.astype('f4'));b['T'].append((T+b['n']).astype('i4'));b['U'].append(np.asarray(uv,'f4').reshape(-1,2));b['C'].append(np.array(C,'f4'));b['n']+=len(V)
BV=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])
BT=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
BB=(BV>0).astype(int);FA=np.array([0,0,0,0,1,1,1,1,2,2,2,2]) # face axis per tri
def hexas(mat,P,col=None,var=.0,long_u=True):
    """n hexahedra, 8 corners each; every one gets its own texture offset and tone"""
    P=np.asarray(P,'f8').reshape(-1,8,3);n=len(P)
    if not n:return
    L=np.stack([np.linalg.norm(P[:,4:]-P[:,:4],axis=2).mean(1),np.linalg.norm(P[:,[2,3,6,7]]-P[:,[0,1,4,5]],axis=2).mean(1),np.linalg.norm(P[:,1::2]-P[:,::2],axis=2).mean(1)],1)
    U=np.zeros((n,12,3,2));off=rng.random((n,3,2))*9
    for t in range(12):
        ax=FA[t];a,b=[i for i in range(3) if i!=ax];ba=BB[BT[t]][:,a];bb=BB[BT[t]][:,b]
        ua=ba[None]*L[:,a:a+1];ub=bb[None]*L[:,b:b+1]
        sw=(L[:,b]>L[:,a])&(long_u is True)
        U[:,t,:,0]=np.where(sw[:,None],ub,ua)+off[:,ax,0:1];U[:,t,:,1]=np.where(sw[:,None],ua,ub)+off[:,ax,1:2]
    c=np.ones((n,3)) if col is None else np.broadcast_to(np.asarray(col,float),(n,3)).copy()
    if var:c=c*(1+var*(rng.random((n,1))*2-1))*(1+.35*var*(rng.random((n,3))*2-1))
    add(mat,P,(BT[None]+np.arange(n)[:,None,None]*8),U.reshape(-1,2),np.repeat(c,8,0))
def box(mat,c,s,yaw=0,R=None,col=None,var=0):
    v=BV*np.array(s,float)
    if yaw:v=v@rz(yaw).T
    if R is not None:v=v@np.asarray(R).T
    hexas(mat,v[None]+np.array(c,float),col,var)
def boxes(mat,C,S,yaw=None,col=None,var=0):
    C=np.asarray(C,float).reshape(-1,3);S=np.broadcast_to(np.asarray(S,float),(len(C),3));v=BV[None]*S[:,None]
    if yaw is not None:
        y=np.broadcast_to(np.asarray(yaw,float),(len(C),));c,s=np.cos(y)[:,None],np.sin(y)[:,None];v=np.stack([v[...,0]*c-v[...,1]*s,v[...,0]*s+v[...,1]*c,v[...,2]],-1)
    hexas(mat,v+C[:,None],col,var)
def struts(mat,A,B,w,h=None,col=None,var=0):
    A=np.asarray(A,float).reshape(-1,3);B=np.asarray(B,float).reshape(-1,3);d=B-A;L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;d=d/L
    up=np.where(np.abs(d[:,2:3])>.95,[[1.,0,0]],[[0,0,1.]]);x=np.cross(d,up);x/=np.linalg.norm(x,axis=1,keepdims=True);y=np.cross(x,d)
    w=np.broadcast_to(np.asarray(w,float).reshape(-1,1),(len(A),1));h=w if h is None else np.broadcast_to(np.asarray(h,float).reshape(-1,1),(len(A),1))
    hexas(mat,((A+B)/2)[:,None]+BV[None,:,0:1]*(x*w)[:,None]+BV[None,:,1:2]*(y*h)[:,None]+BV[None,:,2:3]*(d*L)[:,None],col,var)
def tubes(mat,A,B,r,n=8,col=None,var=0,caps=True):
    """round bars"""
    A=np.asarray(A,float).reshape(-1,3);B=np.asarray(B,float).reshape(-1,3);m=len(A)
    if not m:return
    d=B-A;L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;d=d/L;up=np.where(np.abs(d[:,2:3])>.95,[[1.,0,0]],[[0,0,1.]]);x=np.cross(d,up);x/=np.linalg.norm(x,axis=1,keepdims=True);y=np.cross(d,x)
    r=np.broadcast_to(np.asarray(r,float).reshape(-1,1),(m,1));a=np.arange(n)*2*pi/n
    ring=(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None])*r[:,None]
    V=np.concatenate([A[:,None]+ring,B[:,None]+ring],1);i=np.arange(n);j=(i+1)%n
    T=np.concatenate([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)]);
    uc=np.concatenate([np.stack([i,i+1,i+1],1),np.stack([i,i+1,i],1)])/n;vc=np.concatenate([np.tile([0,0,1],(n,1)),np.tile([0,1,1],(n,1))])
    U=np.stack([vc[None]*L[:,None]+rng.random((m,1,1))*9,uc[None]*(2*pi*r)[:,None]+rng.random((m,1,1))*9],-1)
    if caps:
        k=np.arange(1,n-1);Tc=np.concatenate([np.stack([0*k,k+1,k],1),np.stack([0*k+n,k+n,k+1+n],1)]);T=np.concatenate([T,Tc]);U=np.concatenate([U,np.broadcast_to(rng.random((m,1,1,2)),(m,len(Tc),3,2))*1.],1)
    c=np.ones((m,3)) if col is None else np.broadcast_to(np.asarray(col,float),(m,3)).copy()
    if var:c=c*(1+var*(rng.random((m,1))*2-1))
    add(mat,V,T[None]+np.arange(m)[:,None,None]*2*n,U.reshape(-1,2),np.repeat(c,2*n,0),1)
def cboxes(mat,C,S,bev=.05,yaw=None,col=None,var=0,rough=0.,tilt=None):
    """chamfered, slightly irregular blocks (cut stone, timber): 24 verts each"""
    C=np.asarray(C,float).reshape(-1,3);m=len(C);S=np.broadcast_to(np.asarray(S,float),(m,3))
    sg=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)]);V=[];F=[]
    idx={}
    for c_,s in enumerate(sg):
        for ax in range(3):idx[(c_,ax)]=len(V);V.append((s,ax))
    cid={tuple(s):i for i,s in enumerate(sg)}
    T=[]
    def tri(a,b,c):T.append((a,b,c))
    for ax in range(3):
        a,b=[(1,2),(2,0),(0,1)][ax]
        for sx in(-1,1):
            q=[]
            for (p,r) in((-1,-1),(1,-1),(1,1),(-1,1)):
                s=[0,0,0];s[ax]=sx;s[a]=p;s[b]=r;q.append(idx[(cid[tuple(s)],ax)])
            if sx<0:q=q[::-1]
            tri(q[0],q[1],q[2]);tri(q[0],q[2],q[3])
    for ax in range(3): # edges parallel to ax
        a,b=[(1,2),(2,0),(0,1)][ax]
        for p in(-1,1):
            for r in(-1,1):
                s0=[0,0,0];s1=[0,0,0];s0[ax]=-1;s1[ax]=1
                for s in(s0,s1):s[a]=p;s[b]=r
                q=[idx[(cid[tuple(s0)],a)],idx[(cid[tuple(s1)],a)],idx[(cid[tuple(s1)],b)],idx[(cid[tuple(s0)],b)]]
                if p*r>0:q=q[::-1]
                tri(q[0],q[1],q[2]);tri(q[0],q[2],q[3])
    for c_,s in enumerate(sg):
        q=[idx[(c_,0)],idx[(c_,1)],idx[(c_,2)]]
        if s.prod()<0:q=q[::-1]
        tri(*q)
    T=np.array(T);n=len(V);Sg=np.array([v[0] for v in V],float);Ax=np.array([v[1] for v in V])
    P=np.zeros((m,n,3))
    for ax in range(3):
        ins=(Ax!=ax);P[...,ax]=Sg[:,ax]*(S[:,ax:ax+1]/2-ins*bev)
    if rough:P=P+rng.normal(size=P.shape)*rough
    p4=P[:,T];nr=np.abs(np.cross(p4[:,:,1]-p4[:,:,0],p4[:,:,2]-p4[:,:,0]));k=nr.argmax(-1)[...,None];U=np.stack([np.where(k==0,p4[...,1],p4[...,0]),np.where(k==2,p4[...,1],p4[...,2])],-1)+rng.random((m,1,1,2))*9
    if tilt is not None:P=P@np.asarray(tilt).T
    if yaw is not None:
        y=np.broadcast_to(np.asarray(yaw,float),(m,));c,s=np.cos(y)[:,None],np.sin(y)[:,None];P=np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)
    c=np.ones((m,3)) if col is None else np.broadcast_to(np.asarray(col,float),(m,3)).copy()
    if var:c=c*(1+var*(rng.random((m,1))*2-1))*(1+.35*var*(rng.random((m,3))*2-1))
    add(mat,P+C[:,None],T[None]+np.arange(m)[:,None,None]*n,U.reshape(-1,2),np.repeat(c,n,0))
def grid(mat,P,close=False,mask=None,flip=False,uv=None,col=None,sm=1):
    """uv: (nu(+1 if close),nv,2) grid in metres"""
    nu,nv=P.shape[:2];I=np.arange(nu*nv).reshape(nu,nv);J=np.vstack([I,I[:1]]) if close else I
    a,b,c,d=J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:]
    if uv is not None:ua,ub,uc,ud=uv[:-1,:-1],uv[1:,:-1],uv[1:,1:],uv[:-1,1:]
    if mask is not None:
        a,b,c,d=a[mask],b[mask],c[mask],d[mask]
        if uv is not None:ua,ub,uc,ud=ua[mask],ub[mask],uc[mask],ud[mask]
    T=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);U=None
    if uv is not None:U=np.concatenate([np.stack([ua,ub,uc],-2).reshape(-1,3,2),np.stack([ua,uc,ud],-2).reshape(-1,3,2)])
    if flip:
        T=T[:,::-1]
        if U is not None:U=U[:,::-1]
    if not len(T):return
    used,inv=np.unique(T,return_inverse=True);C=None
    if col is not None:C=np.asarray(col).reshape(-1,3)[used] if np.ndim(col)>1 else col
    add(mat,P.reshape(-1,3)[used],inv.reshape(-1,3),None if U is None else U.reshape(-1,2),C,sm)
def lathe(mat,prof,n=16,c=(0,0,0),rot=0,sx=1,sy=1,star=0,col=None):
    pr=np.asarray(prof,float);a=np.arange(n)*2*pi/n+rot;k=1+star*np.where(np.arange(n)%2,1,-1)
    P=np.stack([np.outer(np.cos(a)*k,pr[:,0])*sx+c[0],np.outer(np.sin(a)*k,pr[:,0])*sy+c[1],np.tile(pr[:,1],(n,1))+c[2]],-1)
    R=max(pr[:,0].max(),.05);arc=np.r_[0,np.cumsum(np.hypot(np.diff(pr[:,0]),np.diff(pr[:,1])))]
    uv=np.stack([np.repeat((np.arange(n+1)*2*pi/n*R)[:,None],len(pr),1),np.tile(arc+pr[0,1]+c[2],(n+1,1))],-1)
    grid(mat,P,True,uv=uv,col=col)
def sphere(mat,c,r,n=8,s=(1,1,1),R=None,col=None):
    t=np.linspace(0,pi,n//2+2);a=np.arange(n)*2*pi/n
    P=np.stack([np.outer(np.cos(a),np.sin(t)),np.outer(np.sin(a),np.sin(t)),-np.tile(np.cos(t),(n,1))],-1)*r*np.array(s)
    if R is not None:P=P@np.asarray(R).T
    uv=np.stack([np.repeat((np.arange(n+1)*2*pi/n*r)[:,None],len(t),1),np.tile(t*r,(n+1,1))],-1);grid(mat,P+np.array(c),True,uv=uv,col=col)
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
_p=np.random.default_rng(3).random((256,256))
def vn(x,y):
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);g=lambda i,j:_p[(xi+i)&255,(yi+j)&255]
    return (g(0,0)*(1-fx)+g(1,0)*fx)*(1-fy)+(g(0,1)*(1-fx)+g(1,1)*fx)*fy
def fbm(x,y,o=4):
    s=0;a=.5
    for i in range(o):s=s+a*vn(x+17*i,y+31*i);x=x*2.03;y=y*2.03;a*=.5
    return s
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
class uvmode:
    def __init__(s,*m):s.m=m
    def __enter__(s):s.o=UVM[0];UVM[0]=s.m
    def __exit__(s,*a):UVM[0]=s.o
class tint:
    def __init__(s,*c):s.c=c
    def __enter__(s):s.o=TINT[0];TINT[0]=s.c
    def __exit__(s,*a):TINT[0]=s.o
def ntris():return sum(sum(len(t) for t in b['T']) for b in BUF.values())
