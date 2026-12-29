# the same in the renderer's scene
from views2 import *
import wallwin,raftfix,importlib;importlib.reload(raftfix);from wallwin import arrays
def put():
    c=bpy.data.collections['site'];gone={}
    for o in list(c.objects):
        if o.name.startswith('raftfix|'):bpy.data.objects.remove(o);continue
        q=o.name.split('|')
        if len(q)<3 or q[2].split('.')[0] not in('plank','stonenew'):continue
        V,T,U,C,oc,s=arrays(o);g=~raftfix.old(V,q[2].split('.')[0])[T].all(1)
        if g.all():continue
        gone[o.name]=(int((~g).sum()),int(g.sum()));nm,mat=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[g]
        if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[g].reshape(-1,2),C[u],mat,s,oc[u]),col=c)
    R=raftfix.build()
    for (m,s),(V,T,U,C) in R.items():link(mk('raftfix|%s|%d'%(m,s),V,T,U,C,m,s,None,35),col=c)
    print('out, left',gone,'new',{k[0]:len(v[1]) for k,v in R.items()})
