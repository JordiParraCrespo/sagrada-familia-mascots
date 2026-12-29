# asks the scene server for the faces of the old debris nets, for nets6.py
import bpy,numpy as np
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.materials and any(m and m.name.split('.')[0]=='net' for m in o.data.materials):
        me=o.data;V=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
        n,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),len(V))),False);print(o.name,[m.name for m in me.materials],len(V),len(F),'panels',n,'matrix',np.abs(np.array(o.matrix_world)-np.eye(4)).max().round(3),'users',me.users,[a.name for a in me.attributes][:6])
        for k in range(n):v=V[l==k];print('  ',k,len(v),'from',v.min(0).round(1).tolist(),'to',v.max(0).round(1).tolist())
np.savez('./nets_raw.npz',V=V,F=F)
