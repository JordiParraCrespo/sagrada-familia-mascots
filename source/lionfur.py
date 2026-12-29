"""the lower mane of the lion as a toothed chisel leaves it: grooves that run down the locks in short strokes, each a little different, instead of an even weave"""
import bpy
KIND=2 # goes up with every change
from mats import N,lin
def cut(m=None,kind=1):
    from dust import fresh,note,mark,V,TIP
    m=m or bpy.data.materials['lionstone'];
    if m.get('sf_k')==KIND:return 0
    fresh(m,'sd_');fresh(m,'sf_');t=m.node_tree;B=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');was=note(m,'sf_',B,('Normal','Base Color'));g=N(t,B);P=g.pos();z=g.sep(P)[2];w=g.noise(P,5.,3.);lo=g.rng(g.add(z,g.mul(g.m('SUBTRACT',w,.5),.55)),1.44,1.27)
    v=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':8.5});r=g.sep(v.outputs['Color'])[0];wob=g.add(g.mul(g.noise(P,9.,2.),.034),g.mul(g.noise(P,38.,2.),.006))
    def lines(d,k):
        l=sum(x*x for x in d)**.5;s=g.add(g.n('ShaderNodeVectorMath',{0:P,1:tuple(x/l for x in d)},operation='DOT_PRODUCT').outputs['Value'],wob);return g.m('PINGPONG',g.mul(s,1/k),.5)
    pick=lambda a,b,c:g.n('ShaderNodeMix',{0:g.m('GREATER_THAN',a,b),2:c[0],3:c[1]}).outputs[0]
    h=pick(r,.36,(lines((.93,.34,.20),.0112),pick(r,.70,(lines((.90,.38,-.24),.0096),lines((.95,.30,-.02),.0128)))))
    q=g.noise(g.vm('MULTIPLY',P,(1.,1.,.20)),52.,2.);keep=g.mul(g.rng(q,.36,.60),g.rng(g.noise(P,13.,3.),.36,.62,.18,1.));h=g.mul(g.mul(g.m('SUBTRACT',h,.5),lo),keep)
    c=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':31.},feature='SMOOTH_F1').outputs['Distance'];facet=g.mul(g.mul(c,lo),.55)
    d=g.n('ShaderNodeVectorMath',{0:g.vm('SUBTRACT',P,TIP)},operation='LENGTH').outputs['Value'];new=g.rng(g.add(d,g.mul(g.m('SUBTRACT',g.noise(P,26.,3.),.5),.09)),.115,.070);f=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':62.},feature='F1').outputs['Distance']
    I=B.inputs['Normal'];old=I.links[0].from_socket if I.links else None;b=g.bump(facet,.0060,.9,old);b=g.bump(h,.0050,.95,b);b2=g.bump(g.mul(f,new),.010,.9,b);g.L.new(b2,I)
    I=B.inputs['Base Color'];c=I.links[0].from_socket;c=g.mix(g.mul(new,.62),c,lin('F1E8D6')[:3]);c=g.mix(g.mul(g.mul(lo,g.rng(h,-.05,-.40)),.20),c,g.mix(1.,c,(.62,.56,.48),'MULTIPLY'));g.L.new(c,I);mark(m,'sf_',was);m['sf_v']=V;m['sf_k']=KIND;return kind
