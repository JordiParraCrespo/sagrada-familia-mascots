# takes the strands of the fur out of the scene, for seams.py
import bpy,numpy as np
D='./'
src=lambda n:next(o for o in bpy.data.objects if o.type=='EMPTY' and o.name.split('.')[0]==n and o.instance_collection)
b=src('c_body');me=b.instance_collection.objects[0].data;V=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);N=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('normal',N);me.calc_loop_triangles();T=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',T)
o=dict(V=V.reshape(-1,3),N=N.reshape(-1,3),T=T.reshape(-1,3));print('body',len(me.vertices),len(me.polygons),me.name,[m.name for m in me.materials])
seen={}
for e in bpy.data.objects:
    if e.type=='EMPTY' and e.name.split('.')[0]=='fz_body' and e.instance_collection:
        s=e.instance_collection.objects[0]
        if s.name in seen:continue
        w=[q for q in bpy.data.objects if q.type=='EMPTY' and q.name.split('.')[0]=='c_body' and q.get('who1')==e.get('who1')]
        d=np.abs(np.array(e.matrix_world)-np.array(w[0].matrix_world)).max() if w else -1
        c=s.data;P=np.empty(len(c.points)*3,'f4');c.points.foreach_get('position',P);r=np.empty(len(c.points),'f4');c.attributes['radius'].data.foreach_get('value',r);seen[s.name]=(len(c.curves),float(d));o['P_'+s.name]=P.reshape(-1,3,3);o['r_'+s.name]=r.reshape(-1,3);print(s.name,'owner',e.get('who1'),'matrix differs from the body by',d,'points a curve',len(c.points)/len(c.curves))
print(seen);np.savez(D+'fur_raw.npz',**o)
