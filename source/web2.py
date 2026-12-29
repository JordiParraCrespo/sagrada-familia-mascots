# light geometry for the live page: the same generators with cheaper primitives and the same random draws
import geo2,numpy as np,math,pickle,json,sys,time
pi=math.pi;O_={k:getattr(geo2,k) for k in('tubes','cboxes','lathe','sphere')}
def tubes(mat,A,B,r,n=8,col=None,var=0,caps=True):
    A=np.asarray(A,float).reshape(-1,3);B=np.asarray(B,float).reshape(-1,3);m=len(A)
    if not m:return
    g=geo2.rng;r=np.broadcast_to(np.asarray(r,float).reshape(-1,1),(m,1));R=r.max();g.random((m,1,1));g.random((m,1,1))
    if caps:g.random((m,1,1,2))
    c=np.ones((m,3)) if col is None else np.broadcast_to(np.asarray(col,float),(m,3)).copy()
    if var:c=c*(1+var*(g.random((m,1))*2-1))
    n=min(n,3 if R<.03 else 4 if R<.13 else 8);d=B-A;L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;d=d/L;up=np.where(np.abs(d[:,2:3])>.95,[[1.,0,0]],[[0,0,1.]]);x=np.cross(d,up);x/=np.linalg.norm(x,axis=1,keepdims=True);y=np.cross(d,x);a=(np.arange(n)+.5)*2*pi/n
    ring=(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None])*r[:,None]*(1.12 if n<5 else 1);V=np.concatenate([A[:,None]+ring,B[:,None]+ring],1);i=np.arange(n);j=(i+1)%n;T=np.concatenate([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)])
    if caps and R>.03:k=np.arange(1,n-1);T=np.concatenate([T,np.stack([0*k,k+1,k],1),np.stack([0*k+n,k+n,k+1+n],1)])
    geo2.add(mat,V,T[None]+np.arange(m)[:,None,None]*2*n,np.zeros((m*len(T)*3,2)),np.repeat(c,2*n,0),1)
def cboxes(mat,C,S,bev=.05,yaw=None,col=None,var=0,rough=0.,tilt=None):
    C=np.asarray(C,float).reshape(-1,3);m=len(C);S=np.broadcast_to(np.asarray(S,float),(m,3));g=geo2.rng;P=geo2.BV[None]*S[:,None]
    if rough:g.normal(size=(m,24,3))
    g.random((m,1,1,2))
    if tilt is not None:P=P@np.asarray(tilt).T
    if yaw is not None:
        y=np.broadcast_to(np.asarray(yaw,float),(m,));c,s=np.cos(y)[:,None],np.sin(y)[:,None];P=np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)
    c=np.ones((m,3)) if col is None else np.broadcast_to(np.asarray(col,float),(m,3)).copy()
    if var:c=c*(1+var*(g.random((m,1))*2-1))*(1+.35*var*(g.random((m,3))*2-1))
    geo2.add(mat,P+C[:,None],geo2.BT[None]+np.arange(m)[:,None,None]*8,np.zeros((m*36,2)),np.repeat(c,8,0))
def lathe(mat,prof,n=16,c=(0,0,0),rot=0,sx=1,sy=1,star=0,col=None):
    if not star and n>9:R=np.max(np.asarray(prof,float)[:,0])*max(sx,sy);n=int(np.clip(7+R*5,8,n))
    O_['lathe'](mat,prof,n,c,rot,sx,sy,star,col)
def sphere(mat,c,r,n=8,s=(1,1,1),R=None,col=None):O_['sphere'](mat,c,r,min(n,4 if r<.12 else 6 if r<.6 else 10),s,R,col)
geo2.tubes,geo2.cboxes,geo2.lathe,geo2.sphere=tubes,cboxes,lathe,sphere
import church2,site2
def weld(V,T,C,q=1e-3):
    K=np.round(V/q).astype(np.int64);_,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);T=inv.reshape(-1)[T];ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[ok]
    s=np.sort(T,1);_,k=np.unique(s,axis=0,return_index=True);return V[i],T[np.sort(k)],C[i]
def buf():
    O={}
    for k,b in geo2.BUF.items():V,T,C=np.concatenate(b['V']),np.concatenate(b['T']),np.concatenate(b['C']);O.setdefault(k[:2],[]).append((V,T,C))
    R={}
    for k,L in O.items():
        o=0;Vs,Ts,Cs=[],[],[]
        for V,T,C in L:Vs.append(V);Ts.append(T+o);Cs.append(C);o+=len(V)
        R[k]=(np.concatenate(Vs),np.concatenate(Ts),np.concatenate(Cs))
    return R
if __name__=='__main__':
    t=time.time();w=sys.argv[1]
    if w=='church':church2.NV[0]=.07;geo2.reset();church2.church();O=buf();I=list(church2.INST)
    if w=='site':geo2.reset(77);church2.INST.clear();site2.site();site2.foreground();site2.mason();O=buf();I=list(church2.INST);assert len(site2.MAS)==152,len(site2.MAS)
    if w=='park':geo2.reset(78);church2.INST.clear();site2.park();O=buf();I=list(church2.INST)
    for k,b in sorted(O.items(),key=lambda x:-len(x[1][1]))[:24]:print(k,len(b[1]),len(b[0]))
    print(w,sum(len(b[1]) for b in O.values()),'tris',len(I),'inst',round(time.time()-t,1),'s');pickle.dump((O,I),open('web/r_%s.pkl'%w,'wb'),protocol=4)
