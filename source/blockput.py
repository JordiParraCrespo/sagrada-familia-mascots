"""the block under the lion as it comes from the quarry: split along a row of drill holes in front, sawn on the other sides, knocked edges, a painted number.  build() -> V,T,tint;  put() in the renderer's scene"""
import numpy as np,math
from lionbase import noise
D_='./';C=np.array([-4.9,-57.5,.505]);H=np.array([.75,.56,.21]);YAW=.03
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
HOLES=[(-.655,.27),(-.482,.31),(-.330,.25),(-.151,.33),(.012,.28),(.187,.30),(.351,.24),(.528,.32),(.677,.27)] # where, and how far down from the top
def build(n=(300,112,84)):
    V=[];T=[];S=[];k=0
    for ax,sg in((1,-1),(1,1),(0,-1),(0,1),(2,1)): # nobody sees it from below
        u,v=[a for a in range(3) if a!=ax];a,b=np.meshgrid(np.linspace(-1,1,n[u]+1)*H[u],np.linspace(-1,1,n[v]+1)*H[v],indexing='ij');P=np.zeros(a.shape+(3,));P[...,u]=a;P[...,v]=b;P[...,ax]=sg*H[ax];m,w=a.shape;I=np.arange(m*w).reshape(m,w)+k
        q=[I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]];t=np.concatenate([np.stack([q[0],q[1],q[2]],-1).reshape(-1,3),np.stack([q[0],q[2],q[3]],-1).reshape(-1,3)]);nn=np.zeros(3);nn[ax]=sg;P=P.reshape(-1,3);f=np.cross(P[t[0,1]-k]-P[t[0,0]-k],P[t[0,2]-k]-P[t[0,0]-k])@nn;V.append(P);T.append(t if f>0 else t[:,::-1]);S.append(np.tile(nn,(len(P),1)));k+=len(P)
    P0=np.vstack(V);N=np.vstack(S);T=np.vstack(T);P=P0.copy();W=P0+C;q=np.abs(P0);e=H-q # distance from each pair of sides
    # knocked edges: planes and shells of different depth across every edge
    depth=.008+.052*sm(.60,.86,noise(W,.095,11))+.026*sm(.60,.80,noise(W,.036,12))+.006*noise(W,.012,13);chip=np.zeros(len(P))
    for a,b in((0,1),(1,2),(0,2)):
        c=np.maximum(depth-(e[:,a]+e[:,b]),0)*.5;c*=1.+.35*(noise(W,.02,14+a)-.5);P[:,a]-=np.sign(P0[:,a])*c;P[:,b]-=np.sign(P0[:,b])*c;chip=np.maximum(chip,sm(.0,.004,c))
    es=np.sort(e+np.abs(N)*9,axis=1)[:,0];fade=sm(.0,.022,es) # distance from the nearest edge of the side a point lies on
    front=(N[:,1]<-.5);x,z=P0[:,0]+.006*(noise(W,.10,20)-.5),P0[:,2];hole=np.zeros(len(P));R=.0155
    for c,l in HOLES:dx=np.abs(x-c-.004*np.sin(z*9+c*40));lo=H[2]-l;g=np.sqrt(np.maximum(R*R-dx**2,0))*sm(lo-.004,lo+.010,z);hole=np.maximum(hole,g)
    hole*=front;inh=sm(.002,.006,hole)
    split=(noise(W,.27,1)-.5)*.024+(noise(W,.095,2)-.5)*.013+(noise(W,.033,3)-.5)*.0065+(noise(W,.013,4)-.5)*.0028
    rho=np.hypot(W[:,1]+58.6,W[:,2]+.9)*(np.abs(N[:,0])>.5)+np.hypot(W[:,0]+6.6,W[:,1]+59.)*(N[:,2]>.5)+np.hypot(W[:,0]+3.1,W[:,2]+1.2)*(N[:,1]>.5);saw=(noise(W,.33,5)-.5)*.004+.0014*(noise(np.stack([rho,0*rho,0*rho],1),.055,7)-.5)
    d=np.where(front,split*(1-.85*inh)*fade,saw*fade)-hole*np.where(front,np.maximum(fade,sm(-.02,.02,z-H[2]+.03)*0+fade),0);P=P+N*d[:,None]
    c,s=math.cos(YAW),math.sin(YAW);P=P@np.array([[c,s,0],[-s,c,0],[0,0,1]])+C;tint=np.stack([chip*(1-inh),inh,front.astype(float)],1)
    key=np.round(P0*1e5).astype(np.int64);u,i,j=np.unique(key,axis=0,return_index=True,return_inverse=True);j=j.ravel();A=np.zeros((len(u),3));B=np.zeros((len(u),3));cnt=np.bincount(j)
    for k_ in range(3):A[:,k_]=np.bincount(j,P[:,k_])/cnt;B[:,k_]=np.bincount(j,tint[:,k_])/cnt
    return A,j[T],B
def mark(f=D_+'blockmark.png'):
    """B 27 and an arrow, with a broad brush and not much paint"""
    from PIL import Image,ImageDraw,ImageFilter
    W,Hh=900,520;m=np.zeros((Hh,W),'f4');r=np.random.default_rng(5);L=[[(95,95),(88,420)],[(95,100),(205,108),(236,168),(196,236),(98,246)],[(98,246),(220,262),(252,338),(206,410),(90,418)],
        [(372,160),(420,100),(500,104),(528,170),(486,258),(380,402),(384,412),(556,404)],[(600,112),(770,102),(752,150),(660,420)]]
    for S in L:
        P=[];S=np.array(S,float)+r.normal(0,5,(len(S),2))
        for a,b in zip(S[:-1],S[1:]):
            n=max(2,int(np.hypot(*(b-a))/3))
            for t in np.linspace(0,1,n):P.append(a+(b-a)*t)
        P=np.array(P);k=15;P=np.stack([np.convolve(np.pad(P[:,i],k//2,mode='edge'),np.ones(k)/k,'valid') for i in(0,1)],1);n=len(P);im=Image.new('L',(W,Hh));d=ImageDraw.Draw(im)
        for i,(x,y) in enumerate(P):w=17+4*math.sin(i*.05)+r.normal()*.8;d.ellipse([x-w,y-w*.8,x+w,y+w*.8],fill=255)
        a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype('f4')/255;yy,xx=np.mgrid[0:Hh,0:W];streak=noise(np.stack([xx/60.,yy/7.,0*xx],-1),1.,31);dry=noise(np.stack([xx/9.,yy/9.,0*xx],-1),1.,32);m=np.maximum(m,a*np.clip(1.25-.95*sm(.55,.85,streak)-.8*sm(.62,.80,dry),0,1))
    for x,y0 in((300,330),(822,190)): # paint runs
        n=int(r.integers(60,110));yy=np.arange(n)
    Image.fromarray((m.clip(0,1)*255).astype('u1')).save(f);return f
def material():
    import bpy
    from mats import reg,REG,lin,M
    mark()
    @reg('sawnstone')
    def _(g,n):
        P=g.pos();t=g.sep(g.attr('tint').outputs[0]);chip,hole,front=t[0],t[1],t[2];p=g.sep(P);z=p[2]
        big=g.noise(P,1.9,4);bed=g.n('ShaderNodeCombineXYZ',{0:g.mul(p[0],1.1),1:g.mul(p[1],1.1),2:g.add(g.mul(z,15.),g.add(g.mul(p[0],1.9),g.mul(big,2.2)))}).outputs[0];b1=g.noise(bed,1.,4,.55);b2=g.noise(g.vm('MULTIPLY',bed,(2.,2.,4.6)),1.,3,.6)
        c=g.mix(g.rng(big,.34,.66),lin('C3B69E'),lin('B4A58B'));c=g.mix(g.rng(b1,.50,.66,0,.72),c,lin('A0875F'));c=g.mix(g.rng(b1,.46,.34,0,.45),c,lin('CFC5B2'));c=g.mix(g.rng(b2,.54,.66,0,.55),c,lin('947D5E'))
        rust=g.rng(g.noise(P,2.7,6,.62),.60,.74);c=g.mix(g.mul(rust,.42),c,lin('9A6B3E')) # iron in the stone
        gr=g.noise(P,430.,3,.75);g2=g.noise(P,95.,4,.7);c=g.mix(1.,c,g.mix(g.rng(gr,.30,.70),(.72,.71,.69),(1.22,1.21,1.20)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.rng(g2,.32,.68),(.90,.89,.87),(1.07,1.07,1.06)),'MULTIPLY')
        vo=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':75.});q=g.sep(vo.outputs['Color']);where=g.rng(g.noise(P,6.,3),.50,.66);pit=g.mul(g.rng(g.m('DIVIDE',vo.outputs['Distance'],g.add(g.mul(q[1],.9),.12)),.30,.12),g.m('GREATER_THAN',g.add(q[0],g.mul(where,.10)),.955));c=g.mix(g.mul(pit,.5),c,g.mix(1.,c,(.45,.41,.36),'MULTIPLY')) # a pore here and there, in some beds more
        c=g.mix(g.mul(chip,.55),c,g.mix(1.,c,(1.20,1.19,1.16),'MULTIPLY'));c=g.mix(g.mul(hole,.75),c,g.mix(1.,c,(.80,.80,.81),'MULTIPLY')) # fresh breaks are paler, stone powder in the holes is grey
        # sawn sides: the blade's arcs, a little darker where it stopped
        rh=g.n('ShaderNodeCombineXYZ',{0:g.mul(g.m('SQRT',g.add(g.mul(g.add(p[1],58.6),g.add(p[1],58.6)),g.mul(g.add(z,.9),g.add(z,.9)))),46.),1:0.,2:0.}).outputs[0];arc=g.noise(rh,1.,3,.7);c=g.mix(g.mul(g.m('SUBTRACT',1.,front),g.rng(arc,.50,.68,0,.40)),c,g.mix(1.,c,(.84,.82,.79),'MULTIPLY'))
        # number of the quarry
        yw=YAW;u=g.m('DIVIDE',g.add(p[0],-(C[0]-.62)),.40);v=g.m('DIVIDE',g.add(z,-(C[2]-.125)),.231);im=bpy.data.images.load(D_+'blockmark.png',check_existing=True);im.colorspace_settings.name='Non-Color';x=g.n('ShaderNodeTexImage',{0:g.n('ShaderNodeCombineXYZ',{0:u,1:v}).outputs[0]});x.image=im;x.extension='CLIP';a=g.mul(g.sep(x.outputs[0])[0],g.mul(front,g.rng(gr,.36,.50,.25,1.)));c=g.mix(g.mul(a,.86),c,lin('9E2B1C'))
        # splashed earth below, dust above
        sp=g.rng(g.add(z,g.mul(g.m('SUBTRACT',g.noise(P,11.,5,.7),.5),.16)),.395,.315);c=g.mix(g.mul(sp,.62),c,lin('8A7557'));c=g.mix(g.mul(g.rng(z,.700,.712),.5),c,lin('D2C7B2'))
        h=g.add(g.mul(gr,.0011),g.add(g.mul(g2,.0024),g.add(g.mul(pit,-.0022),g.mul(g.mul(arc,.0011),g.m('SUBTRACT',1.,front)))));g.set(Base_Color=c,Roughness=g.mix(a,(.90,)*3,(.62,)*3),Normal=g.bump(h,1.,1.));g.b.inputs['Specular IOR Level'].default_value=.3
def put():
    import bpy
    from views2 import link,mk
    from wallwin import arrays
    for m in [m for m in bpy.data.materials if m.name.split('.')[0]=='sawnstone']:bpy.data.materials.remove(m)
    material();col=bpy.data.collections['site'];n=0;lo,hi=C-[.82,.66,.225],C+[.82,.66,.225]
    for o in list(col.objects):
        if o.name.startswith('site|sawn|'):bpy.data.objects.remove(o);continue
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or o.data.materials[0].name.split('.')[0]!='stonenew':continue
        V,T,U,C_,oc,s=arrays(o);F=V[T];k=((F>lo)&(F<hi)).all((1,2))
        if not k.any():continue
        big=np.linalg.norm(np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]),axis=1)>1e-4;import collections
        # only the block itself, not the chips on top of it: pieces that hang together and are as long as the block
        idx=np.where(k)[0];u,j=np.unique(T[idx],return_inverse=True);j=j.reshape(-1,3);key=np.unique(np.round(V[u]*2000).astype(np.int64),axis=0,return_inverse=True)[1].ravel()[j]
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        m_=key.max()+1;_,lab=connected_components(coo_matrix((np.ones(len(key)*2),(np.r_[key[:,0],key[:,1]],np.r_[key[:,1],key[:,2]])),(m_,m_)),False);l=lab[key[:,0]];kill=np.zeros(len(T),bool)
        for c in np.unique(l):
            i=idx[l==c];e=np.ptp(V[T[i]].reshape(-1,3),axis=0)
            if e[0]>1.2 and e[1]>.9:kill[i]=True
        if not kill.any():continue
        n+=int(kill.sum());nm,mt=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill]
        if len(Q):w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C_[w],mt,s,oc[w]),col=col)
    V,T,t=build();link(mk('site|sawn|block',V.astype('f4'),T.astype('i4'),V[T][...,:2].reshape(-1,2).astype('f4'),t.astype('f4'),'sawnstone',2,None,38),col=col);print('block: old faces',n,'new',len(T),V.min(0).round(3),V.max(0).round(3))
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');V,T,t=build();print(len(V),len(T),V.min(0).round(3),V.max(0).round(3),t.mean(0).round(3));mark()
