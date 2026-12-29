# hangs the beam from the higher hook in the renderer's scene
from views2 import *
import wallwin,hook,sling,importlib;importlib.reload(hook);importlib.reload(sling);from wallwin import arrays
def put():
    c=bpy.data.collections['site'];gone={}
    for o in list(c.objects):
        if o.name.startswith('hook|craneB|'):bpy.data.objects.remove(o);continue
        q=o.name.split('|')
        if len(q)<3 or q[1]!='craneB' or q[2].split('.')[0]!='cable':continue
        V,T,U,C,oc,s=arrays(o);g=~sling.ropes(V)[T].all(1)
        if g.all():continue
        gone[o.name]=(int((~g).sum()),int(g.sum()));nm,mat=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[g]
        if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[g].reshape(-1,2),C[u],mat,s,oc[u]),col=c)
    R=sling.build()
    for (m,s),(V,T,U,C) in R.items():link(mk('hook|craneB|%s|%d'%(m,s),V,T,U,C,m,s,None,35),col=c)
    print('old rope faces out, left',gone,'new',sum(len(q[1]) for q in R.values()),'top of the hook',max(q[0][:,2].max() for q in R.values()))
