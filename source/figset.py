"""which of the 28 figures stands where, and the brackets and canopies that belong to them -> figset.npz"""
import numpy as np,json,math,time,os
open('/proc/self/oom_score_adj','w').write('900')
from rays import scene
import church2 as ch
from scipy.spatial import cKDTree
D_='./'
def normals(V,T):
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);n=np.zeros_like(V)
    for j in range(3):
        for a in range(3):n[:,a]+=np.bincount(T[:,j],fn[:,a],len(V))
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def occ(V,T,rng=.42,ns=26,extra=None):
    ms=[(V,T)]+([extra] if extra else []);S=scene(ms)[0];n=normals(V.astype('f8'),T);ch._G.update(P=(V+n*.010).astype('f4'),N=n.astype('f4'),S=S,ns=ns,rng=rng);return ch._job((0,len(V)))
def capitals():
    """the plain funnels of the portal: (centre, lathe profile, sides, stretch) and the stick fronds of the two tall columns"""
    import nativ
    yf=nativ.YF;db=float(nativ.dmap(.3,3.)[0]);L=[((0,yf-db-.9,0),[(.36,6.4),(.55,6.7),(1.15,7.3),(1.5,7.7),(1.55,7.95),(0,7.98)],28,1.25)];F=[]
    for sg in(-1,1):
        x=sg*7.35;y=yf-6.6;L.append(((x,y,0),[(.6,13.2),(.95,14.2),(1.45,15.1),(1.5,15.5),(0,15.55)],24,1.))
        for k in range(22):a=k*2.39996;l=1.15+.35*(k%3);t=np.linspace(0,1,7);r_=.5+l*t**1.1;z_=13.4+1.5*np.sin(t*2.1)+.05*k;c=np.stack([x+np.cos(a)*r_,y+np.sin(a)*r_,z_],1);F.append((c,.34*(1-.75*t[:-1])))
        for x_ in(sg*(12.7-4.9),sg*(12.7+4.9)):L.append(((x_,yf-4.4,0),[(.36,6.1),(.7,6.9),(.75,7.2),(0,7.25)],20,1.))
    return L,F
def lathes(C):
    """the plain cones that go (positions of their corners)"""
    import geo2;geo2.reset(21)
    for x,y,z in C:geo2.lathe('stoneold',[(.05,-1.0),(.12,-.75),(.20,-.45),(.42,-.12),(.46,0),(0,.02)],12,(x,y-.12,z));geo2.lathe('stoneold',[(.0,1.0),(.18,1.02),(.42,.86),(.40,1.05),(.16,1.5),(.05,1.9)],6,(x,y+.02,z+1.25))
    L,F=capitals()
    for c,pr,n,sx in L:geo2.lathe('stoneold',pr,n,c,0,sx=sx)
    for c,w in F:geo2.struts('stoneold',c[:-1],c[1:],w,.09)
    P=np.vstack([np.concatenate(b['V']) for b in geo2.BUF.values()]);geo2.reset();return P
def lathe_skin(C):
    """dense points on the surfaces of the plain cones, whatever their number of sides"""
    o=[]
    for x,y,z in C:
        for pr,(cx,cy,cz) in(([(.05,-1.0),(.12,-.75),(.20,-.45),(.42,-.12),(.46,0),(0,.02)],(x,y-.12,z)),([(.0,1.0),(.18,1.02),(.42,.86),(.40,1.05),(.16,1.5),(.05,1.9)],(x,y+.02,z+1.25))):
            pr=np.array(pr);q=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))];u=np.arange(0,q[-1],.03);r=np.interp(u,q,pr[:,0]);h=np.interp(u,q,pr[:,1])
            for k in(1.,.93,.86): # chords of a many-sided cone run inside it
                a=np.arange(0,2*math.pi,.09);o.append(np.stack([cx+k*np.outer(r,np.cos(a)).ravel(),cy+k*np.outer(r,np.sin(a)).ravel(),cz+np.repeat(h,len(a))],1))
    L,F=capitals()
    for (cx,cy,cz),pr,n,sx in L:
        pr=np.array(pr);q=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))];u=np.arange(0,q[-1],.04);r=np.interp(u,q,pr[:,0]);h=np.interp(u,q,pr[:,1])
        for k in(1.,.97,.94,.91,.88,.85):a=np.arange(0,2*math.pi,.05);o.append(np.stack([cx+k*sx*np.outer(r,np.cos(a)).ravel(),cy+k*np.outer(r,np.sin(a)).ravel(),cz+np.repeat(h,len(a))],1))
    for c,w in F:
        t=np.linspace(0,6,160);m=np.stack([np.interp(t,np.arange(7),c[:,k]) for k in range(3)],1);d=np.gradient(m,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);s_=np.cross(d,[0,0,1.]);s_/=np.linalg.norm(s_,axis=1,keepdims=True);ww=np.interp(t,np.arange(6)+.5,w)
        for a in np.linspace(-.5,.5,9):o.append(m+s_*(ww*a)[:,None])
    return np.vstack(o)
def old_cones(V,T,C):
    t=cKDTree(lathe_skin(C));Q=np.concatenate([V[T],V[T].mean(1,keepdims=True)],1);return (t.query(Q.reshape(-1,3),distance_upper_bound=.2)[0].reshape(len(T),4)<.062).all(1)
if __name__=='__main__':
    import fast_simplification as fs;from bracket import bracket,canopy
    t0=time.time();out={}
    ex=np.zeros(28);r_=np.zeros(28)
    for k in range(28):
        f=np.load('figs/%d.npz'%k);V,T=f['V'],f['T'];V,T=fs.simplify(V,T,target_count=36000,agg=4.);V=V.astype('f4');T=T.astype('i4');out['V%d'%k]=V;out['T%d'%k]=T;out['O%d'%k]=occ(V,T).astype('f4');ex[k]=V[:,2].max();b=V[V[:,2]<.12];r_[k]=np.linalg.norm(b[:,:2],axis=1).max()
    print('28 figures ready',round(time.time()-t0,1),'s; base radius',r_.round(2).tolist(),'cavity',np.mean([out['O%d'%k][:,0].mean() for k in range(28)]).round(2))
    I=json.load(open('figinst.json'));z=np.load('nat_70.npz',allow_pickle=True);C=z['C'].astype('f8');M=np.array([q['m'] for q in I]);k0=np.array([q['k'] for q in I]);P=M[:,:3,3];s=np.linalg.norm(M[:,:3,0],axis=1)
    # neighbours in the same part get the other version
    var=-np.ones(len(I),int)
    for i in np.argsort(P[:,2]*7+P[:,0]):
        j=np.where((k0==k0[i])&(var>=0))[0];var[i]=0 if not len(j) else 1-var[j[np.linalg.norm(P[j]-P[i],axis=1).argmin()]]
    kk=k0+14*var;print('used',np.bincount(kk,minlength=28).tolist())
    from bracket import capital
    caps=[]
    for j,((x,y,_),pr,n,sx) in enumerate(capitals()[0]):
        z0,z1=pr[0][1],pr[-1][1];big=pr[-2][0];v,t=capital(500+j,pr[0][0],big,z1-z0,palm=n==24,v=.034 if big>1 else .022,sx=sx,rows=2,m0=13 if n==28 else 8);v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=60000 if big>1 else 20000,agg=3.);v=v+[x,y,z0];caps.append((v,t))
    S=np.load('keepSeat/r_b_stone.npz');V,T,m=S['V'].astype('f8'),S['T'],S['M'].astype(str)[S['T'][:,0]];old=np.zeros(len(T),bool);so=m=='stoneold';old[so]=old_cones(V,T[so],C);print('old cones in the still model',int(old.sum()),'faces');near=(V[T].max(1)[:,1]>-50)&(V[T].min(1)[:,1]<-15)&(np.abs(V[T].mean(1)[:,0])<40)&~np.isin(m,['statue','galv','plank','net','glass','mC','mG','mW','mY','mO','mR','leaf','steelW','steelK','steelY'])&~old;R=scene([(z['V'].astype('f8'),z['T']),(V,T[near])]+caps)[0]
    def front(Q):o=Q.copy();o[:,1]-=1.3;h=R.run(o.astype('f4'),np.tile(np.array([[0,1,0]],'f4'),(len(o),1)),output=1);return np.where(h['primID']>=0,o[:,1]+h['tfar'],1e3)-Q[:,1]
    BV,BT,BO=[],[],[];nb=0;info=[];o=0;oc=0;CV,CT,CO=[],[],[];nc=0;has=np.array([len(C)>0 and np.abs(C-p).max(1).min()<.02 for p in P[:,[0,1,2]]+0*P]);has|=np.array([np.abs(C[:,[0,2]]-p[[0,2]]).max(1).min()<.02 for p in P])
    for i in range(len(I)):
        V_=out['V%d'%kk[i]];f=V_[(V_[:,2]<.10)]@M[i,:3,:3].T+P[i];a=np.arctan2(f[:,1]-P[i,1],f[:,0]-P[i,0]);rad=np.linalg.norm((f-P[i])[:,:2],axis=1);g=[]
        for q in range(16):
            j=np.where(np.abs((a-(q-8+.5)*math.pi/8+math.pi)%(2*math.pi)-math.pi)<math.pi/16)[0]
            if len(j):e=f[j[rad[j].argmax()]]-P[i];g+=[P[i]+e*[.88,.88,0],P[i]+e*[.5,.5,0]]
        g=np.array(g);un=np.zeros(len(g),bool)
        for dz in(.05,.14):un|=front(g-[0,0,dz])<=.03
        h=R.run((g+[0,0,.10]).astype('f4'),np.tile(np.array([[0,0,-1]],'f4'),(len(g),1)),output=1);un|=(h['primID']>=0)&(h['tfar']<.24);fr=g[:,1]<P[i,1]-.05;sup=un[fr].mean()
        if has[i]:
            sc=.80;top=P[i,2]+ex[kk[i]]*s[i]+.04;zc=np.linspace(0,1.17,24);rc=np.interp(zc,[0,.36,1.17],[.38,.36,.06]);fit=True
            for j in range(len(I)):
                if j==i or P[j,2]<P[i,2]+.3:continue
                dh=math.hypot(P[j,0]-P[i,0],P[j,1]-P[i,1]-.05);zr=top+zc-P[j,2];rb=np.where(zr>0,np.where(zr<2.2*s[j],.48,0),np.interp(zr,[-1.05,-1.,-.5,0],[0,.16,.34,.52]));fit&=bool((rc+rb<dh+.07)[rb>0].all())
            if fit:v,t=canopy(300+i);v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=14000,agg=4.);v=v*sc+[P[i,0],P[i,1]+.05,top];CV.append(v);CT.append(t+oc);oc+=len(v);nc+=1
        if sup>.55 and not (has[i] and sup<.8):info.append((i,sup,0));continue
        w=[float(np.median(front(np.array([[P[i,0]+b*s[i],P[i,1],P[i,2]-k*s[i]] for b in(-.15,0,.15)])))) for k in(.05,.25,.5,.8,1.1)];w=[min(max(b,-.35),1.5) for b in w];R_=np.linalg.norm((f-P[i])[:,:2],axis=1).max()
        v,t=bracket(100+i,1.,np.array(w),big=min(max(R_+.015,.46*s[i]),.62));v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=9000,agg=4.);v=v+P[i];BV.append(v);BT.append(t+o);o+=len(v);nb+=1;info.append((i,sup,1))
    for v,t in caps:CV.append(v);CT.append(t+oc);oc+=len(v)
    BV=np.vstack(BV);BT=np.vstack(BT);CV=np.vstack(CV);CT=np.vstack(CT);print(nb,'brackets',len(BT),'faces;',nc,'canopies',len(CT),'faces',round(time.time()-t0,1),'s')
    out.update(BV=BV.astype('f4'),BT=BT.astype('i4'),BO=occ(BV.astype('f4'),BT.astype('i4'),.42,22),CV=CV.astype('f4'),CT=CT.astype('i4'),CO=occ(CV.astype('f4'),CT.astype('i4'),.42,22),kk=kk,M=M,gone=lathes(C));np.savez('figset.npz',**out);print('supported without a bracket:',sum(1 for q in info if not q[2]),round(time.time()-t0,1),'s')
