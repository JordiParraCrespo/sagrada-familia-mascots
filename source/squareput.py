"""the square behind the church in the renderer's scene: the green box goes, square.py's pieces come"""
from views2 import *
import bpy,numpy as np,importlib,wallwin,square;importlib.reload(square);from wallwin import arrays
from mats import *
@reg('sqground')
def _(g,n):
    P=g.pos();s=g.sep(P);u=g.n('ShaderNodeCombineXYZ',{0:g.mul(g.add(s[0],20.+square.HB),1/(2*square.HB)),1:g.mul(g.add(s[1],-133.+square.HB),1/(2*square.HB))}).outputs[0]
    t=g.n('ShaderNodeTexImage',{0:u},extension='EXTEND',interpolation='Cubic');t.image=bpy.data.images.load('./sq_ground.png',check_existing=True);g.set(Base_Color=t.outputs[0],Roughness=.93,Normal=g.bump(g.add(g.mul(g.noise(P,7.,4),.03),g.mul(g.noise(P,31.,3),.012)),1.,1.))
def put():
    c=bpy.data.collections['park'];gone=0
    for o in [o for o in c.objects if o.name.startswith('park|square|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    for cn in('park','site','city'):
        for o in list(bpy.data.collections[cn].objects):
            if o.type!='MESH' or o.name.split('|')[-1].split('.')[0]!='soil':continue
            V,T,U,C,oc,s=arrays(o);P=V[T];q=((np.abs(P[...,0]+20)<61.8)&(np.abs(P[...,1]-133)<61.8)&(np.abs(P[...,2])<.4)).all(1)
            if not q.any():continue
            gone+=int(q.sum());nm,mat=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[~q]
            if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[~q].reshape(-1,2),C[u],mat,s,oc[u]),col=bpy.data.collections[cn])
    B=square.build(2)
    for (g_,m,s),(V,T,U,C) in B.items():link(mk('park|square|'+m,V,T,U,C,m,s,None,35),col=c)
    bpy.context.view_layer.update();print('the square: old faces out',gone,'new',{k[1]:len(v[1]) for k,v in B.items()})
