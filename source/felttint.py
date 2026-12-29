"""how the photographs show the new pile, against the page's own light on it: one factor per corner, smooth over each mascot.  python3 felttint.py names…  -> feltratio.npz (crew3web.py uses it)"""
import os;os.nice(3);open('/proc/self/oom_score_adj','w').write('1000')
import sys,time;names=sys.argv[1:];sys.argv=sys.argv[:1]
import numpy as np
from tint import Plate,light,webscene
from scipy.spatial import cKDTree
t0=time.time();Y=np.load('web/b_crew.npz');M=Y['M'];V=Y['V'].astype('f8');N=Y['N'].astype('f8');T=Y['T'];k=M=='felt';B=Y['B'];who=(B-4)//8
F=T[k[T].all(1)];c=V[F].mean(1);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);n/=l[:,None]+1e-12;m=N[F].mean(1);n*=np.sign((n*m).sum(1))[:,None];size=np.sqrt(l*.5);alb=Y['C'][F].mean(1);ao,vs=Y['ao'][F].mean(1),Y['vis'][F].mean(1);pred=alb*light(n,ao,vs);S=webscene()
R=np.zeros((len(F),3));W=np.zeros(len(F))
import turned;TN=list(turned.table());FRESH=set(open('fresh.txt').read().split()) if os.path.exists('fresh.txt') else set()
for q in names:
    if not os.path.exists('p_%s.exr'%q):continue
    i,rad,w=Plate(q,S).see(c,n,size);
    if TN and q[:3] in('mas','bea','cro','raf') and q not in FRESH:g=~np.isin(who[F[i,0]],TN);i,rad,w=i[g],rad[g],w[g] # taken before these turned to their wall
    g=pred[i].min(1)>1e-3;i,rad,w=i[g],rad[g],w[g];r=np.clip(rad/pred[i],.1,8);R[i]+=np.log(r)*w[:,None];W[i]+=w;print(q,len(i),'median',np.exp(np.median(np.log(r),0)).round(2) if len(i) else '',round(time.time()-t0,1),flush=True)
s=W>0;R[s]/=W[s][:,None];wf=who[F[:,0]];allr=np.average(R[s],axis=0,weights=np.minimum(W[s],8));print('all together',np.exp(allr).round(3),'faces seen',int(s.sum()),'of',len(F))
u=np.unique(F);out=np.tile(allr,(len(u),1));sz=np.zeros(who.max()+1)
for i in np.unique(who[u]):
    a=np.where(s&(wf==i))[0];b=np.where(who[u]==i)[0]
    if len(a)<30:continue
    h=np.ptp(V[u[b]],axis=0).max()/8;t=cKDTree(np.c_[c[a],n[a]*h*2.2]);d,j=t.query(np.c_[V[u[b]],N[u[b]]*h*2.2],k=min(60,len(a)));w=np.minimum(W[a][j],8)*np.exp(-(d/(h*1.6))**2)+1e-9;x=(R[a][j]*w[...,None]).sum(1);y=w.sum(1);pr=1.2;out[b]=(x+allr*pr)/(y+pr)[:,None]
r=np.exp(allr+np.clip(out-allr,-.32,.32));print('per corner',np.percentile(r,[2,25,50,75,98],axis=0).round(2).tolist());np.savez('feltratio.npz',turned=__import__('turned').on(),V=V[u].astype('f4'),B=B[u],R=r.astype('f4'))
