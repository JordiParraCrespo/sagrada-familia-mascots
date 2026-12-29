# hanging cloth on a body: position-based grid cloth against a signed-distance field, then turned to stone
import numpy as np,math
from numba import njit
@njit(cache=True,fastmath=True)
def samp(F,o,v,x,y,z):
    a=(x-o[0])/v;b=(y-o[1])/v;c=(z-o[2])/v;i=int(a);j=int(b);k=int(c)
    if a<1 or b<1 or c<1 or i>=F.shape[0]-2 or j>=F.shape[1]-2 or k>=F.shape[2]-2:return 1.
    f=a-i;g=b-j;h=c-k
    return ((F[i,j,k]*(1-f)+F[i+1,j,k]*f)*(1-g)+(F[i,j+1,k]*(1-f)+F[i+1,j+1,k]*f)*g)*(1-h)+((F[i,j,k+1]*(1-f)+F[i+1,j,k+1]*f)*(1-g)+(F[i,j+1,k+1]*(1-f)+F[i+1,j+1,k+1]*f)*g)*h
@njit(cache=True,fastmath=True)
def link(P,W,a,b,c,d,L,k,both):
    wa=W[a,b];wb=W[c,d];w=wa+wb
    if w<=0:return
    x=P[c,d,0]-P[a,b,0];y=P[c,d,1]-P[a,b,1];z=P[c,d,2]-P[a,b,2];l=math.sqrt(x*x+y*y+z*z)+1e-9
    if not both and l>L:return
    q=k*(l-L)/l/w;P[a,b,0]+=wa*q*x;P[a,b,1]+=wa*q*y;P[a,b,2]+=wa*q*z;P[c,d,0]-=wb*q*x;P[c,d,1]-=wb*q*y;P[c,d,2]-=wb*q*z
@njit(cache=True,fastmath=True)
def run(P,W,Lu,Lv,closed,F,o,v,steps,iters,dt,kb,ks,eps,mu,damp,pin,G,wind,belt,bc,br):
    """P (nu,nv,3), W inverse mass, Lu/Lv rest lengths, pin[i,j]=row of the column's pin (or -1), belt row index (or -1) with centre bc and half-axes br"""
    nu,nv=P.shape[:2];Q=P.copy();V=np.zeros_like(P)
    for s in range(steps):
        for i in range(nu):
            for j in range(nv):
                for a in range(3):Q[i,j,a]=P[i,j,a]
                if W[i,j]>0:
                    for a in range(3):V[i,j,a]=(V[i,j,a]+dt*(G[a]+wind[a]))*damp;P[i,j,a]+=dt*V[i,j,a]
        for it in range(iters):
            rev=it&1
            for i0 in range(nu):
                i=nu-1-i0 if rev else i0;i1=i+1;i2=i+2
                if closed:i1%=nu;i2%=nu
                for j0 in range(nv):
                    j=nv-1-j0 if rev else j0
                    if j+1<nv:link(P,W,i,j,i,j+1,Lv[i,j],1.,True)
                    if i1<nu:
                        link(P,W,i,j,i1,j,Lu[i,j],1.,True)
                        if j+1<nv:
                            D=math.sqrt(Lu[i,j]**2+Lv[i,j]**2);link(P,W,i,j,i1,j+1,D,ks,True);link(P,W,i1,j,i,j+1,D,ks,True)
                    if i2<nu:link(P,W,i,j,i2,j,2*Lu[i,j],kb,False)
                    if j+2<nv:link(P,W,i,j,i,j+2,2*Lv[i,j],kb,False)
            if belt>=0:
                for i in range(nu):
                    for j in range(belt-1,belt+2):
                        x=(P[i,j,0]-bc[0])/br[0];y=(P[i,j,1]-bc[1])/br[1];r=math.sqrt(x*x+y*y)
                        if r>1:P[i,j,0]=bc[0]+x/r*br[0];P[i,j,1]=bc[1]+y/r*br[1]
        # inextensible strands, then the body
        for i in range(nu):
            for j in range(nv):
                if W[i,j]<=0:continue
                k=pin[i,j]
                if k>=0:
                    L=0.
                    for q in range(min(k,j),max(k,j)):L+=Lv[i,q]
                    x=P[i,j,0]-P[i,k,0];y=P[i,j,1]-P[i,k,1];z=P[i,j,2]-P[i,k,2];l=math.sqrt(x*x+y*y+z*z)
                    if l>L*1.01:
                        q=L*1.01/l;P[i,j,0]=P[i,k,0]+x*q;P[i,j,1]=P[i,k,1]+y*q;P[i,j,2]=P[i,k,2]+z*q
                x,y,z=P[i,j,0],P[i,j,1],P[i,j,2];d=samp(F,o,v,x,y,z)
                if d<eps:
                    h=v*.7;gx=samp(F,o,v,x+h,y,z)-samp(F,o,v,x-h,y,z);gy=samp(F,o,v,x,y+h,z)-samp(F,o,v,x,y-h,z);gz=samp(F,o,v,x,y,z+h)-samp(F,o,v,x,y,z-h);n=math.sqrt(gx*gx+gy*gy+gz*gz)+1e-9;gx/=n;gy/=n;gz/=n;e=min(eps-d,.03)
                    x+=gx*e;y+=gy*e;z+=gz*e;dx=x-Q[i,j,0];dy=y-Q[i,j,1];dz=z-Q[i,j,2];t=dx*gx+dy*gy+dz*gz
                    x-=mu*(dx-t*gx);y-=mu*(dy-t*gy);z-=mu*(dz-t*gz);P[i,j,0]=x;P[i,j,1]=y;P[i,j,2]=z
                for a in range(3):V[i,j,a]=(P[i,j,a]-Q[i,j,a])/dt
def up(P,closed):
    """twice as fine a grid"""
    nu,nv=P.shape[:2];A=np.zeros((2*nu if closed else 2*nu-1,nv,3));A[::2]=P;N=np.roll(P,-1,0);A[1::2]=((P+N)/2 if closed else (P[:-1]+P[1:])/2);B=np.zeros((len(A),2*nv-1,3));B[:,::2]=A;B[:,1::2]=(A[:,:-1]+A[:,1:])/2;return B
def upW(W,closed):
    nu,nv=W.shape;A=np.zeros((2*nu if closed else 2*nu-1,nv));A[::2]=W;N=np.roll(W,-1,0);A[1::2]=np.maximum(W,N) if closed else np.maximum(W[:-1],W[1:]);B=np.zeros((len(A),2*nv-1));B[:,::2]=A;B[:,1::2]=np.maximum(A[:,:-1],A[:,1:]);return B
def cloth(P,W,Lu,Lv,closed,F,o,v,seed=0,steps=(420,260),iters=(10,12),kb=(.10,.05),ks=.25,eps=.012,mu=.35,damp=.985,wind=(0,0,0),belt=-1,bc=(0,0),br=(1,1),noise=.006,pinrow=0):
    """Lu,Lv: rest lengths per row (nv,) ; two resolutions"""
    r=np.random.default_rng(seed);P=np.array(P,float);W=np.array(W,float);Lu=np.array(Lu,float);Lv=np.array(Lv,float);nu,nv=W.shape;o=np.array(o,float);F=np.ascontiguousarray(F.astype('f4'))
    for lv in range(len(steps)):
        nu,nv=W.shape;pin=np.full((nu,nv),-1,np.int64)
        if lv==0:
            Lu=np.broadcast_to(Lu,(nu,nv)).copy();Lv=(np.broadcast_to(np.r_[Lv,Lv[-1:]][:nv],(nu,nv)) if Lv.ndim==1 else Lv).copy()
        if pinrow is not None:pin[:]=pinrow
        P+=r.normal(0,noise/(1+lv*3),P.shape)*(W[...,None]>0)
        run(P,W,Lu,Lv,closed,F,o,float(v),steps[lv],iters[lv],1/120.,kb[lv],ks,eps,mu,damp,pin,np.array([0,0,-9.8]),np.array(wind,float),belt,np.array(bc,float),np.array(br,float))
        if lv+1<len(steps):
            P=up(P,closed);W=upW(W,closed);Lu=up(np.repeat(Lu[...,None],3,2),closed)[...,0]/2;Lv=up(np.repeat(Lv[...,None],3,2),closed)[...,0]/2;pinrow=None if pinrow is None else pinrow*2;belt=belt*2 if belt>=0 else -1
    return P
def quads(P,closed):
    nu,nv=P.shape[:2];I=np.arange(nu*nv).reshape(nu,nv)
    if closed:I=np.vstack([I,I[:1]])
    a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];return P.reshape(-1,3),np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)])
def shell(F,o,v,P,closed,th):
    """union with the cloth, th thick on either side"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import binary_dilation
    Q=up(up(P,closed),closed).reshape(-1,3);i=np.round((Q-o)/v).astype(int);n=np.array(F.shape);ok=((i>=2)&(i<n-2)).all(1);m=np.zeros(F.shape,bool);m[tuple(i[ok].T)]=True;m=binary_dilation(m,np.ones((3,3,3)),iterations=3);g=np.argwhere(m);d,_=cKDTree(Q).query(g*v+o,distance_upper_bound=.09);d=np.minimum(d,.09);a=F[m];b=(d-th).astype('f4');k=.02;h=np.maximum(k-np.abs(a-b),0)/k;F[m]=np.minimum(a,b)-h*h*k*.25
def solid(F,v):
    """fills everything the open air cannot reach, and gives true distances again"""
    from scipy.ndimage import label,distance_transform_edt as edt
    l,_=label(F>0);out=l==l[0,0,-1];di=edt(~out)*v;do=edt(out)*v;near=np.abs(F)<v*1.2;G=np.where(out,do-v*.5,-(di-v*.5)).astype('f4');keep=near&((F>0)==out);G[keep]=F[keep];return G
