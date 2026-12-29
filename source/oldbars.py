"""the ribs, posts and ropes of the great cross as it was before, out of the page's list of thin bars.   out(records) -> (records without them, faces taken out)"""
import numpy as np,base64
def gone(A):
    A=np.asarray(A,float);r=np.abs(A[...,:2]).max(-1);z=A[...,2]
    return ((r<7.2)&(z>158.9)&(z<164.06)).all(-1)|((r<2.4)&(z>153.98)&(z<164.06)).all(-1)|((r<2.2)&(z>165.1)&(z<170.95)).all(-1)
def out(R):
    from tint import unpack
    from lattice import pieces
    L=[];n=0
    for r in R:
        lo=np.array(r['lo']);hi=lo+np.array(r['s'])
        if lo[0]>7.2 or hi[0]<-7.2 or lo[1]>7.2 or hi[1]<-7.2 or hi[2]<153.98:L.append(r);continue
        _,p,q,t=unpack(r);p=np.asarray(p,float);k=gone(p[t])
        if not k.any():L.append(r);continue
        n+=int(k.sum());t=t[~k]
        if not len(t):continue
        m=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1');b=np.cumsum(v[10*m:11*m].astype(np.uint16)+(v[11*m:12*m].astype(np.uint16)<<8)).astype(np.uint16);N=np.stack([np.cumsum(v[(12+a)*m:(13+a)*m]).astype('u1').view('i1') for a in range(3)],1);w=np.frombuffer(base64.b64decode(r['w']),'u1')
        u,i=np.unique(t,return_inverse=True);L+=pieces(p[u],i.reshape(-1,3),q[u].astype('u1'),b[u].astype('i8'),np.ascontiguousarray(N[u]),62.,w[u]*.0008)[0]
    return L,n
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');import json
    R=[r for r in (json.loads(l.rstrip(',')) for l in open('keepI/w_crew.json').read().split('\n')[1:-2]) if r.get('w')];L,n=out(R);print(len(R),'records',sum(r['t'] for r in R),'faces ->',len(L),sum(r['t'] for r in L),'taken out',n)
    from tint import unpack
    P=[unpack(r)[1] for r in L];print('left inside',sum(int(gone(p[unpack(r)[3]]).sum()) for p,r in zip(P,L)))
