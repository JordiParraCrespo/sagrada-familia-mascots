"""the second edition of the mascots in the renderer's scene: run after everything else that touches the crew"""
import bpy,json,numpy as np
from mathutils import Matrix as X
import crewput,newcrew
D_=crewput.D_
def swap(me,V):
    assert len(me.vertices)==len(V),(me.name,len(me.vertices),len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.update()
def src(o):return o.instance_collection.objects[0]
def first(n):return next(o for o in bpy.data.objects if o.type=='EMPTY' and o.name.split('.')[0]==n and o.instance_type=='COLLECTION' and o.instance_collection)
def put():
    N=np.load(D_+'crew2.npz');ob=bpy.data.objects;out=[];swap(src(first('c_body')).data,N['body'])
    h=np.load(D_+'hat_new.npy').astype('f8').reshape(-1,3);h[:,2]+=newcrew.RAISE
    for q in'yowbg':
        try:me=src(first('c_hat'+q)).data
        except StopIteration:print('no hat',q);continue
        swap(me,h)
    # three ways the vest hangs, dealt out along the list of mascots
    n=[0,0,0]
    for k in('hivis','hiviso'):
        if not bpy.data.collections.get('g2_%s_0'%k):
            c0=first('c_'+k).instance_collection;me=c0.objects[0].data;c0.name='g2_%s_0'%k;swap(me,N['vest0'])
            for i in(1,2):m=me.copy();m.name='c_%s_%d'%(k,i);swap(m,N['vest%d'%i]);c=bpy.data.collections.new('g2_%s_%d'%(k,i));c.objects.link(bpy.data.objects.new(m.name,m))
        for o in ob:
            if o.type=='EMPTY' and o.name.split('.')[0]=='c_'+k:i=int(o.get('who1',0))%3;o.instance_collection=bpy.data.collections['g2_%s_%d'%(k,i)];n[i]+=1
    for k,c in(('fz_body','_src_fuzz'),('fz_bodyv','_src_fuzzv'),('fz_leg',None),('fz_arm',None)):
        c=bpy.data.collections[c] if c else first(k).instance_collection;so=c.objects[0];d=so.data;q=N[k+'_q'];out.append((k,c.name,d.name,len(d.curves),len(q)))
        if len(d.curves)!=len(q):nw=bpy.data.hair_curves.new('g2_'+k);nw.add_curves([3]*len(q));nw.materials.append(d.materials[0]);so.data=nw;bpy.data.hair_curves.remove(d);d=nw
        d.attributes['position'].data.foreach_set('vector',q.ravel());at=d.attributes.get('radius') or d.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',N[k+'_r']);d.update_tag()
    m=0
    for k,z in newcrew.HELD.items():
        for o in ob:
            if o.type=='EMPTY' and o.name.split('.')[0]=='c_P:'+k and 'who1' in o:
                if 'g2' not in o:o['g2']=[v for r in o.matrix_world for v in r]
                M_=X(np.array(o['g2'][:]).reshape(4,4).tolist());M_.translation.z+=z;o.matrix_world=M_;m+=1
    bpy.context.view_layer.update();print('vests',n,'held things raised',m,out)
def waders():
    """the six in the pond stand on its floor, and the tow rope comes down with the paws that pull it"""
    N=json.load(open(D_+'crewnew2.json'));old=crewput.json.load;f=open(D_+'crewnew.json').read()
    import builtins;o=builtins.open;crewput.open=lambda p,*a,**k:o(p.replace('crewnew.json','crewnew2.json'),*a,**k)
    try:crewput.put()
    finally:del crewput.open
import math
A_=np.array([-2.75,-177.2])+np.array([2.6*math.cos(.10)-.2*math.sin(.10),2.6*math.sin(.10)+.2*math.cos(.10)]);B_=np.array([14.2,-165.6])
def sink(V,only=None):
    """how far each corner of the tow rope goes down"""
    d=B_-A_;L=np.linalg.norm(d);d/=L;q=V[:,:2]-A_;t=q@d/L;side=np.abs(q@np.array([-d[1],d[0]]));u=np.clip((t-.012)/.55,0,1);dz=-.46*(u*u*(3-2*u));on=(side<.12)&(t>.012)&(t<1.03)&(V[:,2]>.45)&(V[:,2]<.95);return np.where(on,dz,0.),on
def rope():
    n=0
    for o in bpy.data.collections['site'].objects:
        if o.type!='MESH' or 'rope' not in o.name or 'g2' in o:continue
        me=o.data;V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype('f8');z,on=sink(V)
        if on.any():V[:,2]+=z;me.vertices.foreach_set('co',V.astype('f4').ravel());me.update();o['g2']=1;n+=int(on.sum())
    print('rope corners lowered',n)
def trees():
    """the trees the residents have planted in their courtyards"""
    import pickle;from scene2 import KIT,coll;from mats import ilink
    Y=pickle.load(open(D_+'yardtrees.pkl','rb'));L=pickle.load(open(D_+'g_city_layout.pkl','rb'));c=bpy.data.collections['park'];H={i:max(v.co.z for v in KIT[('tree',i)].vertices) for i in range(3)};r=np.random.default_rng(77);n=0
    for o in list(c.objects):
        if o.name.startswith('treeyard'):bpy.data.objects.remove(o)
    for(k,v,x,y,t) in L:
        for i,(a,b,h) in enumerate(Y.get('blk%s%d'%(k,v),[])):
            q=t*math.pi/2;j=int(r.integers(3));s=h/H[j];ilink(KIT[('tree',j)],X.Translation((x+a*math.cos(q)-b*math.sin(q),y+a*math.sin(q)+b*math.cos(q),3.62))@X.Rotation(r.uniform(0,6.28),4,'Z')@X.Scale(s,4),c,'treeyard%d'%n);n+=1
    bpy.context.view_layer.update();print('courtyard trees',n,'kit heights',H)
