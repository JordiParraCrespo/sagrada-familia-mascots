"""the hills with their ravines in fewer faces: the thinning works in kilometres, otherwise its error limits are never reached at this size. The skyline keeps more: what stands against the sky from the tower top is not thinned"""
import numpy as np,time
def thin(V,T,target,agg=5.):
    import fast_simplification as fs
    m=V.mean(0);W,F=fs.simplify(((V-m)/1000.).astype('f4'),T.astype('i4'),target_count=int(target),agg=agg);W=W.astype('f8')*1000+m
    a=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]);F=F[np.linalg.norm(a,axis=1)>1e-3];u,i=np.unique(F,return_inverse=True);return W[u],i.reshape(-1,3).astype('i4')
def compare(V,T,W,F,eye=(0,0,165.)):
    from scipy.interpolate import LinearNDInterpolator
    q=np.random.default_rng(1).choice(len(V),6000,replace=False);f=LinearNDInterpolator(W[:,:2],W[:,2]);d=np.abs(f(V[q,:2])-V[q,2]);d=d[np.isfinite(d)]
    e=np.asarray(eye)
    def sky(P,F):
        # the skyline: highest elevation angle in each of 3000 directions, edges sampled
        A=P[F[:,[0,1,2,0]]];S=np.concatenate([A[:,i]*(1-t)+A[:,i+1]*t for i in range(3) for t in(0,.25,.5,.75)]);r=S-e;az=np.arctan2(r[:,1],r[:,0]);el=np.degrees(np.arctan2(r[:,2],np.hypot(r[:,0],r[:,1])));b=((az+np.pi)/(2*np.pi)*3000).astype(int)%3000;o=np.full(3000,-90.);np.maximum.at(o,b,el);return o
    a,b=sky(V,T),sky(W,F);k=(a>-60)&(b>-60);return d,np.abs(a-b)[k]
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');t=time.time();z=np.load('hillsfine.npz');V,T=z['V'].astype('f8'),z['T']
    for n in(34000,60000,90000):
        W,F=thin(V,T,n);d,s=compare(V,T,W,F);print(n,len(F),'height off by',np.percentile(d,[50,90,99]).round(1),'m; skyline off by',np.percentile(s,[50,90,99]).round(3),'degrees',round(time.time()-t,1),'s',flush=True)
