"""who holds a drawing in front of the belly has it in front of coat and vest: whatever sticks out through the sheet is pressed back behind it"""
import numpy as np
from rays import scene
def press(V1,HV,HT,Hw,M,who,sz,NV,NNo,NBo,nw,PILE,mid,edge=.06):
    bp=M=='blueprint';fw=Hw[HT[:,0]];n_=0;deep=0.
    for k in np.unique(fw):
        u,i=np.unique(HT[fw==k],return_inverse=True);P=HV[u].astype('f8');t=i.reshape(-1,3);x=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);c=P.mean(0);ref=c-mid[k];x*=np.sign(x@ref)[:,None];n=x.sum(0);n/=np.linalg.norm(n)
        d=P-c;d-=n*(d@n)[:,None];l=np.linalg.norm(d,axis=1);Q=P+d/np.maximum(l,1e-6)[:,None]*edge # a little larger all round
        S=scene([(Q.astype('f4'),t.astype('i4'))])[0]
        def out(p):
            r=S.run(p.astype('f4'),np.tile((-n).astype('f4'),(len(p),1)),output=1);h=(r['primID']>=0)&(r['tfar']<.35);return h,r['tfar']
        q=np.where((nw==k)&((NBo-4)%8==0))[0];h,l=out(NV[q]+NNo[q]*(PILE*sz[k]));NV[q[h]]-=n*(l[h]+.024)[:,None];n_+=int(h.sum());deep=max(deep,float(l[h].max()) if h.any() else 0)
        q=np.where((who==k)&np.isin(M,['hivis','hiviso','leather','enamel','felt'])&~bp)[0];p=V1[q];h,l=out(p);g=np.isin(M[q],['hivis','hiviso','leather']);h&=g;V1[q[h]]-=(n*(l[h]+.012)[:,None]).astype(V1.dtype);n_+=int(h.sum())
    print('behind the drawings:',len(np.unique(fw)),'mascots,',n_,'corners pressed back, deepest %.3f m'%deep);return V1,NV
