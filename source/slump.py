"""stuffed bodies slump: each leans a little to a neighbour or to its load, forward or back, while its seat or its feet stay where they are (a shear, not a turn); and the lunch party on the beam sits in pairs.
who -> (sideways, forwards: metres per metre of height; along x: metres).   put(): the renderer's scene;   page(V,who): corners of the page's model;   vec(N,who): directions.  Switched on by slump.on"""
import os,json,numpy as np
D_='./'
L={0:(.075,-.03,.17),1:(-.055,.05,-.03),2:(.06,-.045,.10),3:(-.085,.02,-.12),4:(.05,.06,.12),5:(-.065,-.02,-.14),
   7:(.04,.03,0),8:(.03,-.03,0),9:(.05,.0,0),11:(-.035,.02,0),12:(.03,-.03,0),13:(.03,.03,0),14:(-.03,.03,0),15:(.05,.03,0),16:(-.05,-.03,0),17:(.04,.02,0),18:(-.045,.03,0)}
def on():return os.path.exists(D_+'slump.on')
def crew():
    if not hasattr(crew,'a'):crew.a=json.load(open(D_+'web/out/scene.json'))['crew']
    return crew.a
def mat(k):
    """sideways and forwards are those of the mascot: it faces -y when its yaw is 0"""
    a,b,dx=L[k];c=crew()[k];y=c['yaw'];s,f=np.array([np.cos(y),np.sin(y)]),np.array([np.sin(y),-np.cos(y)]);v=s*a+f*b;M=np.eye(4);M[0,2],M[1,2]=v;M[:2,3]=-v*c['p'][2];M[0,3]+=dx;M[2,3]-=.035 if k<6 else 0;return M # those on the beam sink into their seat a little, so that the steel presses into the plush
def page(V,who):
    if not on():return V
    V=np.asarray(V).copy()
    for k in L:
        q=np.where(who==k)[0]
        if len(q):M=mat(k);V[q]=(V[q].astype('f8')@M[:3,:3].T+M[:3,3]).astype(V.dtype)
    return V
def vec(N,who):
    if not on():return N
    N=np.asarray(N).copy()
    for k in L:
        q=np.where(who==k)[0]
        if len(q):n=N[q].astype('f8')@np.linalg.inv(mat(k)[:3,:3]);N[q]=(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)).astype(N.dtype)
    return N
def put():
    import bpy
    from mathutils import Matrix as X
    e=bpy.data.objects.get('slump_') or bpy.data.objects.new('slump_',None)
    if e.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(e)
    n={}
    for o in list(bpy.data.objects):
        if 'who1' not in o or int(o['who1']) not in L or o.name[:2] not in('c_','fz') or o.parent is not None and o.parent is not e:continue
        k=int(o['who1']);w=X([list(r) for r in o.matrix_basis]);o.parent=e;o.matrix_parent_inverse=X(mat(k).tolist());o.matrix_basis=w;n[k]=n.get(k,0)+1
    bpy.context.view_layer.update();print('leaning',len(n),'parts each',min(n.values(),default=0),'to',max(n.values(),default=0))
if __name__=='__main__':
    for k in L:print(k,mat(k)[:2].round(3).tolist())
