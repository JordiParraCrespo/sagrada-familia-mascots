"""debris nets as they hang on real scaffolds: laced to the tubes at every lift, the wind bellies the cloth between the laces (a skin held in points, solved, not drawn), puckers run out from each lace,
the free edges give way, here and there a corner has come loose; and one sees through the cloth, the more so the squarer one looks at it.
panels(): the twelve of the scene (nets_raw.npz, asknets.py);   put(): the renderer's scene;   web(), old(): the page"""
import os,math,numpy as np
D_='./';LIFT=2.2;BAY=2.3
def panels():
    z=np.load(D_+'nets_raw.npz');V,F=z['V'].astype('f8'),z['F'];from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    n,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),len(V))),False);out=[]
    for k in range(n):
        q=np.where(l==k)[0];assert (np.diff(q)==1).all();P=V[q];z_=P[:,2];nz=int(np.argmax(np.diff(z_)<-2.))+1;ns=len(P)//nz;assert ns*nz==len(P),(k,len(P),nz);G=P.reshape(ns,nz,3);a,b=G[0,0],G[-1,0];u=b-a;u[2]=0;W=np.linalg.norm(u);u/=W;H=G[0,-1,2]-a[2]
        o=np.array([u[1],-u[0],0]);m=G.reshape(-1,3).mean(0);o*=np.sign((m-a)@o) or 1;o*=-1 if k in(0,4) else 1 # it billows outwards: away from the tubes it is tied to (asknets2.py)
        base=a-o*0.;off=(G.reshape(-1,3)-a)@o;out.append(dict(a=base-o*(np.percentile(off,50)-.11)*0,u=u,o=o,W=W,H=H,k=k,n=(ns-1)//9,off=(round(float(off.min()),2),round(float(np.median(off)),2),round(float(off.max()),2))))
    return out
LOOSE={0:(0,0),5:(1,0),8:(1,0),9:(0,0),6:(1,1)} # panel -> the corner that has come undone (side, top)
def shape(p,res=16,seed=5):
    """a grid (ns,nz,3) and (s,z) of its points"""
    from scipy.sparse import coo_matrix,diags;from scipy.sparse.linalg import spsolve
    r=np.random.default_rng(seed*100+p['k']);W,H=p['W'],p['H'];ns,nz=int(round(W*res))+1,int(round(H*res))+1;s,z=np.linspace(0,W,ns),np.linspace(0,H,nz);S,Z=np.meshgrid(s,z,indexing='ij');h=1./res
    rows=[j*LIFT for j in range(int(H/LIFT)+1)]+[H-.02];rows=[q for i,q in enumerate(rows) if i==0 or q-rows[i-1]>.35];ties=[]
    for q in rows:
        x=0.;edge=q in(rows[0],rows[-1])
        for b in range(p['n']+1):
            c=b*W/p['n'];ties.append((c,q))
            if b<p['n']:
                m=3 if edge else r.integers(2,4)
                for f in range(1,m):ties.append((c+W/p['n']*(f/m+r.uniform(-.07,.07)),q+r.uniform(-.02,.02)))
    for q in np.arange(LIFT/2,H,LIFT):ties+=[(0,q+r.uniform(-.2,.2)),(W,q+r.uniform(-.2,.2))] # and halfway up the uprights at either side
    ties=np.array(ties)
    if p['k'] in LOOSE:cx,cz=LOOSE[p['k']];d=np.hypot(ties[:,0]-cx*W,ties[:,1]-cz*H);ties=ties[d>1.55]
    ti=np.clip(np.round(ties[:,0]/W*(ns-1)).astype(int),0,ns-1);tj=np.clip(np.round(ties[:,1]/H*(nz-1)).astype(int),0,nz-1);N=ns*nz;id_=np.arange(N).reshape(ns,nz);held=np.zeros(N,bool);held[id_[ti,tj]]=True
    E=np.vstack([np.c_[id_[:-1].ravel(),id_[1:].ravel()],np.c_[id_[:,:-1].ravel(),id_[:,1:].ravel()]]);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(N,N)).tocsr();L=diags(np.asarray(A.sum(1)).ravel())-A
    def field(k,sx,sz):
        a=r.normal(size=(int(W/sx)+3,int(H/sz)+3));from scipy.ndimage import map_coordinates;return map_coordinates(a,[S/sx+.7,Z/sz+.7],order=3,mode='nearest')
    wind=(1.+.55*field(0,1.6,2.4))*.42+.10;fr=np.where(~held)[0];d=np.zeros(N);d[fr]=spsolve((L[fr][:,fr]).tocsc(),(wind.ravel()*h*h)[fr]);d=d.reshape(ns,nz)
    d*=r.uniform(.17,.24)/np.percentile(d,85);d=np.where(d>.25,.25+.5*np.tanh((d-.25)/.5),d) # stretched cloth does not give for ever; where it is loose it flaps
    from scipy.spatial import cKDTree
    K=cKDTree(np.c_[s[ti],z[tj]]);D,J=K.query(np.c_[S.ravel(),Z.ravel()]);D=D.reshape(ns,nz);J=J.reshape(ns,nz);th=np.arctan2(Z-z[tj][J],S-s[ti][J]);ph=r.uniform(0,6.28,len(ti));kk=r.integers(5,9,len(ti));am=r.uniform(.4,1.,len(ti))
    pk=np.cos(th*kk[J]+ph[J]+2.*np.sin(th*2+ph[J]))*am[J]*np.minimum(D/.10,1.)*np.exp(-D/.26)*.022 # puckers round the laces
    free=1-np.exp(-(D/.55)**2);x=S+.16*field(1,.9,1.1);fold=np.zeros_like(S)
    for f,a in((.85,.030),(1.55,.019),(2.9,.009)):fold+=a*np.abs(np.sin(np.pi*(x*f+.45*field(2,1.3,3.0)+r.uniform(0,9)))) # hanging folds, none like its neighbour
    d=d+pk+(fold-.03)*free*(.55+.45*np.clip(field(3,1.2,1.9),-1,1));d+=.010*field(4,.33,.42)*free
    g=lambda x,y:np.exp(-np.maximum(x,0)/y);cr=1-np.exp(-(D/.45)**2);e1,e2=1+.6*np.clip(field(9,9.,.9),-1.2,1.2),1+.6*np.clip(field(9,.9,9.),-1.2,1.2);ds=.060*cr*(g(S,.30)-g(W-S,.30))*e1;dz=(-.055*cr*g(H-Z,.35)+.040*cr*g(Z,.35))*e2-.02*cr
    P=p['a']+p['u']*(S+ds)[...,None]+p['o']*d[...,None]+np.array([0,0,1.])*(Z+dz)[...,None];return P,S,Z,np.c_[s[ti],z[tj]]
def mesh(p,res):
    P,S,Z,ties=shape(p,res);ns,nz=S.shape;i=np.arange(ns*nz).reshape(ns,nz);a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();F=np.vstack([np.c_[a,b,c],np.c_[a,c,d]]);uv=np.stack([S+p['k']*20.,Z],-1).reshape(-1,2);e=np.minimum(np.minimum(S,p['W']-S),np.minimum(Z,p['H']-Z)).reshape(-1);return P.reshape(-1,3),F,uv,e,ties
def coarse(p):
    """for the page: the same surface on a grid of a third of the fineness"""
    P,S,Z,_=shape(p,15);i,j=(np.unique(np.r_[np.arange(0,n,5),n-1]) for n in S.shape);P=P[np.ix_(i,j)];n,m=P.shape[:2];q=np.arange(n*m).reshape(n,m);a,b,c,d=q[:-1,:-1].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(),q[:-1,1:].ravel();return P.reshape(-1,3),np.vstack([np.c_[a,b,c],np.c_[a,c,d]])
def laces():
    """short loops of cord, from the cloth round the tube behind it"""
    A,B=[],[]
    for p in panels():
        _,S,Z,t=shape(p,4)
        for s,z in t:
            c=p['a']+p['u']*s+np.array([0,0,z]);w=p['u']*.035
            for q in(-1,1):A.append(c+w*q+p['o']*.012);B.append(c+w*q*.5-p['o']*.14)
            A.append(c-w+p['o']*.014);B.append(c+w+p['o']*.014)
    return np.array(A),np.array(B)
def sticks(A,B,r,n=5):
    d=B-A;d/=np.linalg.norm(d,axis=1,keepdims=True);h=np.where(np.abs(d[:,2:])>.8,[[1.,0,0]],[[0,0,1.]]);u=np.cross(d,h);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(d,u);a=np.arange(n)*2*np.pi/n;R=(u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None])*r;V=np.concatenate([A[:,None]+R,B[:,None]+R],1);k=np.arange(n);q=(k+1)%n;F=np.vstack([np.c_[k,q,q+n],np.c_[k,q+n,k+n]]);return V.reshape(-1,3),(F[None]+np.arange(len(A))[:,None,None]*2*n).reshape(-1,3)
def material():
    """gen5's shade cloth, but one sees through it"""
    import bpy
    for m in bpy.data.materials:
        if m.name.split('.')[0]!='net' or not m.use_nodes:continue
        t=m.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');mx=next(n for n in t.nodes if n.type=='MIX_SHADER' and n.inputs[1].links and n.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT');f=mx.inputs[0];g_=o.inputs['Surface'].links[0].from_node
        if g_.type=='GROUP':t.links.new(mx.outputs[0],g_.inputs['S']) # the haze lies over it
        for n in [n for n in t.nodes if n.name.startswith('see_')]:t.nodes.remove(n)
        def N(k,name,**a):
            n=t.nodes.new(k);n.name='see_'+name
            for q,v in a.items():setattr(n,q,v)
            return n
        l=N('ShaderNodeLayerWeight','l');l.inputs['Blend'].default_value=.5;c=N('ShaderNodeMath','c',operation='SUBTRACT');c.inputs[0].default_value=1.;t.links.new(l.outputs['Facing'],c.inputs[1]);c2=N('ShaderNodeMath','c2',operation='MAXIMUM');c2.inputs[1].default_value=.14;t.links.new(c.outputs[0],c2.inputs[0]);i=N('ShaderNodeMath','i',operation='DIVIDE');i.inputs[0].default_value=1.;t.links.new(c2.outputs[0],i.inputs[1])
        at=N('ShaderNodeAttribute','a',attribute_name='tint');sp=N('ShaderNodeSeparateColor','s');t.links.new(at.outputs['Color'],sp.inputs[0]);b=N('ShaderNodeMath','b',operation='POWER');t.links.new(sp.outputs[0],b.inputs[0]);t.links.new(i.outputs[0],b.inputs[1]);q=N('ShaderNodeMath','q',operation='SUBTRACT');q.inputs[0].default_value=1.;t.links.new(b.outputs[0],q.inputs[1]);t.links.new(q.outputs[0],f);print('see-through',m.name,m.users)
def put():
    import bpy
    from mats import mk,link,M
    old=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('site|laces') or o.name=='site|static|net')];col=bpy.data.collections['site'];V,F,U,C=[],[],[],[];o_=0
    import importlib,gen5;importlib.reload(gen5);gen5.materials()
    for m in [m for m in bpy.data.materials if m.name.split('.')[0]=='net']:m.name='was_net'
    for o in old:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    for p in panels():
        v,f,uv,e,_=mesh(p,16);hem=(e<.075);k=np.where(hem,.06,.47);sm=np.abs((uv[:,0]-p['k']*20.)%2.5-1.25);k=np.where(np.abs(sm-1.25)<.06,.16,k);V.append(v);F.append(f+o_);U.append(uv[f].reshape(-1,2));C.append(np.stack([k]*3,1));o_+=len(v) # tint: how much light goes straight through
    V,F,U,C=np.vstack(V),np.vstack(F),np.vstack(U),np.vstack(C);me=mk('site|static|net',V.astype('f4'),F.astype('i4'),U.astype('f4'),C.astype('f4'),'net',1,None);me['g3']=1;link(me,col=col);material();A,B=laces()
    v,t=sticks(A,B,.0035);link(mk('site|laces',v.astype('f4'),t.astype('i4'),None,np.tile([.5,.5,.5],(len(v),1)).astype('f4'),'cable',1,None),col=col);print('nets hung anew: faces',len(F),'laces',len(A))
def web():
    from web7 import vn
    V,T=[],[];o=0
    for p in panels():v,f=coarse(p);V.append(v);T.append(f+o);o+=len(v)
    V,T=np.vstack(V),np.vstack(T);return V,T,np.tile([.17,.30,.22],(len(V),1)),vn(V,T),np.zeros(len(V)),np.array(['net']*len(V))
def old(A,Q=None):
    """the page's faces of the nets as they were: thin green cloth in front of the scaffold"""
    A=np.asarray(A,float);k=np.zeros(len(A),bool)
    for p in panels():
        q=A-p['a'];s,d,z=q@p['u'],q@p['o'],q[...,2];k|=((s>-.25)&(s<p['W']+.25)&(z>-.2)&(z<p['H']+.25)&(d>-.10)&(d<.55)).all(1)
    if Q is not None:c=np.asarray(Q)[...,:3].astype(float).mean(1);k&=c[:,1]>c[:,0]*1.06
    return k
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');import time;t=time.time()
    for p in panels():print(p['k'],'corner',p['a'].round(2).tolist(),'along',p['u'].round(2).tolist(),'out',p['o'].round(2).tolist(),'W %.2f H %.2f'%(p['W'],p['H']),'offsets',p['off'])
    P,S,Z,ti=shape(panels()[10],16);d=(P-panels()[10]['a'])@panels()[10]['o'];print('belly',np.percentile(d,[0,5,50,95,100]).round(3),'laces',len(ti),round(time.time()-t,1),'s');v,f,_,_,_=(np.vstack([x]) if 0 else x for x in(*web()[:2],0,0,0));print('page faces',len(f))
