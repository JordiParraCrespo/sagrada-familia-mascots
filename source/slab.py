"""the slab that closes the lantern under the great cross: slightly fallen to the rim, in eight cut pieces"""
import geo2,numpy as np,math
from geo2 import *
def build(light=False):
    geo2.reset(9);n=6 if not light else 3;R=(0.,1.1,1.75,2.41);z=(153.994,153.990,153.984,153.976)
    for k in range(8):
        a=np.linspace(k*pi/4+.004,(k+1)*pi/4-.004,n+1);P=np.stack([np.stack([r*np.cos(a),r*np.sin(a),0*a+h],1) for r,h in zip(R,z)],1);g=.96+.08*geo2.rng.random();grid('stonenew',P,col=(g,g,g*.99),sm=0)
    b=geo2.BUF;k=list(b)[0];V,T,U,C=[np.concatenate(b[k][q]) for q in 'VTUC'];f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])[:,2]<0;U=U.reshape(-1,3,2);T[f]=T[f][:,::-1];U[f]=U[f][:,::-1];ok=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)>1e-7;geo2.reset();return V,T[ok],U[ok].reshape(-1,2),C
def put():
    from views2 import link,mk,bpy
    c=bpy.data.collections['church']
    for o in [o for o in c.objects if o.name.startswith('topslab')]:bpy.data.objects.remove(o)
    V,T,U,C=build();link(mk('topslab',V,T,U,C,'stonenew',0,np.full((len(V),3),.86,'f4')),col=c);print('slab',len(T),V[:,2].min(),V[:,2].max())
if __name__=='__main__':V,T,U,C=build(True);print(len(V),len(T),V.min(0),V.max(0));print(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])[:,2].min())
