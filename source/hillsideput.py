"""the houses on the slope behind the city (hillside.py) in the renderer's scene, and the hills' own surface without the painted squares: ground of streets and gardens where there is town, a track for walkers along the slope higher up"""
import bpy,numpy as np,pickle,mats
from mats import lin,mk,link
D='./'
def surface(g,n):
    # pine and oak woods with clearings and fire breaks
    P=g.pos();z=g.sep(P)[2];Q=g.vm('MULTIPLY',P,(1.,1.,0.));t=g.sep(g.attr('tint').outputs[0]);n1=g.noise(P,.0035,7,.62);n2=g.noise(P,.018,6,.7);tr=g.noise(P,.075,3,.7)
    c=g.mix(g.rng(n2,.35,.65),lin('202B16'),lin('3E4928'));c=g.mix(g.rng(g.add(g.mul(n1,.6),g.mul(n2,.4)),.575,.625),c,g.mix(n2,lin('7E7450'),lin('A3946F')));c=g.mix(1.,c,g.mix(g.rng(tr,.32,.66),(.36,.40,.38),(1.55,1.48,1.32)),'MULTIPLY')
    r_=g.m('ABSOLUTE',g.m('SUBTRACT',g.noise(P,.0021,4,.55),.5));c=g.mix(g.rng(r_,.0022,.0012,0,.55),c,lin('A89A7C'))
    # the coast hills far away keep the houses that are only drawn: one to a plot, fewer and fewer up the slope
    v=g.n('ShaderNodeTexVoronoi',{'Vector':Q,'Scale':1/34.,'Randomness':.75},feature='F1',distance='CHEBYCHEV');w=g.n('ShaderNodeTexWhiteNoise',{'Vector':v.outputs['Position']}).outputs['Color'];q=g.sep(w)
    dens=g.mul(g.rng(g.add(z,g.mul(g.m('SUBTRACT',g.noise(P,.0016,4),.5),300.)),215.,15.,0.,.95),g.rng(g.noise(P,.004,3),.36,.52));hs=g.mul(g.m('LESS_THAN',q[0],dens),g.m('LESS_THAN',v.outputs['Distance'],g.rng(q[1],0.,1.,.20,.36)));hs=g.mul(hs,g.m('GREATER_THAN',t[1],.5))
    hc=g.mix(g.rng(q[2],.62,.66),g.mix(q[1],lin('E6DDCB'),lin('C9B08F')),lin('A8664A'));c=g.mix(hs,c,hc)
    # between the houses: asphalt, yards and gardens
    u=g.m('SUBTRACT',1.,t[0]);gn=g.noise(P,.055,4,.62);c=g.mix(g.mul(g.rng(u,.12,.75),g.rng(gn,.25,.40)),c,g.mix(g.rng(g.noise(P,.09,3,.7),.56,.64,0.,.6),g.mix(g.noise(P,.02,3),lin('6F6A60'),lin('9A9080')),lin('8E5B44')))
    # the walkers' track that follows the slope at one height, and a lane or two that climb to it
    h0=g.add(446.,g.mul(g.m('SUBTRACT',g.noise(P,.0012,3),.5),46.));k=g.m('ABSOLUTE',g.m('SUBTRACT',z,h0));c=g.mix(g.mul(g.rng(k,3.0,1.3),g.mul(g.rng(g.noise(P,.006,3),.36,.44),g.rng(t[1],.6,.4))),c,lin('B7A27C'))
    h=g.add(g.add(g.mul(g.noise(P,.0028,7,.6),150.),g.mul(n2,26.)),g.mul(tr,9.));g.set(Base_Color=c,Roughness=1.,Normal=g.bump(h,1.,.85))
def put():
    m=bpy.data.materials['hills'];t=m.node_tree;t.nodes.clear();b=t.nodes.new('ShaderNodeBsdfPrincipled');o=t.nodes.new('ShaderNodeOutputMaterial');o.name='Material Output';t.links.new(b.outputs[0],o.inputs[0])
    if 'hz' in m:del m['hz']
    g=mats.N(t,b);g.mat=m;surface(g,'hills');mats.hazeify(m)
    z=np.load(D+'hillside.npz');U=z['U'];me=bpy.data.objects['city|hills'].data;n=len(me.vertices);assert n==len(U),(n,len(U));a=me.attributes.get('tint') or me.attributes.new('tint','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[1-U,np.zeros(n),np.ones(n),np.ones(n)].astype('f4').ravel());me.update()
    c=bpy.data.collections['city']
    for q in [q for q in c.objects if q.name.startswith('slope|')]:e=q.data;bpy.data.objects.remove(q);bpy.data.meshes.remove(e)
    V,T,C=z['V'],z['T'],z['C'];link(mk('slope|houses',V,T,V[T.ravel(),:2],C,'ltint',0,None,40),col=c)
    out=pickle.load(open(D+'landblocks.pkl','rb'))[1];P={(round(x,2),round(y,2)) for _,_,x,y,_ in out};L=[q for q in c.objects if q.name.startswith('bF_') and (round(q.matrix_world.translation.x,2),round(q.matrix_world.translation.y,2)) in P]
    if L:bpy.data.batch_remove(L)
    print('houses on the slope:',len(T),'faces; buried blocks out',len(L),'of',len(out))
