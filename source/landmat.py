# surfaces of the far landmarks
from mats import *
from mats import reg
@reg('ltint')
def _(g,n):
    P=g.pos();s=g.sep(P);C=g.attr('tint').outputs[0];nz=g.m('ABSOLUTE',g.sep(g.nrm())[2]);w=g.mul(g.rng(g.m('PINGPONG',s[2],1.6),.55,.75),g.rng(nz,.5,.3));u=g.rng(g.m('PINGPONG',g.add(s[0],s[1]),1.9),.55,.8)
    c=g.mix(1.,C,g.mix(g.noise(P,.09,5),(.78,.77,.75),(1.16,1.15,1.13)),'MULTIPLY');g.set(Base_Color=g.mix(g.mul(g.mul(w,u),.55),c,g.mix(1.,c,(.25,.26,.28),'MULTIPLY')),Roughness=.75)
@reg('lglass')
def _(g,n):
    P=g.pos();s=g.sep(P);C=g.attr('tint').outputs[0];b=g.rng(g.m('PINGPONG',s[2],1.75),.2,.45);c=g.mix(b,g.mix(1.,C,(1.3,1.3,1.3),'MULTIPLY'),g.mix(1.,C,(.45,.47,.5),'MULTIPLY'));g.set(Base_Color=c,Roughness=.12,Metallic=.35,Normal=g.bump(g.noise(P,.35,2),.05));g.b.inputs['Specular IOR Level'].default_value=.8
@reg('lagbar')
def _(g,n):
    P=g.pos();s=g.sep(P);v=g.n('ShaderNodeTexVoronoi',{'Vector':g.vm('MULTIPLY',P,(1.,1.,.8)),'Scale':.75}).outputs['Color'];r=g.sep(v)[0];lo=g.noise(P,.07,3);h=g.add(g.mul(s[2],1/95.),g.mul(g.m('SUBTRACT',lo,.5),1.1));h=g.add(h,g.mul(g.m('SUBTRACT',r,.5),.35))
    red=g.mix(g.sep(v)[1],lin('A02818'),lin('C2562E'));blu=g.mix(g.sep(v)[1],lin('2C4F7C'),lin('5C84A6'));c=g.mix(g.rng(h,.12,.5),red,blu);c=g.mix(g.rng(h,.72,1.35),c,lin('A9BCC6'));win=g.rng(r,.70,.72);c=g.mix(win,c,(.02,.03,.04));c=g.mix(.22,c,lin('B9C4C8'));g.set(Base_Color=c,Roughness=.22,Normal=g.bump(g.m('PINGPONG',s[2],.7),.12));g.b.inputs['Specular IOR Level'].default_value=.7
@reg('lsand')
def _(g,n):P=g.pos();c=g.mix(1.,g.attr('tint').outputs[0],g.mix(g.noise(P,.03,6),(.85,.84,.82),(1.12,1.12,1.12)),'MULTIPLY');g.set(Base_Color=c,Roughness=.95)
@reg('lrock')
def _(g,n):
    P=g.pos();v=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':.33}).outputs;c=g.mix(1.,g.attr('tint').outputs[0],g.mix(g.sep(v['Color'])[0],(.55,.55,.55),(1.35,1.33,1.3)),'MULTIPLY');g.set(Base_Color=c,Roughness=.9,Normal=g.bump(v['Distance'],1.8))
@reg('lpine')
def _(g,n):
    P=g.pos();nz=g.sep(g.nrm())[2];a=g.noise(P,.012,5,.62);b=g.noise(P,.055,6,.7);v=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':.13}).outputs;c=g.mix(g.rng(a,.36,.62),lin('2E3A1E'),lin('4B5530'));c=g.mix(1.,c,g.mix(g.sep(v['Color'])[0],(.6,.62,.55),(1.4,1.36,1.2)),'MULTIPLY')
    dry=g.mix(g.noise(P,.05,4),lin('8F8258'),lin('A89672'));c=g.mix(g.rng(b,.585,.64),c,dry);cl=g.mix(g.noise(g.vm('MULTIPLY',P,(1.,1.,3.)),.06,6,.7),lin('A58A63'),lin('6E5E45'));c=g.mix(g.rng(g.add(nz,g.mul(g.m('SUBTRACT',b,.5),.35)),.80,.70),c,cl)
    g.set(Base_Color=c,Roughness=1.,Normal=g.bump(g.add(g.mul(v['Distance'],-1.),b),4.5,.9))
@reg('lgrass')
def _(g,n):P=g.pos();g.set(Base_Color=g.mix(g.rng(g.noise(P,.05,6),.4,.6),lin('4E6230'),lin('7C7C4C')),Roughness=1.)
@reg('lplain')
def _(g,n):
    P=g.pos();v=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':.0042,'Randomness':.85}).outputs['Color'];q=g.sep(v);f=g.mix(q[0],lin('5A6636'),lin('8A8656'));f=g.mix(g.rng(q[1],.55,.6),f,lin('A08F68'));f=g.mix(g.rng(q[2],.8,.82),f,lin('3C4A26'))
    t=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':.035}).outputs['Color'];t=g.sep(t);tw=g.mix(t[0],lin('8C6E58'),lin('C9C2B4'));tw=g.mix(g.rng(t[1],.7,.75),tw,lin('5B5E50'));c=g.mix(g.rng(g.noise(P,.00055,5,.55),.47,.53),f,tw);T=g.attr('tint').outputs[0];c=g.mix(g.rng(g.sep(T)[2],.55,.9),T,c);g.set(Base_Color=c,Roughness=1.)
