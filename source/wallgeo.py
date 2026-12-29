# the exchange of the wall bays, prepared outside the renderer: which old faces go, what comes instead, and its weathering
import numpy as np,pickle,time,math,multiprocessing as mp
import geo2,church2,walls,cores
from geo2 import *
t0=time.time()
def key(V):q=np.round(np.asarray(V,'f8')*5000).astype(np.int64)+10_000_000;return (q[:,0]*20_000_003+q[:,1])*20_000_003+q[:,2]
def build():
    """new parts: {(material, smooth): [V,T,U,C]}"""
    geo2.reset(11);B=walls.bays()
    for b in B:walls.new(b)
    walls.extras();walls.ends();walls.backs();N={k[1:]:[np.concatenate(v[q]) for q in 'VTUC'] for k,v in geo2.BUF.items()}
    for k,v in cores.shafts().items():
        n=N.get(k[1:]);a=[np.concatenate(v[q]) for q in 'VTUC'];N[k[1:]]=a if n is None else [np.vstack([n[0],a[0]]),np.vstack([n[1],a[1]+len(n[0])]),np.vstack([n[2],a[2]]),np.vstack([n[3],a[3]])]
    geo2.reset();return N,B
if __name__=='__main__':
    N,B=build();print('new faces',{k:len(v[1]) for k,v in N.items()},round(time.time()-t0,1));K={}
    for b in B:
        for m,(V,T) in walls.old(b).items():K.setdefault((m,b[-1]=='front'),[]).append(key(V))
    K={k:np.unique(np.concatenate(v)) for k,v in K.items()};Oc,_=pickle.load(open('g_church.pkl','rb'));Os,_=pickle.load(open('g_site.pkl','rb'));keep={};SV=[];ST=[];o=0
    for tag,O in(('church',Oc),('site',Os)):
        for k,b in O.items():
            s=K.get((k[1],tag=='site'));g=np.ones(len(b[1]),bool);V=b[0]
            if s is not None and k[2]==1:
                i=np.isin(key(V),s);g=~i[b[1]].all(1)
                if (~g).any():keep[(tag,)+k]=g;print(tag,k,'faces',len(g),'taken out',int((~g).sum()))
            if tag=='church' or k[1] in('stonemid','concrete','stonenew'):
                if k[1]=='stonenew':c=cores.core(V);V=cores.moved(V,c).astype('f4') if c.any() else V
                SV.append(V);ST.append(b[1][g]+o);o+=len(V)
    print('expected to go',{k:len(v) for k,v in K.items()},round(time.time()-t0,1))
    ks=[k for k in N if k[0]!='glass'];kk=list(N)
    for k in kk:SV.append(N[k][0]);ST.append(N[k][1]+o);o+=len(N[k][0])
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    V=np.vstack(SV).astype('f4');T=np.vstack(ST).astype('i4');q=np.array([[-400,-400,-.05],[400,-400,-.05],[400,400,-.05],[-400,400,-.05]],'f4');T=np.vstack([T,np.array([[0,1,2],[0,2,3]],'i4')+len(V)]).astype('i4');V=np.vstack([V,q]);S=rs.EmbreeScene();TriangleMesh(S,V,T);S.run(np.array([[0,0,500]],'f4'),np.array([[0,0,1]],'f4'),query='OCCLUDED');church2.S=S;Ps=[];Ns=[]
    for k in ks:
        v,t=N[k][0].astype('f4'),N[k][1];fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v)
        for j in range(3):
            for a in range(3):n[:,a]+=np.bincount(t[:,j],fn[:,a],len(v)).astype('f4')
        n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;Ps.append(v+n*.035);Ns.append(n)
    P=np.vstack(Ps).astype('f4');church2._G.update(P=P,N=np.vstack(Ns).astype('f4'),S=S,ns=22,rng=2.4);J=[(i,min(i+50000,len(P))) for i in range(0,len(P),50000)]
    with mp.get_context('fork').Pool(4) as p:R=np.vstack(p.map(church2._job,J,chunksize=1))
    o=0
    for k in N:N[k].append(None)
    for k,p in zip(ks,Ps):N[k][4]=R[o:o+len(p)];o+=len(p)
    print('weathering',len(P),'corners',R.mean(0).round(3),round(time.time()-t0,1),'s');pickle.dump((N,keep),open('g_walls.pkl','wb'),protocol=4)
