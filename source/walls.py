# the wall bays of nave, apse, transept and unfinished front, with true curves instead of the steps of a coarse grid, real reveals and round mouldings.
# Every bay keeps its place and its main measures, so that all the rest of the model still fits
import numpy as np,math
import geo2
from geo2 import *
from church2 import plane_map
pi=math.pi
def bays():
    """(origin, yaw, width, height, gable, sill, stone, old grid, group) as in church() and site()"""
    L=[]
    for sx in(-1,1):
        for y in(-21.5,21.5):L.append(((sx*21,y,0),sx*pi/2,9,38,True,5,'stonenew',.13,'transept'))
    x0,x1,n=-66,-21,6;w=(x1-x0)/n
    for i in range(n):
        x=x0+w*(i+.5);L+=[((x,-22.5,0),0,w,30,True,5,'stonenew',.13,'nave'),((x,22.5,0),pi,w,30,True,5,'stonenew',.13,'nave'),((x,-9.5,31),0,w,17,True,3,'stonenew',.13,'upper'),((x,9.5,31),pi,w,17,True,3,'stonenew',.13,'upper')]
    N=7
    for i in range(N):
        a=-pi/2+(i+.5)*pi/N;L.append(((20+math.cos(a)*22,math.sin(a)*22,0),a+pi/2,2*22*math.tan(pi/2/N),30,True,5,'stoneold',.13,'apse'));L.append(((20+math.cos(a)*11,math.sin(a)*11,30),a+pi/2,2*11*math.tan(pi/2/N),16,True,3,'stonemid',.13,'apse2'))
    for i in range(5):L.append(((-78,(i-2)*9.,0),-pi/2,9,24,False,5,'stonenew',.17,'front'))
    return L
def old(b):
    """the corners of the old bay, exactly as they were made"""
    import church2;o,yaw,w,h,g,lz,mat,dq,_=b;k=church2.pinnacle,church2.cboxes;church2.pinnacle=church2.cboxes=lambda *a,**q:None;keep=geo2.rng;R={q:dict(v) for q,v in geo2.BUF.items()};geo2.BUF.clear()
    try:church2.bay(o,yaw,w,h,g,lz,mat,dq);return {q[1]:(np.concatenate(v['V']),np.concatenate(v['T'])) for q,v in geo2.BUF.items()}
    finally:church2.pinnacle,church2.cboxes=k;geo2.rng=keep;geo2.BUF.clear();geo2.BUF.update(R)
class Shape:
    """the outlines of a bay as distances: positive inside"""
    def __init__(s,w,h,gable,lz):
        s.w,s.h,s.g,s.lz=w,h,gable,lz;s.hw=w/2-1.7;s.cx=s.hw/2+.15;s.zt=lz+(h-lz)*.52;s.hwl=s.hw/2-.12;s.ah=2.6 if s.hwl>.5 else 1.2;s.zs=s.zt-s.ah;s.rho=(s.ah**2+s.hwl**2)/(2*s.hwl);s.zr=lz+(h-lz)*.76;s.R=min(s.hw,(h-lz)*.2);s.o=h+1.7;q=math.hypot(6.5,w/2);s.cg,s.sg=6.5/q,(w/2)/q;s.ro=.9 if w>6 else .7
    def lancet(s,X,Z):
        dx=np.abs(X)-s.cx;dl=np.abs(dx);u=dl+s.rho-s.hwl;v=Z-s.zs;r=np.hypot(u,np.maximum(v,0))+1e-9;f=np.where(v>0,s.rho-r,s.hwl-dl);gx=np.where(v>0,-u/r,-1.)*np.sign(dx)*np.sign(X);gz=np.where(v>0,-np.maximum(v,0)/r,0.);b=Z-s.lz;low=b<f
        return np.where(low,b,f),np.where(low,0.,gx),np.where(low,1.,gz)
    def rose(s,X,Z):r=np.hypot(X,Z-s.zr)+1e-9;return s.R-r,-X/r,-(Z-s.zr)/r
    def petal(s,X,Z):
        dz=Z-s.zr;r=np.hypot(X,dz);an=np.arctan2(dz,X);k=np.floor(an/(pi/4))*pi/4+pi/8;x0,z0=np.cos(k)*s.R*.68,np.sin(k)*s.R*.68;p=np.hypot(X-x0,dz-z0)+1e-9;a=s.R*.25-p;c=s.R*.30-r;m=c>a;r=r+1e-9
        return np.where(m,c,a),np.where(m,-X/r,-(X-x0)/p),np.where(m,-dz/r,-(dz-z0)/p)
    def gab(s,X,Z):f=(s.w/2*(1-(Z-s.h)/6.5)-np.abs(X))*s.cg;return f,-np.sign(X)*s.cg,np.full_like(X,-s.sg)
    def eye(s,X,Z):r=np.hypot(X,Z-s.o)+1e-9;return s.ro-r,-X/r,-(Z-s.o)/r
def wide(m):
    """also the neighbours, corners included"""
    q=np.pad(m,1);o=np.zeros_like(m)
    for a in(0,1,2):
        for b in(0,1,2):o|=q[a:a+m.shape[0],b:b+m.shape[1]]
    return o
def surface(b,dq=.09):
    o,yaw,w,h,gable,lz,mat,_,grp=b;S=Shape(w,h,gable,lz);ht=h+(6.5 if gable else 0);s=np.linspace(-w/2,w/2,int(round(w/dq))+1);z=np.linspace(0,ht,int(round(ht/dq))+1);X,Z=np.meshgrid(s,z,indexing='ij');ax=np.abs(X);e=w/2-ax
    D=1.5*ss(1.05,.75,e)*(1-.35*Z/h)+.25*ss(.5,.35,np.abs(e-.5))+.16*(np.abs((Z%3.1)-1.55)<.09)*ss(1.05,.75,e)
    for zz in(lz-1.2,h-.8):D=D+.55*ss(.5,.3,np.abs(Z-zz))+.12*(np.abs(Z-zz-.62)<.1)
    M=np.zeros(X.shape,bool);cut=[];mask=np.ones(X.shape,bool)
    fl=S.lancet(X,Z);D=np.where(fl[0]>-.38,.30,D);D=np.where(fl[0]>0,-.8,D);M|=fl[0]>0;cut+=[(fl,0.),(fl,-.38)]
    fr=S.rose(X,Z);fp=S.petal(X,Z);D=np.where(fr[0]>-.45,.48,D);D=np.where(fr[0]>0,-.35,D);D=np.where(fp[0]>0,-.95,D);M|=fp[0]>0;cut+=[(fr,0.),(fr,-.45),(fp,0.)]
    if gable:
        fg=S.gab(X,Z);up=Z>h-.5;D=np.where(up&(fg[0]<.65),.78,D);fo=S.eye(X,Z);D=np.where(fo[0]>-.3,.35,D);D=np.where(fo[0]>0,-.35,D);M|=fo[0]>0;mask=(Z<h-1e-6)|(fg[0]>0);cut+=[(fo,0.),(fo,-.3),(fg,.65),(fg,0.)]
    D=D+.10*(fbm(X*1.3+o[0],Z*1.3)-.5)
    best=np.full(X.shape,1e9);dx=np.zeros_like(X);dz=np.zeros_like(X);on=mask.copy()
    for (f,gx,gz),c in cut: # both sides of every outline are moved onto it, so that a step stands upright and follows the true curve
        g=f-c;i=g>0;lim=np.ones(X.shape,bool)
        if gable and f is cut[-1][0][0]:lim=Z>h-(.5 if c>0 else 1e-6)
        n=lim&(np.where(i,wide(lim&~i),wide(lim&i)))&(np.abs(g)<1.5*dq);t=n&(np.abs(g)<best);best[t]=np.abs(g)[t];dx[t]=(-g*gx)[t];dz[t]=(-g*gz)[t]
        if c==0. and gable and f is cut[-1][0][0]:on|=n
    X2=np.clip(X+dx,-w/2,w/2);Z2=np.clip(Z+dz,0,ht);return S,X2,Z2,D,M,on
def pipe(mat,path,D,r,n,pm,closed=False):
    """a round moulding along a line in the plane of the wall; D: how far out its middle lies"""
    p=np.asarray(path,float);D=np.broadcast_to(np.asarray(D,float),(len(p),));q=p if not closed else p[:-1]
    if closed:d0=q-np.roll(q,1,0);d1=np.roll(q,-1,0)-q
    else:d1=np.r_[np.diff(p,axis=0),[p[-1]-p[-2]]];d0=np.r_[[p[1]-p[0]],np.diff(p,axis=0)]
    d0/=np.linalg.norm(d0,axis=1)[:,None];d1/=np.linalg.norm(d1,axis=1)[:,None];t=d0+d1;t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;k=1/np.maximum((t*d1).sum(1),.5);nn=np.stack([-t[:,1],t[:,0]],1)*k[:,None]
    if closed:nn=np.r_[nn,nn[:1]]
    a=np.arange(n)*2*pi/n+pi/n;S=p[None,:,0]+r*np.cos(a)[:,None]*nn[None,:,0];Z=p[None,:,1]+r*np.cos(a)[:,None]*nn[None,:,1];O=np.broadcast_to(D[None]+r*np.sin(a)[:,None],S.shape);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];uv=np.stack([np.broadcast_to(arc[None]+p[0,0],(n+1,len(p))),np.broadcast_to((np.arange(n+1)*2*pi*r/n)[:,None]+p[0,1],(n+1,len(p)))],-1);grid(mat,pm(S,Z,O),True,uv=uv,flip=True)
def ring(cx,cz,r,m):a=np.arange(m+1)*2*pi/m;return np.stack([cx+r*np.cos(a),cz+r*np.sin(a)],1)
def arch(S,sg,off,m):
    """the outline of a lancet window, from sill to sill"""
    r=S.rho+off;x=S.rho-S.hwl;t=math.acos(min(1,x/r));a=np.linspace(0,t,m);R=np.stack([r*np.cos(a)-x,S.zs+r*np.sin(a)],1);R=np.r_[[[S.hwl+off,S.lz-.02]],R];L=R[::-1][1:]*[-1,1];return np.r_[R,L]+[sg*S.cx,0]
def trim(b,light=False):
    """mouldings, bars and shafts of one bay"""
    o,yaw,w,h,gable,lz,mat,_,grp=b;S=Shape(w,h,gable,lz);pm=plane_map(o,yaw);k=.6 if w<6 else 1.;n=5 if light else 8;big=w>6
    for sg in(-1,1):
        pipe(mat,arch(S,sg,.34,6 if light else 14),.34,.10*k,n,pm)
        if not light:pipe(mat,arch(S,sg,.08,14),.28,.07*k,n,pm)
        z=np.arange(lz+1.35,S.zt-.25,1.35);u=np.sqrt(np.maximum(S.rho**2-np.maximum(z-S.zs,0)**2,0))-(S.rho-S.hwl);z,u=z[u>.15],u[u>.15];ca,sa=math.cos(yaw),math.sin(yaw)
        P=pm(np.full(len(z),sg*S.cx),z,np.full(len(z),-.70));boxes(mat,P,np.stack([2*u+.1,np.full(len(z),.22),np.full(len(z),.13)],1),yaw=np.full(len(z),yaw));P=pm(np.array([sg*S.cx]),np.array([(lz+S.zt)/2-.05]),np.array([-.66]));boxes(mat,P,[[.17*k,.3,S.zt-lz-.1]],yaw=np.array([yaw]))
    m=18 if light else 48;pipe(mat,ring(0,S.zr,S.R+.23,m),.50,.13*k,n,pm,True)
    if not light:
        pipe(mat,ring(0,S.zr,S.R+.03,m),.30,.06*k,6,pm,True);pipe(mat,ring(0,S.zr,S.R*.30+.03,20),-.34,.05*k,6,pm,True)
        for q in range(8):a=pi/8+q*pi/4;pipe(mat,ring(math.cos(a)*S.R*.68,S.zr+math.sin(a)*S.R*.68,S.R*.25+.03,18),-.34,.05*k,6,pm,True)
    if gable:
        c,s_=S.cg,S.sg;ap=h+6.5
        for of,r in((.10,.11),(.62,.09)):
            x0=w/2-of/c;pipe(mat,[(-x0,h),(0,ap-of/s_),(x0,h)],.80,r*k,n,pm)
        pipe(mat,ring(0,S.o,S.ro+.16,12 if light else 28),.36,.10*k,n,pm,True)
    if big: # slender shafts on both sides of the windows
        for sg in(-1,1):
            x=sg*(w/2-1.27);z0,z1=lz-.55,h-1.35;prof=[(.16,z0),(.16,z0+.35),(.11,z0+.5),(.10,z0+.6),(.10,z1-.75),(.12,z1-.68),(.12,z1-.6),(.10,z1-.55),(.17,z1-.1),(.19,z1)] if not light else [(.11,z0),(.10,z1-.55),(.19,z1)];p=pm(np.array(x),np.array(0.),np.array(.10));lathe(mat,[(r,q) for r,q in prof],6 if light else 10,(p[0],p[1],o[2]))
def new(b,dq=.09,light=False):
    o,yaw,w,h,gable,lz,mat,_,grp=b;S,X,Z,D,M,on=surface(b,dq);P=plane_map(o,yaw)(X,Z,D);c=on[:-1,:-1]&on[1:,1:]&on[1:,:-1]&on[:-1,1:];g=M[:-1,:-1]&M[1:,1:]&M[1:,:-1]&M[:-1,1:]
    with uvmode('plane',o[0],o[1],yaw):
        for n,k in((mat,~g),('glass',g)):grid(n,P,mask=c&k)
        trim(b,light)
def backs(light=False,back=-.42):
    """what one sees of the gables from behind: a flat wall with the round opening, and the thickness of the wall along the slopes"""
    for b in bays():
        o,yaw,w,h,gable,lz,mat,_,grp=b
        if not gable:continue
        S=Shape(w,h,gable,lz);pm=plane_map(o,yaw);z0=max(S.zr+S.R+.25,h-2.5);ap=h+6.5;hw=w/2-.01;Q=np.array([(-hw,z0),(hw,z0),(hw,h),(0,ap-.02),(-hw,h)]);c=np.array([0,S.o]);r0=S.ro+.02;an=np.unique(np.round(np.r_[np.linspace(-pi,pi,17 if light else 49),np.arctan2(Q[:,1]-c[1],Q[:,0]-c[0])],6));d=np.stack([np.cos(an),np.sin(an)],1);far=np.full(len(an),1e9)
        for i in range(5): # from the opening outwards to the edge of the gable
            p,q=Q[i],Q[(i+1)%5];e=q-p;n=np.array([e[1],-e[0]]);n=n/np.linalg.norm(n);t=((p-c)@n)/np.maximum(d@n,1e-9);far=np.where(d@n>1e-6,np.minimum(far,t),far)
        f=np.linspace(0,1,2 if light else 7)[None];R=r0+(far[:,None]-r0)*f;X=c[0]+d[:,:1]*R;Z=c[1]+d[:,1:]*R
        with uvmode('plane',o[0],o[1],yaw):
            grid(mat,pm(X,Z,np.full(X.shape,back)))
            u=np.linspace(back,-.35,2)[None];grid(mat,pm(np.repeat(c[0]+d[:,:1]*r0,2,1),np.repeat(c[1]+d[:,1:]*r0,2,1),np.repeat(u,len(an),0)))
            m=2 if light else 9;E=np.vstack([np.stack([np.linspace(p[0],q[0],m),np.linspace(p[1],q[1],m)],1) for p,q in((Q[1],Q[2]),(Q[2],Q[3]),(Q[3],Q[4]),(Q[4],Q[0]))]);u=np.linspace(back,-.02,2 if light else 4)[None];grid(mat,pm(np.repeat(E[:,:1],u.shape[1],1),np.repeat(E[:,1:],u.shape[1],1),np.repeat(u,len(E),0)))
            cs=S.cg;pipe(mat,[(-hw+.14/cs,h),(0,ap-.14/S.sg),(hw-.14/cs,h)],back-.02,.11,5 if light else 8,pm);pipe(mat,ring(0,S.o,S.ro+.18,12 if light else 28),back-.02,.09,5 if light else 8,pm,True)
def ends(light=False,dq=.12):
    """the two gables of the transept, between the bell towers: a wall under the roof, with round windows"""
    TOP,HW,Z0=53.72,20.,39.6;k=(54-39)/20.;cg=1/math.hypot(1,k)
    for y,yaw,mat in((-27.7,0,'stoneold'),(27.7,pi,'stonenew')):
        pm=plane_map((0,y,0),yaw);x=np.linspace(-19.1,19.1,2*int(round(19.1/dq))+1);z=np.linspace(Z0,TOP,int(round((TOP-Z0)/dq))+1);X,Z=np.meshgrid(x,z,indexing='ij');fg=((TOP-Z)-k*np.abs(X))*cg;cut=[((fg,-np.sign(X)*k*cg,np.full_like(X,-cg)),0.)];D=.45*ss(.5,.3,np.abs(Z-40.3));M=np.zeros(X.shape,bool);EY=[(-12.4,42.2,.72),(12.4,42.2,.72),(0,47.2,1.5)]
        for cx,cz,ro in EY:
            r=np.hypot(X-cx,Z-cz)+1e-9;f=(ro-r,-(X-cx)/r,-(Z-cz)/r);D=np.where(f[0]>-.3,.30,D);D=np.where(f[0]>0,-.35,D);M|=f[0]>0;cut+=[(f,0.),(f,-.3)]
        D=D+.10*(fbm(X*1.3+y,Z*1.3)-.5);best=np.full(X.shape,1e9);dx=np.zeros_like(X);dz=np.zeros_like(X);on=fg>0
        for (f,gx,gz),c in cut:
            g=f-c;i=g>0;n=np.where(i,wide(~i),wide(i))&(np.abs(g)<1.5*dq);t=n&(np.abs(g)<best);best[t]=np.abs(g)[t];dx[t]=(-g*gx)[t];dz[t]=(-g*gz)[t]
            if f is fg:on=on|n
        P=pm(np.clip(X+dx,-19.1,19.1),np.clip(Z+dz,Z0,TOP),D);c=on[:-1,:-1]&on[1:,1:]&on[1:,:-1]&on[:-1,1:];g=M[:-1,:-1]&M[1:,1:]&M[1:,:-1]&M[:-1,1:]
        with uvmode('plane',0,y,yaw):
            grid(mat,P,mask=c&~g);grid('glass',P,mask=c&g)
            for cx,cz,ro in EY:pipe(mat,ring(cx,cz,ro+.16,14 if light else 32),.32,.11,5 if light else 8,pm,True)
            pipe(mat,[(-19.1,TOP-19.1*k-.15),(0,TOP-.15),(19.1,TOP-19.1*k-.15)],.08,.17,5 if light else 8,pm)
def extras():
    """thin walls that close the open ends of the rows"""
    q=[]
    for s in(-1,1):
        box('stonenew',(-66.07,s*22.45,15.),(.14,2.9,30.));box('stonenew',(-66.07,s*9.45,39.5),(.14,2.8,17.));box('stonenew',(-78.0,s*22.57,12.),(2.75,.14,24.))
if __name__=='__main__':
    import time
    for b in bays()[:6]:
        t=time.time();geo2.reset();new(b);print(b[-1],{k[1:]:sum(len(t) for t in v['T']) for k,v in geo2.BUF.items()},round(time.time()-t,2),'s');geo2.reset()
    print(len(bays()))
