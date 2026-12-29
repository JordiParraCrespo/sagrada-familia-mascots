"""the larger splinters of stone around the carver as real shapes for the page (web/chips.npz): from chips_raw.npz (q23.py)"""
import os;open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from collections import Counter
z=np.load('chips_raw.npz');V,T=z['V'].astype('f8'),z['T'];k=np.round(V/2e-4).astype(np.int64);u,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();P=V[fi];F=inv[T];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
n=len(P);_,c=connected_components(coo_matrix((np.ones(3*len(F),'i1'),(F.ravel(),np.roll(F,-1,1).ravel())),shape=(n,n)),directed=False);cf=c[F[:,0]];ids,ct=np.unique(cf,return_counts=True);lo=np.full((n,3),1e9);hi=-lo
for a in range(3):np.minimum.at(lo[:,a],c,P[:,a]);np.maximum.at(hi[:,a],c,P[:,a])
sz=(hi-lo)[ids];mid=((hi+lo)/2)[ids];big=sz.max(1);print('pieces',len(ids),'faces each',Counter(ct.tolist()).most_common(8));ch=(ct>=8)&(ct<=40)&(big<.24)&(big>.004);print('chips',int(ch.sum()),'size cm percentiles',np.percentile(big[ch]*100,[5,25,50,75,90,97,100]).round(1))
for lim in(.05,.035,.028,.022,.018,.014):q=ch&(big>=lim);print('at least %.1f cm:'%(lim*100),int(q.sum()),'faces',int(ct[q].sum()))
LIM=float(os.environ.get('LIM',.02));q=ch&(big>=LIM);keep=np.isin(cf,ids[q]);F=F[keep];uu,iv=np.unique(F,return_inverse=True);P=P[uu];F=iv.reshape(-1,3);g=c[uu]
# outwards
cen=np.stack([np.bincount(g,P[:,a],minlength=c.max()+1)/np.maximum(np.bincount(g,minlength=c.max()+1),1) for a in range(3)],1);nr=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);f=(nr*(P[F].mean(1)-cen[g[F[:,0]]])).sum(1)<0;F[f]=F[f][:,::-1];print('kept',int(q.sum()),'corners',len(P),'faces',len(F),'turned',int(f.sum()),'where',P.min(0).round(2),P.max(0).round(2),'heights',np.percentile(P[:,2],[1,50,99]).round(3));np.savez('web/chips.npz',V=P.astype('f4'),T=F.astype('i4'),G=g)
