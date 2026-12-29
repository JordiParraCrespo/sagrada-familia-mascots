"""stone dust where a carver works. Everything near the chisel that faces up has a thin pale film on it, patchy, with coarser grains; so have the paw that holds the chisel, and the shins.
And the lower part of the lion is not finished yet: a toothed chisel has left its furrows there, and where the edge stands now the stone is freshly broken"""
import bpy,os
from mats import N,lin
D='./';TIP=(-4.824,-57.730,.999);PALE=lin('DDCFB4')[:3];on=lambda:os.path.exists(D+'dust.on')
V=3 # goes up with every change of the group below
def group():
    n=f'STONEDUST{V}';t=bpy.data.node_groups.get(n)
    if t:return t
    t=bpy.data.node_groups.new(n,'ShaderNodeTree');I=t.interface
    for a,k in(('Amount','NodeSocketFloat'),('Any side','NodeSocketFloat')):I.new_socket(a,in_out='INPUT',socket_type=k)
    I.new_socket('Share',in_out='OUTPUT',socket_type='NodeSocketFloat');I.new_socket('Colour',in_out='OUTPUT',socket_type='NodeSocketColor')
    g=N(t);i=g.n('NodeGroupInput').outputs;o=g.n('NodeGroupOutput');P=g.pos();nz=g.sep(g.n('ShaderNodeNewGeometry').outputs['Normal'])[2]
    d=g.n('ShaderNodeVectorMath',{0:g.vm('MULTIPLY',g.vm('SUBTRACT',P,TIP),(1.,1.1,.45))},operation='LENGTH').outputs['Value'];near=g.rng(d,2.6,.55)
    up=g.m('MAXIMUM',g.rng(nz,.02,.72,.10,1.),i['Any side']);a=g.noise(P,6.5,5.);b=g.noise(P,48.,4.);c=g.noise(P,210.,2.)
    film=g.mul(g.rng(a,.30,.68,.22,1.),.62);grain=g.mul(g.rng(b,.57,.66),g.rng(c,.40,.62,.25,.60));s=g.mul(g.mul(g.m('MAXIMUM',film,grain),g.mul(up,near)),i['Amount'])
    g.L.new(g.m('MINIMUM',s,.92),o.inputs[0]);g.L.new(g.mix(c,tuple(x*.80 for x in PALE),tuple(min(1.,x*1.12) for x in PALE)),o.inputs[1]);return t
def fresh(m,pre):
    """takes away what an earlier run added to a material (nodes named pre...) and puts its links back"""
    import json
    t=m.node_tree;K=pre+'links'
    if K in m:
        for x in [x for x in t.nodes if x.name.startswith(pre)]:t.nodes.remove(x)
        for a,ai,b,bi in json.loads(m[K]):t.links.new(t.nodes[a].outputs[ai],t.nodes[b].inputs[bi])
        del m[K]
def note(m,pre,B,names):
    """remembers what is linked to the shader now, and marks everything that is added from here on"""
    import json
    L=[]
    for n in names:
        i=B.inputs.get(n)
        if i and i.links:l=i.links[0];L.append((l.from_node.name,list(l.from_node.outputs).index(l.from_socket),B.name,list(B.inputs).index(i)))
    m[pre+'links']=json.dumps(L);return {x.name for x in m.node_tree.nodes}
def mark(m,pre,old):
    for x in m.node_tree.nodes:
        if x.name not in old and not x.name.startswith(pre):x.name=pre+x.name
def coat(m,amount,side=0.):
    """the film over one material: its colour, and matt where it lies"""
    if not m or not m.use_nodes:return 0
    t=m.node_tree;q=t.nodes.get('sd_group')
    if q:q.node_tree=group();q.inputs[0].default_value=amount;q.inputs[1].default_value=side;return 1
    B=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if not B:return 0
    note(m,'sd_',B,('Base Color','Roughness','Metallic','Coat Weight','Specular IOR Level'));q=t.nodes.new('ShaderNodeGroup');q.name='sd_group';q.node_tree=group();q.inputs[0].default_value=amount;q.inputs[1].default_value=side
    for name,to in(('Base Color',None),('Roughness',.96),('Metallic',0.),('Coat Weight',0.),('Specular IOR Level',.18)):
        i=B.inputs.get(name)
        if i is None:continue
        x=t.nodes.new('ShaderNodeMix');x.name='sd_mx_'+name.replace(' ','');col=to is None;x.data_type='RGBA' if col else 'FLOAT';x.clamp_factor=True;a,b,o=((x.inputs[6],x.inputs[7],x.outputs[2]) if col else (x.inputs[2],x.inputs[3],x.outputs[0]))
        if i.links:t.links.new(i.links[0].from_socket,a)
        else:a.default_value=i.default_value
        if col:t.links.new(q.outputs[1],b)
        else:b.default_value=to
        t.links.new(q.outputs[0],x.inputs[0]);t.links.new(o,i)
    return 1
def furrows(m):
    """the lion: furrows of a toothed chisel below, in patches that run different ways, a fresh break at the edge itself"""
    if m.get('sf_v')==V:return 0
    fresh(m,'sd_');fresh(m,'sf_');t=m.node_tree;B=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');was=note(m,'sf_',B,('Normal','Base Color'));g=N(t,B);P=g.pos();z=g.sep(P)[2];w=g.noise(P,5.,3.);lo=g.rng(g.add(z,g.mul(g.m('SUBTRACT',w,.5),.55)),1.44,1.27)
    v=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':8.5});r=g.sep(v.outputs['Color'])[0];wob=g.mul(g.noise(P,22.,2.),.012)
    def lines(d,k):
        l=sum(x*x for x in d)**.5;s=g.add(g.n('ShaderNodeVectorMath',{0:P,1:tuple(x/l for x in d)},operation='DOT_PRODUCT').outputs['Value'],wob);return g.m('PINGPONG',g.mul(s,1/k),.5)
    h=g.n('ShaderNodeMix',{0:g.m('GREATER_THAN',r,.5),2:lines((.80,.35,-.42),.0098),3:lines((.38,.30,.86),.0112)}).outputs[0]
    keep=g.rng(g.noise(P,34.,3.),.36,.50);h=g.mul(g.mul(g.m('SUBTRACT',h,.5),lo),keep)
    d=g.n('ShaderNodeVectorMath',{0:g.vm('SUBTRACT',P,TIP)},operation='LENGTH').outputs['Value'];new=g.rng(g.add(d,g.mul(g.m('SUBTRACT',g.noise(P,26.,3.),.5),.09)),.115,.070);f=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':62.},feature='F1').outputs['Distance']
    I=B.inputs['Normal'];old=I.links[0].from_socket if I.links else None;b=g.bump(h,.0046,.95,old);b2=g.bump(g.mul(f,new),.010,.9,b);g.L.new(b2,I)
    I=B.inputs['Base Color'];c=I.links[0].from_socket;c=g.mix(g.mul(new,.62),c,lin('F1E8D6')[:3]);c=g.mix(g.mul(g.mul(lo,g.rng(h,-.05,-.40)),.22),c,g.mix(1.,c,(.62,.56,.48),'MULTIPLY'));g.L.new(c,I);mark(m,'sf_',was);m['sf_v']=V;return 1
def fur():
    """the pile of the paw at the chisel, and of the shins"""
    n=0
    for m in bpy.data.materials:
        if m.name.split('.')[0] not in('fuzz','fuzza','fuzzl') or not m.use_nodes:continue
        t=m.node_tree;B=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');I=B.inputs['Base Color']
        if m.get('sf_v')==V:continue
        fresh(m,'sf_');was=note(m,'sf_',B,('Base Color',));g=N(t,B);P=g.pos();d=g.n('ShaderNodeVectorMath',{0:g.vm('SUBTRACT',P,(-4.60,-57.78,1.02))},operation='LENGTH').outputs['Value'];a=g.noise(P,16.,4.);hand=g.mul(g.rng(d,.62,.12),g.rng(a,.34,.62,.15,1.))
        r=g.n('ShaderNodeVectorMath',{0:g.vm('MULTIPLY',g.vm('SUBTRACT',P,TIP),(1.,1.,0.))},operation='LENGTH').outputs['Value'];shin=g.mul(g.mul(g.rng(g.sep(P)[2],.62,.18),g.rng(r,3.2,1.6)),g.rng(a,.36,.66,.10,.75))
        c=g.mix(g.m('MAXIMUM',g.mul(hand,.80),g.mul(shin,.60)),I.links[0].from_socket,PALE);g.L.new(c,I);mark(m,'sf_',was);m['sf_v']=V;n+=1
    if n:
        import furmat;furmat.best()
    return n

SRC={'_src_toolbox0':(2.1,.52),'_src_hammer0':(1.3,.5),'_src_trowel0':(1.3,.4),'_src_c_haty':(1.6,.16),'_src_c_belt':(1.5,.5),'_src_c_buckle':(.7,.35),'g2_hivis_0':(1.5,.52)} # how much, and how much of it on upright sides
MAT={'sawnstone':(.60,.10),'rawmarble':(.65,.12),'timber':(1.1,.35),'dirt':(.85,0.),'lionstone':(.45,.10)}
def put(force=False):
    if not(on() or force):return print('no dust')
    L=[];n={}
    for c,a in SRC.items():
        q=bpy.data.collections.get(c)
        if q is None:print('dust: nothing called',c);continue
        for o in q.objects:
            if o.type=='MESH':L+=[(m,a) for m in o.data.materials if m]
    L+=[(bpy.data.materials.get(k),a) for k,a in MAT.items()]
    import lionfur;f=lionfur.cut()
    for m,a in L:
        if m is None or m.name in n:continue
        n[m.name]=coat(m,*a)
    print('dust on',n,'furrows',f,'plush',fur())
