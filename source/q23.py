# the splinters of stone around the carver, for the page
import bpy,numpy as np
from collections import Counter
out=[];o_=0;lo=np.array([-10.5,-62.5,.10]);hi=np.array([1.5,-54.0,1.4]);n0=0
for o in bpy.data.objects:
    if o.type!='MESH' or 'site|' not in o.name or not any(m and m.name.split('.')[0] in('stonenew','stonepan','stoneold') for m in o.data.materials):continue
    me=o.data;V=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);M=np.array(o.matrix_world);V=V@M[:3,:3].T+M[:3,3];in_=((V>lo)&(V<hi)).all(1)
    if not in_.any():continue
    me.calc_loop_triangles();T=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3);k=in_[T].all(1);T=T[k]
    if not len(T):continue
    mi=np.empty(len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('material_index',mi);mi=mi[k]
    # connected pieces
    p=np.arange(len(V))
    for _ in range(60):
        q=np.minimum(np.minimum(p[T[:,0]],p[T[:,1]]),p[T[:,2]]);n=p.copy()
        for a in range(3):np.minimum.at(n,T[:,a],q)
        n=n[n]
        if (n==p).all():break
        p=n
    c=p[T[:,0]];u,i,ct=np.unique(c,return_inverse=True,return_counts=True);print(o.name,'faces',len(T),'pieces',len(u),'faces per piece',Counter(ct.tolist()).most_common(6),[m.name for m in me.materials])
    uv,iv=np.unique(T,return_inverse=True);out.append((V[uv],iv.reshape(-1,3)+o_,i+n0,mi));o_+=len(uv);n0+=len(u)
if out:np.savez('./chips_raw.npz',V=np.concatenate([a[0] for a in out]),T=np.concatenate([a[1] for a in out]),P=np.concatenate([a[2] for a in out]));print('saved',o_,'corners',n0,'pieces')
