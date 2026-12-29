# sets the crew on the great cross down on its tiles, with the new rail, in the renderer's scene
from views2 import *
import geo2,rail,seat,importlib;importlib.reload(rail);importlib.reload(seat);from wallwin import arrays
from mathutils import Matrix
def put():
    c=bpy.data.collections['site'];gone={}
    for o in list(c.objects):
        if o.name.startswith('rail|'):bpy.data.objects.remove(o);continue
        q=o.name.split('|')
        if o.type!='MESH' or len(q)<3 or q[2].split('.')[0] not in('steelY','cable'):continue
        V,T,U,C,oc,s=arrays(o);i=rail.inside(V);g=~i[T].all(1)
        if g.all():continue
        gone[o.name]=int((~g).sum());nm,mat=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[g]
        if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[g].reshape(-1,2),C[u],mat,s,oc[u]),col=c)
    R=rail.build()
    for (m,s),(V,T,U,C) in R.items():link(mk('rail|%s|%d'%(m,s),V,T,U,C,m,s,None,35),col=c)
    print('old rail faces out',gone,'new',sum(len(q[1]) for q in R.values()))
    K=list(seat.NEW);P=np.array([seat.OLD[k]['p'] for k in K]);n={k:0 for k in K};D={k:seat.delta(k) for k in K}
    L=[o for o in bpy.data.objects if 'm0' in o]
    if not L: # first time: remember where every part was
        for o in [o for o in bpy.data.objects if o.name[:2]=='c_' or o.name[:3]=='fz_']:
            m=np.array(o.matrix_world);t=m[:3,3]
            if t[2]<161.5 or abs(t[0])>8 or abs(t[1])>8:continue
            Q=P
            if bpy.context.scene.get('seated')==1:Q=np.array([seat.NEW[k][0] for k in K]) # moved once already, with the first heights
            k=K[int(np.linalg.norm(Q[:,:2]-t[:2],axis=1).argmin())];assert o.parent is None
            if bpy.context.scene.get('seated')==1:z=seat.NEW[k][0][2];seat.NEW[k][0][2]={9:162.93}.get(k,162.02);m=np.linalg.inv(seat.delta(k))@m;seat.NEW[k][0][2]=z
            o['m0']=m.ravel().tolist();o['who']=k;L.append(o)
    legs=0
    for o in L:
        k=o['who'];m=np.array(o['m0'][:]).reshape(4,4);w=D[k]@m
        if o.name.split('.')[0] in('c_leg','c_boot','fz_leg'):
            x=(np.linalg.inv(seat.root(seat.OLD[k]['p'],seat.OLD[k]['yaw'],seat.OLD[k]['s']))@m)[:3,3];d=np.abs(np.array([-3.35,-1.85,1.85,3.35])-x[0]);assert d.min()<.02,(o.name,x);w[2,3]+=seat.LEG[k][int(d.argmin())];legs+=1
        o.matrix_world=Matrix(w.tolist());n[k]+=1
    bpy.context.view_layer.update();bpy.context.scene['seated']=2;print('moved',n,'leg parts',legs)
