"""third round of corrections to the scene: glazed courses that run round the arms of the cross, nets that hang in folds, a forged chisel, plans held in front of the face"""
import math,json,numpy as np
D_='./'
def rot(a):c,s=math.cos(a),math.sin(a);R=np.eye(4);R[1:3,1:3]=[[c,-s],[s,c]];return R
def shift(x,y,z):R=np.eye(4);R[:3,3]=x,y,z;return R
def bend(L):L=L.astype('f8').copy();L[:,1]+=.13*(np.abs(L[:,0])/.9)**4;return L # the sheet bulges away from the reader; the sides lie in the paws
def plan(W,s):return np.asarray(W,'f8')@rot(.62)@shift(0,-.47*s,-1.7*s)@rot(-.18)@np.diag([s/.2,s/.2,.66*s/.2,1.])
def fold(V,F):
    """debris nets: tied at every upright and every lift, blown out between the ties, in loose folds; the edges give between the ties"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    V=V.astype('f8').copy();n=len(V);e=np.concatenate([F[:,[a,b]] for a,b in((0,1),(1,2),(2,0))]);k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);w=0
    for i in range(k):
        q=np.where(l==i)[0]
        if len(q)<30:continue
        P=V[q];h=P[:,:2]-P[:,:2].mean(0);u=np.linalg.svd(h,full_matrices=False)[2][0];o=np.array([-u[1],u[0]]);o*=np.sign(o@(P[:,:2].mean(0)-[-20.,0.])) or 1
        s=P[:,:2]@u;z=P[:,2];s0,s1,z0,z1=s.min(),s.max(),z.min(),z.max()
        if s1-s0<1 or z1-z0<1:continue
        b=(s1-s0)/max(1,round((s1-s0)/2.5));f=lambda x:np.abs(np.sin(np.pi*x));a=f((s-s0)/b);c=f((z-z0)/2.2);r=np.random.default_rng(i);p=r.uniform(0,6.28,4)
        d=.20*(a*c)**.7+.075*np.sin(2*np.pi*(s/.64+.22*np.sin(z*1.3+p[0])+.10*np.sin(s*1.1+p[1])))*(.30+.70*c)+.035*np.sin(2*np.pi*(s*.7+z*.62)/1.25+p[2])*(.3+.7*a);g=lambda x,y:np.exp(-np.maximum(x,0)/y)
        ds=.13*c*(g(s-s0,.3)-g(s1-s,.3));dz=-.10*a*g(z1-z,.3)+.07*a*g(z-z0,.3);V[q,:2]+=o*d[:,None]+u*ds[:,None];V[q,2]+=dz;w+=1
    return V,w
def put():
    import bpy;from mathutils import Matrix as X;from mats import M
    get=lambda me:(lambda V:(me.vertices.foreach_get('co',V),V.reshape(-1,3))[1])(np.empty(len(me.vertices)*3,'f4'))
    # tiles
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.data.materials or o.data.materials[0] is None or o.data.materials[0].name!='ceramic' or o.data.get('g3'):continue
        me=o.data;V=get(me);n=len(me.polygons);st=np.empty(n,'i4');to=st.copy();me.polygons.foreach_get('loop_start',st);me.polygons.foreach_get('loop_total',to);N=np.empty(n*3,'f4');me.polygons.foreach_get('normal',N);N=N.reshape(-1,3);C=np.empty(n*3,'f4');me.polygons.foreach_get('center',C);C=C.reshape(-1,3);li=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',li);pl=np.repeat(np.arange(n),to);uv=me.uv_layers['uv'];U=np.empty(len(li)*2,'f4');uv.data.foreach_get('uv',U);U=U.reshape(-1,2)
        c0=np.array([0,0,161.]) if 'church' in o.name else np.r_[(V[:,:2].max(0)+V[:,:2].min(0))/2,V[:,2].mean()];r=C-c0;ax=np.full(n,2);ar=np.abs(r);ax[(ar[:,0]>1.66)&(ar[:,0]>=ar[:,1])]=0;ax[(ar[:,1]>1.66)&(ar[:,1]>ar[:,0])]=1
        if 'church' not in o.name:ax[:]=2
        A=np.eye(3)[ax];cap=np.abs((N*A).sum(1))>.8;side=~cap;T=np.cross(A,N);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;P=V[li];q=side[pl];U[q,0]=(P[q]*T[pl[q]]).sum(1);U[q,1]=(P[q]*A[pl[q]]).sum(1);uv.data.foreach_set('uv',U.ravel());me['g3']=1;me.update();print('tiles',o.name,n,'faces, along x y z',np.bincount(ax[side],minlength=3),'ends',int(cap.sum()))
    # nets
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='net' and not o.data.get('g3'):
            me=o.data;V=get(me);me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',F);W,k=fold(V,F.reshape(-1,3));me.vertices.foreach_set('co',W.astype('f4').ravel());me['g3']=1;me.update();print('nets',o.name,k,'panels, moved by at most',np.linalg.norm(W-V,axis=1).max().round(2))
    # the chisel, and the plans
    first=lambda n:next((o for o in bpy.data.objects if o.type=='EMPTY' and o.name.split('.')[0]==n and o.instance_collection),None)
    e=first('c_P:chisel');me=[o for o in e.instance_collection.objects if o.type=='MESH'][0].data
    for i,m in enumerate(me.materials):
        if m and m.name=='galv':me.materials[i]=M('forged')
    e=first('c_P:plan');me=[o for o in e.instance_collection.objects if o.type=='MESH'][0].data
    if not me.get('g3'):me.vertices.foreach_set('co',bend(get(me)).astype('f4').ravel());me['g3']=1;me.update()
    S=[c['s'] for c in json.load(open(D_+'web/out/scene.json'))['crew']];k=0
    for o in bpy.data.objects:
        if o.type=='EMPTY' and o.name.split('.')[0]=='c_P:plan' and 'who1' in o:
            if 'g3' not in o:o['g3']=[v for r in o.matrix_world for v in r]
            o.matrix_world=X(plan(np.array(o['g3'][:]).reshape(4,4),S[int(o['who1'])]).tolist());k+=1
    bpy.context.view_layer.update();print('plans held out',k)
