"""what the raft and its crew still lacked when seen from close by: boots that are boots, with the pile left out inside them, and sawn log ends that show the wood.  put() in the renderer's scene, after crew3put"""
import numpy as np,math
D_='./';RIM=-.545 # below this height of a leg nothing grows in a boot
def materials():
    from mats import reg,lin
    @reg('rubber')
    def _(g,n):
        P0=g.n('ShaderNodeTexCoord').outputs['Object'];ri=g.n('ShaderNodeObjectInfo').outputs['Random'];P=g.vm('ADD',P0,g.n('ShaderNodeCombineXYZ',{0:g.mul(ri,31.),1:g.mul(ri,17.)}).outputs[0]);z=g.sep(P0)[2];n1=g.noise(P,1.6,6,.6);n2=g.noise(P,11.,5,.7);up=g.sep(g.nrm())[2]
        c=g.mix(g.rng(n1,.35,.68),lin('26321F'),lin('3B4A30'));s=g.mix(g.rng(n1,.35,.68),lin('A9793C'),lin('C29653'));sole=g.rng(z,-1.572,-1.584);c=g.mix(sole,c,s)
        mud=g.mul(g.rng(g.add(z,g.mul(g.m('SUBTRACT',g.noise(P,3.3,7,.72),.5),1.35)),-1.00,-1.40),.88);c=g.mix(mud,c,g.mix(n2,lin('6A573F'),lin('9A8463')));dust=g.mul(g.rng(up,.20,.95),g.rng(n1,.30,.62,.10,.45));c=g.mix(dust,c,lin('A3947C'))
        rough=g.add(g.mul(mud,.46),g.add(.34,g.mul(n2,.14)));g.set(Base_Color=c,Roughness=rough,Normal=g.bump(g.add(g.mul(n2,.010),g.mul(mud,.020)),1.,.7),Coat_Weight=g.mul(g.m('SUBTRACT',1.,mud),.15),Coat_Roughness=.25)
    @reg('endgrain')
    def _(g,n):
        P=g.pos();t=g.sep(g.attr('tint').outputs[0]);rr,k,R=t[0],t[1],t[2];a=g.sep(g.uv());w=g.noise(P,9.,4);q=g.add(g.mul(rr,R),g.mul(g.m('SUBTRACT',w,.5),.022));ring=g.noise(g.n('ShaderNodeCombineXYZ',{0:g.mul(q,165.),1:g.mul(k,50.),2:0.}).outputs[0],1.,2,.5);fine=g.noise(P,260.,3,.7)
        c=g.mix(g.rng(ring,.34,.62),lin('C6A477'),lin('8E6A40'));c=g.mix(g.rng(rr,.20,.05,0,.55),c,lin('7E5930'));c=g.mix(g.rng(g.noise(P,6.,5,.65),.36,.66,.12,.62),c,lin('7D6F5B')) # greyed by the weather
        c=g.mix(1.,c,g.mix(fine,(.84,.83,.81),(1.14,1.13,1.12)),'MULTIPLY');v=g.n('ShaderNodeCombineXYZ',{0:g.mul(a[0],2.1),1:g.mul(a[1],2.1),2:g.mul(k,37.)}).outputs[0];cr=g.m('ABSOLUTE',g.m('SUBTRACT',g.noise(v,1.,3,.6),.5));crack=g.mul(g.rng(cr,.016,.006),g.rng(g.add(rr,g.mul(w,.5)),.45,.80));c=g.mix(crack,c,(.018,.013,.010,1))
        bark=g.rng(g.add(rr,g.mul(g.m('SUBTRACT',g.noise(P,38.,3),.5),.10)),.895,.925);c=g.mix(bark,c,g.mix(fine,lin('33271C'),lin('5B4836')));saw=g.noise(g.vm('MULTIPLY',P,(14.,14.,330.)),1.,2)
        g.set(Base_Color=c,Roughness=.86,Normal=g.bump(g.add(g.mul(ring,.0009),g.add(g.mul(crack,-.006),g.mul(saw,.0010))),1.,1.));g.b.inputs['Specular IOR Level'].default_value=.25
def disc(c,ax,out,k):
    """a round of wood: centre, direction it looks in, points of its outline in turn -> V,T,uv per corner (direction from the middle), (r, k, R) per point"""
    out=np.asarray(out,float);m=len(out);rows=np.linspace(0,1,9)[1:];V=np.vstack([[c]]+[c+(out-c)*r for r in rows]);d=(out-c);l=np.linalg.norm(d,axis=1);R=float(l.mean());u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(u,ax);A=np.stack([d@u,d@w],1)/l[:,None]
    T=[(0,1+i,1+(i+1)%m) for i in range(m)]
    for j in range(len(rows)-1):
        for i in range(m):a,b,e,f=1+j*m+i,1+j*m+(i+1)%m,1+(j+1)*m+(i+1)%m,1+(j+1)*m+i;T+=[(a,f,e),(a,e,b)]
    T=np.array(T);n=np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])
    if n@ax<0:T=T[:,::-1]
    U=np.vstack([[[0,0]]]+[A]*len(rows));rad=np.concatenate([[0],np.repeat(rows,m)]);return V+np.asarray(ax)*.004,T,U[T].reshape(-1,2),np.stack([rad,np.full(len(V),(k*.381)%1),np.full(len(V),R)],1)
def ends():
    """the visible ends of the raft's nine trunks and three cross logs (site2.foreground)"""
    c0=np.array([-2.75,-177.2]);yw=.10;cs,sn=math.cos(yw),math.sin(yw);f=lambda a,b,z:np.array([c0[0]+a*cs-b*sn,c0[1]+a*sn+b*cs,z]);X_=np.array([cs,sn,0.]);Y_=np.array([-sn,cs,0.]);O=[];i=0
    for a in(-2.0,0,2.0):
        for s in(-1,1):
            c=f(a,1.8*s,.42);ax=Y_*s;u=X_;w=np.array([0,0,1.]);an=np.linspace(0,2*math.pi,49)[:-1];O.append(disc(c,ax,[c+(u*math.cos(q)+w*math.sin(q))*.0855*(1+.02*math.sin(3*q+a)) for q in an],i));i+=1
    n=16;m=26;an=np.arange(n)*2*math.pi/n
    for k in range(9):
        y=(k-4)*.40;t=np.linspace(0,1,m);rr=.20*(1+.06*np.sin(t*9+k)+.10*(.5-t)*(1 if k%2 else -1))+.012*np.sin(t*41+k*3);L=5.4+.35*math.sin(k*5);Xk=-L/2+L*t+.08*math.sin(k*3)
        for e,s in((0,-1),(m-1,1)):
            Q=np.array([f(Xk[e],y+math.cos(q)*rr[e]*(1+.05*math.sin(q*3+k)),.13+math.sin(q)*rr[e]*(1+.05*math.sin(q*3+k))) for q in an]);P=np.concatenate([Q[j]+(Q[(j+1)%n]-Q[j])*np.linspace(0,1,4)[:-1,None] for j in range(n)]);O.append(disc(Q.mean(0),X_*s,P,i));i+=1
    return O
def put():
    import bpy,importlib,soft;importlib.reload(soft)
    from views2 import link,mk
    from mats import M
    from clawd import rbox,boxuv
    from crew2put import src,first
    for k in('rubber','endgrain'):
        m=bpy.data.materials.get(k)
        if m:m.name=k+'_old'
    materials()
    # boots
    V,T,_=rbox((.62,.72,.62),.2,44);V[:,2]-=1.12;V[:,1]-=.08;U=boxuv(V,T);V=soft.boot(V);so=src(first('c_boot'));so.data=mk('c_boot5',V.astype('f4'),T.astype('i4'),U.astype('f4'),None,'rubber',2)
    # legs in boots: the pile only above the rim
    ob=bpy.data.objects;bpy.context.view_layer.update();key=lambda o:tuple(np.round(np.array(o.matrix_world.translation),3));B={key(o) for o in ob if o.name.split('.')[0]=='c_boot'};L=[o for o in ob if o.name.split('.')[0]=='fz_leg'];c=bpy.data.collections.get('_src_fuzz_legboot')
    if not c:
        d=next(o for o in L if o.instance_collection and o.instance_collection.name!='_src_fuzz_legboot').instance_collection.objects[0].data;n=len(d.curves);q=np.empty(n*9,'f4');d.attributes['position'].data.foreach_get('vector',q);q=q.reshape(n,3,3);r=np.empty(n*3,'f4');d.attributes['radius'].data.foreach_get('value',r);r=r.reshape(n,3);k=q[:,0,2]>RIM
        h=bpy.data.hair_curves.new('g5_fz_legboot');h.add_curves([3]*int(k.sum()));h.materials.append(d.materials[0]);h.attributes['position'].data.foreach_set('vector',q[k].ravel());at=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',r[k].ravel());h.update_tag();c=bpy.data.collections.new('_src_fuzz_legboot');c.objects.link(bpy.data.objects.new('fuzz_legboot',h));print('strands on a leg in a boot',int(k.sum()),'of',n)
    m=0
    for o in L:
        if key(o) in B:o.instance_collection=c;m+=1
    # log ends
    col=bpy.data.collections['site']
    for o in list(col.objects):
        if o.name.startswith('site|endgrain'):bpy.data.objects.remove(o)
    Q=[];TT=[];UU=[];CC=[];k=0
    for V,T,U,C in ends():Q.append(V);TT.append(T+k);UU.append(U);CC.append(C);k+=len(V)
    link(mk('site|endgrain|0',np.vstack(Q).astype('f4'),np.vstack(TT).astype('i4'),np.vstack(UU).astype('f4'),np.vstack(CC).astype('f4'),'endgrain',0),col=col);print('boots',len(B),'legs without pile inside them',m,'log ends',len(Q))
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');O=ends();print(len(O),[tuple(o[0][0].round(2)) for o in O[:8]],'radius',[round(float(o[3][0,2]),3) for o in O[5:9]])
