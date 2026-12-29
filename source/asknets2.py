# measures how far tubes and planks reach out from each scaffold panel, for nets6.py
import bpy,numpy as np,sys,importlib
import nets6;importlib.reload(nets6)
A=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in('galv','plank') and o.name.startswith('site'):
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v=v@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3];A.append(v)
V=np.vstack(A);print('corners of tubes and planks',len(V))
for p in nets6.panels():
    q=V-p['a'];s,d,z=q@p['u'],q@p['o'],q[:,2];k=(s>.2)&(s<p['W']-.2)&(z>.3)&(z<p['H']-.3)&(np.abs(d)<1.6);h,e=np.histogram(d[k],np.arange(-1.6,1.61,.2));print(p['k'],'out',p['o'].round(0).tolist(),'corners by offset',dict((round(float(e[i]+.1),1),int(h[i])) for i in range(len(h)) if h[i]))
