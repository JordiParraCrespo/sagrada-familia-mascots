# places the mascots (felt body + fur) and every scanned plant, rock and prop
import bpy,json,math,numpy as np
from mathutils import Matrix as X
from mats import *
import clawd,props,assets,scene2
from scene2 import coll,D,KIT
CP={}
def parts():
    if CP:return CP
    P=clawd.parts();CP.update({k:[(m,X())] for k,m in P.items()})
    for t,sfx,n in(('body','',900000),('leg','l',34000),('arm','a',60000)):
        me=P[t].copy();me.materials.clear();me.materials.append(M('felt'+sfx));CP[t]=[(me,X())];CP['fz_'+t]=[(clawd.fuzz(P[t],n,.075,mat='fuzz'+sfx),X())]
    CP['fz_bodyv']=[(clawd.fuzz(P['body'],900000,.075,mat='fuzz',under=P['hivis'],name='fuzzv'),X())]
    for k,v in props.build().items():CP['P:'+k]=v
    return CP
def put(m,col,far=False):
    P=parts();W=X.Translation(m['p'])@X.Rotation(m['yaw'],4,'Z')@X.Scale(m['s'],4);rs=[]
    for t,A_ in clawd.pose(m):
        if t[:2]=='P:':
            if t not in P:print('missing',t);continue
            for me,L in P[t]:rs.append(ilink(me,W@A_@X.Scale(1/m['s'],4)@L,col,'c_'+t))
            continue
        for me,L in P[t]:rs.append(ilink(me,W@A_@L,col,'c_'+t))
        if t in('body','leg','arm'):o=ilink(P['fz_'+t+('v' if t=='body' and m.get('vest') else '')][0][0],W@A_,col,'fz_'+t);o['fz']=1;rs.append(o)
    return rs
def load_crew(name='crew',L=None,keep=None):
    c=coll(name,True);J=json.load(open(D+'g_mas.json'));n=0;r=np.random.default_rng(4)
    for i,m in enumerate(L or J['mas']):
        if keep and not keep(m):continue
        m=dict(m);m['s']*=float(r.uniform(.96,1.04));m.setdefault('tilt',float(r.normal()*.015));m.setdefault('hr',float(r.normal()*.05));put(m,c);n+=1
    print('crew',n,'mascots',len(c.objects),'objects')
def lod(dist=48.):
    """fur only where a camera can resolve it"""
    p=bpy.data.objects['cam'].matrix_world.translation;n=0
    for o in bpy.data.objects:
        if o.get('fz'):h=(o.matrix_world.translation-p).length>dist;o.hide_render=h;n+=not h
    return n
def shrink(names,k=1024):
    for im in bpy.data.images:
        if im.size[0]>k and any(q in (im.filepath or im.name) for q in names):im.scale(k,k)
def kit2(small=True):
    """scanned nature and street furniture"""
    J=assets.joined;ex=lambda *n:(lambda o:o in n)
    if ('tree',0) in KIT:return
    for i,(f,o) in enumerate((('tree_small_02','tree_small_02_LOD1'),('island_tree_01','island_tree_01_LOD1'),('island_tree_02','island_tree_02_LOD1'))):KIT[('tree',i)]=J(f,ex(o),'tree%d'%i,center='z')
    for i,q in enumerate('abcd'):KIT[('shrub',i)]=J('shrub_02',ex(f'shrub_02_{q}_LOD1'),'shrub%d'%i);KIT[('fern',i)]=J('fern_02',ex(f'fern_02_{q}'),'fern%d'%i)
    for i,q in enumerate('abcde'):KIT[('grass',i)]=J('grass_medium_02',ex(f'grass_medium_02_{q}'),'grass%d'%i)
    for i in range(6):KIT[('rock',i)]=J('rock_moss_set_01',ex('rock_moss_set_01_rock0%d'%(i+1)),'rock%d'%i)
    KIT[('jaca',0)]=J('jacaranda_tree',ex('jacaranda_tree_LOD1'),'jaca0',center='z')
    KIT[('lamp',0)]=J('street_lamp_01',lambda o:1,'lamp0');KIT[('barrel',0)]=J('Barrel_01',lambda o:1,'barrel0');KIT[('bag',0)]=J('cement_bag',lambda o:1,'bag0');KIT[('barrier',0)]=J('concrete_road_barrier_02',ex('concrete_road_barrier_02_LOD2'),'barrier0')
    KIT[('hammerp',0)]=J('cross_pein_hammer',lambda o:1,'hammer0',rot=X.Rotation(math.pi/2,4,'X'));KIT[('toolbox',0)]=J('metal_toolbox',lambda o:1,'toolbox0');KIT[('trowelp',0)]=J('trowel_01',lambda o:1,'trowel0',scale=1.5)
    li=J('lion_head',lambda o:1,'lion0');KIT[('lion',0)]=li;V=np.zeros(len(li.vertices)*3,'f4');li.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype('f8');li.calc_loop_triangles();T=np.zeros(len(li.loop_triangles)*3,'i4');li.loop_triangles.foreach_get('vertices',T);oc=scene2.occl(V,T.reshape(-1,3),.10);a=li.attributes.new('occ','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[oc,np.ones(len(oc))].astype('f4').ravel())
    nor=[i for i in bpy.data.images if 'lion_head_nor' in i.name][0];lm=bpy.data.materials.new('lionstone');lm.use_nodes=True;g=N(lm.node_tree,lm.node_tree.nodes['Principled BSDF']);P=g.n('ShaderNodeTexCoord').outputs['Object'];o=g.sep(g.attr('occ').outputs['Vector']);uv=li.uv_layers[0].name
    ix=g.n('ShaderNodeTexImage',{0:g.n('ShaderNodeUVMap',uv_map=uv).outputs[0]});ix.image=nor;nm=g.n('ShaderNodeNormalMap',{'Strength':1.15,'Color':ix.outputs[0]},uv_map=uv).outputs[0];c_=g.texc('sandstone_blocks_08',P,'D2C09E',.55,True);n2=g.noise(P,38.,5,.65);c_=g.mix(g.rng(n2,.45,.7,0,.35),c_,lin('E6DAC0'));c_=g.mix(g.rng(o[0],.88,.38,0,.8),c_,g.mix(1.,c_,(.40,.34,.28),'MULTIPLY'))
    g.set(Base_Color=c_,Roughness=.88,Normal=g.bump(g.add(g.mul(n2,.004),g.mul(g.noise(P,130.,3),.0012)),1.,.8,nm));g.b.inputs['Specular IOR Level'].default_value=.3;hazeify(lm);li.materials.clear();li.materials.append(lm)
    shrink(('jacaranda','tree_small','island_tree','shrub','fern','grass_medium','rock_moss','street_lamp','barrier','Barrel'))
    print('kit2 images',len(bpy.data.images),'mem MB',round(sum(i.size[0]*i.size[1]*4 for i in bpy.data.images)/1e6))
