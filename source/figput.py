# the re-sculpted figures, their brackets and canopies in the scene
import bpy,numpy as np
from mats import mk,M
D='./'
def put():
    from scipy.spatial import cKDTree
    Z=np.load(D+'figset.npz');me={}
    for k in range(28):
        n='figN%d'%k;old=bpy.data.meshes.get(n)
        if old:old.name=n+'_old'
        me[k]=mk(n,Z['V%d'%k],Z['T%d'%k],None,None,'statue',2,Z['O%d'%k]);c=bpy.data.collections.get('_src_figN%d'%k)
        if not c:c=bpy.data.collections.new('_src_figN%d'%k);c.objects.link(bpy.data.objects.new(n,me[k]))
        else:c.objects[0].data=me[k]
    o=[q for q in bpy.data.objects if q.instance_collection and (q.instance_collection.name.startswith('_src_fig'))];P=np.array([list(q.matrix_world.translation) for q in o]);M_=Z['M'];d,j=cKDTree(M_[:,:3,3]).query(P);assert d.max()<1e-3 and len(set(j))==len(j)==len(M_),(d.max(),len(j))
    for q,i in zip(o,j):q.instance_collection=bpy.data.collections['_src_figN%d'%Z['kk'][i]]
    for k in range(14): # the first set is no longer used
        q=bpy.data.collections.get('_src_fig%d'%k)
        if q:
            for x in list(q.objects):m=x.data;bpy.data.objects.remove(x);bpy.data.meshes.remove(m)
            bpy.data.collections.remove(q)
    G=cKDTree(Z['gone']);tot=0
    for n in('church|static|stoneold','church|static|stoneold.001'):
        m=bpy.data.objects[n].data;V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3);bad=G.query(V,distance_upper_bound=2e-3)[0]<2e-3
        if not bad.any():continue
        import bmesh
        b=bmesh.new();b.from_mesh(m);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.where(bad)[0]],context='VERTS');b.to_mesh(m);b.free();m.update();tot+=int(bad.sum())
    c=bpy.data.objects['church|static|stoneold'].users_collection[0]
    for n,a in(('brackets','B'),('canopies','C')):
        x=bpy.data.objects.get(n)
        if x:m=x.data;bpy.data.objects.remove(x);bpy.data.meshes.remove(m)
        c.objects.link(bpy.data.objects.new(n,mk(n,Z[a+'V'],Z[a+'T'],None,None,'statue',2,Z[a+'O'])))
    bpy.context.view_layer.update();print('figures',len(o),'corners of the old cones out',tot,'of',len(Z['gone']),'brackets',len(Z['BT']),'canopies',len(Z['CT']))
