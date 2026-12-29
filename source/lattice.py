"""the page's models cut into pieces again so that neighbouring pieces agree exactly on every corner they share:
each piece has a grid of its own, but every grid is a power of two and starts on a multiple of itself, and a shared corner uses the coarsest grid of the pieces it belongs to"""
import json,sys,os,time,base64,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from exact import load
from tj2 import opened,junctions,unpack
from web7 import planes,d8,b64,morton,dump
def attributes(X,bones):
    """colour, part and direction of each original corner, taken from the same triangle of the page"""
    w,T0,TT,j=X['w'],X['T0'],X['T'],X['j'];mul=np.array([1,1<<21,1<<42],dtype='i8')
    def keyed(t,c):o=np.argsort(t,1,kind='stable');return np.take_along_axis(t,o,1)@mul,np.take_along_axis(c,o,1)
    ka,ca=keyed(w[T0],T0);kb,cb=keyed(w[j[TT]],TT)
    def nth(k):o=np.argsort(k,kind='stable');s=k[o];f=np.r_[0,np.where(np.diff(s))[0]+1];n=np.empty(len(k),int);n[o]=np.arange(len(k))-np.repeat(f,np.diff(np.r_[f,len(k)]));return n # which of several triangles in one place
    ua=np.stack([ka,nth(ka)],1);ub=np.stack([kb,nth(kb)],1);oa=np.lexsort((ua[:,1],ua[:,0]));D=dict(zip(map(tuple,ub.tolist()),range(len(ub))));m=np.array([D.get(q,-1) for q in map(tuple,ua.tolist())]);n=len(X['E']);at=np.full(n,-1);g=m>=0;at[ca[g].ravel()]=cb[m[g]].ravel()
    used=np.zeros(n,bool);used[T0]=True;miss=np.where(used&(at<0))[0];left=np.ones(len(TT),bool);left[m[g]]=False;pool=np.unique(TT[left])
    print('  triangles matched',int(g.sum()),'of',len(T0),'left over',int(left.sum()),'corners without a match',len(miss))
    if len(miss):
        if bones:d,k=cKDTree(np.c_[X['P'][pool],X['B'][pool]*20.]).query(np.c_[X['E'][miss],X['B0'][miss]*20.],workers=4)
        else:d,k=cKDTree(X['P'][pool]).query(X['E'][miss],workers=4)
        at[miss]=pool[k];print('  nearest for those: half within %.2f mm, most %.2f mm'%(np.median(d)*1000,d.max()*1000))
    at[at<0]=0;return X['Q'][at],(X['B'][at] if bones else None),(X['N'][at] if bones else None)
STEEL=['galv','cable','steelY','steelR','steelW','steelB','steelBl','steelK']
def bars(E,T,Q,B,N,M):
    """thin round bars, pipes and ropes: which triangles belong to them, and the same bars built anew in lengths of at most 5 m, with smooth round sides and their thickness"""
    B=np.zeros(len(E),int) if B is None else B;w=weld(E,B);t=w[T];L=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(w.max()+1,)*2),directed=False)[1][w]
    o=np.argsort(L,kind='stable');cut_=np.r_[0,np.flatnonzero(np.diff(L[o]))+1,len(o)];gone=np.zeros(L.max()+1,bool);k_=[];e_,t_,q_,b_,n_,r_=[],[],[],[],[],[];c0=0;odd=0;count={}
    for a0,a1 in zip(cut_[:-1],cut_[1:]):
        j=o[a0:a1]
        if not 6<=len(j)<=40 or M[j[0]] not in STEEL or B[j[0]]>3:continue
        u,f=np.unique(w[j],return_index=True);j=j[f];p=E[j];k=len(j)//2
        if len(j)%2 or not 3<=k<=8:continue
        c=p.mean(0);h=p-c;e,A=np.linalg.eigh(h.T@h);x=A[:,2];z=h@x;r=h-np.outer(z,x);l=np.linalg.norm(r,axis=1);ln=np.ptp(z)
        if l.max()>.125 or l.max()>1.06*l.min() or ln<8*l.max() or (z<0).sum()!=k:continue
        an=np.arctan2(r@A[:,1],r@np.cross(x,A[:,1])*-1.) ;lo=np.flatnonzero(z<0);hi=np.flatnonzero(z>0);lo=lo[np.argsort(an[lo])];hi=hi[np.argsort(an[hi])]
        turn=[np.abs(np.angle(np.exp(1j*(an[np.roll(hi,-m)]-an[lo])))).max() for m in range(k)];m=int(np.argmin(turn))
        if turn[m]>.2:odd+=1;continue
        hi=np.roll(hi,-m);g=max(1,int(np.ceil(ln/5.)));f=np.linspace(0,1,g+1)[:,None,None];P=p[lo]*(1-f)+p[hi]*f;C=Q[j[lo]].astype('f8')*(1-f)+Q[j[hi]]*f;R=r[lo]/l[lo][:,None]*(1-f)+r[hi]/l[hi][:,None]*f;R/=np.linalg.norm(R,axis=2,keepdims=True)
        i=np.arange(k);n=(i+1)%k;q=[np.r_[np.c_[i,n,n+k],np.c_[i,n+k,i+k]]+v*k for v in range(g)];cap=np.c_[np.zeros(k-2,int),i[1:-1],i[2:]];tt=np.vstack(q+[cap[:,::-1],cap+g*k]);V=P.reshape(-1,3);nn=np.cross(V[tt[0,1]]-V[tt[0,0]],V[tt[0,2]]-V[tt[0,0]])
        if nn@R.reshape(-1,3)[tt[0]].sum(0)<0:tt=tt[:,::-1]
        name=M[j[0]];crane=B[j[0]]>0;D=C.reshape(-1,4)
        if crane and name=='cable':D[:]=58,58,60,0 # measured in the photographs: steel wire glints
        if crane and name=='galv' and ln>4:D[:]=172,177,184,0 # the same for the stay bars
        k_.append(np.full(len(V),STEEL.index(name)));e_.append(V);t_.append(tt+c0);q_.append(D);b_.append(np.full(len(V),B[j[0]]));n_.append(R.reshape(-1,3));r_.append(np.full(len(V),l.mean()*k*np.sin(np.pi/k)/np.pi));c0+=len(V);gone[L[j[0]]]=True;count[(name,int(B[j[0]]))]=count.get((name,int(B[j[0]])),0)+1
    q=np.clip(np.vstack(q_).round(),0,255).astype(int);m=((q[:,:3]&3)==(2,1,3)).all(1);q[m,0]+=1 # that pattern marks felt
    print('  bars',sum(count.values()),count,'twisted',odd,'corners',c0,'triangles',sum(len(x) for x in t_));return gone[L[T[:,0]]],(np.vstack(e_),np.vstack(t_),q.astype(Q.dtype),np.concatenate(b_).astype('i8'),np.clip((np.vstack(n_)*127).round(),-127,127).astype('i1'),np.concatenate(r_)),np.concatenate(k_)
def weld(E,B):_,w=np.unique(np.c_[E,B] if B is not None else E,axis=0,return_inverse=True);return w.ravel()
def join(E,T,B,M,tol=.0003):
    """corners of open edges a hair apart become one place"""
    w=weld(E,B);W=np.zeros((w.max()+1,3));W[w]=E;t=w[T];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);e,_,_=opened(t[ok]);u=np.unique(e);p=cKDTree(W[u]).query_pairs(tol,output_type='ndarray')
    if not len(p):return E,0
    L=connected_components(coo_matrix((np.ones(len(p)),(u[p[:,0]],u[p[:,1]])),shape=(len(W),)*2),directed=False)[1];f=np.full(L.max()+1,-1);f[L[::-1]]=np.arange(len(L))[::-1];return W[f[L]][w],len(p)
def close(E,T,Q,B,N,M,tol=.0005):
    """edges with a neighbour's corner on them get that corner too"""
    tot=0
    for turn in range(6):
        w=weld(E,B);W=np.zeros((w.max()+1,3));W[w]=E;t=w[T];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);T=T[ok];t=t[ok];e,tr,c=opened(t);mw=np.empty(len(W),M.dtype);mw[w]=M;I,J,s,h,L=junctions(W,None,e,tol);k=mw[J]==M[T[tr[I],0]]
        if B is not None:bw=np.zeros(len(W),int);bw[w]=B;k&=bw[J]==B[T[tr[I],0]]
        I,J,s=I[k],J[k],s[k]
        if not len(I):break
        _,q=np.unique(tr[I],return_index=True);side=dict(zip(tr[I][q].tolist(),I[q].tolist()));k=np.array([side[a]==b for a,b in zip(tr[I].tolist(),I.tolist())]);I,J,s=I[k],J[k],s[k];o=np.lexsort((s,I));I,J,s=I[o],J[o],s[o] # one side of a triangle at a time
        nE,nQ,nT,nB,nN,nM=[],[],[],[],[],[];drop=np.zeros(len(T),bool);b=len(E);i=0
        while i<len(I):
            z=i
            while z<len(I) and I[z]==I[i]:z+=1
            f,sd=tr[I[i]],c[I[i]];A,Bv,C=T[f][sd],T[f][(sd+1)%3],T[f][(sd+2)%3];chain=[A];last=None
            for m in range(i,z):
                if J[m]==last or J[m]==w[C]:continue
                last=J[m];nE.append(W[J[m]]);a=s[m];x=Q[A].astype(float)*(1-a)+Q[Bv]*a;x=x.round().astype('u1');x[:3]=np.where(a<.5,Q[A][:3],Q[Bv][:3]) if B is not None else x[:3]
                if B is None:x[2]=(x[2]&254)|(Q[A][2]&1)
                x[3]=(Q[A] if a<.5 else Q[Bv])[3];nQ.append(x);nM.append(M[A])
                if B is not None:nB.append(B[A]);nN.append(N[A] if a<.5 else N[Bv])
                chain.append(b);b+=1
            if len(chain)==1:i=z;continue
            chain.append(Bv);nT+=[(chain[g],chain[g+1],C) for g in range(len(chain)-1)];drop[f]=True;i=z
        if not len(nE):break
        E=np.vstack([E,nE]);Q=np.vstack([Q,nQ]).astype('u1');M=np.r_[M,np.array(nM,M.dtype)];T=np.vstack([T[~drop],np.array(nT)]);tot+=int(drop.sum())
        if B is not None:B=np.r_[B,nB];N=np.vstack([N,nN]).astype('i1')
    return E,T,Q,B,N,M,tot
VIEWS=json.load(open('web/out/scene.json'))['views'];EYES=np.array([v['p'] for v in VIEWS],float)
def cut(E,T,size,lim=60000,most=110000):
    """triangles into compact pieces: none longer than size, except where single triangles are"""
    p=E[T];lo,hi=p.min(1),p.max(1);reach=np.maximum(np.abs(p[...,0]),np.where(p[...,1]<0,-p[...,1]*150/262,p[...,1])).max(1);ext=(hi-lo).max(1);G=[]
    big=ext>size*.45;cl=np.where(reach>700,3,np.where(reach>150,2,np.where(big,1,0)))
    gap=lambda c:np.sqrt(((np.clip(c[None],lo[:,None],hi[:,None])-c[None])**2).sum(2));near=gap(EYES).min(1)
    for v in VIEWS: # one can also come closer to what a view turns round
        if v['dist'][0]<=13:r=gap(np.array([v['t']],float))[:,0];near=np.where(r<=.6*v['dist'][0],np.minimum(near,v['dist'][0]-r),near)
    cl=np.where(cl==0,np.where(near<6.6,-2,np.where(near<14,-1,0)),cl) # what stands close to a camera gets a finer grid
    def go(i,limit):
        x=hi[i].max(0)-lo[i].min(0);nv=len(np.unique(T[i]))
        if (x.max()<=limit or limit==0) and nv<=lim and len(i)<=most:G.append(i);return
        c=(lo[i]+hi[i])/2;a=int(np.argmax(x));m=(c[:,a].min()+c[:,a].max())/2 if x.max()>limit>0 and nv<=lim else np.median(c[:,a]);k=c[:,a]<m
        if k.all() or not k.any():k=np.arange(len(i))<len(i)//2
        go(i[k],limit);go(i[~k],limit)
    for k in range(-2,4):
        i=np.where(cl==k)[0]
        if len(i):go(i,{0:size,-1:size/2,-2:size/4}.get(k,0))
    # small pieces join a neighbour as long as the two together stay within the limits
    B=[[lo[i].min(0),hi[i].max(0),i,cl[i[0]]] for i in G]
    for kind,reachable,small in((-2,size/4,most),(-2,size/2,700),(-1,size/2,most),(-1,size,700),(0,size,most),(0,size*2,2500),(0,size*4,900)):
        ch=True
        while ch:
            ch=False;B.sort(key=lambda b:len(b[2]))
            for a in range(len(B)):
                best=None
                if B[a][3]!=kind and not(kind==0 and B[a][3]==1 and reachable>size) or len(B[a][2])>small:continue
                for b in range(len(B)):
                    if b==a or B[b][3]!=kind and not(kind==0 and B[b][3]==1 and reachable>size):continue
                    if len(B[b][2])>small and (B[b][1]-B[b][0]).max()<=reachable/2:continue # a large, fine piece keeps its fine grid
                    l,h=np.minimum(B[a][0],B[b][0]),np.maximum(B[a][1],B[b][1]);x=(h-l).max()
                    if x<=reachable and len(B[a][2])+len(B[b][2])<=most and (best is None or x<best[0]) and len(np.unique(T[np.r_[B[a][2],B[b][2]]]))<=lim:best=(x,b,l,h)
                if best:x,b,l,h=best;n=[l,h,np.r_[B[a][2],B[b][2]],min(B[a][3],B[b][3])];B=[q for g,q in enumerate(B) if g not in(a,b)]+[n];ch=True;break
    return [b[2] for b in B]
def pieces(E,T,Q,B,N,size,R0=None):
    G=cut(E,T,size);w=weld(E,None);nw=w.max()+1;W=np.zeros((nw,3));W[w]=E;S=[]
    for i in G:p=W[np.unique(w[T[i]])];S.append(np.maximum(np.ceil(np.log2(np.maximum((p.max(0)-p.min(0))/65500,1e-9))),-13))
    for turn in range(8):
        st=np.full((nw,3),-99.)
        for i,s in zip(G,S):u=np.unique(w[T[i]]);st[u]=np.maximum(st[u],s)
        h=2.**st;R=np.where(st>-99,np.round(W/h)*h,W);ok=True;O=[]
        for g,(i,s) in enumerate(zip(G,S)):
            p=R[np.unique(w[T[i]])];l=np.floor(p.min(0)/2**s)*2**s;x=(p.max(0)-l)/2**s;O.append(l)
            if (x>65535).any():S[g]=s+(x>65535);ok=False
        if ok:break
    assert ok;out=[]
    for i,s,l in zip(G,S,O):
        c=W[w[T[i]]].mean(1);t=T[i[np.argsort(morton(c,c.min(0),(c.max(0)-c.min(0)).max()+1e-6),kind='stable')]];u,fi,inv=np.unique(t.ravel(),return_index=True,return_inverse=True);o=np.argsort(fi);rk=np.empty_like(o);rk[o]=np.arange(len(o));idx=rk[inv.ravel()];vs=u[o];q=(R[w[vs]]-l)/2**s;assert np.abs(q-q.round()).max()<1e-6 and q.min()>=0 and q.max()<=65535;q=q.round().astype(np.uint16)
        hw=np.maximum.accumulate(np.r_[-1,idx[:-1]])+1;code=(hw-idx).astype(np.uint16);v=[planes(q[:,a]) for a in range(3)]+[d8(Q[vs,a]) for a in range(4)]
        if B is not None:v.append(planes(B[vs].astype(np.uint16)));v+=[d8(N[vs,a].view('u1')) for a in range(3)]
        if R0 is not None:w0=np.clip((R0[vs]/.0008).round(),1,127).astype('u1')
        out.append(dict(**({} if R0 is None else dict(w=b64(w0))),n=len(vs),t=len(t),lo=[float(a) for a in l],s=[float(a) for a in 65535*2.**s],v=b64(np.concatenate(v)),i=b64(np.concatenate([(code&255).astype('u1'),(code>>8).astype('u1')]))))
    return out,R[w]-E
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('900');t0=time.time();BARS=[]
    for name,size in(('crew',62.),('stone',62.)):
        X=load(name);z=np.load('web/b_%s.npz'%name);bones=name=='crew'
        if bones:X['B0']=z['B'].astype('i8');X['N0']=z['N'].astype('f8')
        Q,B,N=attributes(X,bones);E,T,M=X['E'],X['T0'],X['M'].astype('U20');W=[]
        k,(e1,t1,q1,b1,n1,r1),k1=bars(E,T,Q,B,N,M)
        import barlight,json,os
        lit=barlight.run({name:(e1,t1,q1,b1,n1,r1)});ao,su=lit[name+'_ao'],lit[name+'_sun'];piv=np.array(list(json.load(open('web/out/scene.json'))['piv'].values()))[:,:2];up=n1[:,2]/127.
        crane=(b1>0)|(np.linalg.norm(e1[:,None,:2]-piv[None],axis=2).min(1)<2.7);ao=np.where(crane,np.minimum(ao*1.6,1),ao) # what stands free in the air also gets some light from below, as the photographs show
        # the paint of the cranes as the photographs show it against the sky
        f=q1.astype(float);y=crane&(k1==STEEL.index('steelR'));f[y]*=[1.19,.85,1,1];which=np.where(b1>0,b1,np.linalg.norm(e1[:,None,:2]-piv[None],axis=2).argmin(1)+1);y=crane&(k1==STEEL.index('steelY'))&(f[:,0]>150);f[y&(which!=3)]*=[1.08,.94,1.05,1];f[y&(which==3)]*=[.94,.98,1.2,1];f[:,:3]=np.clip(f[:,:3],0,255).round();m=((f[:,:3].astype(int)&3)==(2,1,3)).all(1);f[m,0]-=1;q1=f.astype(q1.dtype)
        q1[:,3]=(np.round(ao*31).astype(int)<<3)|np.round(su*7).astype(int);print('  on cranes',int(crane.sum()),'corners, sky',ao[crane].mean().round(2),'sun',su[crane].mean().round(2),'; elsewhere sky',ao[~crane].mean().round(2) if (~crane).any() else '','sun',su[~crane].mean().round(2) if (~crane).any() else '')
        for c in np.unique(b1):W+=pieces(e1,t1[b1[t1[:,0]]==c],q1,b1,n1,size,r1)[0]
        T=T[~k];BARS+=W
        E,nj=join(E,T,B,M);E,T,Q,B,N,M,nc=close(E,T,Q,B,N,M);P,mv=pieces(E,T,Q,B,N,size);u=np.unique(T);d=np.linalg.norm(mv[u],axis=1)
        print(name,'joined pairs',nj,'edges closed',nc,'triangles',len(T),'pieces',len(P),'moved by rounding (mm): half',(np.median(d)*1000).round(2),'99 of 100',(np.percentile(d,99)*1000).round(2),'most',(d.max()*1000).round(1),round(time.time()-t0,1),'s')
        for r in P:print('   ',r['n'],r['t'],'extent',np.round(r['s'],1).tolist(),'grid mm',(np.array(r['s'])/65.535).round(3).tolist())
        if bones:CREW=P
        else:
            s=np.cumsum([r['t'] for r in P]);c=int(np.searchsorted(s,s[-1]/2))+1;a=dump('stone1.json',P[:c]);b=dump('stone2.json',P[c:]);c=dump('crew.json',CREW+BARS);print('  files %.2f %.2f %.2f MB'%(a/1e6,b/1e6,c/1e6));print('   ',len(BARS),'pieces of bars',[(r['n'],r['t'],(np.array(r['s'])/65.535).round(3).tolist()) for r in BARS])
