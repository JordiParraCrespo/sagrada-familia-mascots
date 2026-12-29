# bakes sky and sun visibility per vertex, then writes compact geometry for the page
import numpy as np,pickle,json,math,time,base64,os,sys,cv2
from rays import scene
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
pi=math.pi;t0=time.time();HD='../assets/ph/hdr/'
SK=json.load(open(HD+'sky.json'))
src=open('mats.py').read();g={'math':math,'SK':SK,'np':np}
for l in src.split('\n'):
    if l.startswith(('SUNEL','SUNAZ','ROT')):exec(l,g)
EL,AZ,ROT=g['SUNEL'],g['SUNAZ'],g['ROT'];SD=np.array([math.cos(EL)*math.cos(AZ),math.cos(EL)*math.sin(AZ),math.sin(EL)])
hx=lambda h:np.array([(lambda x:x/12.92 if x<.04045 else((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)])
ALB={k:hx(v) for k,v in dict(carved='C9AE82',stonenew='D8C6A2',stoneold='A88D68',stonemid='C4AC84',statue='C2A67C',alab='DDD6C6',glass='2A3236',glassx='2A3A40',mW='DAD5C8',mC='B8A890',mR='A3352A',mO='C8702C',mY='D0A032',mG='5E8040',bronze='6A5233',dark='1A1714',steelW='D8D6D0',ceramic='E6E2D8',star='FFF3D0',rooft='8D6A4C',plank='A88A5E',galv='9DA2A5',steelY='D9A010',net='7E8E84',steelR='B5281C',rock='77705F',petal='E8B8C8',lily='4F6B2C',soil='6A6A38',dirt='A58D6A',paving='A39A8B',soilw='4A3A2C',concrete='A19C94',timber='A9804E',rope='B79A66',steelB='7A3B22',bag='C2B49A',logs='7A5C3C',lion='D2C09E',barrel='4A6A8A',lamp='2A2A2C',cable='222222',flag='D8A020',hoard='D8D8D4',steelBl='2F5E9E',steelK='1E1E1F',asphalt='43423E',walk='8E877C',wall='FFFFFF',wallt='F8F8F8',rooff='DDDDDD',cornice='FFFFFF',sheet='9A9A96',win='20282C',awning='FFFFFF',carp='FFFFFF',carg='101214',shop='6E655A',iron='1D1D1E',hills='5E6A44',sea='1E4258',felt='DE7A50',eye='0A0908',rubber='2A2826',haty='E5A50A',hato='DB4B12',hatw='E9E6DD',hatb='1F5FA8',hatg='3E7C3A',hivis='B9D21A',hiviso='F0641A',leather='7A5230',enamel='FFFFFF',coffee='2A1408',crust='C07A38',crumb='F0E2C0',ham='B85A50',appler='B03020',plastic='FFFFFF',blueprint='3A6090',woodnew='C8A472',cross_pein_hammer='6A5A4A',sledgehammer_01='6A5A4A',trowel_01='8A8A86',cement_bag='C2B49A',toolbox='A03028',hammerp='6A5A4A',trowelp='8A8A86',barrier='A8A49C').items()}
if os.path.exists('web/alb.json'):
    for k,v in json.load(open('web/alb.json')).items():ALB[k]=np.array(v)
TINTED={'wall','wallt','rooff','cornice','awning','carp','plastic','enamel','hoard','stonenew','stoneold','stonemid','carved','plank','petal','lily','flag','concrete'}
def vn(V,T):
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros_like(V,'f8')
    for j in range(3):
        for a in range(3):n[:,a]+=np.bincount(T[:,j],fn[:,a],len(V))
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
_G={}
def _j(a):
    lo,hi=a;P,N,S,ns=_G['P'][lo:hi],_G['N'][lo:hi],_G['S'],_G['ns'];r=np.random.default_rng(lo);n=len(P);up=np.where(np.abs(N[:,2:3])>.9,[[1.,0,0]],[[0,0,1.]]);X=np.cross(up,N);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Y=np.cross(N,X);ao=np.zeros(n);rot=r.random(n)*2*pi
    for i in range(ns):
        u=(i+r.random(n))/ns;ph=i*2.399963+rot;R=np.sqrt(u);d=X*(R*np.cos(ph))[:,None]+Y*(R*np.sin(ph))[:,None]+N*np.sqrt(1-u)[:,None];o=S.run(P,d.astype('f4'),query='OCCLUDED');ao+=np.where(o!=0,1.,0) # miss is reported as non-zero
    vs=np.zeros((n,len(_G['sd'])))
    for q,sd in enumerate(_G['sd']):
        for i in range(4):vs[:,q]+=(S.run(P,np.broadcast_to((sd+r.normal(size=3)*.006).astype('f4'),(n,3)).copy(),query='OCCLUDED')!=0)/4
    return ao/ns,vs
def bake(S,P,N,sd,ns=40):
    import multiprocessing as mp
    _G.update(P=P.astype('f4'),N=N.astype('f4'),S=S,ns=ns,sd=sd);J=[(i,min(i+40000,len(P))) for i in range(0,len(P),40000)]
    with mp.get_context('fork').Pool(4) as p:R=p.map(_j,J,chunksize=1)
    return np.concatenate([r[0] for r in R]),np.vstack([r[1] for r in R])
def _f(a):
    """sky and sun seen from random points on both sides of each face"""
    lo,hi,ns=a;V,T,S,sd=_G['fV'],_G['fT'][lo:hi],_G['S'],_G['sd'];r=np.random.default_rng(lo+ns);A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]];n=np.cross(B-A,C-A);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;m=len(T);ao=np.zeros((m,2));su=np.zeros((m,2,len(sd)))
    for i in range(ns):
        q=r.dirichlet((1,1,1),m);p=A*q[:,:1]+B*q[:,1:2]+C*q[:,2:];d=r.normal(size=(m,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
        for k,sg in enumerate((1,-1)):
            c=n*sg+d*.999;c/=np.linalg.norm(c,axis=1,keepdims=True)+1e-9;P=(p+n*sg*_G['eps']).astype('f4');ao[:,k]+=S.run(P,c.astype('f4'),query='OCCLUDED')!=0
            if i<4:
                for j,s_ in enumerate(sd):su[:,k,j]+=((n@s_)*sg>0)&(S.run(P,np.broadcast_to(s_.astype('f4'),P.shape).copy(),query='OCCLUDED')!=0)
    return ao/ns,su/min(4,ns)
def fbake(S,V,T,sd,ns,eps=.035):
    import multiprocessing as mp
    _G.update(fV=V,fT=T,S=S,sd=sd,eps=eps);J=[(i,min(i+40000,len(T)),ns) for i in range(0,len(T),40000)]
    with mp.get_context('fork').Pool(4) as p:R=p.map(_f,J,chunksize=1)
    return np.concatenate([r[0] for r in R]),np.concatenate([r[1] for r in R])
def light(S,V,T,sd,ns=24,eps=.035,drop=True):
    """per vertex: normal on the open side, sky share, sun share; plus a mask of faces that anything can see"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    ao,su=fbake(S,V,T,sd,ns,eps);k=ao.sum(1)+su.sum((1,2))>0;c=np.where(~k)[0]
    if drop and len(c):x,y=fbake(S,V,T[c],sd,160,eps);k[c[x.sum(1)+y.sum((1,2))>0]]=True
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);ar=np.linalg.norm(fn,axis=1)*.5+1e-9;nv=len(V);_,L=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(nv,)*2),directed=False)
    g=np.bincount(L[T[:,0]],ar*(ao[:,1]-ao[:,0]+.3*(su[:,1]-su[:,0]).mean(1)),L.max()+1);f=np.where(g>0,1,0)[L[T[:,0]]];i=np.arange(len(T));fa=ao[i,f];fs=su[i,f]
    W=np.bincount(T.ravel(),np.repeat(ar,3),nv)+1e-12;va=np.bincount(T.ravel(),np.repeat(ar*fa,3),nv)/W;vs=np.stack([np.bincount(T.ravel(),np.repeat(ar*fs[:,j],3),nv)/W for j in range(len(sd))],1)
    N=vn(V,T);sg=np.where(g>0,-1.,1.)[L];N=N*sg[:,None];a2,s2=bake(S,V+N*eps,N,sd,ns);t=np.clip(a2/.04,0,1)*.5;va=np.maximum(va*(1-t)+a2*t,.7*va);vs=vs*(1-t[:,None])+s2*t[:,None]
    return N,va,vs,k
def srgb(x):x=np.clip(x,0,1);return np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def morton(C,lo,ex):
    q=np.clip((C-lo)/ex*1023,0,1023).astype(np.uint64);k=np.zeros(len(C),np.uint64)
    for b in range(10):
        for a in range(3):k|=((q[:,a]>>np.uint64(b))&np.uint64(1))<<np.uint64(3*b+a)
    return k
def b64(a):return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def planes(x):x=np.asarray(x).astype(np.uint16);d=np.diff(x,prepend=np.uint16(0)).astype(np.uint16);return np.concatenate([(d&255).astype('u1'),(d>>8).astype('u1')])
def d8(x):return np.diff(np.asarray(x,'u1'),prepend=np.uint8(0)).astype('u1')
def chunks(V,T,rgba,bone=None,nor=None,lim=60000):
    """spatially sorted pieces with 16-bit indices; vertices in order of first use"""
    # ground that reaches far out goes into pieces of its own: positions are rounded to 1/65535 of a piece's size
    reach=np.abs(V[T][...,:2]).max((1,2))
    for r in (700,150):
        far=reach>r
        if far.any() and not far.all():
            a,b=np.unique(T[far]),np.unique(T[~far]);l=V[a].min(0);x=np.maximum(V[a].max(0)-l,1e-4);c=np.intersect1d(a,b);V=V.copy();V[c]=l+np.round((V[c]-l)/x*65535)/65535*x # where two pieces meet both use the coarser position, or gaps would open
            return chunks(V,T[~far],rgba,bone,nor,lim)+chunks(V,T[far],rgba,bone,nor,lim)
    C=V[T].mean(1);lo=C.min(0);T=T[np.argsort(morton(C,lo,(C.max(0)-lo).max()+1e-6),kind='stable')];out=[];s=0
    while s<len(T):
        e=min(len(T),s+110000)
        while True:
            f=T[s:e].ravel();u,fi,inv=np.unique(f,return_index=True,return_inverse=True)
            if len(u)<=lim:break
            e=s+int((e-s)*.92*lim/len(u))
        o=np.argsort(fi);rk=np.empty_like(o);rk[o]=np.arange(len(o));idx=rk[inv];vs=u[o];P=V[vs];l=P.min(0);x=np.maximum(P.max(0)-l,1e-4);q=np.round((P-l)/x*65535).astype(np.uint16)
        hw=np.maximum.accumulate(np.r_[-1,idx[:-1]])+1;code=(hw-idx).astype(np.uint16)
        v=[planes(q[:,a]) for a in range(3)]+[d8(rgba[vs,a]) for a in range(4)]
        if bone is not None:v.append(planes(bone[vs]))
        if nor is not None:v+=[d8((nor[vs,a]*127).round().astype('i1').view('u1')) for a in range(3)]
        out.append(dict(n=len(vs),t=e-s,lo=[round(float(a),4) for a in l],s=[round(float(a),5) for a in x],v=b64(np.concatenate(v)),i=b64(np.concatenate([(code&255).astype('u1'),(code>>8).astype('u1')]))));s=e
    return out
def dump(f,recs):
    s='[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in recs)+'\n]\n';open('web/out/'+f,'w').write(s);return len(s)
def col(m,C):
    a=np.broadcast_to(ALB[m],(len(C),3));return a*C if m in TINTED else a
def pack(lin,ao,vis):return np.c_[(srgb(lin)*255).round(),(np.round(ao*31).astype(int)<<3)|np.round(vis*7).astype(int)].astype('u1')
if __name__=='__main__':
    os.makedirs('web/out',exist_ok=True);L,TR=pickle.load(open('web/s_static.pkl','rb'));K,M,PIV=pickle.load(open('web/s_crew.pkl','rb'));R,TB=pickle.load(open('web/r_city.pkl','rb'));lay=pickle.load(open('g_city_layout.pkl','rb'));G=dict(static=0,craneA=1,craneB=2,craneC=3)
    miss={a[2] for a in L}|{a[0] for a in K}|{b[0] for q in R.values() for b in q};print('no colour for',miss-set(ALB)-{'water'})
    S1=[];B1=[]
    for tag,gr,m,V,T,C in L:
        if m=='water':W=(V,T);continue
        (S1 if G.get(gr,0)==0 else B1).append((V,T,col(m,C),G.get(gr,0),m))
    for m,V,T,C,b in K:B1.append((V,T,col(m,C),b,m))
    # ground: fine near the site, coarse beyond
    gx=np.unique(np.r_[np.linspace(-2750,-300,8),np.arange(-300,281,7),np.linspace(280,5200,14)]);gy=np.unique(np.r_[np.linspace(-5200,-330,14),np.arange(-330,281,7),np.linspace(280,5200,14)]);X,Y=np.meshgrid(gx,gy,indexing='ij');n,k=X.shape;I=np.arange(n*k).reshape(n,k);a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];AV=np.stack([X,Y,0*X],-1).reshape(-1,3);AT=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);far=[]
    from web3 import deci
    for m,V,T,C in R['static']:
        if m=='asphalt':S1.append((AV,AT,col(m,np.ones_like(AV)),0,m))
        elif m=='sea':v=np.array([[-46000,-46000,-2.],[-2740,-46000,-2],[-2740,46000,-2],[-46000,46000,-2]]);far.append((v,np.array([[0,1,2],[0,2,3]]),col(m,np.ones((4,3))),0,m))
        elif m=='hills':V,T,C=deci(V,T,C,7000,q=.1);far.append((V,T,col(m,C),0,m))
        else:far.append((V,T,col(m,C),0,m))
    near=[]
    def blk(k,v,x,y,t):c,s=math.cos(t*pi/2),math.sin(t*pi/2);Q=np.array([[c,-s,0],[s,c,0],[0,0,1]]);return [(b[1]@Q.T+[x,y,0],b[2]) for b in R['blk%s%d'%(k,v)]]
    for q in lay:
        if math.hypot(q[2]+20,q[3])<560:near+=blk(*q)
    SC=scene([(a[0],a[1]) for a in S1+B1]+near)[0];print('scene',round(time.time()-t0,1))
    def merge(A):
        o=0;Vs,Ts,Cs,Bs,Ms=[],[],[],[],[]
        for V,T,C,b,m in A:Vs.append(V);Ts.append(T+o);Cs.append(C);Bs.append(np.full(len(V),b,'i4'));Ms+=[m]*len(V);o+=len(V)
        return np.vstack(Vs).astype('f8'),np.vstack(Ts),np.vstack(Cs),np.concatenate(Bs),np.array(Ms)
    man={'files':{}}
    for name,A,bone in(('stone',S1,False),('crew',B1,True)):
        V,T,C,B,Ms=merge(A);N,ao,vs,kp=light(SC,V,T,[SD]);T=T[kp];print(name,'hidden faces dropped',int((~kp).sum()));uq,iv=np.unique(T,return_inverse=True);T=iv.reshape(-1,3).astype('i4');V,N,C,B,Ms,ao,vs=V[uq],N[uq],C[uq],B[uq],Ms[uq],ao[uq],vs[uq];rgba=pack(C,ao,vs[:,0]);ch=chunks(V,T,rgba,B if bone else None,N if bone else None);np.savez('web/b_%s.npz'%name,V=V.astype('f4'),T=T.astype('i4'),C=C.astype('f4'),N=N.astype('f4'),ao=ao.astype('f4'),vis=vs[:,0].astype('f4'),B=B,M=Ms.astype('U20'))
        k=max(1,round(len(T)/420000));P=[ch[i::1] for i in[0]][0];sz=np.cumsum([c['t'] for c in P]);cut=[int(np.searchsorted(sz,sz[-1]*(i+1)/k)) for i in range(k)];s=0
        for i,e in enumerate(cut):f=f'{name}{i+1}.json' if k>1 else f'{name}.json';man['files'][f]=dump(f,P[s:e+1]);s=e+1
        print(name,len(T),'tris',len(V),'verts',len(ch),'pieces',round(time.time()-t0,1))
    # city: block variants with sun visibility for the four orientations
    recs=[];r=np.random.default_rng(3)
    for g_ in sorted(k for k in R if k!='static'):
        V,T,C,B,_=merge([(b[1],b[2],col(b[0],b[3]),0,b[0]) for b in R[g_]]);sn=[]
        for i in(-1,0,1):
            for j in(-1,0,1):
                if (i,j)!=(0,0):sn+=blk('M',int(r.integers(6)),i*133.,j*133.,int(r.integers(4)))
        S=scene([(V,T)]+sn+[(np.array([[-300,-300,0],[300,-300,0],[300,300,0],[-300,300,0.]]),np.array([[0,1,2],[0,2,3]]))])[0];sd=[np.array([[math.cos(t*pi/2),math.sin(t*pi/2),0],[-math.sin(t*pi/2),math.cos(t*pi/2),0],[0,0,1]])@SD for t in range(4)];N,ao,vs,_=light(S,V,T,sd,16,.04,False);bits=sum((vs[:,t]>.5).astype(int)<<t for t in range(4));rgba=np.c_[(srgb(C)*255).round(),(np.round(ao*15).astype(int)<<4)|bits].astype('u1');c,=chunks(V,T,rgba);c['k']=g_[3:];recs.append(c)
    man['files']['blocks.json']=dump('blocks.json',recs);V,T,C,B,_=merge(far);pd,=chunks(W[0].astype('f8'),W[1],np.zeros((len(W[0]),4),'u1'));pd['k']='pond';man['files']['far.json']=dump('far.json',chunks(V,T,pack(C,np.ones(len(V))*.8,np.ones(len(V))))+[pd]);print('city',round(time.time()-t0,1))
    # light: second-order harmonics of the sunless sky, sun colour, airlight by azimuth, tone table
    b=cv2.imread(HD+'sky_nosun_2k.hdr',-1)[...,::-1].astype('f8');h,w=b.shape[:2];y,x=np.mgrid[0:h,0:w];th=(y+.5)/h*pi;ph=(x+.5)/w*2*pi
    np.savez('web/sky_tmp.npz',b=b.astype('f4'));man['sun']=[float(x) for x in SD];man['_']='';json.dump(dict(man=man,mas=M,piv=PIV),open('web/man_geo.json','w'));print({k:round(v/1e6,2) for k,v in man['files'].items()},'MB',round(time.time()-t0,1),'s')
