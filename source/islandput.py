# loose drops of carved rock go (their corners are drawn together inside the rock)
import bpy,numpy as np
D='./'
def put():
    I=np.load(D+'islands.npz');T=np.load(D+'nat_70.npz',allow_pickle=True)['T'];m=bpy.data.objects['church|static|carved'].data;assert len(m.polygons)==len(T)
    bad=np.unique(T[np.isin(I['f'],I['o'])]);V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3);Z=np.load(D+'nat_70.npz',allow_pickle=True)['V'];assert abs(V[bad[:200]]-Z[bad[:200]]).max()<1e-3 or V[bad[0]].tolist()==[0,-30.5,9],abs(V[bad[:200]]-Z[bad[:200]]).max()
    V[bad]=(0,-30.5,9);m.vertices.foreach_set('co',V.ravel());m.update();print('corners of loose pieces drawn in',len(bad))
