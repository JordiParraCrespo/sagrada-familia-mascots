"""the new helmet (gen5.hat) for the page's mascots that are seen from near: thinned to a given number of faces, soft across its curves, sharp at its edges.  shape(faces) -> V,N,T in the mascot's units"""
import numpy as np
RAISE=.19;_C={}
def creased(V,T,deg=38.):
    """every corner with the mean direction of the faces round it that do not turn away by more than deg; equal corners are one"""
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);ar=np.linalg.norm(fn,axis=1);u=fn/(ar[:,None]+1e-15);k=np.cos(np.radians(deg));at=[[] for _ in range(len(V))]
    for f,t in enumerate(T):
        for v in t:at[v].append(f)
    N=np.zeros((len(T),3,3))
    for f,t in enumerate(T):
        for c,v in enumerate(t):q=np.array(at[v]);q=q[u[q]@u[f]>k];m=fn[q].sum(0);N[f,c]=m/(np.linalg.norm(m)+1e-15)
    key=np.c_[T.ravel(),np.round(N.reshape(-1,3)*60).astype(int)];_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);return V[T.ravel()[first]],N.reshape(-1,3)[first],inv.reshape(-1,3)
def shape(n,nn=288,mm=92):
    if n not in _C:
        import qem,gen5
        V,T=gen5.hat(nn,mm,raise_=RAISE);k=nn*mm;t=T[(T<k).all(1)].astype('i4');v=V[:k].astype('f4');inside=V[k:] # the outside alone, its faces look outwards
        v,t=qem.thin(v,t,n)
        v=np.asarray(v,float);t=np.asarray(t,int)
        # the inside: a coarse shell that begins just under the edge of the brim
        out=V[:k].reshape(nn,mm,3);end=mm-1 if abs(np.hypot(*out[0,-1,:2]))>abs(np.hypot(*out[0,0,:2])) else 0;du=np.roll(out,-1,0)-np.roll(out,1,0);dv=np.gradient(out,axis=1);m=np.cross(du,dv);m/=np.linalg.norm(m,axis=2,keepdims=True)+1e-9;m*=np.sign(((m*(out-[0,0,.8])).sum(2)*(out[...,2]>1.4)).sum()) # one side for the whole sheet: outwards on the dome
        c_=np.array([0,2,5,8,12,15,18,21,24,28,33,40,52,mm-1] if n>3000 else [0,4,9,14,18,22,27,36,54,mm-1]);col=c_ if not end else mm-1-c_[::-1];a=np.arange(0,nn,6 if n>3000 else 12);r_=np.arange(mm) if not end else np.arange(mm)[::-1];G=(out-m*np.interp(r_,[0,5,12,22,60],[.03,.055,.12,.16,.10])[:,None])[a][:,col].copy();G[:,-1 if end else 0]=out[a,end]*[1.001,1.001,1]-[0,0,.004]
        p,q=G.shape[:2];I=np.arange(p*q).reshape(p,q);J=np.vstack([I,I[:1]]);A,B,C,D=J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:];F=np.vstack([np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,D],-1).reshape(-1,3)]);g=G.reshape(-1,3);f=np.cross(g[F[:,1]]-g[F[:,0]],g[F[:,2]]-g[F[:,0]]);F=F if ((g[F].mean(1)-[0,0,.6])*f).sum()<0 else F[:,::-1]
        o=len(v);a_,b_=creased(v,t),creased(g,F);_C[n]=(np.vstack([a_[0],b_[0]]),np.vstack([a_[1],b_[1]]),np.vstack([a_[2],b_[2]+len(a_[0])]))
    return _C[n]
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');import sys,time;t0=time.time()
    for n in(5600,1700):
        V,N,T=shape(n);import raysee;raysee.see(V,T,'web/cb%s.jpg'%('' if n>2000 else '2'),(-7,-13,8) if n>2000 else (-7,-11,-4),(0,0,1.1),w=900,h=560,lens=2.4,N=N,gloss=.6);print(n,'faces',len(T),'corners',len(V),V.min(0).round(2),V.max(0).round(2),round(time.time()-t0,1),'s')
