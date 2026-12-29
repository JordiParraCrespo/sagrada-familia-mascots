"""the page's stone, finished: small reliefs measured in the photographs go in, and large plain faces get light of their own at finer steps, so that none is one flat grey.
Reads the state before from keepG2/fine_stone1/2.json, so it can run again: python3 finelight.py [norelief] [nolight]"""
import os;os.nice(5);open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,time,math,shutil,pickle,numpy as np
from pagegeo import unpack
import pagegeo
from web7 import bake,dump,SD,srgb
from lattice import pieces
from rays import scene
t0=time.time();say=lambda *a:print(*a,round(time.time()-t0,1),'s',flush=True);EPS=.05;AO,SU,LMIN=.12,.25,1.5
for n in(1,2):
    a,b='web/out/stone%d.json'%n,'keepG2/fine_stone%d.json'%n
    if not os.path.exists(b):shutil.copy2(a,b)
P,T,Q=[],[],[];o=0
for n in(1,2):
    for l in open('keepG2/fine_stone%d.json'%n).read().split('\n')[1:-2]:p,q,t=unpack(json.loads(l.rstrip(',')));P.append(p);Q.append(q);T.append(t+o);o+=len(p)
P,T,Q=np.vstack(P),np.vstack(T),np.vstack(Q).astype('u1');say('stone',len(P),len(T))
import square;SQ=None
if not os.environ.get('SUB'): # the square behind the church: its green box goes, paths, hedges and what stands there come (square.py)
    import lionbase,bankweb,bank,joint,clutter,gapweb;CLUT=[0,0];P=bank.lower(P);P=__import__('yard').slab(P) if os.path.exists('yard.on') else P;g=square.old(P[T]);g2=bankweb.old(P[T]);say('bank of the pond: old faces out',int(g2.sum()));g|=g2;g|=clutter.old(P[T]) if os.path.exists('clutter.on') else False;NEW5=os.path.exists('five.on') and os.path.exists('cross.on');import steelweb,crossnew,nets6;g|=crossnew.old(P[T]) if NEW5 else False;NETS=os.path.exists('nets.on');gn=nets6.old(P[T],Q[T]) if NETS else np.zeros(len(T),bool);say('nets as they were: faces out',int(gn.sum()));g|=gn;SQ=square.web()
    for W_ in [lionbase.web(),bankweb.web()]+([steelweb.cross()[1],steelweb.masts()] if NEW5 else [joint.web()])+[gapweb.web()]+([nets6.web()] if NETS else [])+([__import__('court').web()] if os.path.exists('court.on') else [])+([clutter.web()] if os.path.exists('clutter.on') else []):CLUT=[len(SQ[0]),len(SQ[0])+len(W_[0])] if str(W_[5][0]).startswith('cl_') else CLUT;SQ=(np.vstack([SQ[0],W_[0]]),np.vstack([SQ[1],np.asarray(W_[1],SQ[1].dtype)+len(SQ[0])]),np.vstack([SQ[2],W_[2]]),np.vstack([SQ[3],W_[3]]),np.r_[SQ[4],W_[4]],np.r_[np.asarray(SQ[5]).astype('U20'),W_[5].astype('U20')])
    n0=len(P);CLUT=[n0+k for k in CLUT];T=np.vstack([T[~g],(SQ[1]+n0).astype(T.dtype)]);c=np.c_[(srgb(SQ[2])*255).round(),np.full(len(SQ[0]),(26<<3)|7)].astype('u1');c[:,2]=(c[:,2]&254)|(SQ[4]>0);P=np.vstack([P,SQ[0]]);Q=np.vstack([Q,c]);SQ=(n0,)+SQ;say('the square: old faces out',int(g.sum()),'new',len(SQ[2]))
import ropeend;P,on=ropeend.bend(P);say('end of the tow rope',int(on.sum()))
import soft;P,on=soft.flag(P);say('points of the flag moved',int(on.sum()))
SUB=os.environ.get('SUB')
if SUB: # a trial on a part of it
    x0,x1,y0,y1=map(float,SUB.split(','));m=P[T].mean(1);k=(m[:,0]>x0)&(m[:,0]<x1)&(m[:,1]>y0)&(m[:,1]<y1);u,i=np.unique(T[k],return_inverse=True);P,Q,T=P[u],Q[u],i.reshape(-1,3);say('trial',len(P),len(T))
def total(P,T):return np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1).sum()/2
def loose(P,T):
    k=key(P)[T];e=np.stack([np.minimum(k,np.roll(k,-1,1)),np.maximum(k,np.roll(k,-1,1))],-1).reshape(-1,2);_,c=np.unique(e[:,0]*1000003^e[:,1],return_counts=True);return int((c==1).sum())
def key(p):q=np.round(np.asarray(p)*1024).astype(np.int64);return (q[...,0]*73856093)^(q[...,1]*19349663)^(q[...,2]*83492791)
def norm(A):n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);l=np.linalg.norm(n,axis=1,keepdims=True);return n/np.maximum(l,1e-12),l[:,0]/2
say('area',round(total(P,T),2),'open edges',loose(P,T))
if 'nolight' not in sys.argv:
    V2,T2,_,_=pagegeo.load('web/out') if not SUB else (P[:3],np.array([[0,1,2]]),0,0);R=pickle.load(open('web/r_city.pkl','rb'))[0] if not SUB else {};lay=pickle.load(open('g_city_layout.pkl','rb'));near=[]
    for(k,v,x,y,t) in lay:
        if math.hypot(x+20,y)<(420 if not SUB else 0):c,s=math.cos(t*math.pi/2),math.sin(t*math.pi/2);M=np.array([[c,-s,0],[s,c,0],[0,0,1]]);near+=[(b[1]@M.T+[x,y,0],b[2]) for b in R['blk%s%d'%(k,v)]]
    G=np.array([[-3000,-3000,-.6],[3000,-3000,-.6],[3000,3000,-.6],[-3000,3000,-.6]],float);S=scene([(P,T),(V2,T2)]+near+[(G,np.array([[0,1,2],[0,2,3]]))])[0];say('light scene')
    def lit(p,n,ns):a,s=bake(S,p+n*EPS,n,[SD],ns);return np.c_[a,s[:,0]]
    # corners as they are: place, colour, light, number (-1: new)
    A=P[T];C=Q[T][...,:3].astype('f4');L=np.stack([(Q[T][...,3]>>3)/31.,(Q[T][...,3]&7)/7.],-1);I=T.copy();n,ar=norm(A);e=np.linalg.norm(A-np.roll(A,-1,1),axis=2);W=e.max(1);c=A.mean(1)
    flag=(Q[T][...,2]&1).min(1)>0;inner=(ar>150)&((Q[T][...,3]>>3).max(1)==8)&((Q[T][...,3]&7).max(1)==0);cand=(W>1.6)&(ar>.6)&~(flag&(c[:,2]<.4))&~inner&~((T.min(1)>=CLUT[0])&(T.max(1)<CLUT[1]));say('large faces',int(cand.sum()),'of',len(T))
    i=np.where(cand)[0];a,b=lit(c[i],n[i],24),lit(c[i],-n[i],24)
    # the middle of a large face can lie inside a tower that stands on it: look at more spots before calling it hidden
    j=np.where((np.maximum(a.sum(1),b.sum(1))<.01)&(ar[i]>2))[0];k=np.repeat(j,12);w=np.random.default_rng(7).random((len(k),2));fl=w.sum(1)>1;w[fl]=1-w[fl];q=A[i[k]];q=q[:,0]+(q[:,1]-q[:,0])*w[:,:1]+(q[:,2]-q[:,0])*w[:,1:]
    for x,m in((a,n),(b,-n)):v=lit(q,m[i[k]],24).reshape(len(j),12,2);x[j]=np.take_along_axis(v,v.sum(2).argmax(1)[:,None,None],1)[:,0]
    say('large faces hidden in the middle only',int((np.maximum(a[j].sum(1),b[j].sum(1))>=.01).sum()),'of',len(j))
    back=(b.sum(1)>a.sum(1)+.02);N=n.copy();N[i[back]]*=-1;dark=np.maximum(a.sum(1),b.sum(1))<.01;cand[i[dark]]=False;say('of these in the open',int(cand.sum()))
    # what the photographs show well has its light from them: only faces with a spot that none of them sees are worked on
    from heal import Cam;from pdefs import PL
    i=np.where(cand)[0];g=A[i].mean(1);f1=np.repeat(np.arange(len(i)),np.clip((ar[i]/4).astype(int),0,90));w=np.random.default_rng(5).random((len(f1),2));fl=w.sum(1)>1;w[fl]=1-w[fl];a=A[i[f1]] # four spots on every face, and on the large ones as many more as their size asks for
    pts=np.concatenate([g]+[A[i,k]*.8+g*.2 for k in range(3)]+[a[:,0]+(a[:,1]-a[:,0])*w[:,:1]+(a[:,2]-a[:,0])*w[:,1:]]);of=np.concatenate([np.tile(np.arange(len(i)),4),f1]);nn=N[i][of];best=np.zeros(len(pts));say('spots',len(pts))
    for q in json.load(open('web/out/scene.json'))['plates']:
        if q not in PL:continue
        c=Cam(**PL[q]);x,y,z=c.proj(pts);d=c.p-pts;L_=np.linalg.norm(d,axis=1);d/=L_[:,None];ct=(nn*d).sum(1);k=np.where((z>max(c.near,.5))&(x>2)&(x<c.w-2)&(y>2)&(y<c.h-2)&(ct>.12)&(np.minimum(ct*4,1)*c.f/L_>best))[0]
        if not len(k):continue
        h=S.run((pts[k]+nn[k]*EPS).astype('f4'),d[k].astype('f4'),output=1);free=(h['primID']<0)|(h['tfar']>L_[k]-max(c.near,1.));best[k[free]]=(np.minimum(ct*4,1)*c.f/L_)[k[free]]
    miss=best<6
    # and only if somebody can stand where it is seen at a size that matters
    r=np.random.default_rng(3);E=[]
    for v in json.load(open('web/out/scene.json'))['views']:
        p,t=np.array(v['p'],float),np.array(v['t'],float);a0=math.degrees(math.atan2(*(p-t)[[1,0]]));k=r.random((60,3));lo,hi=v['az'] or (-180,180);az=np.radians((a0 if v['az'] else 0)+lo+(hi-lo)*k[:,0]);po=np.radians(v['polar'][0]+(v['polar'][1]-v['polar'][0])*k[:,1]);d=v['dist'][0]*(v['dist'][1]/v['dist'][0])**k[:,2];e=t+d[:,None]*np.c_[np.sin(po)*np.cos(az),np.sin(po)*np.sin(az),np.cos(po)];e[:,2]=np.maximum(e[:,2],.5);E+=list(e)
    met=np.zeros(len(pts),bool);size=W[i][of]
    for e in E:
        j=np.where(miss&~met)[0];d=e-pts[j];L_=np.linalg.norm(d,axis=1);d/=L_[:,None];u=((nn[j]*d).sum(1)>.05)&(size[j]/L_*1500>14);k=j[u]
        if len(k):h=S.run((pts[k]+nn[k]*EPS).astype('f4'),d[u].astype('f4'),output=1);met[k[(h['primID']<0)|(h['tfar']>L_[u])]]=True
    lost=np.zeros(len(i),bool);lost[of[miss&met]]=True;say('spots that no photograph shows',int(miss.sum()),'seen from somewhere',int((miss&met).sum()),'on faces',int(lost.sum()));cand[i[~lost]]=False;say('with spots that no photograph shows',int(cand.sum()),'m2 %.0f of %.0f'%(ar[i[lost]].sum(),ar[i].sum()));own=np.zeros(len(T),bool);new=0
    for level in range(6):
        i=np.where(cand)[0]
        if not len(i):break
        a=A[i];g=a.mean(1);inn=lambda p:p+(g-p)*(.05/np.maximum(np.linalg.norm(g-p,axis=1),.05))[:,None];ns=48;ni=N[i]
        co=np.stack([lit(inn(a[:,k]),ni,ns) for k in range(3)],1);mi=np.stack([lit(inn((a[:,k]+a[:,(k+1)%3])/2),ni,ns) for k in range(3)],1);ce=lit(g,ni,ns);w=np.array([1/AO,1/SU]);sunny=np.clip((ni@SD)*2.2,0,1)
        er=lambda x,y:(np.abs(x-y)*np.stack([np.ones(len(i)),sunny],1).reshape((len(i),)+(1,)*(x.ndim-2)+(2,))*w).max(-1)
        l=L[i];avg=lambda q:(q+np.roll(q,-1,1))/2;bad=np.maximum(np.maximum(er(co,l).max(1),er(mi,avg(l)).max(1)),er(ce,l.mean(1)))>1;need=np.maximum(er(mi,avg(co)).max(1),er(ce,co.mean(1)))>1;huge=np.linalg.norm(a-np.roll(a,-1,1),axis=2).max(1)>6.;bad|=huge;need|=huge # a shadow can hide between the seven spots of a very large face
        L[i[bad]]=co[bad];I[i[bad]]=-1;own[i[bad]]=True;ed=np.linalg.norm(a-np.roll(a,-1,1),axis=2);sp=bad&need&(ed.max(1)>LMIN);mark=np.zeros((len(i),3),bool);mark[sp]=(ed>.55*ed.max(1,keepdims=True))[sp];say('step',level,'faces',len(i),'light was wrong',int(bad.sum()),'to be divided',int(sp.sum()))
        if not sp.any():break
        kc=key(A);ke=np.stack([np.minimum(kc,np.roll(kc,-1,1)),np.maximum(kc,np.roll(kc,-1,1))],-1);ke=ke[...,0]*1000003^ke[...,1];ms=np.unique(ke[i][mark]);mk=np.isin(ke,ms);hit=np.where(mk.any(1))[0]
        Mp=(A[hit]+np.roll(A[hit],-1,1))/2;Mc=(C[hit]+np.roll(C[hit],-1,1))/2;Ml=(L[hit]+np.roll(L[hit],-1,1))/2;pos=np.full(len(A),-1);pos[i]=np.arange(len(i));q=pos[hit];q2=q>=0;q2[q2]&=bad[q[q2]];Ml[q2]=mi[q[q2]]
        cnt=mk[hit].sum(1);r=np.where(cnt==1,mk[hit].argmax(1),np.where(cnt==2,(~mk[hit]).argmax(1)+1,0))%3;ix=(np.arange(3)[None]+r[:,None])%3;tk=lambda x:np.take_along_axis(x,ix.reshape(ix.shape+(1,)*(x.ndim-2)),1) if x.ndim>2 else np.take_along_axis(x,ix,1)
        X={k:(tk(v[hit]),tk(m)) for k,v,m in(('A',A,Mp),('C',C,Mc),('L',L,Ml))};Ih=tk(I[hit]);out={k:[] for k in('A','C','L','I','p')}
        def emit(sel,pat):
            for t in pat:
                for k in 'ACL':v,m=X[k];out[k].append(np.stack([v[sel,j] if j<3 else m[sel,j-3] for j in t],1))
                out['I'].append(np.stack([Ih[sel,j] if j<3 else np.full(sel.sum(),-1) for j in t],1));out['p'].append(hit[sel])
        emit(cnt==1,((0,3,2),(3,1,2)));emit(cnt==2,((3,1,4),(0,3,4),(0,4,2)));emit(cnt==3,((0,3,5),(3,1,4),(5,4,2),(3,4,5)))
        keep=np.ones(len(A),bool);keep[hit]=False;p=np.concatenate(out['p']);A=np.concatenate([A[keep]]+out['A']);C=np.concatenate([C[keep]]+out['C']);L=np.concatenate([L[keep]]+out['L']);I=np.concatenate([I[keep]]+out['I']);N=np.concatenate([N[keep],N[p]]);own=np.concatenate([own[keep],own[p]]);cand=np.zeros(len(A),bool);cand[int(keep.sum()):]=True;_,ar=norm(A);par=np.zeros(len(keep),bool);par[i[bad]]=True;cand[int(keep.sum()):]=par[p]
    # the same place on the same plane has one light, taken with many more rays
    f,k=np.where(I<0);p=A[f,k];nn=N[f];lk=key(p)^(np.round(nn*8).astype(np.int64)@np.array([7,911,104729]));u,first,inv=np.unique(lk,return_index=True,return_inverse=True);inv=inv.ravel();g=A[f].mean(1);q=p+(g-p)*(.05/np.maximum(np.linalg.norm(g-p,axis=1),.05))[:,None];v=lit(q[first],nn[first],224);o_=own[f];w=np.zeros(len(u),bool);w[inv[o_]]=True;say('corners with light of their own',int(w.sum()));L[f[w[inv]],k[w[inv]]]=v[inv[w[inv]]]
    rgba=np.c_[np.clip(np.round(C[f,k]),0,255),(np.round(L[f,k,0].clip(0,1)*31).astype(int)<<3)|np.round(L[f,k,1].clip(0,1)*7).astype(int)].astype('u1')
    odd=(Q[T][...,2]&1).max()>0;fl=np.round(C[f,k,2]).astype(int);rgba[:,2]=(fl&254)|0 # none of these is level ground
    kk=np.c_[key(p),rgba.view('u4').astype(np.int64).ravel()];uu,fi,iv=np.unique(kk,axis=0,return_index=True,return_inverse=True);iv=iv.ravel();I[f,k]=len(P)+iv;P=np.vstack([P,p[fi]]);Q=np.vstack([Q,rgba[fi]]);T=I;say('now',len(T),'faces');say('area',round(total(P,T),2),'open edges',loose(P,T))
if 'norelief' not in sys.argv and os.path.exists('web/relief.pkl'):
    from tint import light;from web7 import vn;o=len(P);mm=0;RV,RT,RQ,RN=[],[],[],[];ro=0
    for a in pickle.load(open('web/relief.pkl','rb')):
        V,t,Lr=a['V'],a['T'],a['rad'];M=vn(V,t);M*=np.sign((M*(a['eye']-V)).sum(1))[:,None];ao=np.full(len(V),.45);sh,su=light(M,ao,np.zeros(len(V))),light(M,ao,np.ones(len(V)));lum=lambda x:x@np.array([.25,.65,.1]);s=(lum(Lr)>lum(sh)*.5)&(M@SD>.08);al=np.clip(Lr/np.where(s[:,None],su,sh),.02,.8);q=np.c_[(srgb(al)*255).round(),(np.round(ao*31).astype(int)<<3)|np.round(s*7.).astype(int)].astype('u1');q[:,2]&=254;P=np.vstack([P,V]);Q=np.vstack([Q,q]);T=np.vstack([T,t+o]);o+=len(V);mm+=len(t);RV.append(V);RT.append(t+ro);RQ.append(np.c_[al,ao,s]);RN.append(M);ro+=len(V)
    say('relief faces',mm)
    # the same for the step that fits the photographs to the model
    bk='keepG2/relief_b_stone.npz'
    if not os.path.exists(bk):shutil.copy2('web/b_stone.npz',bk)
    z=dict(np.load(bk));n0=len(z['V']);j=lambda k,b:np.concatenate([z[k],np.asarray(b).astype(z[k].dtype)]);v,q=np.vstack(RV),np.vstack(RQ);z.update(V=j('V',v),C=j('C',q[:,:3]),N=j('N',np.vstack(RN)),ao=j('ao',q[:,3]),vis=j('vis',q[:,4] if z['vis'].ndim==1 else q[:,4:5]),B=j('B',np.zeros(len(v))),M=j('M',np.array(['carved']*len(v))),T=np.vstack([z['T'],(np.vstack(RT)+n0).astype(z['T'].dtype)]));np.savez('web/b_stone.npz',**z);say('b_stone',n0,'->',len(z['V']))
if SQ is not None:
    n0,V,t,C_,N_,F_,M_=SQ;v=lit(V,N_,64) if 'nolight' not in sys.argv else np.tile([.8,1.],(len(V),1));k_=slice(CLUT[0]-n0,CLUT[1]-n0);v[k_]=np.maximum(v[k_],lit(V[k_],-N_[k_],64)) if CLUT[1]>CLUT[0] and 'nolight' not in sys.argv else v[k_];assert np.allclose(P[n0:n0+len(V)],V);Q[n0:n0+len(V),3]=(np.round(v[:,0].clip(0,1)*31).astype(int)<<3)|np.round(v[:,1].clip(0,1)*7).astype(int);v2=v;say('light of the square %.2f %.2f'%tuple(v.mean(0)))
if os.path.exists('web/chips.npz') and not SUB: # the larger splinters around the carver are shapes of their own (chipweb.py), so that they stay in place from every side
    from web7 import vn;c=np.load('web/chips.npz');V=c['V'].astype('f8');t=c['T'].astype(T.dtype);M=vn(V,t);b=(P>[-5.75,-58.15,.30]).all(1)&(P<[-4.05,-56.85,.73]).all(1);rgb=np.median(Q[b][:,:3],0) if b.any() else np.array([216,198,162.]);g=c['G'];z0=np.full(g.max()+1,9.);np.minimum.at(z0,g,V[:,2]);up=((V[:,2]-z0[g])/.03).clip(0,1)
    v=lit(V,M,64) if 'nolight' not in sys.argv else np.tile([.7,1.],(len(V),1));ao=v[:,0]*(.55+.45*up);q=np.c_[np.tile(rgb,(len(V),1)).round(),(np.round(ao*31).astype(int)<<3)|np.round(v[:,1]*7.).astype(int)].astype('u1');q[:,2]&=254;o=len(P);P=np.vstack([P,V]);Q=np.vstack([Q,q]);T=np.vstack([T,t+o]);say('splinters',len(np.unique(g)),'faces',len(t),'colour',rgb.tolist(),'corners of the block',int(b.sum()),'light %.2f %.2f'%(ao.mean(),v[:,1].mean()))
    z=dict(np.load('keepI/b_stone.nochips.npz'));z['V']=bank.lower(ropeend.bend(z['V'])[0]).astype('f4');z['V']=__import__('yard').slab(z['V']) if os.path.exists('yard.on') else z['V'];A_=z['V'][z['T']];z['T']=z['T'][~(square.old(A_)|bankweb.old(A_)|(clutter.old(A_) if os.path.exists('clutter.on') else False)|(crossnew.old(A_) if NEW5 else False)|((z['M'].astype(str)[z['T'][:,0]]=='net') if NETS else False))];del A_;n0=len(z['V']);j=lambda k,x:np.concatenate([z[k],np.asarray(x).astype(z[k].dtype)]);l=rgb/255.;l=np.where(l<=.04045,l/12.92,((l+.055)/1.055)**2.4);z.update(V=j('V',V),C=j('C',np.tile(l,(len(V),1))),N=j('N',M),ao=j('ao',ao),vis=j('vis',v[:,1] if z['vis'].ndim==1 else v[:,1:2]),B=j('B',np.zeros(len(V))),M=j('M',np.array(['stonenew']*len(V))),T=np.vstack([z['T'],(t+n0).astype(z['T'].dtype)]));
    if SQ is not None:_,sV,sT,sC,sN,sF,sM=SQ;n1=len(z['V']);z.update(V=j('V',sV),C=j('C',sC),N=j('N',sN),ao=j('ao',v2[:,0]),vis=j('vis',v2[:,1] if z['vis'].ndim==1 else v2[:,1:2]),B=j('B',np.zeros(len(sV))),M=j('M',sM),T=np.vstack([z['T'],(sT+n1).astype(z['T'].dtype)]))
    np.savez('web/b_stone.npz',**z);say('b_stone with splinters',n0,'->',len(z['V']))
if not SUB: # what lies about on the scaffolds carries a mark in its colour, so that the page can leave it out; nothing else may carry it
    m=np.zeros(len(P),bool);m[CLUT[0]:CLUT[1]]=CLUT[1]-CLUT[0]<len(P)//2 and CLUT[1]>CLUT[0];k=~m&((Q[:,0]&3)==3)&((Q[:,1]&3)==3)&((Q[:,2]&3)==0);Q[k,0]^=1;Q[m,0]|=3;Q[m,1]|=3;Q[m,2]&=252;say('marked as clutter',int(m.sum()),'moved off the mark',int(k.sum()))
if SUB:np.savez('web/t_fine.npz',P=P,T=T,Q=Q);sys.exit()
A=P[T];_,ar=norm(A);T=T[(ar>1e-9)&(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];X,mv=pieces(P.astype('f8'),T,Q,None,None,62.);s=np.cumsum([r['t'] for r in X]);c=int(np.searchsorted(s,s[-1]/2))+1;a,b=dump('stone1.json',X[:c]),dump('stone2.json',X[c:]);say('pieces',len(X),'files %.2f %.2f MB'%(a/1e6,b/1e6),'moved by rounding at most %.1f mm'%(np.linalg.norm(mv[np.unique(T)],axis=1).max()*1000))
