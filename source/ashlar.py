"""sawn building blocks with knocked edges instead of clean boxes: the three on the raft and the one that carriers bear (python3 ashlar.py: shape only).  put() in the renderer's scene"""
import numpy as np,math
from lionbase import noise
from blockput import sm,D_
YW=.10;C0=np.array([-2.75,-177.2]);RAFT=[((-.62,.55,.87),(1.25,.78,.62),YW),((.72,.52,.87),(1.25,.78,.62),YW+.03),((.08,.56,1.50),(1.80,.76,.60),YW-.02)] # as in site2.foreground and raftfix
def place(p):c,s=math.cos(YW),math.sin(YW);return np.array([C0[0]+c*p[0]-s*p[1],C0[1]+s*p[0]+c*p[1],p[2]])
def build(H,seed=0,step=.009,chips=1.):
    """H: half size.  -> points, triangles, uv per corner (metres on each side; the front 0…1 apart from the others), (chip, –, –) per point"""
    H=np.asarray(H,float);n=[max(4,int(math.ceil(2*h/step))) for h in H];V=[];T=[];S=[];Q=[];k=0
    for f,(ax,sg) in enumerate(((1,-1),(1,1),(0,-1),(0,1),(2,1),(2,-1))):
        u,v=[a for a in range(3) if a!=ax];a,b=np.meshgrid(np.linspace(-1,1,n[u]+1)*H[u],np.linspace(-1,1,n[v]+1)*H[v],indexing='ij');P=np.zeros(a.shape+(3,));P[...,u]=a;P[...,v]=b;P[...,ax]=sg*H[ax];m,w=a.shape;I=np.arange(m*w).reshape(m,w)+k
        q=[I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]];t=np.concatenate([np.stack([q[0],q[1],q[2]],-1).reshape(-1,3),np.stack([q[0],q[2],q[3]],-1).reshape(-1,3)]);nn=np.zeros(3);nn[ax]=sg;P=P.reshape(-1,3);g=np.cross(P[t[0,1]-k]-P[t[0,0]-k],P[t[0,2]-k]-P[t[0,0]-k])@nn;V.append(P);T.append(t if g>0 else t[:,::-1]);S.append(np.tile(nn,(len(P),1)));Q.append(np.stack([a.ravel()+10*f,b.ravel()],1));k+=len(P)
    P0=np.vstack(V);N=np.vstack(S);T=np.vstack(T);Q=np.vstack(Q);W=P0+np.array([3.1,7.7,1.3])*(seed+1);P=P0.copy();e=H-np.abs(P0)
    depth=chips*(.006+.062*sm(.60,.84,noise(W,.125,11+seed))+.022*sm(.60,.80,noise(W,.040,12+seed))+.005*noise(W,.012,13+seed));chip=np.zeros(len(P))
    for a,b in((0,1),(1,2),(0,2)):c=np.maximum(depth-(e[:,a]+e[:,b]),0)*.5;c*=1.+.35*(noise(W,.02,14+a)-.5);P[:,a]-=np.sign(P0[:,a])*c;P[:,b]-=np.sign(P0[:,b])*c;chip=np.maximum(chip,sm(.0,.0035,c))
    # and now and then a whole corner is gone
    r=np.random.default_rng(seed+3)
    for i in range(8):
        s=np.array([1 if i>>j&1 else -1 for j in range(3)])
        if r.random()<.45:d=r.uniform(.04,.13)*chips;c=np.maximum(d*(1+.5*(noise(W,.03,50+i)-.5))-(np.abs(P0-s*H).sum(1)),0)/3;P-=s*c[:,None];chip=np.maximum(chip,sm(0,.004,c))
    es=np.sort(e+np.abs(N)*9,axis=1)[:,0];d=((noise(W,.31,5)-.5)*.005+(noise(W,.07,6)-.5)*.0014)*sm(0,.02,es);P=P+N*d[:,None]
    key=np.round(P0*1e5).astype(np.int64);u,j=np.unique(key,axis=0,return_inverse=True);j=j.ravel();cnt=np.bincount(j);A=np.stack([np.bincount(j,P[:,i])/cnt for i in range(3)],1);B=np.bincount(j,chip)/cnt
    return A,j[T],Q[T],np.stack([B,0*B,0*B],1)
def mark(f=D_+'blockmark2.png'):
    """B 14 and an arrow that says which side is up"""
    from PIL import Image,ImageDraw,ImageFilter
    W,Hh=1100,520;m=np.zeros((Hh,W),'f4');r=np.random.default_rng(9);L=[[(95,95),(88,420)],[(95,100),(205,108),(236,168),(196,236),(98,246)],[(98,246),(220,262),(252,338),(206,410),(90,418)],
        [(372,168),(446,96),(442,414)],[(640,96),(560,300),(724,292)],[(668,226),(660,420)],[(930,420),(936,110)],[(850,206),(936,104),(1010,212)]]
    for S in L:
        P=[];S=np.array(S,float)+r.normal(0,5,(len(S),2))
        for a,b in zip(S[:-1],S[1:]):
            n=max(2,int(np.hypot(*(b-a))/3))
            for t in np.linspace(0,1,n):P.append(a+(b-a)*t)
        P=np.array(P);k=15;P=np.stack([np.convolve(np.pad(P[:,i],k//2,mode='edge'),np.ones(k)/k,'valid') for i in(0,1)],1);im=Image.new('L',(W,Hh));d=ImageDraw.Draw(im)
        for i,(x,y) in enumerate(P):w=17+4*math.sin(i*.05)+r.normal()*.8;d.ellipse([x-w,y-w*.8,x+w,y+w*.8],fill=255)
        a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype('f4')/255;yy,xx=np.mgrid[0:Hh,0:W];streak=noise(np.stack([xx/60.,yy/7.,0*xx],-1),1.,41);dry=noise(np.stack([xx/9.,yy/9.,0*xx],-1),1.,42);m=np.maximum(m,a*np.clip(1.25-.95*sm(.55,.85,streak)-.8*sm(.62,.80,dry),0,1))
    Image.fromarray((m.clip(0,1)*255).astype('u1')).save(f);return f
def material():
    import bpy
    from mats import reg,lin
    mark()
    @reg('ashlar')
    def _(g,n):
        P=g.pos();chip=g.sep(g.attr('tint').outputs[0])[0];uv=g.uv();q=g.sep(uv);u,v=q[0],q[1];rnd=g.n('ShaderNodeObjectInfo').outputs['Random'];p=g.sep(P);z=g.add(p[2],g.mul(rnd,7.3))
        P2=g.vm('ADD',P,g.n('ShaderNodeCombineXYZ',{0:g.mul(rnd,31.),1:0.,2:g.mul(rnd,7.3)}).outputs[0]);big=g.noise(P2,1.6,4);bed=g.n('ShaderNodeCombineXYZ',{0:g.mul(p[0],1.6),1:g.mul(p[1],1.6),2:g.add(g.mul(z,5.2),g.mul(big,1.6))}).outputs[0];b1=g.noise(bed,1.,3,.5)
        c=g.mix(g.rng(big,.34,.66),lin('BFB5A2'),lin('AEA38F'));c=g.mix(g.rng(b1,.46,.70,0,.34),c,lin('998B74'));c=g.mix(g.rng(b1,.48,.32,0,.30),c,lin('CCC4B5'));c=g.mix(g.mul(g.rng(g.noise(P2,2.7,6,.62),.62,.76),.26),c,lin('94704A')) # layers only as soft drifts of tone: drawn finely they look like the grain of a board
        spot=g.rng(g.noise(P2,17.,6,.74),.56,.70);c=g.mix(g.mul(spot,.30),c,lin('8B8071'));vo=g.n('ShaderNodeTexVoronoi',{'Vector':P2,'Scale':58.});q_=g.sep(vo.outputs['Color']);pit=g.mul(g.rng(g.m('DIVIDE',vo.outputs['Distance'],g.add(g.mul(q_[1],.9),.12)),.32,.14),g.m('GREATER_THAN',q_[0],.90));c=g.mix(g.mul(pit,.55),c,g.mix(1.,c,(.42,.39,.35),'MULTIPLY'))
        c=g.mix(1.,c,g.mix(rnd,(.90,.89,.87),(1.05,1.05,1.05)),'MULTIPLY') # no two from the same bed
        gr=g.noise(P,430.,3,.75);g2=g.noise(P,95.,4,.7);c=g.mix(1.,c,g.mix(g.rng(gr,.30,.70),(.74,.73,.71),(1.20,1.19,1.18)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.rng(g2,.32,.68),(.90,.89,.87),(1.07,1.07,1.06)),'MULTIPLY')
        # the blade's arcs across every side
        a_,b_=g.add(u,1.3),g.add(v,1.9);rh=g.n('ShaderNodeCombineXYZ',{0:g.mul(g.m('SQRT',g.add(g.mul(a_,a_),g.mul(b_,b_))),44.),1:g.mul(rnd,50.),2:0.}).outputs[0];arc=g.noise(rh,1.,3,.7);flat=g.m('SUBTRACT',1.,chip);c=g.mix(g.mul(flat,g.rng(arc,.50,.68,0,.30)),c,g.mix(1.,c,(.86,.85,.83),'MULTIPLY'))
        c=g.mix(g.mul(chip,.55),c,g.mix(1.,c,(1.20,1.19,1.16),'MULTIPLY'))
        # number on the front of the one whose uv lies there (u from 100 on)
        im=bpy.data.images.load(D_+'blockmark2.png',check_existing=True);im.reload();im.colorspace_settings.name='Non-Color';x=g.n('ShaderNodeTexImage',{0:g.n('ShaderNodeCombineXYZ',{0:g.m('DIVIDE',g.add(u,-(100.-.46)),.52),1:g.m('DIVIDE',g.add(v,.10),.246)}).outputs[0]});x.image=im;x.extension='CLIP';a=g.mul(g.sep(x.outputs[0])[0],g.mul(flat,g.rng(gr,.36,.50,.25,1.)));c=g.mix(g.mul(a,.84),c,lin('9E2B1C'))
        # hands, slings and dust leave the lower edge darker
        side=g.m('LESS_THAN',g.m('ABSOLUTE',g.sep(g.n('ShaderNodeNewGeometry').outputs['Normal'])[2]),.6);dirt=g.mul(g.mul(side,g.rng(v,-.12,-.31)),g.rng(g.noise(P2,7.,5,.7),.40,.62));c=g.mix(g.mul(dirt,.45),c,lin('8A7557'))
        h=g.add(g.mul(gr,.0010),g.add(g.add(g.mul(g2,.0024),g.mul(pit,-.0024)),g.mul(g.mul(arc,.0010),flat)));g.set(Base_Color=c,Roughness=g.mix(a,(.90,)*3,(.62,)*3),Normal=g.bump(h,1.,1.));g.b.inputs['Specular IOR Level'].default_value=.3
def put():
    import bpy
    from views2 import link,mk
    from wallwin import arrays
    from mats import M
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    for m in [m for m in bpy.data.materials if m.name.split('.')[0]=='ashlar']:m.name='gone_ashlar'
    material();col=bpy.data.collections['site'];gone=0;K=[(place(p),np.array(s)/2,y) for p,s,y in RAFT]
    for o in list(col.objects):
        if o.name.startswith('site|ashlar'):bpy.data.objects.remove(o);continue
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or o.data.materials[0].name.split('.')[0]!='stonenew':continue
        V,T,U,C_,oc,s=arrays(o);F=V[T].mean(1);kill=np.zeros(len(T),bool)
        for c,h,y in K:
            d=F-c;cs,sn=math.cos(y),math.sin(y);q=np.abs(np.stack([d[:,0]*cs+d[:,1]*sn,-d[:,0]*sn+d[:,1]*cs,d[:,2]],1));kill|=(q<h+.012).all(1)&(q>h-.045).any(1)
        if not kill.any():continue
        gone+=int(kill.sum());nm,mt=o.name,o.data.materials[0];me=o.data;print('taken from',nm,int(kill.sum()));bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill]
        if len(Q):w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C_[w],mt,s,oc[w]),col=col)
    for i,(c,h,y) in enumerate(K):
        V,T,Q,t=build(h,i);cs,sn=math.cos(y),math.sin(y);V=V@np.array([[cs,sn,0],[-sn,cs,0],[0,0,1]])+c;Q=Q.copy()
        if i==2:f=Q[...,0]<5;Q[f]+=np.array([100.,0]) # the topmost one bears its number in front
        link(mk('site|ashlar|%d'%i,V.astype('f4'),T.astype('i4'),Q.reshape(-1,2).astype('f4'),t.astype('f4'),'ashlar',2,None,38),col=col)
    e=next(o for o in bpy.data.objects if o.name.split('.')[0]=='c_P:block');o=next(q for q in e.instance_collection.objects if q.type=='MESH') # the one that carriers bear, all of them the same mesh
    if o.data.name.startswith('prop|ashlar'):o.data.materials[0]=M('ashlar')
    else:
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);h=(hi-lo)/2-.004;V,T,Q,t=build(h,7,.010);V=V+(lo+hi)/2;o.data=mk('prop|ashlar',V.astype('f4'),T.astype('i4'),Q.reshape(-1,2).astype('f4'),t.astype('f4'),'ashlar',2,None,38);print('carried block',lo.round(3),hi.round(3),len(T),'faces')
    print('raft: old faces',gone,'new blocks 3')
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    for i,(p,s,y) in enumerate(RAFT):V,T,Q,t=build(np.array(s)/2,i);print(place(p).round(2),len(V),len(T),V.min(0).round(3),V.max(0).round(3),'chipped',round(float((t[:,0]>.5).mean()),3))
    mark()
