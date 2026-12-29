"""daylight along the thin bars, measured between their ends (which lie inside other bars), against the whole model"""
import numpy as np,json,time,os
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
open('/proc/self/oom_score_adj','w').write('900')
def run(B=None):
    """B: {name: (corners, triangles, tones, bones, normals, thickness)}; gives back the share of sky and of sun at every corner"""
    t0=time.time();V=[];T=[];o=0
    for n in('stone','crew'):z=np.load('web/b_%s.npz'%n);V.append(z['V'].astype('f4'));T.append(z['T']+o);o+=len(z['V'])
    V.append(np.array([[-900,-900,-.05],[900,-900,-.05],[900,900,-.05],[-900,900,-.05]],'f4'));T.append(np.array([[0,1,2],[0,2,3]])+o);V=np.vstack(V).astype('f4');T=np.vstack(T).astype('i4');S=rs.EmbreeScene();TriangleMesh(S,V,T);S.run(np.array([[0,0,900]],'f4'),np.array([[0,0,1]],'f4'),query='OCCLUDED');free=lambda p,d:S.run(p.astype('f4'),d.astype('f4'),query='OCCLUDED')!=0
    sun=np.array(json.load(open('web/out/scene.json'))['sun']);rg=np.random.default_rng(3);res={}
    for name in(B or ('crew','stone')):
        z=dict(zip('etqbnr',B[name])) if B else np.load('bars_%s.npz'%name);e,t,n,r=z['e'],z['t'],z['n']/127.,z['r'];n=n/np.linalg.norm(n,axis=1,keepdims=True)
        # lengths of bar: triangles that join two neighbouring rings share both; group corners by triangle links is not needed: every side triangle is a small piece of one length
        a,b,c=e[t[:,0]],e[t[:,1]],e[t[:,2]];L=np.maximum(np.linalg.norm(a-b,axis=1),np.maximum(np.linalg.norm(b-c,axis=1),np.linalg.norm(a-c,axis=1)));side=L>4*r[t[:,0]];ts=t[side];m=len(ts);so=np.zeros(m);sw=np.zeros(m);A=np.zeros((m,3));K=10
        lt=np.zeros(m);wl=np.zeros(m);ao=np.zeros((m,K));nn=np.zeros((m,K,3))
        for k in range(K):
            u=rg.random((m,3))**.8;u/=u.sum(1,keepdims=True);p=(e[ts]*u[...,None]).sum(1);q=(n[ts]*u[...,None]).sum(1);q/=np.linalg.norm(q,axis=1,keepdims=True);nn[:,k]=q;P=p+q*.02;f=(q@sun)>.15;v=free(P,np.broadcast_to(sun,P.shape)+rg.normal(size=P.shape)*.004);lt+=v*f;wl+=f
            for _ in range(8):d=rg.normal(size=P.shape);d/=np.linalg.norm(d,axis=1,keepdims=True);d=q+d*.999;d/=np.linalg.norm(d,axis=1,keepdims=True);ao[:,k]+=free(P,d)/8
        # one bar at a time: average sun, and sky as a plane over the direction of the surface
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        C=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(len(e),)*2),directed=False)[1]
        # along a long bar: by lengths of about 5 m, that is by the middle of the triangle
        lo=np.full((C.max()+1,3),1e9);np.minimum.at(lo,C,e);mid=e[ts].mean(1);step=np.floor(np.linalg.norm(mid-lo[C[ts[:,0]]],axis=1)/5.).astype(int);g=np.unique(np.c_[C[ts[:,0]],step],axis=0,return_inverse=True)[1].ravel();G=g.max()+1
        s=np.bincount(g,lt,G)/np.maximum(np.bincount(g,wl,G),1e-9);have=np.bincount(g,wl,G)>1
        X=np.concatenate([np.ones((m,K,1)),nn],2);M=np.zeros((G,4,4));Y=np.zeros((G,4));np.add.at(M,g,np.einsum('mki,mkj->mij',X,X));np.add.at(Y,g,np.einsum('mki,mk->mi',X,ao));M+=np.eye(4)*[1e-3,1.,1.,1.];co=np.linalg.solve(M,Y[...,None])[...,0]
        # every corner takes the mean of the lengths that meet there
        aa=np.zeros(len(e));ss=np.zeros(len(e));w=np.zeros(len(e));w2=np.zeros(len(e))
        for k in range(3):i=ts[:,k];np.add.at(aa,i,(co[g]*np.c_[np.ones(m),n[i]]).sum(1));np.add.at(w,i,1.);np.add.at(ss,i,s[g]*have[g]);np.add.at(w2,i,have[g]*1.)
        res[name+'_ao']=np.clip(aa/np.maximum(w,1),0,1);res[name+'_sun']=np.where(w2>0,ss/np.maximum(w2,1),0);print(name,len(e),'corners',G,'lengths; without a side',int((w==0).sum()),'; sky 10/50/90',np.percentile(res[name+'_ao'],[10,50,90]).round(2),'sun',np.percentile(res[name+'_sun'],[10,50,90]).round(2),round(time.time()-t0,1),'s')
        if name=='crew' and not B:
            for c in(1,2,3):
                i=z['b']==c;x=e[i][:,0]
                for s_ in np.array_split(np.argsort(x),6):print('    jib',c,'x %.0f..%.0f sun %.2f sky %.2f'%(x[s_].min(),x[s_].max(),res['crew_sun'][i][s_].mean(),res['crew_ao'][i][s_].mean()))
    if not B:np.savez('bars_light.npz',**res)
    return res
if __name__=='__main__':run()
