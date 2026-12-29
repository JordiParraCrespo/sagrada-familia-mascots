# materials built from scanned (CC0) surfaces; everything is mapped in metres
import bpy,numpy as np,math,os,json
A='../assets/ph/';HD=A+'hdr/'
SK=json.load(open(HD+'sky.json'))
_t=json.load(open('../assets/ph_textures.json'))
DIM={k:v['dimensions'][0]/1000 for k,v in _t.items() if v.get('dimensions')}
AVF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'avg.json');AVG=json.load(open(AVF)) if os.path.exists(AVF) else {}
def lin(h,a=1):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple([x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c]+[a])
def avg(n):
    if n not in AVG:
        from PIL import Image
        a=np.asarray(Image.open(f'{A}tex/{n}/diff.jpg').convert('RGB').resize((256,256),Image.BOX)).astype(float)/255;a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4);AVG[n]=a.mean((0,1)).tolist();json.dump(AVG,open(AVF,'w'))
    return AVG[n]
SUNAZ=math.radians(-42);SUNEL=math.radians(19)
ROT=(.5-SK['u'])*2*math.pi-SUNAZ
HAZE=dict(beta=1/5200.,gain=1.0)
class N:
    """small node-building helper"""
    def __init__(s,t,b=None):s.t=t;s.L=t.links;s.b=b
    def n(s,ty,inp={},**k):
        x=s.t.nodes.new(ty)
        for a,b in k.items():setattr(x,a,b)
        for a,b in inp.items():
            i=x.inputs[a]
            if hasattr(b,'is_output'):s.L.new(b,i)
            else:i.default_value=b
        return x
    def m(s,op,a,b=0.,c=0.):return s.n('ShaderNodeMath',{0:a,1:b,2:c},operation=op).outputs[0]
    def add(s,a,b):return s.m('ADD',a,b)
    def mul(s,a,b):return s.m('MULTIPLY',a,b)
    def mix(s,f,a,b,t='MIX'):
        x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=t;x.clamp_factor=True
        for i,v in((0,f),(6,a),(7,b)):
            if hasattr(v,'is_output'):s.L.new(v,x.inputs[i])
            else:x.inputs[i].default_value=v if i==0 else (tuple(v)+(1,))[:4]
        return x.outputs[2]
    def rng(s,f,a,b,c=0.,d=1.,smooth=True):return s.n('ShaderNodeMapRange',{0:f,1:a,2:b,3:c,4:d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def pos(s):return s.n('ShaderNodeNewGeometry').outputs['Position']
    def nrm(s):return s.n('ShaderNodeNewGeometry').outputs['Normal']
    def uv(s):return s.n('ShaderNodeUVMap',uv_map='uv').outputs[0]
    def attr(s,n):return s.n('ShaderNodeAttribute',attribute_name=n,attribute_type='GEOMETRY')
    def sep(s,v):return s.n('ShaderNodeSeparateXYZ',{0:v}).outputs
    def vm(s,op,a,b):return s.n('ShaderNodeVectorMath',{0:a,1:b},operation=op).outputs[0]
    def noise(s,v,sc,d=4.,r=.58,dist=0.):return s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':sc,'Detail':float(d),'Roughness':r,'Distortion':dist}).outputs[0]
    def img(s,n,k,vec,sc=1.,box=False,path=None):
        f=path or f'{A}tex/{n}/{k}.jpg';im=bpy.data.images.load(f,check_existing=True)
        if k!='diff':im.colorspace_settings.name='Non-Color'
        q=1/(DIM.get(n,1)*sc);x=s.n('ShaderNodeTexImage',{0:s.vm('MULTIPLY',vec,(q,q,q))});x.image=im
        if box:x.projection='BOX';x.projection_blend=.35
        return x.outputs[0]
    def texc(s,n,vec,target=None,sc=1.,box=False,con=1.):
        """scanned colour, rescaled so that its average is the wanted colour"""
        c=s.img(n,'diff',vec,sc,box)
        if target is None:return c
        a=avg(n);t=lin(target) if isinstance(target,str) else target;c=s.mix(1.,c,tuple(t[i]/a[i] for i in range(3)),'MULTIPLY')
        if con!=1:c=s.n('ShaderNodeBrightContrast',{0:c,1:0.,2:con-1}).outputs[0]
        return c
    def nmap(s,n,vec,sc=1.,st=1.):return s.n('ShaderNodeNormalMap',{'Strength':st,'Color':s.img(n,'nor',vec,sc)},uv_map='uv').outputs[0]
    def bump(s,h,dist,st=1.,nor=None):
        i={'Height':h,'Distance':dist,'Strength':st}
        if nor is not None:i['Normal']=nor
        return s.n('ShaderNodeBump',i).outputs[0]
    def set(s,**k):
        for a,b in k.items():
            i=s.b.inputs[a.replace('_',' ')]
            if hasattr(b,'is_output'):s.L.new(b,i)
            else:i.default_value=b
def haze_group():
    g=bpy.data.node_groups.get('HAZE')
    if g:return g
    g=bpy.data.node_groups.new('HAZE','ShaderNodeTree');g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    n=N(g);i=n.n('NodeGroupInput');o=n.n('NodeGroupOutput');lp=n.n('ShaderNodeLightPath').outputs
    dist=n.n('ShaderNodeCameraData').outputs['View Distance'];ge=n.n('ShaderNodeNewGeometry').outputs
    # exponential atmosphere: mean density between eye height and surface height
    z=n.sep(ge['Position'])[2];dens=n.m('EXPONENT',n.mul(z,-1/420.))
    f=n.m('SUBTRACT',1.,n.m('EXPONENT',n.mul(n.mul(dist,dens),-HAZE['beta'])));f=n.mul(f,lp['Is Camera Ray'])
    d=n.vm('MULTIPLY',ge['Incoming'],(-1,-1,-1));r=n.n('ShaderNodeVectorRotate',{'Vector':d,'Angle':ROT},rotation_type='Z_AXIS').outputs[0]
    e=n.n('ShaderNodeTexEnvironment',{0:r});e.image=bpy.data.images.load(HD+'airlight.hdr',check_existing=True)
    em=n.n('ShaderNodeEmission',{0:e.outputs[0],1:HAZE['gain']}).outputs[0]
    g.links.new(n.n('ShaderNodeMixShader',{0:f,1:i.outputs[0],2:em}).outputs[0],o.inputs[0]);return g
def hazeify(m):
    if not m or not m.use_nodes or m.get('hz'):return
    for out in [x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL']:
        if not out.inputs[0].links:continue
        src=out.inputs[0].links[0].from_socket;h=m.node_tree.nodes.new('ShaderNodeGroup');h.node_tree=haze_group();m.node_tree.links.new(src,h.inputs[0]);m.node_tree.links.new(h.outputs[0],out.inputs[0])
    m['hz']=1;m.cycles.emission_sampling='NONE'
REG={}
def reg(*names):
    def d(f):
        for n in names:REG[n]=f
        return f
    return d
def M(name):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;g=N(m.node_tree,m.node_tree.nodes['Principled BSDF']);g.mat=m;REG[name](g,name);hazeify(m);return m
def surf(g,sh):g.L.new(sh,g.t.nodes['Material Output'].inputs[0])
# ------------------------------------------------------------------ stone
def weather(g,c,dark,wash,amt=1.,P=None):
    """dirt in hollows and below ledges, rain-washed light stone on exposed faces"""
    o=g.sep(g.attr('occ').outputs['Vector']);P=P or g.pos();n1=g.noise(P,.55,6);n2=g.noise(g.vm('MULTIPLY',P,(1.7,1.7,.11)),1.,5,.62)
    cav=g.rng(g.add(o[0],g.mul(g.m('SUBTRACT',n1,.5),.40)),.84,.34)
    st=g.mul(g.rng(n2,.52,.74),g.rng(o[1],.95,.35,.25,1.))
    c=g.mix(g.mul(g.rng(o[1],.55,1.),.38*amt),c,g.mix(1.,c,wash,'MULTIPLY'))
    c=g.mix(g.mul(st,.62*amt),c,g.mix(1.,c,dark,'MULTIPLY'))
    return g.mix(g.mul(cav,.85*amt),c,g.mix(1.,c,tuple(x*.55 for x in dark),'MULTIPLY'))
@reg('stoneold','stonenew','stonemid','stonepan')
def _(g,n):
    v=g.uv();P=g.pos();C=g.attr('tint').outputs[0];big=g.noise(P,.09,4);mid=g.noise(P,.8,5)
    if n=='stoneold':
        c=g.texc('medieval_blocks_03',v,'9C8468',1.5);c2=g.texc('worn_rock_natural_01',v,'8E785E',1.7);c=g.mix(g.rng(mid,.45,.68,0,.7),c,c2);c=g.mix(g.rng(big,.35,.65),c,g.mix(1.,c,(1.16,1.08,.98),'MULTIPLY'))
        nor=g.nmap('medieval_blocks_03',v,1.5,1.2);c=weather(g,c,(.42,.37,.33),(1.32,1.28,1.2));r=.9
    else:
        t='CDBA98' if n in('stonenew','stonepan') else 'B29B7A'
        c=g.texc('sandstone_blocks_08',v,t,1.35,con=1.15);c2=g.texc('worn_rock_natural_01',v,t,1.3);c=g.mix(g.rng(mid,.42,.7,0,.55),c,c2);c=g.mix(g.rng(big,.35,.65),c,g.mix(1.,c,(.90,.87,.84),'MULTIPLY'))
        nor=g.nmap('sandstone_blocks_08',v,1.35,1.3);c=weather(g,c,(.50,.45,.40),(1.12,1.11,1.08),.75);r=.86
    if n=='stonepan': # the walls of the new towers: courses of cut stone right round, every stone from another corner of the quarry; edges knocked in the hoisting, joints pointed by many hands, rain and dust since
        jit=g.n('ShaderNodeTexNoise',{'Vector':P,'Scale':5.5,'Detail':5.,'Roughness':.72});z=g.add(g.sep(P)[2],g.mul(g.m('SUBTRACT',g.sep(jit.outputs['Color'])[0],.5),.050));u=g.add(g.sep(v)[0],g.mul(g.m('SUBTRACT',g.sep(jit.outputs['Color'])[1],.5),.050))
        br=g.n('ShaderNodeTexBrick',{'Vector':g.n('ShaderNodeCombineXYZ',{0:u,1:z}).outputs[0],'Scale':1.,'Mortar Size':.013,'Mortar Smooth':.55,'Bias':0.,'Brick Width':1.18,'Row Height':.47,'Color1':(0,0,0,1),'Color2':(1,1,1,1),'Mortar':(.5,.5,.5,1)});br.offset=.38;br.offset_frequency=2;br.squash=.70;br.squash_frequency=3
        k=g.sep(br.outputs['Color'])[0];w=g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(k,917.)},noise_dimensions='1D').outputs['Value'];j=br.outputs['Fac']
        c=g.mix(1.,c,g.mix(k,(.87,.85,.82),(1.09,1.07,1.03)),'MULTIPLY');c=g.mix(g.rng(w,.80,.86,0,.42),c,g.mix(1.,c,(1.02,.86,.74),'MULTIPLY'));c=g.mix(g.rng(w,.16,.10,0,.45),c,g.mix(1.,c,(.80,.82,.84),'MULTIPLY'))
        pit=g.noise(P,16.,7,.74);bed=g.noise(g.vm('MULTIPLY',P,(2.6,2.6,13.)),1.,5,.6) # pores and the bedding of the sandstone
        c=g.mix(1.,c,g.mix(g.rng(pit,.30,.66),(.76,.73,.69),(1.13,1.12,1.10)),'MULTIPLY');c=g.mix(g.rng(bed,.50,.70,0,.5),c,g.mix(1.,c,(.86,.80,.72),'MULTIPLY'))
        run=g.noise(g.vm('MULTIPLY',P,(1.1,1.1,.055)),1.,6,.66);c=g.mix(g.rng(run,.50,.70,0,.62),c,g.mix(1.,c,(.60,.565,.53),'MULTIPLY'));c=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(2.3,2.3,.09)),1.,5,.6),.60,.76,0,.40),c,g.mix(1.,c,(1.22,1.21,1.18),'MULTIPLY')) # dark runs below the ledges, pale ones of lime
        lime=g.rng(g.noise(P,.62,4),.42,.60);c=g.mix(g.mul(j,.60),c,g.mix(1.,c,g.mix(lime,(.50,.46,.42),(1.02,1.0,.96)),'MULTIPLY')) # some joints open and dark, most still full of mortar
        nor=g.bump(g.add(g.mul(j,g.mix(lime,(-.013,)*3,(-.004,)*3)),g.add(g.mul(pit,.016),g.mul(g.noise(P,2.6,4),.030))),1.,1.,nor)
    if n=='stonenew': # freshly cut: the grain of the sandstone itself, seen from close by
        gr=g.noise(P,95.,4,.7);c=g.mix(1.,c,g.mix(g.rng(gr,.32,.68),(.80,.78,.75),(1.13,1.12,1.10)),'MULTIPLY');nor=g.bump(gr,.0022,1.,nor)
    g.set(Base_Color=g.mix(1.,c,C,'MULTIPLY'),Roughness=r,Normal=g.bump(mid,.02,.5,nor));g.b.inputs['Specular IOR Level'].default_value=.3
@reg('carved','carvednew')
def _(g,n):
    P=g.pos();C=g.attr('tint').outputs[0];old=n=='carved';t=('97805F','8C7A66') if old else('CFBE9E','C4B08C');big=g.noise(P,.13,5);mid=g.noise(P,.55,5)
    c=g.texc('worn_rock_natural_01',P,t[0],1.0,True);c2=g.texc('rock_face_03',P,t[1],1.6,True);c=g.mix(g.rng(big,.38,.66,0,.75 if old else .3),c,c2)
    bl=g.texc('medieval_blocks_03',P,'9A8468',1.6,True);mk_=g.rng(mid,.44,.60,0,.85);c=g.mix(mk_,c,bl)
    # leafy carving: two sizes of overlapping petals
    q=g.n('ShaderNodeVectorMath',{0:P,1:g.vm('MULTIPLY',g.n('ShaderNodeTexNoise',{'Vector':P,'Scale':1.6,'Detail':2.}).outputs['Color'],(.5,.5,.5))},operation='ADD').outputs[0]
    v1=g.n('ShaderNodeTexVoronoi',{'Vector':q,'Scale':2.7},feature='F1').outputs[0];v2=g.n('ShaderNodeTexVoronoi',{'Vector':q,'Scale':6.5}).outputs[0];lf=g.rng(g.noise(P,.31,3),.42,.58)
    c=g.mix(g.mul(g.rng(v1,.35,.62),g.mul(lf,.45)),c,g.mix(1.,c,(.42,.37,.32),'MULTIPLY'));c=g.mix(g.mul(g.rng(v2,.42,.75),.4),c,g.mix(1.,c,(.45,.40,.35),'MULTIPLY'))
    c=weather(g,c,(.34,.29,.25) if old else(.5,.45,.4),(1.42,1.36,1.26) if old else(1.1,1.09,1.06),1.1 if old else .7)
    h=g.add(g.mul(g.img('worn_rock_natural_01','disp',P,1.0,True),.05),g.add(g.mul(g.noise(P,7.,5,.65),.05),g.add(g.mul(g.mul(v1,lf),-.16),g.mul(v2,-.055))));h=g.add(h,g.mul(g.mul(g.img('medieval_blocks_03','disp',P,1.6,True),mk_),.05))
    g.set(Base_Color=g.mix(1.,c,C,'MULTIPLY'),Roughness=.92,Normal=g.bump(h,1.,1.));g.b.inputs['Specular IOR Level'].default_value=.25
@reg('statue')
def _(g,n):
    P=g.n('ShaderNodeTexCoord').outputs['Object'];c=g.texc('worn_rock_natural_01',P,'9A8565',.45,True);o=g.sep(g.attr('occ').outputs['Vector'])
    ri=g.n('ShaderNodeObjectInfo').outputs['Random'];c=g.mix(1.,c,g.mix(ri,(.60,.56,.52),(1.22,1.17,1.10)),'MULTIPLY');sk=g.rng(g.noise(g.vm('MULTIPLY',P,(3.4,3.4,.7)),1.,5,.65),.50,.70,0,.6);c=g.mix(sk,c,g.mix(1.,c,(.42,.37,.33),'MULTIPLY'))
    c=g.mix(g.rng(o[0],.86,.34,0,.95),c,(.060,.046,.036));h=g.add(g.mul(g.noise(P,22.,5,.6),.012),g.mul(g.img('worn_rock_natural_01','disp',P,.45,True),.02));g.set(Base_Color=c,Roughness=.9,Normal=g.bump(h,1.,.8))
@reg('concrete')
def _(g,n):
    v=g.uv();c=g.mix(1.,g.texc('concrete_layers_02',v,'9A958C',1.2),g.attr('tint').outputs[0],'MULTIPLY');n1=g.noise(g.pos(),.7,6);c=g.mix(g.rng(n1,.5,.72,0,.5),c,g.mix(1.,c,(.6,.56,.5),'MULTIPLY'))
    g.set(Base_Color=c,Roughness=.88,Normal=g.nmap('concrete_layers_02',v,1.2,1.))
# ------------------------------------------------------------------ broken-tile mosaic
def mosaic(g,cols,cell=.13,rough=.12,grout='8C8374',jit=.22,vec=None):
    P=vec or g.pos();vo=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':1/cell});e=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':1/cell},feature='DISTANCE_TO_EDGE').outputs[0]
    s=g.n('ShaderNodeSeparateColor',{0:vo.outputs['Color']}).outputs;c=g.mix(g.rng(s[0],.3,.7,smooth=False),lin(cols[0]),lin(cols[-1]));c=g.mix(1.,c,g.mix(s[1],(.55,.55,.55),(1.35,1.35,1.35)),'MULTIPLY')
    gm=g.rng(e,.035,.07);c=g.mix(gm,lin(grout),c);d=g.noise(P,.6,5);c=g.mix(g.rng(d,.5,.75,0,.45),c,g.mix(1.,c,(.5,.45,.4),'MULTIPLY'))
    ge=g.n('ShaderNodeNewGeometry').outputs['Normal'];nr=g.n('ShaderNodeVectorMath',{0:g.vm('ADD',ge,g.vm('MULTIPLY',g.vm('SUBTRACT',vo.outputs['Color'],(.5,.5,.5)),(jit,jit,jit)))},operation='NORMALIZE').outputs[0]
    return c,g.mix(gm,(.8,.8,.8),(rough,)*3),g.bump(g.rng(e,0.,.09),.012,.6,nr)
@reg('mR','mO','mG','mY','mW','mB','mC')
def _(g,n):
    c,r,nn=mosaic(g,dict(mR=('8E1B14','B3281C'),mO=('C4570F','E07A1E'),mG=('2F5A22','5E8A34'),mY=('C98A10','E8B93A'),mW=('D9D4C6','F1EDE2'),mB=('1E4E86','3E86B4'),mC=('5B7C2C','2A4A1C'))[n],.12 if n!='mC' else .16)
    g.set(Base_Color=c,Roughness=r,Normal=nn)
@reg('glass')
def _(g,n):
    P=g.pos();v=g.uv();s=g.sep(v);lead=g.m('MINIMUM',g.m('PINGPONG',s[0],.45),g.m('PINGPONG',s[1],.45));vo=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':2.2}).outputs['Color']
    gr=g.n('ShaderNodeHueSaturation',{'Color':vo,'Saturation':.35,'Value':.10}).outputs[0];c=g.mix(g.rng(lead,.0,.03),(.05,.048,.045),g.mix(.55,gr,(.008,.010,.013)));g.set(Base_Color=c,Roughness=g.rng(g.noise(P,3.,2),.3,.7,.05,.22),Normal=g.bump(g.add(g.noise(P,2.5,2),g.rng(lead,.0,.03)),.012));g.b.inputs['Specular IOR Level'].default_value=.7
@reg('dark')
def _(g,n):g.set(Base_Color=(.012,.010,.008,1),Roughness=1.);g.b.inputs['Specular IOR Level'].default_value=0
@reg('bronze')
def _(g,n): # the doors: a wall of bronze ivy, leaf by leaf a little greener or browner, bare metal on the edges, dark between
    P=g.pos();nz=g.n('ShaderNodeTexNoise',{'Vector':P,'Scale':7.,'Detail':2.}).outputs['Color'];q=g.n('ShaderNodeVectorMath',{0:P,1:g.n('ShaderNodeVectorMath',{0:nz,1:(.13,.13,.13)},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]
    vo=g.n('ShaderNodeTexVoronoi',{'Vector':q,'Scale':8.5},feature='F1');d=vo.outputs['Distance'];r,r2,_b=g.sep(vo.outputs['Color']);c=g.mix(g.rng(r,.30,.80),lin('38452F'),lin('4F3F27'));c=g.mix(g.mul(g.rng(r2,.75,.95),.6),c,lin('5C3323'))
    c=g.mix(g.rng(d,.30,.62),c,(.006,.007,.005));c=g.mix(g.mul(g.rng(g.noise(P,26.,3),.55,.75),.45),c,lin('8A6E44'));h=g.add(g.mul(g.rng(d,.0,.62),-1.),g.mul(g.noise(P,40.,3),.12));g.set(Base_Color=c,Metallic=.55,Roughness=g.rng(g.noise(P,14.,3),.3,.7,.34,.60),Normal=g.bump(h,.035))
@reg('rooft')
def _(g,n):v=g.uv();c=g.texc('clay_roof_tiles_02',v,'8A5E40',1.1);c=g.mix(g.rng(g.noise(g.pos(),.4,5),.4,.7,0,.6),c,lin('6E5A45'));g.set(Base_Color=c,Roughness=.9,Normal=g.nmap('clay_roof_tiles_02',v,1.1,1.))
# ------------------------------------------------------------------ steel, paint, timber
def paint(g,col,chip='6E3A22',wear=.5,rough=.42,sc=3.):
    P=g.pos();n1=g.noise(P,sc,8,.7);n2=g.noise(P,.8,5);c=g.mix(g.rng(n2,.35,.7,0,.45),lin(col),g.mix(1.,lin(col),(.62,.58,.55),'MULTIPLY'))
    dust=g.rng(g.sep(g.nrm())[2],.5,1.,0,.45);c=g.mix(dust,c,lin('B7A68C'));ch=g.rng(n1,.74-.16*wear,.78-.16*wear);c=g.mix(ch,c,g.mix(g.noise(P,20.,3),lin(chip),lin('A2623A')))
    c=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY');g.set(Base_Color=c,Roughness=g.rng(n2,.2,.8,rough-.12,rough+.25),Metallic=0.,Normal=g.bump(g.mul(ch,-1.),.003))
@reg('steelY','steelR','steelB','steelW','steelK','steelBl')
def _(g,n):paint(g,*dict(steelY=('DC960C',),steelR=('A9211A',),steelB=('7C3E26','4A2A1C',1.3,.6,2.),steelW=('D9D5CB',),steelK=('2A2B2D',),steelBl=('1D4F86',))[n])
@reg('galv')
def _(g,n):
    P=g.pos();n1=g.noise(P,4.,6);n2=g.noise(P,1.1,5);c=g.mix(g.rng(n1,.3,.7),(.31,.32,.33),(.53,.54,.55));sp=g.rng(n2,.6,.68);c=g.mix(sp,c,lin('B4AB9B'));c=g.mix(g.rng(n1,.66,.74,0,.8),c,lin('7A4527'))
    g.set(Base_Color=c,Metallic=g.rng(sp,0.,1.,.9,.05),Roughness=g.rng(n1,.3,.7,.54,.76),Normal=g.bump(g.mul(sp,1.),.004))
@reg('cable')
def _(g,n):g.set(Base_Color=(.09,.09,.095,1),Metallic=.6,Roughness=.5)
@reg('rope')
def _(g,n):v=g.uv();s=g.sep(v);h=g.m('SINE',g.mul(g.add(s[0],g.mul(s[1],1.6)),75.));g.set(Base_Color=g.mix(g.rng(h,-1.,1.),lin('6E5836'),lin('C0A574')),Roughness=.95,Normal=g.bump(h,.01))
@reg('plank','woodnew','timber')
def _(g,n):
    v=g.uv();C=g.attr('tint').outputs[0];P=g.pos();t={'plank':('brown_planks_09','B0A088'),'woodnew':('raw_plank_wall','BE935C'),'timber':('brown_planks_09','A98A60')}[n]
    c=g.mix(1.,g.texc(t[0],v,t[1],1.4),C,'MULTIPLY');sp=g.rng(g.noise(P,2.2,7,.7),.58,.7,0,.7);c=g.mix(sp,c,lin('B9AF9F'));c=g.mix(g.rng(g.noise(P,.9,4),.5,.7,0,.5),c,g.mix(1.,c,(.5,.45,.4),'MULTIPLY'))
    g.set(Base_Color=c,Roughness=.82,Normal=g.nmap(t[0],v,1.4,1.1))
@reg('logs')
def _(g,n):v=g.uv();c=g.mix(1.,g.texc('bark_willow_02',v,'8A7358',.8),g.attr('tint').outputs[0],'MULTIPLY');z=g.sep(g.pos())[2];c=g.mix(g.rng(g.add(z,g.mul(g.noise(g.pos(),3.,4),.15)),.34,.2),c,g.mix(1.,c,(.3,.28,.26),'MULTIPLY'));g.set(Base_Color=c,Roughness=g.rng(z,.2,.34,.25,.85),Normal=g.nmap('bark_willow_02',v,.8,1.))
@reg('hoard')
def _(g,n):
    P=g.pos();z=g.sep(P)[2];n1=g.noise(P,1.3,6);c=g.mix(g.rng(g.add(z,g.mul(n1,.8)),1.1,.35,0,.75),lin('D5D1C7'),lin('8E7C63'));c=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(3,3,.2)),1.,4),.55,.75,0,.4),c,lin('9A917F'))
    g.set(Base_Color=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY'),Roughness=.6,Normal=g.nmap('corrugated_iron',g.uv(),1.,.5))
@reg('net')
def _(g,n):
    # debris netting: a close green weave, nearly opaque in the sun, with a doubled hem along every lift, faded, and dusty towards the bottom of each panel
    P=g.pos();z=g.sep(P)[2];n1=g.noise(P,.5,5);n2=g.noise(g.vm('MULTIPLY',P,(1.,1.,.35)),2.6,5);f=g.m('FRACT',g.m('DIVIDE',g.m('SUBTRACT',z,.17),2.2));hem=g.rng(g.m('ABSOLUTE',g.m('SUBTRACT',f,.5)),.478,.486)
    c=g.mix(n1,lin('6F9A80'),lin('3E6B55'));c=g.mix(g.rng(n2,.45,.75,0,.5),c,lin('A3A48E'));c=g.mix(g.mul(g.rng(f,.40,0.),.45),c,lin('9C9A80'));c=g.mix(g.mul(hem,.55),c,lin('2C4C3D'))
    ri=g.n('ShaderNodeNewGeometry').outputs['Random Per Island'];w=g.sep(g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(ri,517.)},noise_dimensions='1D').outputs['Color']);c=g.mix(g.rng(w[0],.35,1.,0,.70),c,g.mix(1.,c,g.mix(w[1],(1.45,1.40,1.30),(.62,.66,.64)),'MULTIPLY'));c=g.mix(g.mul(g.m('GREATER_THAN',w[2],.86),.8),c,lin('8FA3AC'))
    # the weave crowds together in the folds and lets the light through between them
    fo=g.noise(g.vm('MULTIPLY',P,(2.6,2.6,.30)),1.,4,.6);c=g.mix(1.,c,g.mix(g.rng(fo,.36,.62),(.70,.72,.71),(1.16,1.15,1.12)),'MULTIPLY')
    d=g.n('ShaderNodeBsdfDiffuse',{0:c}).outputs[0];t=g.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0];a=g.n('ShaderNodeMixShader',{0:.40,1:d,2:t}).outputs[0]
    surf(g,g.n('ShaderNodeMixShader',{0:g.m('MAXIMUM',g.mul(g.rng(n1,.3,.7,.78,.92),g.rng(fo,.34,.60,1.04,.84)),g.mul(hem,.99)),1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:a}).outputs[0])
@reg('forged')
def _(g,n):
    # a hand chisel: black scale from the forge, rubbed bright along its edges, a little rust
    P=g.n('ShaderNodeTexCoord').outputs['Object'];n1=g.noise(P,55.,6);n2=g.noise(P,14.,5);c=g.mix(g.rng(n1,.35,.7),(.055,.052,.050),(.16,.155,.15));c=g.mix(g.rng(n2,.58,.72,0,.6),c,lin('6B4630'))
    g.set(Base_Color=c,Metallic=.8,Roughness=g.rng(n1,.3,.7,.36,.6),Normal=g.bump(n1,.0008))
# ------------------------------------------------------------------ ground
@reg('paving','walk')
def _(g,n):
    v=g.uv();P=g.pos();n1=g.noise(P,.22,6);n2=g.noise(P,1.6,6)
    if n=='paving':c=g.texc('large_square_pattern_01',v,'A79C8A',.9);nn=g.nmap('large_square_pattern_01',v,.9,1.)
    else:c=g.texc('square_concrete_pavers',v,'8E887D',1.);nn=g.nmap('square_concrete_pavers',v,1.,1.)
    c=g.mix(g.rng(n1,.4,.68,0,.55),c,lin('B9A88C' if n=='paving' else '7A7266'));c=g.mix(g.rng(n2,.58,.75,0,.5),c,g.mix(1.,c,(.45,.42,.38),'MULTIPLY'))
    g.set(Base_Color=c,Roughness=g.rng(n2,.35,.6,.9,.6),Normal=nn)
@reg('asphalt')
def _(g,n):v=g.uv();P=g.pos();c=g.texc('aerial_asphalt_01',v,'46443F',1.);c=g.mix(.45,c,g.texc('asphalt_07',v,'46443F',1.));c=g.mix(g.rng(g.noise(P,.12,5),.45,.65,0,.5),c,lin('55524B'));g.set(Base_Color=c,Roughness=.86,Normal=g.nmap('asphalt_07',v,1.,.7))
@reg('mark')
def _(g,n):P=g.pos();g.set(Base_Color=g.mix(g.rng(g.noise(P,5.,7,.7),.48,.6),lin('C9C5BA'),lin('6A675F')),Roughness=.7)
@reg('soil')
def _(g,n):v=g.uv();P=g.pos();c=g.mix(g.rng(g.noise(P,.35,6),.4,.6),g.texc('forrest_ground_01',v,'5E6438',1.3),g.texc('leafy_grass',v,'6B6A3E',1.2));g.set(Base_Color=c,Roughness=.95,Normal=g.nmap('forrest_ground_01',v,1.3,1.))
@reg('dirt')
def _(g,n):
    v=g.uv();P=g.pos();c=g.mix(g.rng(g.noise(P,.3,6),.4,.65),g.texc('sandy_gravel_02',v,'A28E70',1.3),g.texc('gravel_floor',v,'9C8C72',1.2));c=g.mix(g.rng(g.noise(P,.9,5),.55,.72,0,.6),c,lin('6B5B46'));nm=g.nmap('sandy_gravel_02',v,1.3,1.);rough=.93
    f='./web/sitemask.png'
    if os.path.exists(f):
        # the building site from above: the gravel laid twice, turned and at other sizes, so that no pattern repeats; and what traffic, rain and stone dust did to it (sitemask.py)
        s=g.sep(P);u=g.n('ShaderNodeCombineXYZ',{0:g.mul(g.add(s[0],92.),1/138.),1:g.mul(g.add(s[1],68.),1/130.)}).outputs[0];t=g.n('ShaderNodeTexImage',{0:u},extension='EXTEND',interpolation='Cubic');t.image=bpy.data.images.load(f,check_existing=True);t.image.colorspace_settings.name='Non-Color';M=g.n('ShaderNodeSeparateColor',{0:t.outputs[0]}).outputs
        turn=lambda a,k,o:g.n('ShaderNodeMapping',{'Vector':v,'Location':(o,o*.7,0),'Rotation':(0,0,a),'Scale':(k,k,k)}).outputs[0];A_,B_=turn(.61,.83,3.1),turn(-1.17,1.31,7.7);two=lambda w,x:g.mix(g.rng(g.noise(P,.3,6),.4,.65),g.texc('sandy_gravel_02',w,'A28E70',x),g.texc('gravel_floor',w,'9C8C72',x))
        q=g.mix(g.rng(g.noise(P,.45,4),.44,.56),two(A_,1.),two(B_,1.));q=g.mix(g.rng(g.noise(P,.9,5),.56,.74,0,.4),q,lin('6B5B46'));k=g.mul(M[0],255/128.);q=g.n('ShaderNodeVectorMath',{0:q,'Scale':k},operation='SCALE').outputs[0]
        q=g.mix(g.rng(k,1.12,1.32,0,.55),q,lin('C9BFAB'));q=g.mix(M[1],q,lin('2E2A22'));c=g.mix(M[2],c,q);w=g.mul(M[1],M[2]);rough=g.add(.93,g.mul(w,-.88));nm=g.n('ShaderNodeMix',{0:w,4:nm,5:g.nrm()},data_type='VECTOR').outputs[1]
    g.set(Base_Color=c,Roughness=rough,Normal=nm)
@reg('lily')
def _(g,n):
    P=g.pos();C=g.attr('tint').outputs[0];c=g.mix(1.,g.mix(g.rng(g.noise(P,9.,5),.35,.65),lin('4E6B2A'),lin('6F8A3C')),C,'MULTIPLY');c=g.mix(g.rng(g.noise(P,30.,4),.62,.7,0,.6),c,lin('7A6234'));g.set(Base_Color=c,Roughness=g.rng(g.noise(P,12.,3),.3,.7,.22,.5),Normal=g.bump(g.noise(P,38.,3),.002))
@reg('petal')
def _(g,n):
    c=lin('F1DDE2');tr=g.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0];g.set(Base_Color=c,Roughness=.5);surf(g,g.n('ShaderNodeMixShader',{0:.35,1:g.b.outputs[0],2:tr}).outputs[0])
@reg('soilw')
def _(g,n):v=g.uv();P=g.pos();c=g.mix(g.rng(g.noise(P,.8,5),.4,.6),lin('2A2718'),lin('3B3A22'));g.set(Base_Color=c,Roughness=.7)
@reg('flag')
def _(g,n):
    # senyera: four red bars on gold, woven cloth with light shining through
    v=g.uv();s=g.sep(v);k=g.m('FRACT',g.mul(s[1],9/.92/2));red=g.m('GREATER_THAN',k,.5);w=g.noise(g.vm('MULTIPLY',v,(1,1,1)),420.,2);c=g.mix(red,lin('E9B411'),lin('B8121B'));c=g.mix(1.,c,g.mix(g.noise(v,3.,5),(.82,.80,.78),(1.08,1.06,1.04)),'MULTIPLY')
    tr=g.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0];g.set(Base_Color=c,Roughness=.85,Normal=g.bump(w,.001),Sheen_Weight=.2);surf(g,g.n('ShaderNodeMixShader',{0:.38,1:g.b.outputs[0],2:tr}).outputs[0])
COMPACT=0
RIP=[(3.7,-181.3,.009),(7.3,-176.6,.008),(7.82,-169.25,.008),(12.81,-167.97,.008),(-13.5,-171.,.008),(-17.5,-165.5,.008),(-2.9,-179.1,.0035)]
@reg('water')
def _(g,n):
    P=g.pos();h=g.add(g.mul(g.noise(g.vm('MULTIPLY',P,(1,1.7,1)),.55,3),.05),g.add(g.mul(g.noise(g.vm('MULTIPLY',P,(1,1.8,1)),2.3,3),.011),g.mul(g.noise(g.vm('MULTIPLY',P,(1,1.5,1)),8.,2),.0016)));calm=g.rng(g.noise(P,.05,3),.4,.62,.35,1.);h=g.mul(h,calm)
    for(x,y,a) in RIP:
        d=g.n('ShaderNodeVectorMath',{0:P,1:(x,y,0)},operation='DISTANCE').outputs['Value'];h=g.add(h,g.mul(g.mul(g.m('SINE',g.mul(d,11.)),g.m('EXPONENT',g.mul(d,-.75))),a))
    # shallow and muddy along the shore, clouds of algae further out, and gusts that roughen the mirror here and there
    q=g.sep(g.vm('MULTIPLY',g.vm('ADD',P,(8.,140.,0.)),(1/35.,1/46.,1.)));e=1/.62;k=g.m('POWER',g.add(g.m('POWER',g.m('ABSOLUTE',q[0]),2*e),g.m('POWER',g.m('ABSOLUTE',q[1]),2*e)),.5/e)
    sh=g.rng(g.add(k,g.mul(g.m('SUBTRACT',g.noise(P,.22,4),.5),.16)),.86,1.02);al=g.rng(g.noise(P,.055,6,.62),.46,.66);gu=g.rng(g.noise(g.vm('MULTIPLY',P,(1.,.45,1.)),.045,4),.50,.64)
    c=g.mix(g.noise(P,.3,4),(.017,.028,.016),(.034,.048,.024));c=g.mix(g.mul(al,.75),c,(.044,.062,.022));c=g.mix(sh,c,(.088,.076,.046)) # murky, as ponds in town are
    g.set(Base_Color=c,Roughness=g.add(.015,g.mul(gu,.075)),IOR=1.333,Normal=g.bump(h,1.,1.))
# ------------------------------------------------------------------ city
@reg('wall','wallt','cornice')
def _(g,n):
    v=g.uv();P=g.pos();C=g.attr('tint').outputs[0];tx='white_plaster_02' if n!='wallt' else 'rough_plasterbrick_05';c=g.texc(tx,v,(.86,.86,.86),2.2);c2=g.texc('grey_plaster_02',v,(.80,.79,.77),2.6);n1=g.noise(P,.17,5);c=g.mix(g.rng(n1,.42,.66,0,.75),c,c2)
    c=g.mix(1.,c,C,'MULTIPLY');st=g.rng(g.noise(g.vm('MULTIPLY',P,(1.1,1.1,.07)),1.,5,.65),.5,.72,0,.55);c=g.mix(st,c,g.mix(1.,c,(.48,.42,.36),'MULTIPLY'));g.set(Base_Color=c,Roughness=.9,Normal=g.nmap(tx,v,2.2,.8))
@reg('win')
def _(g,n):
    # a sash in its frame: two wings, often a fanlight, curtains or a blind behind the glass, and panes that hang a little out of true, so that each mirrors another bit of the street or sky
    C=g.attr('tint').outputs[0];s=g.n('ShaderNodeSeparateColor',{0:C}).outputs;P=g.pos();uv=g.sep(g.uv());sz=g.sep(g.attr('psize').outputs['Vector']);w,h=sz[0],sz[1];u,v=g.m('DIVIDE',uv[0],g.m('MAXIMUM',w,.01)),g.m('DIVIDE',uv[1],g.m('MAXIMUM',h,.01))
    ri=g.n('ShaderNodeNewGeometry').outputs['Random Per Island'];R=g.sep(g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(ri,913.)},noise_dimensions='1D').outputs['Color']);H=g.sep(g.n('ShaderNodeTexWhiteNoise',{'Vector':g.n('ShaderNodeVectorMath',{0:g.vm('MULTIPLY',P,(1/11.,1/11.,0.))},operation='FLOOR').outputs[0]}).outputs['Color'])
    du=g.mul(g.m('MINIMUM',u,g.m('SUBTRACT',1.,u)),w);dv=g.mul(g.m('MINIMUM',v,g.m('SUBTRACT',1.,v)),h);mid=g.mul(g.m('ABSOLUTE',g.m('SUBTRACT',u,.5)),w);bar=g.mul(g.m('ABSOLUTE',g.m('SUBTRACT',v,.74)),h)
    known=g.m('GREATER_THAN',w,.3);fr=g.m('MAXIMUM',g.m('LESS_THAN',du,.055),g.m('LESS_THAN',dv,.06));fr=g.m('MAXIMUM',fr,g.mul(g.m('LESS_THAN',mid,.038),g.m('GREATER_THAN',w,.72)));fr=g.m('MAXIMUM',fr,g.mul(g.m('LESS_THAN',bar,.028),g.mul(g.m('GREATER_THAN',R[0],.45),g.m('GREATER_THAN',h,1.5))));fr=g.mul(fr,known)
    fc=g.mix(g.m('GREATER_THAN',H[0],.58),lin('DAD6CB'),lin('5E3F28'));fc=g.mix(g.m('GREATER_THAN',H[0],.84),fc,lin('4A4C4C'));fc=g.mix(1.,fc,g.mix(g.noise(P,3.,4),(.78,.77,.74),(1.05,1.05,1.05)),'MULTIPLY')
    # behind the glass: a pair of curtains drawn by some amount, or a blind let down
    am=g.mul(s[0],g.rng(R[1],0.,1.,.55,1.5));side=g.mul(g.m('ABSOLUTE',g.m('SUBTRACT',u,.5)),2.);cur=g.m('GREATER_THAN',side,g.m('SUBTRACT',1.02,am));bl=g.m('GREATER_THAN',v,g.m('SUBTRACT',1.,am));cu=g.mix(g.m('GREATER_THAN',R[2],.5),cur,bl);cu=g.sep(cu)[0]
    fold=g.rng(g.m('SINE',g.add(g.mul(g.mul(u,w),62.),g.mul(R[0],6.))),-1.,1.,.62,1.05);cc=g.mix(1.,g.mix(s[1],lin('8F8576'),lin('D8D2C4')),g.n('ShaderNodeCombineColor',{0:fold,1:fold,2:fold}).outputs[0],'MULTIPLY');cc=g.mix(1.,cc,(.62,.62,.60),'MULTIPLY');c=g.mix(cu,(.010,.011,.013),cc);c=g.mix(fr,c,fc)
    half=g.mul(g.m('SIGN',g.m('SUBTRACT',u,.5)),.011);ge=g.n('ShaderNodeNewGeometry').outputs['Normal'];nr=g.n('ShaderNodeVectorMath',{0:g.vm('ADD',ge,g.vm('ADD',g.vm('MULTIPLY',g.vm('SUBTRACT',g.n('ShaderNodeCombineXYZ',{0:R[0],1:R[1],2:R[2]}).outputs[0],(.5,.5,.5)),(.05,.05,.035)),g.n('ShaderNodeCombineXYZ',{0:half,1:half,2:0.}).outputs[0]))},operation='NORMALIZE').outputs[0]
    g.set(Base_Color=c,Roughness=g.rng(fr,0.,1.,.035,.5),Normal=g.bump(g.add(g.mul(g.noise(P,1.4,2),.012),g.mul(fr,.03)),1.,1.,nr));g.b.inputs['Specular IOR Level'].default_value=.8
@reg('shutter')
def _(g,n):s=g.sep(g.uv());h=g.m('PINGPONG',s[1],.035);C=g.attr('tint').outputs[0];g.set(Base_Color=g.mix(g.rng(h,.004,.02),g.mix(1.,C,(.35,.35,.35),'MULTIPLY'),C),Roughness=.65,Normal=g.bump(h,.6))
@reg('iron')
def _(g,n):g.set(Base_Color=(.018,.018,.020,1),Metallic=.2,Roughness=.55)
@reg('rooff')
def _(g,n):
    v=g.uv();P=g.pos();C=g.attr('tint').outputs[0];c=g.texc('red_plaster_weathered',v,(.75,.75,.75),3.);c=g.mix(g.rng(g.noise(P,.5,6),.42,.66,0,.7),c,g.mix(1.,c,(.62,.58,.55),'MULTIPLY'));br=g.n('ShaderNodeTexBrick',{'Vector':v,'Color1':(.9,.9,.9,1),'Color2':(1.1,1.08,1.05,1),'Mortar':(.6,.58,.55,1),'Scale':1.,'Mortar Size':.012,'Brick Width':.56,'Row Height':.28}).outputs[0];c=g.mix(1.,c,br,'MULTIPLY')
    g.set(Base_Color=g.mix(1.,c,C,'MULTIPLY'),Roughness=.88)
@reg('awning','carp','plastic')
def _(g,n):C=g.attr('tint').outputs[0];g.set(Base_Color=C,Roughness=.8 if n=='awning' else .22 if n=='carp' else .5);n=='carp' and g.set(Coat_Weight=.8,Coat_Roughness=.04)
@reg('sheet')
def _(g,n):v=g.uv();g.set(Base_Color=g.mix(1.,g.texc('corrugated_iron',v,(.6,.6,.6),1.),g.attr('tint').outputs[0],'MULTIPLY'),Roughness=.5,Metallic=.3,Normal=g.nmap('corrugated_iron',v,1.,1.))
@reg('leafc')
def _(g,n):
    P=g.pos();C=g.attr('tint').outputs[0];c=g.mix(1.,g.mix(g.rng(g.noise(P,.25,4),.35,.65),lin('3E5320'),lin('6A7630')),C,'MULTIPLY');tr=g.n('ShaderNodeBsdfTranslucent',{0:g.mix(1.,c,(1.5,1.6,.7),'MULTIPLY')}).outputs[0];g.set(Base_Color=c,Roughness=.6);g.b.inputs['Specular IOR Level'].default_value=.3;surf(g,g.n('ShaderNodeMixShader',{0:.32,1:g.b.outputs[0],2:tr}).outputs[0])
@reg('carg')
def _(g,n):g.set(Base_Color=(.012,.014,.016,1),Roughness=.04);g.b.inputs['Specular IOR Level'].default_value=.8
@reg('rubberc')
def _(g,n):g.set(Base_Color=(.018,.018,.018,1),Roughness=.8)
@reg('lampr')
def _(g,n):g.set(Base_Color=(.35,.01,.008,1),Roughness=.15)
@reg('lampw')
def _(g,n):g.set(Base_Color=(.75,.75,.72,1),Roughness=.1,Metallic=.3)
@reg('galvp')
def _(g,n):g.set(Base_Color=(.55,.56,.57,1),Roughness=.35,Metallic=.85)
@reg('solar')
def _(g,n):s=g.sep(g.uv());l=g.m('MINIMUM',g.m('PINGPONG',s[0],.08),g.m('PINGPONG',s[1],.08));g.set(Base_Color=g.mix(g.rng(l,.002,.006),(.35,.36,.38),(.008,.014,.045)),Roughness=.08)
@reg('hills')
def _(g,n):
    # pine and oak woods with clearings and fire breaks; on the lower slopes the last houses of the city
    P=g.pos();z=g.sep(P)[2];Q=g.vm('MULTIPLY',P,(1.,1.,0.));n1=g.noise(P,.0035,7,.62);n2=g.noise(P,.018,6,.7);tr=g.noise(P,.075,3,.7)
    c=g.mix(g.rng(n2,.35,.65),lin('202B16'),lin('3E4928'));c=g.mix(g.rng(g.add(g.mul(n1,.6),g.mul(n2,.4)),.575,.625),c,g.mix(n2,lin('7E7450'),lin('A3946F')));c=g.mix(1.,c,g.mix(g.rng(tr,.32,.66),(.36,.40,.38),(1.55,1.48,1.32)),'MULTIPLY')
    r_=g.m('ABSOLUTE',g.m('SUBTRACT',g.noise(P,.0021,4,.55),.5));c=g.mix(g.rng(r_,.0022,.0012,0,.55),c,lin('A89A7C'))
    # houses: one to a plot, fewer and fewer up the slope
    v=g.n('ShaderNodeTexVoronoi',{'Vector':Q,'Scale':1/34.,'Randomness':.75},feature='F1',distance='CHEBYCHEV');w=g.n('ShaderNodeTexWhiteNoise',{'Vector':v.outputs['Position']}).outputs['Color'];q=g.sep(w)
    dens=g.mul(g.rng(g.add(z,g.mul(g.m('SUBTRACT',g.noise(P,.0016,4),.5),300.)),215.,15.,0.,.95),g.rng(g.noise(P,.004,3),.36,.52));hs=g.mul(g.m('LESS_THAN',q[0],dens),g.m('LESS_THAN',v.outputs['Distance'],g.rng(q[1],0.,1.,.20,.36)))
    hc=g.mix(g.rng(q[2],.62,.66),g.mix(q[1],lin('E6DDCB'),lin('C9B08F')),lin('A8664A'));c=g.mix(hs,c,hc)
    h=g.add(g.add(g.mul(g.noise(P,.0028,7,.6),150.),g.mul(n2,26.)),g.mul(tr,9.));g.set(Base_Color=c,Roughness=1.,Normal=g.bump(h,1.,.85))
@reg('sea')
def _(g,n):P=g.pos();g.set(Base_Color=lin('1C3A4C'),Roughness=.18,Normal=g.bump(g.noise(P,.05,5),2.,.35))
# ------------------------------------------------------------------ mesh building
def mesh_from(name,b,mat,sm,occ=None,angle=32):
    V=np.concatenate(b['V']);T=np.concatenate(b['T']);U=np.concatenate(b['U']);C=np.concatenate(b['C']);return mk(name,V,T,U,C,mat,sm,occ,angle)
def mk(name,V,T,U=None,C=None,mat=None,sm=0,occ=None,angle=32):
    me=bpy.data.meshes.new(name);n=len(T);me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f4').ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',np.asarray(T,'i4').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype='i4'))
    if U is not None:l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',np.asarray(U,'f4').ravel())
    for nm,D in(('tint',C),('occ',occ)):
        D=np.ones((len(V),3),'f4') if D is None else np.asarray(D,'f4');a=me.attributes.new(nm,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[D,np.ones(len(D),'f4')].astype('f4').ravel())
    me.update(calc_edges=bool(sm==1));me.polygons.foreach_set('use_smooth',np.full(n,bool(sm)))
    if sm==1:me.set_sharp_from_angle(angle=math.radians(angle))
    if mat:me.materials.append(mat if not isinstance(mat,str) else M(mat))
    return me
def link(me,M4=None,col=None,name=None):
    o=bpy.data.objects.new(name or me.name,me);(col or bpy.context.scene.collection).objects.link(o)
    if M4 is not None:o.matrix_world=M4
    return o
def ilink(me,M4=None,col=None,name=None):
    """true instance: an empty that shows a one-object collection, so that nothing is copied per placement"""
    k='_src_'+me.name;s=bpy.data.collections.get(k)
    if not s:s=bpy.data.collections.new(k);s.objects.link(bpy.data.objects.new(me.name,me))
    o=bpy.data.objects.new(name or me.name,None);o.instance_type='COLLECTION';o.instance_collection=s;o.empty_display_size=.01;(col or bpy.context.scene.collection).objects.link(o)
    if M4 is not None:o.matrix_world=M4
    return o
# ------------------------------------------------------------------ light
def world(k=1.):
    sc=bpy.context.scene;w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();g=N(t)
    d=g.n('ShaderNodeTexCoord').outputs['Generated'];r=g.n('ShaderNodeVectorRotate',{'Vector':d,'Angle':ROT},rotation_type='Z_AXIS').outputs[0]
    def env(f):e=g.n('ShaderNodeTexEnvironment',{0:r});e.image=bpy.data.images.load(HD+f,check_existing=True);return e.outputs[0]
    lp=g.n('ShaderNodeLightPath').outputs;vis=g.m('MAXIMUM',lp['Is Camera Ray'],lp['Is Glossy Ray']);c=g.mix(vis,env('sky_nosun_2k.hdr'),env('sky_nosun.hdr'));bg=g.n('ShaderNodeBackground',{0:c,1:k}).outputs[0];g.L.new(bg,g.n('ShaderNodeOutputWorld').inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
    from mathutils import Vector
    o=bpy.data.objects.get('sun')
    if not o:sd=bpy.data.lights.new('sun','SUN');o=bpy.data.objects.new('sun',sd);sc.collection.objects.link(o)
    E=np.array(SK['Esun'])*np.array([1.04,1.04,1.10]);o.data.energy=float(E.max()*1.12);o.data.color=tuple(E/E.max());o.data.angle=math.radians(.55)
    o.rotation_euler=(-Vector((math.cos(SUNEL)*math.cos(SUNAZ),math.cos(SUNEL)*math.sin(SUNAZ),math.sin(SUNEL)))).to_track_quat('-Z','Y').to_euler()
def cam(p,t,lens,fstop=None,focus=None,sx=0,sy=0,roll=0,blades=7):
    from mathutils import Vector,Matrix
    o=bpy.data.objects.get('cam')
    if not o:c=bpy.data.cameras.new('cam');o=bpy.data.objects.new('cam',c);bpy.context.scene.collection.objects.link(o)
    c=o.data;c.lens=lens;c.clip_start=.05;c.clip_end=60000;c.shift_x=sx;c.shift_y=sy;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4();o.matrix_world=Matrix.Translation(p)@q@Matrix.Rotation(roll,4,'Z');bpy.context.scene.camera=o
    c.dof.use_dof=bool(fstop)
    if fstop:c.dof.aperture_fstop=fstop;c.dof.focus_distance=focus or (Vector(t)-Vector(p)).length;c.dof.aperture_blades=blades
    return o
def settings(w,h,s,adapt=.015,bounces=6,crop=None):
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=s;c.use_adaptive_sampling=True;c.adaptive_threshold=adapt;c.adaptive_min_samples=max(8,s//4);c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    c.max_bounces=bounces;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=10;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=8;c.blur_glossy=.5;c.use_light_tree=False;c.debug_use_compact_bvh=bool(COMPACT)
    r=sc.render;r.use_persistent_data=True;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.film_transparent=False;r.filter_size=1.4;r.use_border=bool(crop);r.use_crop_to_border=bool(crop)
    if crop:r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=crop
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.25
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
def shoot(path,exr=False):
    import time;t=time.time();r=bpy.context.scene.render;im=r.image_settings;im.file_format='OPEN_EXR' if exr else 'JPEG';im.quality=92
    if exr:im.color_depth='16'
    r.filepath=path;bpy.ops.render.render(write_still=True);print('shot',path.split('/')[-1],round(time.time()-t,1),'s')
