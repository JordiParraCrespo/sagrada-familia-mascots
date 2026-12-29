"""whole drawings for everybody who holds one: an early step had taken away whatever part of a sheet lay behind coat or vest at that time"""
import numpy as np,sys,types
sys.modules.setdefault('bpy',types.ModuleType('bpy'))
import gen3
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
def build(MT,CR,V,M,who,fine=(11,)):
    """V: all corners as they are now. -> corners, normals (away from the reader), faces, whose"""
    H=[k for k in MT if any(n=='c_P:plan' for n,_,_ in MT[k])];W={k:gen3.plan(next(w for n,w,_ in MT[k] if n=='c_P:plan'),CR[k]['s']) for k in H};L=[]
    for k in H:
        q=(who==k)&(M=='blueprint')
        if q.any():L.append((V[q].astype('f8')-W[k][:3,3])@np.linalg.inv(W[k][:3,:3]).T)
    L=np.vstack(L);L=L[np.unique(np.round(L*400).astype(int),axis=0,return_index=True)[1]];x0,x1,z0,z1=L[:,0].min(),L[:,0].max(),L[:,2].min(),L[:,2].max();out=[[],[],[],[]];o=0
    for k in H:
        n,m=(29,19) if k in fine else (15,10);X,Z=np.meshgrid(np.linspace(x0,x1,n),np.linspace(z0,z1,m),indexing='ij');p=np.c_[X.ravel(),Z.ravel()];y=griddata(L[:,[0,2]],L[:,1],p,'linear');b=np.isnan(y);y[b]=L[cKDTree(L[:,[0,2]]).query(p[b])[1],1]
        P=np.c_[p[:,0],y,p[:,1]]@W[k][:3,:3].T+W[k][:3,3];I=np.arange(n*m).reshape(n,m);a,b_,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a,b_,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)])
        f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ref=P.mean(0)-(np.array(CR[k]['p'])+[0,0,4*CR[k]['s']])
        if (f@ref).sum()<0:T=T[:,::-1];f=-f
        N=np.zeros_like(P)
        for q in range(3):np.add.at(N,T[:,q],f)
        N/=np.linalg.norm(N,axis=1)[:,None];out[0].append(P);out[1].append(N);out[2].append(T+o);out[3].append(np.full(len(P),k));o+=len(P)
    P,N,T,w=np.vstack(out[0]),np.vstack(out[1]),np.vstack(out[2]).astype('i4'),np.concatenate(out[3]);print('drawings made whole:',len(H),'corners',len(P),'faces',len(T));return P,N,T,w
