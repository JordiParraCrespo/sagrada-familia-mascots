"""quick look at a mesh: python3 shapesee.py  (used from other scripts: see(V,T,file,eye,to,light))"""
import numpy as np
from PIL import Image
def see(V,T,f,eye,to,sun=(.70,-.63,.33),w=1100,h=640,lens=1.6,tint=None,n_=14):
    e,t=np.array(eye,float),np.array(to,float);z=t-e;d=np.linalg.norm(z);z/=d;x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,z);q=(V-e)@np.stack([x,y,z],1);s=lens*w/2;X=q[:,0]/q[:,2]*s+w/2;Y=h/2-q[:,1]/q[:,2]*s;L=np.array(sun);L/=np.linalg.norm(L)
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;c=np.clip(n@L,0,1)*.85+.12+.06*n[:,2];vis=(n*(V[T[:,0]]-e)).sum(1)<0
    im=np.zeros((h,w),'f4');zb=np.full((h,w),1e9)
    k=np.where(vis)[0];r=np.random.default_rng(0)
    for i in range(n_): # points strewn over the triangles
        b=r.random((len(k),2));m=b.sum(1)>1;b[m]=1-b[m];a=1-b.sum(1);px=(X[T[k]]*np.c_[a,b]).sum(1);py=(Y[T[k]]*np.c_[a,b]).sum(1);pz=(q[:,2][T[k]]*np.c_[a,b]).sum(1);ix,iy=px.astype(int),py.astype(int);g=(ix>=0)&(iy>=0)&(ix<w)&(iy<h);ix,iy,pz,cc=ix[g],iy[g],pz[g],c[k][g];o=np.argsort(-pz);ix,iy,pz,cc=ix[o],iy[o],pz[o],cc[o]
        ok=pz<=zb[iy,ix]+1e-3;im[iy[ok],ix[ok]]=cc[ok];zb[iy[ok],ix[ok]]=pz[ok]
    Image.fromarray((np.clip(im,0,1)**.6*255).astype('u1')).save(f,quality=92)
