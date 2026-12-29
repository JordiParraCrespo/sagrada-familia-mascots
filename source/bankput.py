"""the natural near bank in the renderer's scene (bank.py says where everything is).  bankput.put()"""
from views2 import *
import bpy,numpy as np,math,importlib,bank;importlib.reload(bank);from bank import *
from wallwin import arrays
from mats import *
from mathutils import Matrix as X
@reg('mud')
def _(g,n): # trodden earth: black and shining at the waterline, brown and crumbly higher up, with grit, roots and prints of feet
    P=g.pos();h=g.sep(g.attr('tint').outputs[0]);z=g.add(g.mul(h[0],1.),g.mul(g.m('SUBTRACT',g.noise(P,3.1,5),.5),.42)) # height above the water in units of 5 cm
    a=g.noise(P,.9,5);b=g.noise(P,26.,5,.7);c=g.mix(g.rng(a,.35,.65),lin('6E5A42'),lin('83704F'));c=g.mix(g.rng(b,.36,.66),g.mix(1.,c,(.62,.58,.54),'MULTIPLY'),g.mix(1.,c,(1.22,1.20,1.16),'MULTIPLY'))
    gr=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':62.});q=g.sep(gr.outputs['Color']);k=g.mul(g.rng(gr.outputs['Distance'],.36,.26),g.m('GREATER_THAN',q[0],.72));c=g.mix(g.mul(k,.8),c,g.mix(q[1],lin('A79C88'),lin('5D5348')))
    lf=g.rng(g.noise(P,7.,4,.6),.60,.68);c=g.mix(g.mul(lf,.45),c,lin('4C4A2A')) # a film of moss and rotten grass
    wet=g.rng(z,1.15,.30);under=g.rng(z,.05,-.25);c=g.mix(wet,c,g.mix(1.,c,(.34,.30,.27),'MULTIPLY'));c=g.mix(under,c,g.mix(1.,c,(.55,.62,.45),'MULTIPLY'))
    pr=g.n('ShaderNodeTexVoronoi',{'Vector':g.vm('MULTIPLY',P,(1.,1.,.2)),'Scale':4.2,'Randomness':1.},feature='SMOOTH_F1');dent=g.mul(g.rng(pr.outputs['Distance'],.05,.24),.020)
    f=g.add(dent,g.add(g.mul(b,.011),g.add(g.mul(g.noise(P,7.5,4),.020),g.mul(k,.006))));g.set(Base_Color=c,Roughness=g.mix(wet,(.92,)*3,(.17,)*3),Normal=g.bump(f,1.,1.));g.b.inputs['Specular IOR Level'].default_value=.45
@reg('pebble')
def _(g,n):
    P=g.pos();C=g.attr('tint').outputs[0];z=g.add(g.sep(P)[2],g.mul(g.m('SUBTRACT',g.noise(P,9.,3),.5),.02));w=g.rng(z,WATER+.035,WATER+.008);c=g.mix(1.,C,g.mix(g.noise(P,70.,4,.6),(.80,.79,.77),(1.18,1.17,1.15)),'MULTIPLY');g.set(Base_Color=g.mix(w,c,g.mix(1.,c,(.42,.40,.38),'MULTIPLY')),Roughness=g.mix(w,(.8,)*3,(.14,)*3),Normal=g.bump(g.noise(P,90.,3),.002,1.))
def wetrock():
    """the mossy stones of the kit, dark and shining where the water licks them"""
    out={}
    for i in range(6):
        me=bpy.data.collections['_src_rock%d'%i].objects[0].data;q=me.copy();q.name='rockw%d'%i
        for k,m in enumerate(me.materials):
            nm='rockw_'+m.name
            if nm not in out:
                w=bpy.data.materials.get(nm) or m.copy();w.name=nm;out[nm]=w;t=w.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                if not w.get('wet'):
                    g=N(t,b);P=g.pos();z=g.add(g.sep(P)[2],g.mul(g.m('SUBTRACT',g.noise(P,6.,4),.5),.05));f=g.rng(z,WATER+.060,WATER+.022)
                    for nm_,wetv in(('Base Color',None),('Roughness',.13)):
                        i_=b.inputs[nm_];l=i_.links[0].from_socket if i_.links else None
                        if nm_=='Base Color':c0=l if l is not None else tuple(i_.default_value);t.links.new(g.mix(f,c0,g.mix(1.,c0,(.40,.38,.35),'MULTIPLY')),i_)
                        else:
                            c0=l if l is not None else i_.default_value;t.links.new(g.add(g.mul(c0,g.rng(f,0,1,1,0,False)) if l is not None else g.rng(f,0,1,c0,0,False),g.mul(f,wetv)),i_)
                    w['wet']=1
            q.materials[k]=out[nm]
        yield q
def cut(mat,box,drop):
    """takes faces out of the park's ground: drop(points of the faces) says which"""
    n=0
    for o in list(bpy.data.collections['park'].objects):
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or o.data.materials[0].name.split('.')[0]!=mat or o.name.startswith('bank'):continue
        V,T,U,C,oc,s=arrays(o);P=V[T].astype('f8');a=((P[...,0]>box[0])&(P[...,0]<box[1])&(P[...,1]>box[2])&(P[...,1]<box[3])).all(1)&(np.abs(P[...,2])<1.2).all(1)
        if not a.any():continue
        i=np.where(a)[0];k=drop(P[i]);i=i[k]
        if not len(i):continue
        q=np.zeros(len(T),bool);q[i]=True;n+=len(i);nm,mt=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[~q]
        if len(T):u,j=np.unique(T,return_inverse=True);link(mk(nm,V[u],j.reshape(-1,3),U[~q].reshape(-1,2),C[u],mt,s,oc[u]),col=bpy.data.collections['park'])
    return n
def rockout(W,dims,low,hi,n=230):
    """the same stones with few faces, for the page -> rocks.npz"""
    O=dict(dims=np.array(dims),low=np.array(low),hi=np.array(hi))
    for k,me in enumerate(W):
        o=bpy.data.objects.new('dec',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(me.polygons);dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);q=e.to_mesh();q.calc_loop_triangles();V=np.empty(len(q.vertices)*3,'f4');q.vertices.foreach_get('co',V);T=np.empty(len(q.loop_triangles)*3,'i4');q.loop_triangles.foreach_get('vertices',T);O['V%d'%k]=V.reshape(-1,3);O['T%d'%k]=T.reshape(-1,3);e.to_mesh_clear();bpy.data.objects.remove(o)
    np.savez(D_+'rocks.npz',**O);print('stones for the page',[len(O['T%d'%k]) for k in range(6)])
def ground(col):
    for o in list(col.objects):
        if o.name.startswith(('bank|mud','bank|soil')):bpy.data.objects.remove(o)
    dd=np.unique(np.r_[-3.6,-2.9,-2.2,-1.6,-1.2,np.arange(-.9,1.9,.045),2.1,2.4,2.8,3.2,3.7,4.2,4.5]).round(4);S,D,P=grid_of(.06,dd);P[...,2]+=np.where(D>1.3,.003,0)-end(D);b,w,l=lines(S)
    # crumbled: small bumps, more of them on the trodden places
    from numpy.random import default_rng
    r=default_rng(4);nz=np.zeros(S.shape)
    for f_,a_ in((1.7,.012),(4.1,.008),(9.,.005)):
        for _ in range(5):t=r.uniform(0,6.28);nz+=a_*.45*np.sin(P[...,0]*f_*math.cos(t)*2.+P[...,1]*f_*math.sin(t)*2.+r.uniform(0,6.28))
    P[...,2]+=nz*sm(-.8,-.2,D)*(1-sm(-.02,.10,D-l))*fade(S);n,m=S.shape;I=np.arange(n*m).reshape(n,m);a,b_,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a,b_,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);nrm=np.cross(P.reshape(-1,3)[T[0,1]]-P.reshape(-1,3)[T[0,0]],P.reshape(-1,3)[T[0,2]]-P.reshape(-1,3)[T[0,0]])
    if nrm[2]<0:T=T[:,::-1]
    V=P.reshape(-1,3);h=(V[:,2]-WATER)/.05;Tn=np.stack([h,D.ravel(),0*h],1);
    turfy=((D-l-.16-.10*(wave(S,.21,12)-.5)).ravel()[T]>0).all(1) # under the grass the ground of the lawn goes on
    for nm,q,mt,c in(('bank|mud',~turfy,'mud',Tn),('bank|soil',turfy,'soil',np.ones_like(Tn))):
        u,j=np.unique(T[q],return_inverse=True);link(mk(nm,V[u].astype('f4'),j.reshape(-1,3).astype('i4'),V[T[q]][...,:2].reshape(-1,2).astype('f4'),c[u].astype('f4'),mt,2,None,40),col=col)
    n=0
    for o in bpy.data.collections['park'].objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='soil':
            me=o.data;A=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',A);A=A.reshape(-1,3);B=lower(A.astype('f8'));m_=np.abs(B[:,2]-A[:,2])>1e-5
            if m_.any():me.vertices.foreach_set('co',B.astype('f4').ravel());me.update();n+=int(m_.sum())
    print('bank ground: faces of earth',int((~turfy).sum()),'under grass',int(turfy.sum()),'corners of the old lawn lowered',n)
def put():
    from numpy.random import default_rng
    pk=bpy.data.collections['park'];tf=bpy.data.collections['turf']
    if bpy.data.collections.get('bank'):print('the bank is there already');return
    col=bpy.data.collections.new('bank');bpy.context.scene.collection.children.link(col);box=(-38,21,-192,-171)
    def inside(P):s,d=sd(P[...,0],P[...,1]);return ((s>SPAN[0]-.01)&(s<SPAN[1]+.01)&(d>-3.45)&(d<1.62)).all(1)
    print('ground taken out',[ (m,cut(m,box,inside)) for m in('soil','soilw')])
    ground(col)
    # the water reaches further in where the bank is low
    for o in list(pk.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='water':
            me=o.data;V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);s,d=sd(V[:,0],V[:,1]);k=(s>SPAN[0])&(s<SPAN[1])&(np.abs(d)<.5);p,q=at(s[k]);V[k,:2]=p+q*(1.2*fade(s[k]))[:,None]+q*(d[k]*(1-fade(s[k])))[:,None];me.vertices.foreach_set('co',V.ravel());me.update();print('water',o.name,len(V),'corners moved',int(k.sum()))
    # the lawn stops at its new edge and lies on the new ground
    old=lambda d:np.interp(d,[-3.2,-.69,0,1.38,4.6],[-.35,-.02,.12,.20,.17]);gone=moved=0;L=[(o,o.matrix_world.translation) for c_ in(tf,pk) for o in c_.objects if o.name[:4] in('turf','far|','dais','litt','gras','more','fern','shru','rock')];A=np.array([t[:2] for o,t in L]);s,d=sd(A[:,0],A[:,1]);_,w,l=lines(s);ok=(s>SPAN[0])&(s<SPAN[1])&(d<3.4)&(d>-1.5);dz=(height(s,d)-old(d))*fade(s);kill=[]
    for i in np.where(ok)[0]:
        o=L[i][0];nm=o.name[:4]
        if nm in('turf','far|','gras','more') and d[i]<l[i]+(.05 if nm!='gras' else .02) or nm in('dais','litt') and d[i]<l[i]-.2 or nm=='rock' and d[i]<.7:kill.append(o);continue
        o.matrix_world=X.Translation((0,0,float(dz[i])))@o.matrix_world;moved+=1
    gone=len(kill);bpy.data.batch_remove(kill);print('pieces of lawn taken away',gone,'set down again',moved)
    r=default_rng(8);W=list(wetrock());PB=[]
    for i in range(5):v,t=stone(r,3);c=np.array([(.38,.34,.28),(.27,.25,.23),(.46,.42,.35),(.20,.18,.16),(.36,.27,.19)][i]);PB.append(mk('bank_peb%d'%i,v.astype('f4'),t.astype('i4'),None,np.tile(c,(len(v),1)).astype('f4'),'pebble',2,None,60))
    dims=[max(m_.vertices and np.ptp(np.array([v_.co[:] for v_ in m_.vertices]),axis=0)[:2]) for m_ in W];low=[float(min(v_.co[2] for v_ in m_.vertices)) for m_ in W];hi=[float(max(v_.co[2] for v_ in m_.vertices)) for m_ in W];print('rocks',np.round(dims,2),np.round(low,2),np.round(hi,2))
    for o in stones():ilink(W[o[0]],X(seat(o,dims,low,hi).tolist()),col,name='bank|rock')
    rockout(W,dims,low,hi)
    for k,x,y,z,h,a in pebbles():ilink(PB[k],X.Translation((x,y,z+h*.12))@X.Rotation(a,4,'Z')@X.Scale(h,4),col,name='bank|pebble')
    import turf;turf._reg();r=default_rng(31);PL_=[turf._mesh('bank_sedge%d'%i,*sedge(r,int(r.integers(66,104)),r.uniform(.44,.60)),'turf') for i in range(6)]+[turf._mesh('bank_iris%d'%i,*iris(r,int(r.integers(12,20)),r.uniform(.56,.74)),'turf') for i in range(3)]
    for k,x,y,z,h,a in plants():ilink(PL_[k],X.Translation((x,y,z))@X.Rotation(a,4,'Z')@X.Scale(h,4),pk,name='fern_b')
    FR=[turf._mesh('bank_fringe%d'%i,*fringe(r,int(r.integers(44,70)),r.uniform(.085,.13)),'turf') for i in range(8)];n=0
    for s in np.arange(SPAN[0]+.3,SPAN[1]-.3,.075):
        s=s+r.normal()*.03;_,w,l=[float(v) for v in lines(np.array(s))];d=l+r.uniform(.0,.07);p,q=at(np.array(s));x,y=p+q*d;ilink(FR[int(r.integers(8))],X.Translation((x,y,float(z_of(np.array(s),np.array(d+.03)))-.012))@X.Rotation(math.atan2(-q[1],-q[0])+pi/2+r.normal()*.35,4,'Z')@X.Scale(r.uniform(.75,1.35),4),tf,name='turf_fr');n+=1
    bpy.context.view_layer.update();print('stones',len(stones()),'pebbles',len(pebbles()),'plants',len(plants()),'fringe',n)
