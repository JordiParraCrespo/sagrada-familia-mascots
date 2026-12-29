# assembles the scene from the geometry files and keeps everything loaded between photographs
from mats import surf
# assembles the scene from the geometry files; keeps everything loaded between renders
import bpy,pickle,os,math,time,numpy as np
from mathutils import Matrix as X,Vector
from mats import *
import mats
D='./'
KIT={}
def coll(n,fresh=False):
    c=bpy.data.collections.get(n)
    if c and fresh:
        for o in list(c.objects):bpy.data.objects.remove(o)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
@reg('star')
def _(g,n):
    P=g.pos();g.set(Base_Color=lin('EFEBDD'),Roughness=.12,Emission_Color=lin('FFE6AE'),Emission_Strength=.25,Coat_Weight=.5)
@reg('ceramic')
def _(g,n):
    v=g.uv();P=g.pos();n1=g.noise(P,1.4,6);n2=g.noise(P,7.,5,.65);c=g.mix(g.rng(n1,.35,.7),lin('EDEAE1'),lin('DAD6CA'));c=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(2.2,2.2,.25)),1.,5),.55,.78,0,.5),c,lin('A79C8A'));c=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY')
    # glazed slabs: each one fired a little differently, set a little askew, with grime in the joints that the rain has drawn down
    wv=g.vm('ADD',v,g.vm('MULTIPLY',g.vm('SUBTRACT',g.n('ShaderNodeTexNoise',{'Vector':P,'Scale':5.,'Detail':2.}).outputs['Color'],(.5,.5,.5)),(.012,.012,0)))
    fl=g.n('ShaderNodeTexBrick',{'Vector':wv,'Color1':(0,0,0,1),'Color2':(1,1,1,1),'Mortar':(.5,.5,.5,1),'Scale':1.,'Mortar Size':.0072,'Mortar Smooth':.25,'Brick Width':.42,'Row Height':.21});r1=g.sep(fl.outputs[0])[0];wn=g.n('ShaderNodeTexWhiteNoise',{'Vector':g.n('ShaderNodeCombineXYZ',{0:g.mul(r1,97.),1:g.mul(r1,31.)}).outputs[0]}).outputs['Color'];w=g.sep(wn);mo=fl.outputs[1]
    c=g.mix(1.,c,g.mix(w[0],(.70,.675,.62),(1.06,1.055,1.05)),'MULTIPLY');c=g.mix(g.mul(g.rng(w[1],.80,.98),.45),c,g.mix(1.,c,(.80,.84,.86),'MULTIPLY'))
    soft=g.n('ShaderNodeTexBrick',{'Vector':wv,'Color1':(0,0,0,1),'Color2':(0,0,0,1),'Mortar':(1,1,1,1),'Scale':1.,'Mortar Size':.045,'Mortar Smooth':1.,'Brick Width':.42,'Row Height':.21}).outputs[1];run=g.noise(g.vm('MULTIPLY',P,(5.5,5.5,.55)),1.,6,.62);old_=g.noise(P,.45,5)
    c=g.mix(g.mul(g.mul(soft,g.rng(run,.42,.70)),g.rng(old_,.35,.65,.25,.75)),c,g.mix(1.,c,(.50,.44,.36),'MULTIPLY'));c=g.mix(g.mul(mo,g.rng(run,.3,.65,.55,1.)),c,(.13,.115,.095))
    occ=g.sep(g.attr('occ').outputs['Vector']);c=g.mix(g.rng(occ[0],.85,.35,0,.55),c,g.mix(1.,c,(.52,.46,.39),'MULTIPLY'))
    ge=g.n('ShaderNodeNewGeometry').outputs['Normal'];nr=g.n('ShaderNodeVectorMath',{0:g.vm('ADD',ge,g.vm('MULTIPLY',g.vm('SUBTRACT',wn,(.5,.5,.5)),(.13,.13,.13)))},operation='NORMALIZE').outputs[0]
    g.set(Base_Color=c,Roughness=g.add(g.rng(n2,.3,.7,.10,.26),g.mul(mo,.5)),Coat_Weight=1.,Coat_Roughness=.035,Normal=g.bump(g.add(g.add(g.mul(n2,.0035),g.mul(g.noise(P,2.6,3),.012)),g.add(g.mul(mo,-.010),g.mul(soft,-.013))),1.,1.,nr))
@reg('glassx')
def _(g,n):
    # coated panes, each hung a hair out of line: dark from the front, a broken mirror of sky, scaffold and city
    P=g.pos();ge=g.n('ShaderNodeNewGeometry').outputs;R=g.sep(g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(ge['Random Per Island'],331.)},noise_dimensions='1D').outputs['Color']);nr=g.n('ShaderNodeVectorMath',{0:g.vm('ADD',ge['Normal'],g.vm('MULTIPLY',g.vm('SUBTRACT',g.n('ShaderNodeCombineXYZ',{0:R[0],1:R[1],2:R[2]}).outputs[0],(.5,.5,.5)),(.055,.055,.045)))},operation='NORMALIZE').outputs[0]
    b=g.bump(g.mul(g.noise(P,1.1,2),.014),1.,1.,nr);dust=g.rng(g.noise(g.vm('MULTIPLY',P,(3.,3.,.5)),1.,6,.62),.48,.78,0.,.10);d=g.n('ShaderNodeBsdfDiffuse',{0:g.mix(dust,(.0035,.0045,.0055),(.36,.33,.28))}).outputs[0]
    gl=g.n('ShaderNodeBsdfGlossy',{'Color':(.70,.80,.86,1),'Roughness':.03,'Normal':b}).outputs[0];f=g.n('ShaderNodeFresnel',{'IOR':1.52,'Normal':b}).outputs[0];surf(g,g.n('ShaderNodeMixShader',{0:g.m('MINIMUM',g.add(g.mul(f,.95),.16),1.),1:d,2:gl}).outputs[0])
@reg('alab')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];o=g.sep(g.attr('occ').outputs['Vector']);c=g.mix(g.rng(o[0],.75,.3,0,.8),lin('E6E1D3'),lin('8A7F6D'));c=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(3,3,.6)),1.,5),.52,.75,0,.5),c,lin('A3988433'[:6]));g.set(Base_Color=c,Roughness=.5,Normal=g.bump(g.noise(P,9.,5),.02))
def occl(V,T,rng_=.5,ns=20):
    import church2 as c
    O={('x','statue',2):[V.astype('f4'),T.astype('i4'),None,None,None]}
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    S=rs.EmbreeScene();TriangleMesh(S,V.astype('f4'),T.astype('i4'));S.run(np.array([[0,0,500]],'f4'),np.array([[0,0,1]],'f4'),query='OCCLUDED');fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros_like(V)
    for j in range(3):
        for a in range(3):n[:,a]+=np.bincount(T[:,j],fn[:,a],len(V))
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;c._G.update(P=(V+n*.012).astype('f4'),N=n.astype('f4'),S=S,ns=ns,rng=rng_);return c._job((0,len(V)))
def kit():
    """meshes that get instanced"""
    import sdf
    for i,k in enumerate(sdf.CAST):
        if ('fig',i) not in KIT:V,T=sdf.figure(**k);KIT[('fig',i)]=mk('fig%d'%i,V,T,None,None,'statue',2,occl(V,T))
    for i in range(3):
        if ('dove',i) not in KIT:V,T=sdf.dove(i);KIT[('dove',i)]=mk('dove%d'%i,V,T,None,None,'alab',2,occl(V,T,.3))
    for i in range(4):
        if ('evang',i) not in KIT:V,T=sdf.evang(i);KIT[('evang',i)]=mk('evang%d'%i,V,T,None,None,'alab',2,occl(V,T,1.5))
def load(name,f=None,ang=32):
    c=coll(name,True);O,I=pickle.load(open(f or D+'g_%s.pkl'%name,'rb'))
    for (g_,m_,s_),b in O.items():
        me=mk(name+'|'+g_+'|'+m_,b[0],b[1],b[2],b[3],m_,s_,b[4],ang);link(me,col=c)
    for (k,v,x,y,z,yaw,s) in I:
        ilink(KIT[(k,v)],X.Translation((x,y,z))@X.Rotation(yaw,4,'Z')@X.Scale(s,4),c,'%s%d'%(k,v))
    print(name,len(c.objects),'objects')
def merged(name,O,ks,ang=32):
    """one mesh with several material slots (used for instanced city blocks)"""
    ks=sorted(ks,key=lambda k:k[2]);V=[];T=[];U=[];C=[];mi=[];sm=[];o=0
    for i,k in enumerate(ks):b=O[k];V.append(b[0]);T.append(b[1]+o);U.append(b[2]);C.append(b[3]);mi.append(np.full(len(b[1]),i,'i4'));sm.append(np.full(len(b[1]),k[2]>0));o+=len(b[0])
    me=mk(name,np.concatenate(V),np.concatenate(T),np.concatenate(U),np.concatenate(C),None,0,None)
    for k in ks:me.materials.append(M(k[1]))
    me.polygons.foreach_set('material_index',np.concatenate(mi));me.polygons.foreach_set('use_smooth',np.concatenate(sm));return me
def load_city(R=9e9,trees=True):
    c=coll('city',True);O,_=pickle.load(open(D+'g_city.pkl','rb'));L=pickle.load(open(D+'g_city_layout.pkl','rb'));B={}
    for g_ in {k[0] for k in O}:
        ks=[k for k in O if k[0]==g_]
        if g_=='static':
            for k in ks:b=O[k];link(mk('city|'+k[1],b[0],b[1],b[2],b[3],k[1],k[2],None),col=c)
        else:B[g_]=merged(g_,O,ks)
    n=0
    for(k,v,x,y,t) in L:
        if math.hypot(x+20,y)>R:continue
        o=ilink(B['blk%s%d'%(k,v)],X.Translation((x,y,0))@X.Rotation(t*math.pi/2,4,'Z'),c,'b%s_%d_%d'%(k,round(x),round(y)));n+=1
    print('city',n,'blocks',sum(len(m.polygons) for m in B.values()),'unique tris')
def fresh():
    KIT.clear();bpy.ops.wm.read_factory_settings(use_empty=True);world()
VIEWS={
 'facade':dict(p=(21,-88,13),t=(-1.5,-30,31),lens=26),
 'beam':dict(p=(-49,-47,75),t=(-61,-20,71.5),lens=30),
 'aerial':dict(p=(-150,-190,112),t=(-14,0,80),lens=22),
 'hero':dict(p=(3,-199,1.75),t=(-3,-20,1.75),lens=24,sy=.30),
}
def view(n,w,h,s,out,crop=None,exr=False,**k):
    q=dict(VIEWS[n]);q.update(k);cam(**q);settings(w,h,s,crop=crop);shoot(D+out,exr)

def everything(R=9e9):
    import crew
    fresh();kit();crew.kit2();load('church');load('site');load('park');load_city(R);crew.load_crew()
