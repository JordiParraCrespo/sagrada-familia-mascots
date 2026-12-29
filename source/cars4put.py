"""in the scene: the parked and passing cars of the near blocks become the cars of cars4.py (each shape once, set down many times); the old ones leave the block meshes"""
import bpy,numpy as np,math,pickle,time
from mathutils import Matrix
from mats import mk,M,ilink
import cars4
D_='./';P=None
def mesh(k,c):
    """one mesh with several materials"""
    global P
    n='car4_%s%d'%(k,c);me=bpy.data.meshes.get(n)
    if me:return me
    if P is None:P=pickle.load(open(D_+'cars4.pkl','rb'))
    L=P[(k,c)];V,T,C,mi,sm=[],[],[],[],[];o=0;ms=[]
    for m,v,t,q,s in L:
        if m not in ms:ms.append(m)
        V.append(v);T.append(t+o);C.append(q);mi.append(np.full(len(t),ms.index(m),'i4'));sm.append(np.full(len(t),bool(s)));o+=len(v)
    me=mk(n,np.vstack(V),np.vstack(T),None,np.vstack(C),None,0,None)
    for m in ms:me.materials.append(M(m))
    me.polygons.foreach_set('material_index',np.concatenate(mi));me.polygons.foreach_set('use_smooth',np.concatenate(sm));return me
def strip(me,cars):
    """the same block without its cars"""
    n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);nt=len(me.polygons);T=np.empty(nt*3,'i4');me.loops.foreach_get('vertex_index',T);T=T.reshape(-1,3);mi=np.empty(nt,'i4');me.polygons.foreach_get('material_index',mi);sm=np.empty(nt,bool);me.polygons.foreach_get('use_smooth',sm)
    names=[m.name.split('.')[0] if m else '' for m in me.materials];ok=np.isin(mi,[i for i,q in enumerate(names) if q in('carp','carg','rubberc','galvp','lampr','lampw')]);c=co[T].mean(1);hit=np.zeros(nt,bool);J=np.where(ok&(np.abs(c[:,:2]).max(1)>61.3)&(c[:,2]<2.45))[0]
    for k,q,x,y,a in cars:d=c[J,:2]-[x,y];u=d[:,0]*math.cos(a)+d[:,1]*math.sin(a);v=-d[:,0]*math.sin(a)+d[:,1]*math.cos(a);hit[J[(np.abs(u)<2.75)&(np.abs(v)<1.12)]]=1
    keep=~hit;used=np.zeros(n,bool);used[T[keep].ravel()]=1;new=np.cumsum(used)-1;uv=np.empty(nt*6,'f4');me.uv_layers[0].data.foreach_get('uv',uv);A={}
    for a in('tint','occ'):
        b=np.empty(n*4,'f4');me.attributes[a].data.foreach_get('color',b);A[a]=b.reshape(-1,4)[used,:3]
    nm=me.name;me.name=nm+'_old';m2=mk(nm,co[used],new[T[keep]],uv.reshape(-1,3,2)[keep].reshape(-1,2),A['tint'],None,0,A['occ'])
    for m in me.materials:m2.materials.append(m)
    m2.polygons.foreach_set('material_index',mi[keep]);m2.polygons.foreach_set('use_smooth',sm[keep]);return m2,int(hit.sum()),names
def put():
    t=time.time();L=pickle.load(open(D_+'cars4at.pkl','rb'));tot=0
    for i,cars in L.items():
        col=bpy.data.collections['_src_blkN%d'%i]
        for o in [o for o in col.objects if o.instance_type=='COLLECTION' and o.name.startswith('car4')]:bpy.data.objects.remove(o)
        o=[o for o in col.objects if o.type=='MESH'][0];old=o.data
        if not old.get('nocars'):
            new,n,names=strip(old,cars);new['nocars']=1;o.data=new;k=old.name;bpy.data.meshes.remove(old);tot+=n
            if i==0:print('block 0:',n,'old faces out of',len(new.polygons)+n,names)
        for k,c,x,y,a in cars:s,c=cars4.choose(k,c,x,y);ilink(mesh(s,c),Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z'),col,'car4')
    print('old car faces gone',tot,'cars set down',sum(len(v) for v in L.values()),'shapes',len([m for m in bpy.data.meshes if m.name.startswith('car4_')]),round(time.time()-t,1),'s')
