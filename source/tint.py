# teaches the plain lighting of the page what the photographs show: per surface, how far its simple colour is from the rendered one
import numpy as np,json,math,sys,time,base64,os,pickle,cv2
sys.path.insert(0,'.')
from heal import *
from rays import scene
from web7 import chunks,dump,pack,srgb,b64
from cast import lit
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
t0=time.time();man=json.load(open('web/out/scene.json'));SH=np.array(man['sh']);SUN=np.array(man['sun']);SE=np.array(man['sunE']);BETA=man['beta'];AIR=np.array(man['air'])
def sky(n):x,y,z=n.T;b=np.stack([np.ones_like(x),y,z,x,x*y,y*z,3*z*z-1,x*z,x*x-y*y],1);return np.maximum(b@SH,0)
def light(n,ao,vis):return sky(n)*ao[:,None]+SE*(np.maximum(n@SUN,0)*vis+.022+.03*(1-np.exp(-ao/.06)))[:,None] # as in shaders.js
def lin(s):return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
class Plate:
    def __init__(s,n,S):
        s.n=n;s.c=Cam(**PL[n]);L,Dt=read('p_%s.exr'%n);Dw=depth(S,s.c);up,dz=flat(Dw,s.c);ok,eg=masks(Dt,Dw,1.,up,dz,np.zeros(Dw.shape,'f4'));ok[(eg>0)|rim(Dw,n[:3]=='mas')|slit(S,s.c,Dw)]=0;s.D=Dw;s.ok=ok.astype('f4');L=np.nan_to_num(L).clip(0,40);A=L*s.ok[...,None];W=s.ok.copy();s.py=[]
        for k in range(6):s.py.append((A,W));A=cv2.pyrDown(A);W=cv2.pyrDown(W)
    def see(s,P,n,size):
        """radiance (without haze) of small surfaces at P, and how far to trust it"""
        c=s.c;v=P-c.p;x,y,z=c.proj(P);h,w=s.D.shape;xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);i=np.where((z>.3)&(xi>=2)&(yi>=2)&(xi<w-2)&(yi<h-2))[0];D=s.D[yi[i],xi[i]];g=np.isfinite(D)&(np.abs(D-z[i])<.10+.004*z[i]);i=i[g];r=np.linalg.norm(v[i],axis=1);ct=np.abs((v[i]*n[i]).sum(1))/r;px=size[i]*c.f/z[i]*np.sqrt(np.maximum(ct,.02));g=(ct>.08)&(px>.8);i,r,ct,px=i[g],r[g],ct[g],px[g]
        lv=np.clip(np.floor(np.log2(np.maximum(px*.45,1))),0,5).astype(int);col=np.zeros((len(i),3));wt=np.zeros(len(i))
        for k in range(6):
            q=np.where(lv==k)[0]
            if len(q):A,W=s.py[k];a=np.clip((y[i[q]]/2**k).astype(int),0,W.shape[0]-1);b=np.clip((x[i[q]]/2**k).astype(int),0,W.shape[1]-1);wt[q]=W[a,b];col[q]=A[a,b]/np.maximum(W[a,b],1e-4)[:,None]
        d=v[i];f=1-np.exp(-r*np.exp(-np.maximum(P[i,2],0)/420)*BETA);az=(np.arctan2(d[:,1],d[:,0])/(2*np.pi)%1)*len(AIR);air=AIR[az.astype(int)%len(AIR)];rad=(col-air*f[:,None])/np.maximum(1-f,.2)[:,None]
        w=np.where(wt>.55,np.minimum(px,24)*ct*(1-f)**2,0);g=(w>0)&(rad.min(1)>1e-4);return i[g],rad[g],w[g]
def faces(V,T,rgb,ao,vis):
    A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]];n=np.cross(B-A,C-A);l=np.linalg.norm(n,axis=1);return (A+B+C)/3,n/(l[:,None]+1e-12),np.sqrt(l*.5),rgb[T].mean(1),ao[T].mean(1),vis[T].mean(1)
def ratio(plates,P,n,size,alb,ao,vis,R,W,low=None,S=None):
    for p in plates:
        i,rad,w=p.see(P,n,size)
        if S is not None and len(i): # a face just under another, such as the fur below a vest, is not what the photograph shows
            d=p.c.p-P[i];L=np.linalg.norm(d,axis=1);d/=L[:,None];m=n[i]*np.sign((n[i]*d).sum(1))[:,None];h=S.run((P[i]+m*.003+d*(.002+L*2e-5)[:,None]).astype('f4'),d.astype('f4'),output=1);k=(h['primID']<0)|(h['tfar']>L*.98);i,rad,w=i[k],rad[k],w[k]
        if low is not None and p.c.p[2]>40:k=~low[i];i,rad,w=i[k],rad[k],w[k] # from high up the crowns of the trees hide this ground
        if not len(i):continue
        m=n[i]*np.where(((p.c.p-P[i])*n[i]).sum(1)<0,-1,1)[:,None];h=(m[:,2]>.35)&((P[i,:2]**2).sum(1)>9e6);m=np.where(h[:,None],m*[.2,.2,1],m);m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9;r=np.log(np.maximum(rad,1e-5)/np.maximum(alb[i]*light(m,ao[i],vis[i]),1e-6)).clip(-4.5,1.3);np.add.at(R,i,r*w[:,None]);np.add.at(W,i,w)
PAINT=['steelY','steelR','steelB','steelW','steelBl','steelK','galv','plank','timber','ceramic','hoard'] # thin parts, which photographs mix with what is behind them: only the best views of them count
def usual(q,wi,shade,i,s,med,ok):
    """the usual value of a material, separately for each depth of shade, in the sun and out of it"""
    o=np.tile(med,(len(i),1))
    if shade is None:return o
    u=np.minimum(np.ceil(wi/20),20).astype(int);l=np.digitize(shade[i,0]/8,[.04,.1,.2,.35,.6])*2+(shade[i,1]>2)
    for k in np.unique(l):
        g=(l[s]==k)&ok
        if g.sum()>=30:o[l==k]=[np.median(np.repeat(q[g,a],u[g])) for a in range(3)]
    return o
def spread(V,T,mat,R,W,w0=6.,reach=6.,hue=None,shade=None):
    """faces -> vertices -> neighbours of the same material; what no photograph shows gets the usual value of its material"""
    nv=len(V);w=np.bincount(T.ravel(),np.repeat(W,3),nv);r=np.stack([np.bincount(T.ravel(),np.repeat(R[:,a],3),nv) for a in range(3)],1);out=np.zeros((nv,3));rep={};Q=V if shade is None else np.c_[V,shade] # near means near by, and in the same kind of light
    for m in np.unique(mat):
        i=np.where(mat==m)[0];s=w[i]>0
        if s.sum()<30:rep[m]=None;continue
        q=r[i[s]]/w[i[s]][:,None];wi=w[i[s]];g=wi>=(np.quantile(wi,.6) if m in PAINT else 0);med=np.array([np.median(np.repeat(q[g,a],np.minimum(np.ceil(wi[g]/20),20).astype(int))) for a in range(3)]);rep[m]=(np.exp(med).round(2).tolist(),round(float(s.mean()),2));mid=usual(q,wi,shade,i,s,med,g);K=cKDTree(Q[i[s]]);k=min(20,s.sum());d,j=K.query(Q[i],k=k,workers=2);sg=np.maximum(d[:,min(7,k-1)],.05);g=np.exp(-.5*(d/sg[:,None])**2)*np.exp(-d/reach);ww=w[i[s]][j]*g;rr=(r[i[s]]/w[i[s]][:,None])[j];out[i]=((ww[...,None]*rr).sum(1)+w0*mid)/(ww.sum(1)+w0)[:,None]
        if hue is not None:d=out[i]-mid;l=(d@[.35,.5,.15])[:,None];q=hue[i][:,None];out[i]=mid+l+np.clip(d-l,-q,q) # brightness follows the photographs freely, the hue of a material only a little: near a border they show some of the neighbour
    return out,rep
def unpack(rec):
    n_,t_=rec['n'],rec['t'];v=np.frombuffer(base64.b64decode(rec['v']),'u1').copy();dw=lambda o:np.cumsum(v[o:o+n_].astype(np.uint16)+(v[o+n_:o+2*n_].astype(np.uint16)<<8)).astype(np.uint16);pos=np.stack([dw(2*n_*a) for a in range(3)],1)/65535.*np.array(rec['s'])+np.array(rec['lo']);o=6*n_;tone=np.stack([np.cumsum(v[o+a*n_:o+(a+1)*n_]).astype('u1') for a in range(4)],1);ib=np.frombuffer(base64.b64decode(rec['i']),'u1');cd=ib[:3*t_].astype(int)+(ib[3*t_:].astype(int)<<8);top=np.r_[0,np.cumsum(cd==0)[:-1]];return v,pos,tone,(top-cd).reshape(-1,3)
def retone(rec,v,n_,rgb,flag=None):
    new=(srgb(np.clip(rgb,0,1))*255).round().astype('u1');o=6*n_
    if flag is not None:new[:,2]=(new[:,2]&254)|flag
    for a in range(3):v[o+a*n_:o+(a+1)*n_]=np.diff(new[:,a],prepend=np.uint8(0)).astype('u1')
    rec['v']=b64(v)
if __name__=='__main__':
    S=webscene();have=[f[2:-4] for f in sorted(os.listdir('.')) if f.startswith('p_') and f.endswith('.exr') and f[2:-4] in PL and f[2:-4] not in('heroW','lawn') and time.time()-os.path.getmtime(f)>8];plates=[Plate(n,S) for n in have];print(len(plates),'photographs',round(time.time()-t0,1));A={}
    for name in('stone','crew'):
        z=np.load('web/b_%s.npz'%name);V,T,C,N,ao,vis,B,M=[z[k] for k in('V','T','C','N','ao','vis','B','M')];V=V.astype('f8');C=C.astype('f8');C[M=='toolbox']=[.085,.12,.095];P,n,size,alb,a,s=faces(V,T,C,ao,vis);R=np.zeros((len(T),3));W=np.zeros(len(T));low=(P[:,2]<1.5)&(np.hypot(P[:,0]-3,P[:,1]+194)<70);ratio(plates,P,n,size,alb,a,s,R,W,low,S);X,rep=spread(V,T,M,R,W,hue=np.where(np.isin(M,['felt','hivis','hiviso','leather','haty','hatw','hatb','hato','hatg']),.08,.3) if name=='crew' else np.where(np.isin(M,PAINT),.1,99.),shade=np.c_[ao*8,vis*4]);so=np.where((M=='soil')&(V[:,2]<1.5)&(np.hypot(V[:,0]-3,V[:,1]+194)<80))[0];di=np.where((M=='dirt')&(np.hypot(V[:,0]-3,V[:,1]+194)<70))[0]
        if len(so) and len(di):X[di]=X[so][cKDTree(V[so]).query(V[di],k=12)[1]].mean(1) # the path along the lawn has the light of the grass beside it
        gl=np.isin(M,['glass','glassx']);X[gl]=np.minimum(X[gl],.45);print(name,'seen %.2f'%(W>0).mean(),{k:v for k,v in rep.items() if v},round(time.time()-t0,1));C2=np.clip(C*np.exp(X),0,1);rgba=pack(C2,ao,vis)
        if name=='crew': # the page grows loose fibres on felt, which it knows by the last two bits of its colour
            f=M=='felt';rgba[f,:3]=(rgba[f,:3]&252)+np.array([2,1,3],'u1');o=~f&((rgba[:,:3]&3)==[2,1,3]).all(1);rgba[o,0]-=1
        if name=='stone':rgba[:,2]=(rgba[:,2]&254)|np.isin(M,['asphalt','dirt','soil','paving','concrete']) # ground, which the page can show from its own picture
        if name=='stone': # the light lion has cracks between its lips and locks, through which one would see the back of its head: a smaller, dark core inside closes them
            i=np.where(M=='lion')[0];L=V[i];foot=.93;zs=np.arange(foot,L[:,2].max()+.05,.05);mid=np.array([(L[np.abs(L[:,2]-q)<.09,:2].min(0)+L[np.abs(L[:,2]-q)<.09,:2].max(0))/2 for q in zs]);mid=np.stack([np.convolve(np.pad(mid[:,a],3,'edge'),np.ones(7)/7,'valid') for a in range(2)],1)
            tl=T[M[T[:,0]]=='lion'];SL=scene([(L,np.searchsorted(i,tl))])[0];k=L[:,2]>foot;Q=L.copy();ax=np.stack([np.interp(L[:,2],zs,mid[:,a]) for a in range(2)],1);f=np.full(len(L),.78);rg=np.random.default_rng(5);D=rg.normal(size=(96,3));D/=np.linalg.norm(D,axis=1)[:,None]
            for step in range(9): # draws in every corner from which one could look out
                Q[:,:2]=ax+(L[:,:2]-ax)*f[:,None];Q[:,2]=np.maximum(1.62+(L[:,2]-1.62)*.90,foot);out=np.zeros(len(L))
                for d in D:out+=SL.run(Q.astype('f4'),np.repeat(d[None],len(Q),0).astype('f4'),query='OCCLUDED')!=0
                bad=out/96>.04;
                if not bad[k].any():break
                f=np.where(bad,f*.84,f)
            _,inv=np.unique(np.round(Q/.05).astype(int),axis=0,return_inverse=True);inv=inv.ravel();cnt=np.bincount(inv);q=np.stack([np.bincount(inv,Q[:,a])/cnt for a in range(3)],1);m=np.full(len(V),-1);m[i]=np.where(k,inv,-1);t=m[tl];t=t[(t>=0).all(1)];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];t=t[np.unique(np.sort(t,1),axis=0,return_index=True)[1]]
            T=np.vstack([T,t+len(V)]);V=np.vstack([V,q]);rgba=np.vstack([rgba,pack(np.tile([[.9,.78,.6]],(len(q),1)),np.full(len(q),.04),np.zeros(len(q)))]);print('dark core',len(q),'corners',len(t),'faces; still open',int((bad&k).sum()),'after',step+1,'steps')
        ch=chunks(V,T,rgba,B if name=='crew' else None,N if name=='crew' else None);k=max(1,round(len(T)/420000));sz=np.cumsum([c['t'] for c in ch]);q=0
        for i in range(k):e=int(np.searchsorted(sz,sz[-1]*(i+1)/k));f=f'{name}{i+1}.json' if k>1 else f'{name}.json';print(f,round(dump(f,ch[q:e+1])/1e6,2),'MB');q=e+1
    # hills, sea and distant towers
    recs=[json.loads(l.rstrip(',')) for l in open('web/base/far.json').read().split('\n')[1:-2]];r0=recs[0];n_=r0['n'];v,pos,tone,T=unpack(r0);st=pickle.load(open('web/r_city.pkl','rb'))[0]['static'];st=[b for b in st if b[0]!='asphalt'];K=cKDTree(np.vstack([b[1] for b in st]));lab=np.concatenate([[b[0]]*len(b[1]) for b in st]);mat=lab[K.query(pos)[1]];mat[pos[:,2]<-1.5]='sea';rgb=lin(tone[:,:3]/255.);P,n,size,alb,a,s=faces(pos,T,rgb,(tone[:,3]>>3)/31.,(tone[:,3]&7)/7.);R=np.zeros((len(T),3));W=np.zeros(len(T));ratio(plates,P,n,size,alb,a,s,R,W);X,rep=spread(pos,T,mat,R,W,.5,900.);X=np.where((mat=='sea')[:,None],0,X);retone(r0,v,n_,rgb*np.exp(X));dump('far.json',recs);print('far seen %.2f'%(W>0).mean(),rep,round(time.time()-t0,1))
    # city blocks: one correction per block type, averaged over the places where it stands
    recs=[json.loads(l.rstrip(',')) for l in open('web/base/blocks.json').read().split('\n')[1:-2]];high=[p for p in plates if p.c.p[2]>40];lay=pickle.load(open('g_city_layout.pkl','rb'))
    for rec in recs:
        n_,t_=rec['n'],rec['t'];v,pos,tone,T=unpack(rec);rgb=lin(tone[:,:3]/255.);ao=(tone[:,3]>>4)/15.;R=np.zeros((t_,3));W=np.zeros(t_);cnt=0
        for q in sorted(lay,key=lambda q:math.hypot(q[2]+20,q[3])):
            if '%s%d'%(q[0],q[1])!=rec['k'] or math.hypot(q[2]+20,q[3])>(2600 if q[0]=='F' else 620) or cnt>40 or not any(0<x<p.c.w and 0<y<p.c.h and z>0 for p in high for x,y,z in[p.c.proj(np.array([q[2],q[3],12.]))]):continue
            c_,s_=math.cos(q[4]*math.pi/2),math.sin(q[4]*math.pi/2);Q=np.array([[c_,-s_,0],[s_,c_,0],[0,0,1]]);vis=((tone[:,3]&15)>>(int(round(q[4]))%4)&1).astype(float);at=pos@Q.T+[q[2],q[3],0];P,n,size,alb,a,s=faces(at,T,rgb,ao,vis*lit(at));ratio(high,P,n,size,alb,a,s,R,W);cnt+=1
        key=(tone[:,:3]//24).astype(int)@[121,11,1];X,_=spread(pos,T,key,R,W,20.);_,L=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(n_,)*2),directed=False);lo=np.full(L.max()+1,1e9);hi=-lo;np.minimum.at(lo,L,pos[:,2]);np.maximum.at(hi,L,pos[:,2]);fc=((lo<6)&(hi-lo>8))[L] # whole house fronts, which the page gives windows
        retone(rec,v,n_,rgb*np.exp(X),fc.astype('u1'));print(rec['k'],'fronts %.2f'%fc.mean(),'placed',cnt,'seen %.2f'%(W>0).mean(),'mean change',np.exp(X.mean(0)).round(2),round(time.time()-t0,1))
    dump('blocks.json',recs);print('done',round(time.time()-t0,1))
