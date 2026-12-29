# exchanges the hook blocks in the renderer's scene
from views2 import *
import wallwin,hook,importlib;importlib.reload(hook);from wallwin import arrays
def put():
    c=bpy.data.collections['site'];gone={}
    for o in list(c.objects):
        if o.name.startswith('hook|'):bpy.data.objects.remove(o);continue
        q=o.name.split('|')
        if len(q)<3 or q[1] not in hook.HK or q[2].split('.')[0] not in('steelY','steelK'):continue
        V,T,U,C,oc,s=arrays(o);i=hook.inside(V,q[1]);g=~i[T].all(1)
        if g.all():continue
        gone[o.name]=int((~g).sum());nm,mat=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[g]
        if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[g].reshape(-1,2),C[u],mat,s,oc[u]),col=c)
    R=hook.build()
    for (k,m,s),(V,T,U,C) in R.items():link(mk('hook|%s|%s|%d'%(k,m,s),V,T,U,C,m,s,None,35),col=c)
    print('old hook faces out',gone,'new',sum(len(q[1]) for q in R.values()))
