# pinhole cameras identical to the Blender ones, and embree depth maps
import numpy as np,math
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Cam:
    def __init__(s,p,t,w,h,lens=30,sx=0.,sy=0.,final=0,fstop=0,focus=0,exp=0,spp=0,clean=0,near=0,nolawn=0):
        s.near=near # everything closer than this, measured along the axis, is left out
        s.p=np.array(p,float);f=np.array(t,float)-s.p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);s.R=np.stack([r,u,f]);s.w,s.h=int(w),int(h);m=max(s.w,s.h);s.f=lens/36*m;s.cx=s.w/2-sx*m;s.cy=s.h/2+sy*m
    def rays(s,k=1):
        x=(np.arange(0,s.w,k)+.5*k-s.cx)/s.f;y=-(np.arange(0,s.h,k)+.5*k-s.cy)/s.f;X,Y=np.meshgrid(x,y);d=np.stack([X,Y,np.ones_like(X)],-1);return (d@s.R).astype('f4') # length along the axis = 1
    def proj(s,P):
        q=(np.asarray(P)-s.p)@s.R.T;z=q[...,2];return s.cx+s.f*q[...,0]/z,s.cy-s.f*q[...,1]/z,z
def scene(ms):
    V=[];T=[];o=0
    for v,t in ms:V.append(v);T.append(t+o);o+=len(v)
    V=np.vstack(V).astype('f4');T=np.vstack(T).astype('i4');S=rs.EmbreeScene();TriangleMesh(S,V,T);S.run(np.array([[0,0,900]],'f4'),np.array([[0,0,1]],'f4'),query='OCCLUDED');return S,V,T
_G={}
def _j(a):
    D=_G['D'][a[0]:a[1]];h=_G['S'].run(_G['p']+D*_G['n'],D,output=1);t=h['tfar']+_G['n'];t[h['primID']<0]=np.inf;return t,h['primID']
def depth(S,c,k=1,prim=False):
    import multiprocessing as mp
    d=c.rays(k);sh=d.shape[:2];D=d.reshape(-1,3);_G.update(D=D,S=S,p=c.p.astype('f4'),n=np.float32(c.near));J=[(i,min(i+200000,len(D))) for i in range(0,len(D),200000)]
    with mp.get_context('fork').Pool(3) as p:R=p.map(_j,J,chunksize=1)
    z=np.concatenate([r[0] for r in R]).reshape(sh);return (z,np.concatenate([r[1] for r in R]).reshape(sh)) if prim else z
