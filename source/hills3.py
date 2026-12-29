# the far hills as in farhills.py, in the renderer's scene (can be run again)
import bpy,numpy as np
h=bpy.data.objects['city|hills'].data;V=np.load('./hillsnow2.npz')['V'].astype('f4');assert len(h.vertices)==len(V),(len(h.vertices),len(V))
o=np.empty(len(V)*3,'f4');h.vertices.foreach_get('co',o);o=o.reshape(-1,3);print('unchanged part differs by at most %.3f m'%np.abs(o[:7280]-V[:7280]).max());h.vertices.foreach_set('co',V.ravel());h.update();print('far hills moved')
