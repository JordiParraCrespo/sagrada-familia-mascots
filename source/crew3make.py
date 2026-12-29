"""third edition of the mascots: stuffed shapes (soft.py) and a longer, clumpier pile that still reads as plush from twenty metres. python3 crew3make.py [length spacing number]"""
open('/proc/self/oom_score_adj','w').write('1000')
import bpy,sys,time,numpy as np;t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True)
import clawd,plush2,soft;from plush2 import arr,f3,n3,seam
from scipy.spatial import cKDTree
L_,SP,NB=[float(x) for x in (sys.argv[1:4] if len(sys.argv)>3 else (.165,.125,620000))];NB=int(NB)
def pile(V,T,n,L,space,seed=1,under=None,rad=.0056,seams=False,pull=.55,G=.45):
    """fibres lean together in tufts, tufts lie together in locks, and the locks lie the way the cloth was brushed"""
    r=np.random.default_rng(seed);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];N_=np.cross(b-a,c-a);ar=np.linalg.norm(N_,axis=1);N_/=ar[:,None]+1e-12;pr=ar/ar.sum()
    def pick(n):k=r.choice(len(T),n,p=pr);u=r.random((n,2)).astype('f4');f=u.sum(1)>1;u[f]=1-u[f];return k,a[k]+(b[k]-a[k])*u[:,:1]+(c[k]-a[k])*u[:,1:]
    k,p=pick(n)
    if under is not None:
        from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
        S=rs.EmbreeScene();TriangleMesh(S,under[0].astype('f4'),under[1].astype('i4'));z=S.run((p-N_[k]*.02).astype('f4'),N_[k].astype('f4'),query='DISTANCE');o_=z>.9;p,k=p[o_],k[o_]
    n=len(p)
    def lean(p,N,s,G=G):
        fld=np.stack([f3(p*.8+o,3)-.44 for o in(0,31.7,77.1)],1)*3.4;lock=np.stack([n3(p*2.6+o)-.5 for o in(5,41,83)],1)*2.2;d=N*1.05+fld*.34+lock*.58+r.normal(size=(len(p),3))*s+np.array([0,0,-G]);d/=np.linalg.norm(d,axis=1,keepdims=True);dn=(d*N).sum(1,keepdims=True);d=d+N*np.maximum(.38-dn,0);return d/np.linalg.norm(d,axis=1,keepdims=True)
    m=int(ar.sum()/2/(space**2*.87));kc,pc=pick(int(m*2.2));tr=cKDTree(pc);keep=np.ones(len(pc),bool)
    for i,q in enumerate(tr.query_ball_point(pc,space*.80)):
        if keep[i]:
            for j in q:
                if j>i:keep[j]=False
    pc,kc=pc[keep],kc[keep];dc=lean(pc,N_[kc],.42);Lc=L*r.uniform(.70,1.25,(len(pc),1));d=lean(p,N_[k],.24);l=L*r.uniform(.55,1.12,(n,1));dist,i=cKDTree(pc).query(p,workers=2);mt=.6+.9*np.clip((f3(p*1.2+51.,3)-.28)/.32,0,1);w=(pull*mt[:,None]*r.uniform(.5,1.25,(n,1))).clip(0,.88)*np.clip(1.25-dist[:,None]/(space*1.1),.2,1)
    if seams:s=seam(p,N_[k]);g=np.exp(-(s/.085)**2)[:,None];l=l*(1-.72*g);w=w*(1-g)
    root=p-N_[k]*l*.12;tip=p+d*l;mid=p+(d*.5+N_[k]*.17)*l;tc=pc[i]+dc[i]*Lc[i];tip=tip+(tc-tip)*w;mid=mid+(pc[i]+(dc[i]*.5+N_[kc][i]*.15)*Lc[i]-mid)*w*.45
    return np.stack([root,mid,tip],1).astype('f4'),(np.tile([1.,.9,.35],n)*rad).astype('f4')
if __name__=='__main__':
    O=dict(np.load('crew2.npz'));P=clawd.parts();T=arr(P['body'])[1];V=O['body'].astype('f8');U0=arr(P['hivis']);out={k:O[k] for k in('body0','hivis0')};bd=lambda Q:soft.body(Q)
    out['body']=bd(V).astype('f4')
    for k in range(3):out['vest%d'%k]=bd(O['vest%d'%k]).astype('f4')
    q,rd=pile(V,T,NB,L_,SP,seams=True);out['fz_body_q'],out['fz_body_r']=bd(q).astype('f4'),rd;print('body',len(q),round(time.time()-t0,1),flush=True)
    q,rd=pile(V,T,NB,L_,SP,seams=True,under=(O['vest0'],U0[1]));out['fz_bodyv_q'],out['fz_bodyv_r']=bd(q).astype('f4'),rd;print('body with vest',len(q),round(time.time()-t0,1),flush=True)
    for t,n,sd,f in(('leg',26000,2,soft.leg),('arm',46000,3,soft.arm)):
        v,i=arr(P[t]);out[t]=f(v).astype('f4');out[t+'0']=v.astype('f4');q,rd=pile(v,i,n,L_*.85,SP*.9,seed=sd);out['fz_%s_q'%t],out['fz_%s_r'%t]=f(q).astype('f4'),rd
    for t in('belt','buckle'):v,_=arr(P[t]);out[t]=bd(v).astype('f4')
    np.savez('crew3.npz',**out);print({k:v.shape for k,v in out.items()},round(time.time()-t0,1),'s, peak',round(int([l for l in open('/proc/self/status') if l.startswith('VmHWM')][0].split()[1])/1e6,2),'GB')
