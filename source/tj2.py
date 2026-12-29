"""how many open edges have a corner of another triangle lying on them (the cracks), and how wide the gap is"""
open('/proc/self/oom_score_adj','w').write('900')
import json,base64,sys,time,numpy as np
from scipy.spatial import cKDTree
def unpack(rec,bones):
    n,t=rec['n'],rec['t'];v=np.frombuffer(base64.b64decode(rec['v']),'u1');dw=lambda o:np.cumsum(v[o:o+n].astype(np.uint16)+(v[o+n:o+2*n].astype(np.uint16)<<8)).astype(np.uint16);q=np.stack([dw(2*n*a) for a in range(3)],1);o=6*n
    tone=np.stack([np.cumsum(v[o+a*n:o+(a+1)*n]).astype('u1') for a in range(4)],1);o+=4*n;b=nor=None
    if bones:b=dw(o);o+=2*n;nor=np.stack([np.cumsum(v[o+a*n:o+(a+1)*n]).astype('u1') for a in range(3)],1);o+=3*n
    assert o==len(v),(o,len(v))
    ib=np.frombuffer(base64.b64decode(rec['i']),'u1');cd=ib[:3*t].astype(int)+(ib[3*t:].astype(int)<<8);top=np.r_[0,np.cumsum(cd==0)[:-1]];return q,tone,b,nor,(top-cd).reshape(-1,3)
def weld(q,b):
    k=np.c_[q.astype(np.int64),(b if b is not None else np.zeros(len(q))).astype(np.int64)];_,f,w=np.unique(k,axis=0,return_index=True,return_inverse=True);return f,w.ravel()
def opened(t):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);tri=np.tile(np.arange(len(t)),3);c=np.repeat([0,1,2],len(t));s=np.sort(e,1);_,inv,cnt=np.unique(s,axis=0,return_inverse=True,return_counts=True);o=cnt[inv.ravel()]==1;return e[o],tri[o],c[o]
def junctions(P,B,e,tol):
    """for each open edge: corners of other open edges of the same part which lie on it"""
    a,b=P[e[:,0]],P[e[:,1]];d=b-a;L=np.linalg.norm(d,axis=1);m=(a+b)/2;u=np.unique(e);K=cKDTree(P[u]);out=[]
    near=K.query_ball_point(m,L/2+tol)
    I=np.repeat(np.arange(len(e)),[len(x) for x in near]);J=u[np.concatenate([np.array(x,int) for x in near])] if len(I) else np.zeros(0,int)
    k=(J!=e[I,0])&(J!=e[I,1]);
    if B is not None:k&=B[J]==B[e[I,0]]
    I,J=I[k],J[k];r=P[J]-a[I];t=(r*d[I]).sum(1)/np.maximum(L[I]**2,1e-18);h=np.linalg.norm(r-d[I]*t[:,None],axis=1);k=(h<tol)&(t*L[I]>tol*.5)&((1-t)*L[I]>tol*.5);return I[k],J[k],t[k],h[k],L
if __name__=='__main__':
    for f in sys.argv[2:]:
        t0=time.time();tol=float(sys.argv[1])
        for k,r in enumerate(json.load(open('web/out/'+f))):
            bones=f=='crew.json';q,tone,b,nor,i=unpack(r,bones);P0=q/65535.*np.array(r['s'])+np.array(r['lo']);F,w=weld(q,b);t=w[i];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[ok];P=P0[F];B=b[F] if bones else None;e,tr,c=opened(t);I,J,s,h,L=junctions(P,B,e,tol)
            print(f,k,'corners',r['n'],'triangles',r['t'],'flat',int((~ok).sum()),'open edges',len(e),'with a corner on them',len(np.unique(I)),'corners on edges',len(np.unique(J)),'gap mm',np.round(np.percentile(h,[50,90,99])*1000,2) if len(h) else '','grid mm',(np.array(r['s'])/65535*1000).round(2),round(time.time()-t0,1),flush=True)
