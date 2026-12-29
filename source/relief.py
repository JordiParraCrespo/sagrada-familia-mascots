"""small pieces that the photographs show and the page's model lacks, rebuilt from the photographs' own depth: python3 relief.py prefix name …  → web/relief.pkl
Each photograph only adds what the ones before it have not closed. relief2page.py puts them into the page"""
import sys,os,math,time,pickle,numpy as np,cv2
pre=sys.argv[1];names=sys.argv[2:];sys.argv=sys.argv[:1]
from heal import *;import pagegeo
from tint import light
t0=time.time();SRC=os.environ.get('ROOT','web/out');V,T,tone,Fi=pagegeo.load(SRC);nst=int((Fi<2000).sum());R,_=pickle.load(open('web/r_city.pkl','rb'));lay=pickle.load(open('g_city_layout.pkl','rb'));near=[]
for(k,v,x,y,t) in lay:
    if math.hypot(x+20,y)<700:
        c,s=math.cos(t*math.pi/2),math.sin(t*math.pi/2);M=np.array([[c,-s,0],[s,c,0],[0,0,1]]);near+=[(b[1]@M.T+[x,y,0],b[2]) for b in R['blk%s%d'%(k,v)]]
G=np.array([[-3000,-3000,-.6],[3000,-3000,-.6],[3000,3000,-.6],[-3000,3000,-.6]],float);base=[(V,T)]+near+[(G,np.array([[0,1,2],[0,2,3]]))];nT=len(T);out=[];print('model',nT,round(time.time()-t0,1),flush=True)
def inside(P,n):x,y,z=P[...,0],P[...,1],P[...,2];return (x>-93)&(x<48)&(y<47)&(y>(-92 if n[:3]=='mas' else -47))&(z>(.28 if n[:3]=='mas' else .6))
tot=0
for n in names:
    mas=n[:3]=='mas' # taken from close by: there a pixel is about a centimetre
    f='%s_%s.exr'%(pre,n)
    if not os.path.exists(f):f='p_%s.exr'%n
    S=scene(base+[(a['V'],a['T']) for a in out])[0];c=Cam(**PL[n]);L,Dt=read(f);Dw,pr=depth(S,c,prim=True);ray=c.rays();ok=np.isfinite(Dt)&(Dt<900)&(np.nan_to_num(L).max(2)>0);P=c.p+ray*np.where(ok,Dt,1)[...,None]
    crew=cv2.dilate(((pr>=nst)&(pr<nT)).astype('u1'),np.ones((25,25),'u1'))>0;lost=ok&inside(P,n)&~crew&(Dt<Dw-(.10+.003*Dt)) # mascots are measured elsewhere
    k=cv2.morphologyEx(lost.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'));m,l,st,_=cv2.connectedComponentsWithStats(k,connectivity=8);g=np.zeros(m,bool)
    for i in range(1,m):
        x,y,w,h,a=st[i];thick=a/math.hypot(w,h);g[i]=a>=(40 if mas else 12) and thick>(3. if mas else 1.9) and a<(400000 if mas else 60000) # ropes and wires have lines of their own
    q=cv2.dilate((g[l]).astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11) if mas else (7,7)))>0;q&=ok&(Dt<Dw+.25) # and a hem that lies on what is there
    st_=4 if mas else 2 if g.sum() and q.sum()<9000 else 3;H,W=Dt.shape;ys=np.arange(0,H-st_,st_);xs=np.arange(0,W-st_,st_);D=cv2.medianBlur(np.where(ok,Dt,1e4).astype('f4'),3)
    a,b=np.meshgrid(ys,xs,indexing='ij');cn=np.stack([D[a,b],D[a,b+st_],D[a+st_,b+st_],D[a+st_,b]],-1);qq=q[a,b]&q[a,b+st_]&q[a+st_,b+st_]&q[a+st_,b];hot=cv2.boxFilter(g[l].astype('f4'),-1,(2*st_+1,)*2)[a,b]>0
    flat=np.abs(cn[...,0]+cn[...,2]-cn[...,1]-cn[...,3])<.03+.003*cn[...,0];rng=np.ptp(cn,axis=-1)<np.maximum(.10,.012*cn[...,0]);s=qq&flat&rng;I=np.full((H,W),-1);u=np.stack([a[s],b[s]],1)
    if not len(u):print(n,'nothing');continue
    cor=np.concatenate([u,u+[0,st_],u+[st_,st_],u+[st_,0]]);uq,iv=np.unique(cor,axis=0,return_inverse=True);iv=iv.ravel().reshape(4,-1).T;Vp=c.p+ray[uq[:,0],uq[:,1]]*D[uq[:,0],uq[:,1]][:,None];Tp=np.vstack([iv[:,[0,2,1]],iv[:,[0,3,2]]]);col=np.nan_to_num(cv2.GaussianBlur(np.nan_to_num(L).clip(0,20),(0,0),1.5))[uq[:,0],uq[:,1]]
    # loose crumbs go
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    nc,lab=connected_components(coo_matrix((np.ones(2*len(Tp)),(np.r_[Tp[:,0],Tp[:,1]],np.r_[Tp[:,1],Tp[:,2]])),shape=(len(Vp),)*2),directed=False);ct=np.bincount(lab[Tp[:,0]],minlength=nc);kp=ct[lab[Tp[:,0]]]>=6;Tp=Tp[kp];ud,iv=np.unique(Tp,return_inverse=True);Vp,col=Vp[ud],col[ud];Tp=iv.reshape(-1,3);tot+=len(Tp)
    ar=np.linalg.norm(np.cross(Vp[Tp[:,1]]-Vp[Tp[:,0]],Vp[Tp[:,2]]-Vp[Tp[:,0]]),axis=1).sum()/2;out.append(dict(n=n,V=Vp,T=Tp,rad=col,eye=c.p));print('%-9s pieces %4d  faces %6d  %.2f m2'%(n,int(g.sum()),len(Tp),ar),round(time.time()-t0,1),flush=True)
pickle.dump(out,open('web/relief.pkl','wb'));print('all',tot,'faces',round(time.time()-t0,1),'s')
