# decimation: welds each material, collapses edges with a quadric error, keeps tints
import numpy as np,pickle,time,sys,fast_simplification as fs,multiprocessing as mp
from scipy.spatial import cKDTree
from web2 import weld
def deci(V,T,C,target,agg=5.,q=2e-3):
    V,T,C=weld(V,T,C,q)
    if len(T)>target*1.05:
        W,F=fs.simplify(V.astype('f4'),T.astype('i4'),target_count=int(target),agg=agg);D=C[cKDTree(V).query(W)[1]] if len(W) else np.zeros((0,3));V,T,C=W,F,D
        a=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);T=T[np.linalg.norm(a,axis=1)>1e-7]
    u,i=np.unique(T,return_inverse=True);return V[u].astype('f4'),i.reshape(-1,3).astype('i4'),C[u].astype('f4')
def job(a):
    k,b,t=a;r=deci(*b,t);return k,r,len(b[1])
if __name__=='__main__':
    t0=time.time();O,I=pickle.load(open('web/r_church.pkl','rb'))
    # share of the triangle budget
    TG=dict(carved=250000,stonenew=190000,stoneold=125000,stonemid=80000,glass=26000,mW=30000,mC=14000,bronze=12000,mR=11000,mO=8000,mY=6000,mG=5000,dark=3000,steelW=5000,ceramic=4000)
    J=[(k,b,TG.get(k[1],1e9)) for k,b in O.items()];J.sort(key=lambda j:-len(j[1][1]))
    with mp.get_context('fork').Pool(3) as p:R=p.map(job,J,chunksize=1)
    for k,r,n in R:print(k,n,'->',len(r[1]),len(r[0]))
    pickle.dump(({k:r for k,r,n in R},I),open('web/d_church.pkl','wb'),protocol=4);print(sum(len(r[1]) for _,r,_ in R),'tris',round(time.time()-t0,1),'s')
