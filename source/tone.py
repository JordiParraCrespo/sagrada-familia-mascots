# applies the tone curve of lut.py to a picture
import numpy as np,os,numba as nb
_z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lut.npz'));LUT=_z['L'].astype('f4');LO,HI=float(_z['lo']),float(_z['hi']);N=LUT.shape[0]
@nb.njit(parallel=True,fastmath=True,cache=True)
def _ap(X,L,lo,hi,n):
    o=np.empty_like(X);m=X.shape[0];g1=2.**lo
    for i in nb.prange(m):
        f=np.empty(3,np.float32);k=np.empty(3,np.int64)
        for c in range(3):
            x=X[i,c]
            if x<=0:t=0.
            elif x<g1:t=x/g1
            else:t=1+(np.log2(x)-lo)/(hi-lo)*(n-2)
            t=min(t,n-1.0001);k[c]=int(t);f[c]=t-k[c]
        for c in range(3):
            s=0.
            for a in range(2):
                for b in range(2):
                    for d in range(2):s+=L[k[0]+a,k[1]+b,k[2]+d,c]*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if d else 1-f[2])
            o[i,c]=s
    return o
def tone(X,ev=0.):
    X=np.asarray(X,'f4');return _ap((X.reshape(-1,3)*np.float32(2.**ev)),LUT,LO,HI,N).reshape(X.shape)
