"""quick look at any mesh by casting rays, so that no face is missed: see(V,T,file,eye,to,…) ; N: a direction for every corner (soft shading), col: a colour for every corner"""
import numpy as np
from PIL import Image
from rays import scene
def see(V,T,f,eye,to,sun=(.70,-.63,.33),w=900,h=560,lens=1.7,N=None,col=None,gloss=.0):
    V=np.asarray(V,'f8');T=np.asarray(T);S=scene([(V.astype('f4'),T.astype('i4'))])[0];e=np.array(eye,float);z=np.array(to,float)-e;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,z);i,j=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5);d=z+((i-w/2)/(lens*w/2))[...,None]*x-((j-h/2)/(lens*w/2))[...,None]*y;d=d.reshape(-1,3);d/=np.linalg.norm(d,axis=1,keepdims=True)
    r=S.run(np.tile(e,(len(d),1)).astype('f4'),d.astype('f4'),output=1);p=r['primID'].astype(np.int64);p=np.where(p>=len(T),-1,p);k=np.where(p>=0)[0];t=T[p[k]];u,v=r['u'][k][:,None],r['v'][k][:,None];g=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-15;back=(g*d[k]).sum(1)>0
    n=g if N is None else N[t[:,0]]*(1-u-v)+N[t[:,1]]*u+N[t[:,2]]*v;n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-15);n=np.where(((n*d[k]).sum(1)>0)[:,None],-n,n);L=np.array(sun,float);L/=np.linalg.norm(L);P=e+d[k]*r['tfar'][k][:,None];gs=np.where(back[:,None],-g,g);q=S.run((P+gs*.004).astype('f4'),np.tile(L,(len(k),1)).astype('f4'),output=1);lit=(q['primID']<0)|(q['primID']>=len(T)+0*q['primID'])
    c=np.clip(n@L,0,1)*lit*.80+.16+.08*n[:,2];c=c[:,None]*(np.ones(3) if col is None else (col[t[:,0]]*(1-u-v)+col[t[:,1]]*u+col[t[:,2]]*v));H=L-d[k];H/=np.linalg.norm(H,axis=1,keepdims=True);c=c+gloss*lit[:,None]*(np.clip((n*H).sum(1),0,1)**180)[:,None];im=np.full((w*h,3),.16);im[k]=c;im[k[back]]*=np.array([1.,.55,.55]) # what is seen from behind is tinted red
    Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype('u1').reshape(h,w,3)).save(f,quality=92)
