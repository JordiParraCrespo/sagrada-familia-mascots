"""the very faces that the page draws, from its own files: V, T, tone per corner, file and piece of each face"""
import json,numpy as np,base64
def unpack(rec):
    n_,t_=rec['n'],rec['t'];v=np.frombuffer(base64.b64decode(rec['v']),'u1');dw=lambda o:np.cumsum(v[o:o+n_].astype(np.uint16)+(v[o+n_:o+2*n_].astype(np.uint16)<<8)).astype(np.uint16);pos=np.stack([dw(2*n_*a) for a in range(3)],1)/65535.*np.array(rec['s'])+np.array(rec['lo']);o=6*n_;tone=np.stack([np.cumsum(v[o+a*n_:o+(a+1)*n_]).astype('u1') for a in range(4)],1);ib=np.frombuffer(base64.b64decode(rec['i']),'u1');cd=ib[:3*t_].astype(int)+(ib[3*t_:].astype(int)<<8);top=np.r_[0,np.cumsum(cd==0)[:-1]];return pos,tone,(top-cd).reshape(-1,3)
def load(root='web/out',files=('stone1','stone2','crew')):
    o=0;Vs,Ts,Cs,Fs=[],[],[],[]
    for i,f in enumerate(files):
        for j,l in enumerate(open('%s/%s.json'%(root,f)).read().split('\n')[1:-2]):
            r=json.loads(l.rstrip(','))
            if r.get('k'):continue
            p,c,t=unpack(r);Vs.append(p);Ts.append(t+o);Cs.append(c);Fs.append(np.full(len(t),i*1000+j));o+=len(p)
    return np.vstack(Vs),np.vstack(Ts),np.vstack(Cs),np.concatenate(Fs)
