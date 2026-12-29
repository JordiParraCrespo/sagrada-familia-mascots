# gives the helmets in the scene their new shape
import bpy,numpy as np
V=np.load('./hat_new.npy')
for q in 'yowbg':
    me=bpy.data.objects['c_hat'+q].data;assert len(me.vertices)==len(V);me.vertices.foreach_set('co',V.ravel());me.update();a=np.empty(len(V)*3,'f4');me.vertices.foreach_get('co',a);print(q,abs(a-V.ravel()).max(),len(me.polygons))
