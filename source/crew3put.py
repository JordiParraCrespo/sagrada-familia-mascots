"""the third edition of the mascots in the renderer's scene, and what the outside review asked for: window frames and curtains, a sign on the crane that says something. After gen3"""
import bpy,numpy as np,math
from mathutils import Matrix as X,Vector
import soft
from crew2put import swap,src,first
D_='./'
get=lambda me:(lambda V:(me.vertices.foreach_get('co',V),V.reshape(-1,3))[1])(np.empty(len(me.vertices)*3,'f4'))
def figures():
    N=np.load(D_+'crew3.npz');ob=bpy.data.objects;bpy.context.view_layer.update()
    swap(src(first('c_body')).data,N['body'])
    for k in('hivis','hiviso'):
        for i in range(3):swap(bpy.data.collections['g2_%s_%d'%(k,i)].objects[0].data,N['vest%d'%i])
    for t in('leg','arm'):swap(src(first('c_'+t)).data,N[t])
    import beltnew;src(first('c_belt')).data,src(first('c_buckle')).data=beltnew.meshes() # a strap that lies on the plush, with its end drawn through the buckle
    me=src(first('c_boot')).data
    if not me.get('g4'):swap(me,soft.boot(get(me)));me['g4']=1
    out=[]
    for k,c in(('fz_body','_src_fuzz'),('fz_bodyv','_src_fuzzv'),('fz_leg',None),('fz_arm',None)):
        c=bpy.data.collections[c] if c else first(k).instance_collection;so=c.objects[0];d=so.data;q=N[k+'_q']
        if len(d.curves)!=len(q):nw=bpy.data.hair_curves.new('g4_'+k);nw.add_curves([3]*len(q));nw.materials.append(d.materials[0]);so.data=nw;bpy.data.hair_curves.remove(d);d=nw
        q=q.copy()
        if k[:7]=='fz_body': # no pile grows under an eye
            for sx in(-1,1):
                c0=np.array([sx*2.1,-2.36,4.75])+soft.eye(sx)[0];r0=q[:,0]-c0;u_=((np.abs(r0[:,0])/.40)**5+(np.abs(r0[:,2])/.69)**5<1)&(r0[:,1]<1.2);q[u_]=q[u_][:,:1]+np.array([0,.25,0],'f4');print(k,'strands under an eye',int(u_.sum()))
        d.attributes['position'].data.foreach_set('vector',q.ravel());at=d.attributes.get('radius') or d.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',N[k+'_r']);d.update_tag();out.append((k,len(q)))
    # domed plastic toy eyes
    from clawd import rbox
    e=next(o for o in ob if o.type=='MESH' and o.data.name.startswith('c_eye'));V,T,_=rbox((.40,.14,.69),.12,36);me=bpy.data.meshes.new('c_eye3');me.from_pydata(soft.pebble(V).tolist(),[],np.asarray(T).tolist());me.materials.append(e.data.materials[0]);me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),'?'));me.update();e.data=me
    # the eyes sit in the bulging face
    B={int(o['who1']):o.matrix_world.copy() for o in ob if o.type=='EMPTY' and o.name.split('.')[0]=='c_body' and 'who1' in o};n=0
    for o in ob:
        if o.type=='EMPTY' and o.name.split('.')[0]=='c_eye' and 'who1' in o:
            if 'g4' not in o:o['g4']=[v for r in o.matrix_world for v in r]
            E=X(np.array(o['g4'][:]).reshape(4,4).tolist());b=B[int(o['who1'])];L=b.inverted()@E;d,a,x=soft.eye(1 if L.translation.x>0 else -1);o.matrix_world=b@X.Translation(L.translation+Vector(d))@X.Rotation(a,4,'Z')@X.Rotation(x,4,'X')@X.Translation(L.translation).inverted()@L;n+=1
    bpy.context.view_layer.update();print('figures',len(B),'eyes',n,out)
def windows():
    """every pane learns its own size, so that the material can draw a frame, a bar down the middle and a curtain"""
    n=k=0
    for me in bpy.data.meshes:
        w=[i for i,m in enumerate(me.materials) if m and m.name.split('.')[0]=='win']
        if me.get('g4') or not w or not me.uv_layers:continue
        N=len(me.polygons);mi=np.empty(N,'i4');me.polygons.foreach_get('material_index',mi);st=np.empty(N,'i4');me.polygons.foreach_get('loop_start',st);U=np.empty(len(me.loops)*2,'f4');me.uv_layers['uv'].data.foreach_get('uv',U);U=U.reshape(-1,2);f=np.where(np.isin(mi,w))[0]
        if len(f)%2:print('odd',me.name,len(f));continue
        Q=U[st[f][:,None]+np.arange(3)].reshape(-1,6,2);s=Q.max(1);b=np.abs(Q.min(1)).max(1)>.01;s[b]=0;lo=b.mean();S=np.zeros((N,3),'f4');S[f,:2]=np.repeat(s,2,0);a=me.attributes.get('psize') or me.attributes.new('psize','FLOAT_VECTOR','FACE');a.data.foreach_set('vector',S.ravel());me['g4']=1;me.update();n+=1;k+=len(s)
        if lo>.2:print('without a frame',me.name,round(float(lo),2))
    print('window meshes',n,'panes',k)
def sign():
    """the boards on the cranes carry the name of the site, on both sides"""
    from mats import M,lin
    for o in list(bpy.data.objects):
        if o.name.startswith('signtext'):bpy.data.objects.remove(o)
    m=bpy.data.materials.get('signink') or bpy.data.materials.new('signink');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin('8E1F1A')[:3],1);b.inputs['Roughness'].default_value=.45;n=0
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.name.startswith('site|crane') or '|plastic' not in o.name:continue
        P=get(o.data)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation);c=P.mean(0);A=np.linalg.svd(P-c,full_matrices=False)[2];ex=np.array([np.ptp((P-c)@a) for a in A]);k=np.argsort(-ex);d=A[k[0]];w,h,t=ex[k];up=A[k[1]]*np.sign(A[k[1]][2] or 1);nn=np.cross(d,up)
        f=bpy.data.curves.new('signtext','FONT');f.body='SAGRADA FAMÍLIA';f.align_x='CENTER';f.align_y='CENTER';f.size=1.;f.space_character=1.12;f.offset=.018;f.resolution_u=3;q=bpy.data.objects.new('signtext',f);bpy.context.scene.collection.objects.link(q);bpy.context.view_layer.update();x=q.dimensions.x;me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(q);bpy.data.curves.remove(f);me.materials.clear();me.materials.append(m)
        s_=min(w*.86/x,h*.62)
        for sg in(-1,1):
            z=nn*sg;x_=np.cross(up,z);R=np.eye(4);R[:3,0]=x_*s_;R[:3,1]=up*s_;R[:3,2]=z*s_;R[:3,3]=c+z*(t/2+.012);e=bpy.data.objects.new('signtext%d'%n,me);bpy.data.collections['site'].objects.link(e);e.matrix_world=X(R.tolist());n+=1
        print('board',o.name,'%.1f x %.1f x %.2f m'%(w,h,t))
    bpy.context.view_layer.update();print('boards lettered',n)
def flag():
    """the flag on the raft in deeper folds"""
    n=0
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not any(m and m.name.split('.')[0]=='flag' for m in o.data.materials) or o.data.get('g4'):continue
        M=np.array(o.matrix_world);V=get(o.data);W=V@M[:3,:3].T+M[:3,3];Q,on=soft.flag(W)
        if not on.any():continue
        U=(Q-M[:3,3])@np.linalg.inv(M[:3,:3]).T;U=np.where(on[:,None],U,V).astype('f4');o.data.vertices.foreach_set('co',U.ravel());o.data['g4']=1;o.data.update();n+=int(on.sum());print('flag',o.name,int(on.sum()),'of',len(V),[m.type for m in o.modifiers],W[on].min(0).round(2),Q[on].min(0).round(2),Q[on].max(0).round(2))
    print('points of the flag moved',n)
def walls():
    """the walls of the new towers and gables show their courses; loose blocks keep the plain stone"""
    from mats import M
    n=0
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('|')[0]=='church':
            for i,m in enumerate(o.data.materials):
                if m and m.name.split('.')[0]=='stonenew':o.data.materials[i]=M('stonepan');n+=1;print('courses on',o.name,len(o.data.polygons),[u.name for u in o.data.uv_layers])
    print('walls with courses',n)
def reach():
    """the carver's arm and chisel reach the stone"""
    import json
    c=json.load(open(D_+'web/out/scene.json'))['crew'][soft.MASON];D,A=soft.reach(c);n=[]
    for o in bpy.data.objects:
        if o.get('who1') is None or int(o['who1'])!=soft.MASON or o.get('g5'):continue
        t=np.array(o.matrix_world.translation)
        if 'chisel' in o.name or np.linalg.norm(t-A[:3,3])<.05:n.append((o.name,round(float(np.linalg.norm(t-A[:3,3])),4)));o.matrix_world=X(D.tolist())@o.matrix_world;o['g5']=1
    bpy.context.view_layer.update();print('arm of the carver',n)
def props():
    """the snacks sit in the pile of the paw, clear of the face (crew3seat.py)"""
    import importlib,crew3seat;importlib.reload(crew3seat);n=0
    for o in bpy.data.objects:
        k=o.name.split('.')[0]
        if o.type=='EMPTY' and k in('c_P:mug','c_P:bread','c_P:apple','c_P:radio') and not o.get('g7'):
            W=next(q for q in bpy.data.objects if q.name.split('.')[0]=='c_body' and q.get('who1')==o.get('who1')).matrix_world.copy()
            if o.get('g6'):o.matrix_world=X.Translation((0,0,-.10*W.to_scale()[0]))@o.matrix_world # the lift of an earlier try
            o.matrix_world=W@X(crew3seat.seat(k[4:]).tolist())@W.inverted()@o.matrix_world;o['g6']=o['g7']=1;n+=1;print(k,o.get('who1'),[round(v,3) for v in o.matrix_world.translation])
    bpy.context.view_layer.update();print('things seated on their paws',n)
def put():figures();windows();sign();flag();walls();reach();props()
