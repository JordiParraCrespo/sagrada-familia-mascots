# puts the light scene together: one list of triangles in world space, with a material and a bone for every vertex
import numpy as np,pickle,json,math,time,multiprocessing as mp
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
from web3 import deci
pi=math.pi;t0=time.time()
def comps(V,T):
    n=len(V);e=np.vstack([T[:,:2],T[:,1:]]);m,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);lo=np.full((m,3),1e9);hi=-lo;np.minimum.at(lo,l,V);np.maximum.at(hi,l,V);return l,np.linalg.norm(hi-lo,axis=1)
def sub(V,T,C,keep):t=T[keep];u,i=np.unique(t,return_inverse=True);return V[u],i.reshape(-1,3),C[u]
def site():
    O,I=pickle.load(open('web/r_site.pkl','rb'));R=[]
    big={'stonemid':26000,'stonenew':12000,'net':7000,'glass':6000,'logs':2200,'dirt':6000,'flag':700}
    for (g,m),(V,T,C) in O.items():
        l,d=comps(V,T);d=d[l[T[:,0]]];mn={'stonenew':.12,'galv':.3,'steelB':.3,'steelY':.3}.get(m,0.);T=T[d>=mn];d=d[d>=mn];lim=1e9 if m not in big else 3. if m in('stonemid','stonenew') else 0.
        for kp,tg in((d<lim,1e9),(d>=lim,big.get(m,1e9))):
            if kp.any():R.append((g,m,*deci(*sub(V,T,C,kp),tg,q=1e-3)))
    return R,I
def park():
    O,I=pickle.load(open('web/r_park.pkl','rb'));R=[]
    for (g,m),(V,T,C) in O.items():R.append((g,m,*deci(V,T,C,{'lily':14000,'petal':9000}.get(m,1e9),q=1e-3)))
    return R,[i for i in I if i[0] in('rock','lamp','barrel','bag')],[i for i in I if i[0] in('tree','jaca','shrub','fern')]
if __name__=='__main__':
    P=pickle.load(open('web/parts.pkl','rb'));L=[];Oc,Ic=pickle.load(open('web/d_church.pkl','rb'))
    for (g,m),b in Oc.items():L.append(('church',g,m,*b))
    Rs,Is=site();Rp,Ip,TR=park();L+=[('site',*r) for r in Rs]+[('park',*r) for r in Rp]
    for tag,I in(('church',Ic),('site',Is),('park',Ip)):
        for (k,v,x,y,z,yaw,s) in I:
            c,q=math.cos(yaw),math.sin(yaw);R=np.array([[c,-q,0],[q,c,0],[0,0,1]])*s
            for m,V,T,C in P[(k,v)]:L.append((tag,'static',m,(V@R.T+[x,y,z]).astype('f4'),T,C))
    n={}
    for a in L:n[a[0]]=n.get(a[0],0)+len(a[4]);n[a[0]+'.v']=n.get(a[0]+'.v',0)+len(a[3])
    b={}
    for a in L:b[(a[0],a[2])]=b.get((a[0],a[2]),0)+len(a[4])
    print(n,'\n',sorted(b.items(),key=lambda x:-x[1])[:40],'\n trees',len(TR),round(time.time()-t0,1),'s');pickle.dump((L,TR),open('web/s_static.pkl','wb'),protocol=4)
