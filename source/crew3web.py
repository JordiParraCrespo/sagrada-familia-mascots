"""the third edition of the mascots in the page's light model: stuffed bodies, rounder limbs, vests, belts, eyes and boots that follow. After plugs.py and whole.py.  python3 crew3web.py [fresh]"""
import os;os.nice(3);open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,time,base64,shutil,pickle,numpy as np;t0=time.time()
from scipy.spatial import cKDTree
from web7 import *
from tint import unpack
from clawd import rbox
from clawd import f3
import soft
PILE=.085 # how far out the plush is as good as solid (units: 1 = 1/8 of a mascot's width); the same number stands in shaders.js
OLD=.06
for a,b in(('web/out/crew.json','keepI/w_crew.json'),('web/b_crew.npz','keepI/w_b_crew.npz')):
    if 'fresh' in sys.argv or not os.path.exists(b):shutil.copy2(a,b)
MT=pickle.load(open('crewmat.pkl','rb'));import dangle;MT={i_:dangle.parts(i_,p_) for i_,p_ in MT.items()};J=json.load(open('web/out/scene.json'));CR=J['crew'];sz=np.array([c['s'] for c in CR]);S=dict(np.load('web/b_stone.npz'));Y=dict(np.load('keepI/w_b_crew.npz'));V0=Y['V'].astype('f8');N0=Y['N'].astype('f8');M=Y['M'].astype(str);YB=Y['B'].astype(int);yw=np.where(YB>=4,(YB-4)//8,-1);yb=np.where(YB>=4,(YB-4)%8,-1);T0=Y['T']
import joint;g_=joint.old(V0[T0])&(M[T0[:,0]]=='steelB');T0=T0[~g_] # the plain feet of the last piece of the cross: finelight.py puts a bolted joint in their place
np0,np1=len(np.load('keepG2/b_crew_noplug.npz')['V']),int(open('keepI/plug_end.txt').read());plug=np.zeros(len(V0),bool);plug[np0:np1]=1;assert (M[plug]=='felt').all(),'fillings'
P,T,Q,B,NN,BARS=[],[],[],[],[],[];o=0
for l in open('keepI/w_crew.json').read().split('\n')[1:-2]:
    r=json.loads(l.rstrip(','))
    if r.get('w'):BARS.append(r);continue
    _,pos,tone,t=unpack(r);n=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1');b=np.cumsum(v[10*n:11*n].astype(np.uint16)+(v[11*n:12*n].astype(np.uint16)<<8)).astype(np.uint16);nor=np.stack([np.cumsum(v[(12+a)*n:(13+a)*n]).astype('u1').view('i1') for a in range(3)],1)/127.;P.append(pos);T.append(t+o);Q.append(tone.astype('u1'));B.append(b.astype('i4'));NN.append(nor);o+=n
P,T,Q,B,NN=(np.concatenate(x) for x in(P,T,Q,B,NN));P=P.astype('f8');h_=joint.old(P[T]);T=T[~h_];print('feet of the last piece: faces out',int(g_.sum()),'and',int(h_.sum()));felt=(Q[:,0]%4==2)&(Q[:,1]%4==1)&(Q[:,2]%4==3);w=np.where(B>=4,(B-4)//8,-1);bone=np.where(B>=4,(B-4)%8,-1)
for i_,x_ in {}.items(): # one worker takes a step to the left, out of the ladder
    dx=x_-(-76.384);P[w==i_,0]+=dx;V0[yw==i_,0]+=dx;CR[i_]['p'][0]=x_;MT[i_]=[(a_,W_+dx*np.array([[0,0,0,1.],[0]*4,[0]*4,[0]*4]),G_) for a_,W_,G_ in MT[i_]];print('stepped aside',i_,int((w==i_).sum()),int((yw==i_).sum()))
E0=V0-N0*((M=='felt')*OLD*np.where(yw>=0,sz[yw],0))[:,None];K=cKDTree(np.c_[E0,YB*20.,N0*.02]);d,j=K.query(np.c_[P,B*20.,NN*.02],workers=4);e=np.linalg.norm(E0[j]-P,axis=1);print('page corners found: half within %.4f m, all but 1 in 1000 within %.4f, most %.4f'%(np.median(e),np.percentile(e,99.9),e.max()),round(time.time()-t0,1),'s')
pplug=felt&plug[j]
# what lies on the body goes with it
V1=V0.copy();N1=N0.copy()
# the carver's arm and chisel reach the stone
RE,AO=soft.reach(CR[soft.MASON]);MT[soft.MASON]=[(a,(RE@W if a=='c_P:chisel' or (a=='c_arm' and np.linalg.norm(W[:3,3]-AO[:3,3])<.05) else W),G) for a,W,G in MT[soft.MASON]];qc=np.where((yw==soft.MASON)&(yb==7)&(M!='felt'))[0];V1[qc]=V0[qc]@RE[:3,:3].T+RE[:3,3];N1[qc]=N0[qc]@RE[:3,:3].T;print('chisel',len(qc),'corners, arm as expected within',min(np.linalg.norm(W[:3,3]-(RE@AO)[:3,3]) for a,W,G in MT[soft.MASON] if a=='c_arm').round(4))
def moved(L,f):return f(L)-L
def turned(L,n,f,h=.02): # the direction of a surface after the shape has moved it: from three points of it
    a=np.cross(n,np.where(np.abs(n[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]));a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(n,a);u=f(L+a*h)-f(L-a*h);v=f(L+b*h)-f(L-b*h);m=np.cross(u,v);m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12;return m*np.sign((m*n).sum(1,keepdims=True)+1e-12)
cnt={}
def go(q,W,f,nm):
    if not len(q):return
    I=np.linalg.inv(W[:3,:3]);L=(V0[q]-W[:3,3])@I.T;n=N0[q]@W[:3,:3];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;V1[q]+=moved(L,f)@W[:3,:3].T;m=turned(L,n,f)@I;N1[q]=m/(np.linalg.norm(m,axis=1,keepdims=True)+1e-12);cnt[nm]=cnt.get(nm,0)+len(q)
# what lies on a hand lies on the pile, not in it
up=0
from crew3seat import seat
for i,pa in MT.items():
    th=[a for a,_,_ in pa if a in('c_P:mug','c_P:bread','c_P:apple','c_P:radio')]
    if th:q=np.where((yw==i)&(yb==6)&(M!='felt'))[0];Wb_=next(W for a,W,_ in pa if a=='c_body');H_=Wb_@seat(th[0][4:])@np.linalg.inv(Wb_);V1[q]=V0[q]@H_[:3,:3].T+H_[:3,3];R_=H_[:3,:3];N1[q]=N0[q]@R_.T;up+=len(q)
print('things seated on their paws',up,'corners')
from collections import defaultdict
NV,NT,NC,NBo,NNo=[],[],[],[],[];o=0;near=[]
KIT={}
def kit(kind,n):
    """a part in the mascot's own units: the renderer's shape on a coarser grid"""
    if (kind,n) not in KIT:
        if kind=='body':V,T_,Nn=rbox((4,2.3,2.6),.42,n,puff=.10);V=V+Nn*((f3(V*.55)-.45)*.16)[:,None]+np.array([0,0,4.]);V=soft.body(V)
        elif kind in('leg','tucked'):
            V,T_,Nn=rbox((.5,.58,.95),.2,n);V=V+Nn*((f3(V*1.3+7)-.45)*.07)[:,None]+np.array([0,0,-.72]);V=soft.leg(V)
            if kind=='tucked': # a leg in a boot ends inside the shaft, pile and all: one row of corners just above the rim, the next one below it and drawn in
                z=V[:,2].copy();rim=(z<-.25)&(z>-.62) if n>=4 else (z<.14)&(z>-.3);low=z<=(-.62 if n>=4 else -.3);V[rim,2]=-.44+.15*(z[rim]-z[rim].mean());V[low,2]=-.64;V[low,:2]=V[low,:2]*.76+[0,.03]
        else:V,T_,Nn=rbox((1.2,.70,.66),.3,n);V=V+Nn*((f3(V*1.3+7)-.45)*.07)[:,None]+np.array([.95,0,0]);V=soft.arm(V)
        f=np.cross(V[T_[:,1]]-V[T_[:,0]],V[T_[:,2]]-V[T_[:,0]]);m=np.zeros_like(V)
        for a in range(3):np.add.at(m,T_[:,a],f)
        m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12
        if kind=='body' and n>=12 and os.path.exists('seams.on'):import seams;V,T_,m=seams.page(V,T_,.095 if n==13 else .15)
        KIT[kind,n]=V,T_,m
    return KIT[kind,n]
fc=felt[T].all(1)&~pplug[T].all(1);nbody=np.bincount(w[T[fc&(bone[T[:,0]]==0),0]],minlength=len(CR))
for i,parts in MT.items():
    n=defaultdict(list)
    for a,W,_ in parts:n[a[2:]].append(W)
    W=n['body'][0];me=yw==i;go(np.where(me&np.isin(M,['hivis','hiviso']))[0],W,soft.body,'vest')
    if n['belt']:
        go(np.where(me&(yb==0)&(M=='leather'))[0],W,soft.belt,'belt');q=np.where(me&(yb==0)&np.isin(M,['galv','steelK','steelW']))[0];L=(V0[q]-W[:3,3])@np.linalg.inv(W[:3,:3]).T;go(q[(np.abs(L-[0,-2.45,1.62])<[.40,.15,.40]).all(1)],W,soft.buckle,'buckle')
    for k,We in enumerate(n['eye']):
        L0=(np.linalg.inv(W)@We)[:3,3];sx=1 if L0[0]>0 else -1;s_,a,x=soft.eye(sx);ca,sa,cx,sn=np.cos(a),np.sin(a),np.cos(x),np.sin(x);R=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]])@np.array([[1,0,0],[0,cx,-sn],[0,sn,cx]]);q=np.where(me&(M=='eye'))[0];L=(V0[q]-W[:3,3])@np.linalg.inv(W[:3,:3]).T;q=q[np.sign(L[:,0])==sx];go(q,W,lambda L,R=R,L0=L0,s_=s_:soft.pebble(L-L0)@R.T+L0+s_,'eye')
    for k,Wb in enumerate(n['boot'][:4]):go(np.where(me&(M=='rubber')&(yb==1+k))[0],Wb,soft.boot,'boot')
    big=nbody[i]>=400;near.append(big);old=np.where((w==i)&felt&~pplug)[0];tr=cKDTree(P[old]) if len(old) else None
    for kind,Ws,b0,g in(('body',n['body'],0,(13 if i==soft.MASON else 12) if big or i==soft.MASON else 6),('leg',n['leg'][:4],1,5 if big else 2),('arm',n['arm'][:2],6,6 if big else 3)):
        for k,Wp in enumerate(Ws):
            in_=kind=='leg' and k<len(n['boot']);V,t,m=kit('tucked' if in_ else kind,g);t=t[(V[t][...,2]>-.56).any(1)] if in_ else t;v=V@Wp[:3,:3].T+Wp[:3,3];m=m@np.linalg.inv(Wp[:3,:3]);m/=np.linalg.norm(m,axis=1,keepdims=True);NV.append(v);NT.append(t+o);NNo.append(m);NBo.append(np.full(len(v),4+8*i+b0+k));NC.append(Q[old[tr.query(v)[1]]][:,:3] if tr else np.tile(Q[felt][0][:3],(len(v),1)));o+=len(v)
NV,NT,NC,NBo,NNo=(np.concatenate(x) for x in(NV,NT,NC,NBo,NNo));nw=(NBo-4)//8;print('moved with the body',cnt,'near mascots',sum(near),'new felt corners',len(NV),'faces',len(NT),round(time.time()-t0,1),'s')
yfelt=(M=='felt')&~plug;keepT=~yfelt[T0].any(1)
if os.path.exists('feltratio.npz') and 'plain' not in sys.argv: # the colour of the new pile as the photographs show it (felttint.py)
    import turned;G_=np.load('feltratio.npz');d_,j_=cKDTree(np.c_[turned.turn(G_['V'],(G_['B'].astype(int)-4)//8,back=True) if 'turned' in G_.files and bool(G_['turned']) else G_['V'],G_['B']*20.]).query(np.c_[NV+NNo*(PILE*sz[nw])[:,None],NBo*20.]);r_=np.where((d_<.05)[:,None],G_['R'][j_],np.exp(np.log(G_['R']).mean(0)));import felt as felt_shades;own_=np.array([felt_shades.own(i,m['p']) for i,m in enumerate(CR)])**2.1;r_=r_*own_[nw];l_=np.where(NC<=.04045*255,NC/255./12.92,((NC/255.+.055)/1.055)**2.4)*r_;x_=(np.where(l_<=.0031308,l_*12.92,1.055*np.maximum(l_,1e-9)**(1/2.4)-.055)*255).clip(8,250).astype(int);NC=(x_//4*4+np.array([2,1,3])).astype('u1');print('felt colour from the photographs, mean factor',r_.mean(0).round(2))
# under a vest: what it covers entirely is left out, what lies near its edges is pressed flat, so that no plush comes through the cloth
ve=np.isin(M,['hivis','hiviso']);fv=T0[ve[T0].all(1)];u,i_=np.unique(fv,return_inverse=True);SVst=scene([(V1[u],i_.reshape(-1,3))])[0];vw=yw[fv[:,0]];bodyv=(NBo-4)%8==0;s_=sz[nw];q=np.where(bodyv)[0];hit=np.full(len(NV),np.inf)
r_=SVst.run((NV[q]-NNo[q]*(.30*s_[q])[:,None]).astype('f4'),NNo[q].astype('f4'),output=1);ok=(r_['primID']>=0);same=np.zeros(len(q),bool);same[ok]=vw[r_['primID'][ok]]==nw[q][ok];hit[q[same]]=r_['tfar'][same]/s_[q[same]]-.30 # in the mascot's units, from the cloth of the body outwards
cov=hit<.55;E_=np.concatenate([NT[:,[0,1]],NT[:,[1,2]],NT[:,[2,0]]]);E_=np.concatenate([E_,E_[:,::-1]]);deep=cov.copy();np.logical_and.at(deep,E_[:,0],cov[E_[:,1]]);room=np.where(cov,hit,np.inf);r2=room.copy();np.minimum.at(r2,E_[:,0],room[E_[:,1]]);press=np.where(cov,np.clip(PILE+.035-np.minimum(r2,.4),0,.30),0);
belted=np.array([any(p[0]=='c_belt' for p in MT[i]) for i in range(len(CR))]);BI={i:next(W for n,W,G in MT[i] if n=='c_body') for i in MT};LZ=np.full(len(NV),-9.);LN=np.zeros(len(NV))
for i in np.where(belted)[0]:
    k=np.where(bodyv&(nw==i))[0];I=np.linalg.inv(BI[i][:3,:3]);LZ[k]=((NV[k]-BI[i][:3,3])@I.T)[:,2];LN[k]=(NNo[k]@BI[i][:3,:3])[:,2]/s_[k]
press=np.maximum(press,np.where((LZ>1.25)&(LZ<2.05)&(np.abs(LN)<.8),.045,0)) # and under the belt
NV=NV-NNo*(press*s_)[:,None];n_=len(NT);NT=NT[~deep[NT].all(1)];print('under vests: corners covered',int(cov.sum()),'pressed',int((press>0).sum()),'faces left out',n_-len(NT))
import fewer,slump;hm=np.array([i in set(fewer.who()) for i in range(len(CR)+1)]);NT=NT[~hm[nw[NT[:,0]]]] # those who have gone home (fewer.py)
u=np.unique(NT);mp=np.full(len(NV),-1);mp[u]=np.arange(len(u));NT=mp[NT];NV,NC,NBo,NNo,nw=NV[u],NC[u],NBo[u],NNo[u],nw[u]
# some of the workers face the wall they are building (turned.py)
import turned
V1,N1=turned.turn(V1,yw),turned.turn(N1,yw,vec=True);NV,NNo=turned.turn(NV,nw),turned.turn(NNo,nw,vec=True)
import sheetroom,sheets;HV,HN,HT,Hw=sheets.build(MT,CR,V1,M,yw);keepT=keepT&~(M[T0]=='blueprint').all(1);bpv=np.where(M=='blueprint')[0];HC=Y['C'][bpv].mean(0)
V1,NV=sheetroom.press(V1,HV,HT,Hw,M,yw,sz,NV,NNo,NBo,nw,PILE,np.array([np.array(m['p'])+[0,0,4*m['s']] for m in CR]))
keepT=keepT&~hm[yw[T0[:,0]]];n_=len(T);T=T[~hm[w[T[:,0]]]];HT=HT[~hm[Hw[HT[:,0]]]];u=np.unique(HT);mp=np.full(len(HV),-1);mp[u]=np.arange(len(u));HT=mp[HT];HV,HN,Hw=HV[u],HN[u],Hw[u];print('workers gone home',int(hm.sum()),'faces out in the page',n_-len(T))
V1,N1,NV,NNo,HV,HN=slump.page(V1,yw),slump.vec(N1,yw),slump.page(NV,nw),slump.vec(NNo,nw),slump.page(HV,Hw),slump.vec(HN,Hw) # stuffed bodies lean (slump.py)
SV=NV+NNo*(PILE*sz[nw])[:,None]
# what hangs from the cranes, as it is now: the glazed arm of the great cross with its flange, and the rolled beam (steelweb.py)
NEW5=os.path.exists('five.on') and os.path.exists('cross.on');LV,LT,LC,LN,LB,LM=np.zeros((0,3)),np.zeros((0,3),int),np.zeros((0,3)),np.zeros((0,3)),np.zeros(0,int),np.zeros(0,'U20')
if NEW5:
    import steelweb,crossnew
    was=lambda A,m,b:(crossnew.oldup(A)&(b==1)&np.isin(m,['ceramic','glassx','steelW']))|(steelweb.oldbeam(A)&(b==2)&np.isin(m,['steelB','steelK']))
    k_=was(V0[T0],M[T0[:,0]],YB[T0[:,0]]);keepT=keepT&~k_;kp=was(P[T],M[j][T[:,0]],B[T[:,0]]);T=T[~kp]
    for b_ in(1,2):v_,t_,c_,n_v,_,m_=steelweb.hang(b_);LT=np.vstack([LT,t_+len(LV)]);LV=np.vstack([LV,v_]);LC=np.vstack([LC,c_]);LN=np.vstack([LN,n_v]);LB=np.r_[LB,np.full(len(v_),b_)];LM=np.r_[LM,m_.astype('U20')]
    print('loads of the cranes: old faces out',int(k_.sum()),'and in the page',int(kp.sum()),'new',len(LT))
    # the helmets of those who are seen from near (hatweb.py)
    import hatweb;isg=lambda m:np.char.startswith(m,'hat');bigs=np.array([i for i in MT if (nbody[i]>=400 or i==soft.MASON) and not hm[i]]);k_=isg(M[T0[:,0]])&np.isin(yw[T0[:,0]],bigs);hc_={i:Y['C'][np.unique(T0[k_&(yw[T0[:,0]]==i)])].mean(0) for i in bigs if (k_&(yw[T0[:,0]]==i)).any()};hm_={i:M[T0[k_&(yw[T0[:,0]]==i)][0,0]] for i in hc_};keepT=keepT&~(k_&np.isin(yw[T0[:,0]],list(hc_)));kp=isg(M[j][T[:,0]])&np.isin(w[T[:,0]],list(hc_));T=T[~kp];n_l=len(LT)
    for i in hc_:
        W=next(W for a,W,_ in MT[i] if a[2:5]=='hat');v_,n_v,t_=hatweb.shape(5600 if i==soft.MASON else 1700);v_=v_@W[:3,:3].T+W[:3,3];n_v=n_v@np.linalg.inv(W[:3,:3]);n_v/=np.linalg.norm(n_v,axis=1,keepdims=True);who_=np.full(len(v_),i);v_,n_v=slump.page(turned.turn(v_,who_),who_),slump.vec(turned.turn(n_v,who_,vec=True),who_)
        LT=np.vstack([LT,t_+len(LV)]);LV=np.vstack([LV,v_]);LC=np.vstack([LC,np.tile(hc_[i],(len(v_),1))]);LN=np.vstack([LN,n_v]);LB=np.r_[LB,np.full(len(v_),4+8*i)];LM=np.r_[LM,np.full(len(v_),hm_[i])]
    print('helmets',len(hc_),'old faces out',int(k_.sum()),'and in the page',int(kp.sum()),'new',len(LT)-n_l)
SC=scene([(S['V'],S['T']),(V1,T0[keepT]),(SV,NT),(HV.astype('f4'),HT)]+([(LV.astype('f4'),LT.astype('i4'))] if NEW5 else []))[0];_,ao,vs,_=light(SC,SV,NT.astype('i4'),[SD],ns=96,drop=False);vs=vs[:,0]
ch=np.linalg.norm(V1-V0,axis=1)>1e-6;f=ch[T0].all(1)&keepT;u,i_=np.unique(T0[f],return_inverse=True);_,a2,v2,_=light(SC,V1[u],i_.reshape(-1,3).astype('i4'),[SD],ns=48,drop=False);YA,YS=Y['ao'].copy(),Y['vis'].copy();YA[u]=a2;YS[u]=v2[:,0];print('light on the felt: sky %.2f sun %.2f'%(ao.mean(),vs.mean()),round(time.time()-t0,1),'s')
_,aoh,vsh,_=light(SC,HV.astype('f4')+HN.astype('f4')*.004,HT,[SD],ns=96,drop=False);vsh=vsh[:,0];print('light on the drawings: sky %.2f sun %.2f'%(aoh.mean(),vsh.mean()))
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
if NEW5:_,aol,vsl,_=light(SC,(LV+LN*.006).astype('f4'),LT.astype('i4'),[SD],ns=64,drop=False);vsl=vsl[:,0];print('light on the loads: sky %.2f sun %.2f'%(aol.mean(),vsl.mean()),round(time.time()-t0,1),'s')
# the renderer-side list: only what is used
u=np.unique(T0[keepT]);mp=np.full(len(V0),-1);mp[u]=np.arange(len(u));c=lambda k,b:np.concatenate([Y[k][u],np.asarray(b).astype(Y[k].dtype)])
Y2=dict(V=np.concatenate([V1[u],SV]).astype('f4'),N=np.concatenate([N1[u],NNo]).astype('f4'),C=c('C',lin(NC/255.)),ao=np.concatenate([YA[u],ao]).astype('f4'),vis=np.concatenate([YS[u],vs]).astype('f4'),B=c('B',NBo),M=np.concatenate([M[u],np.full(len(NV),'felt')]).astype('U20'),T=np.vstack([mp[T0[keepT]],NT+len(u)]).astype('i4'))
o_=len(Y2['V']);HB=(Hw*8+4).astype(Y2['B'].dtype);Y2['T']=np.vstack([Y2['T'],HT+o_]).astype('i4')
for k_,v_ in(('V',HV),('N',HN),('C',np.tile(HC,(len(HV),1))),('ao',aoh),('vis',vsh),('B',HB),('M',np.full(len(HV),'blueprint'))):Y2[k_]=np.concatenate([Y2[k_],np.asarray(v_).astype(Y2[k_].dtype)])
if NEW5:
    o_=len(Y2['V']);Y2['T']=np.vstack([Y2['T'],LT+o_]).astype('i4')
    for k_,v_ in(('V',LV),('N',LN),('C',LC),('ao',aol),('vis',vsl),('B',LB),('M',LM)):Y2[k_]=np.concatenate([Y2[k_],np.asarray(v_).astype(Y2[k_].dtype)])
# the page's list
far=e>.012;dP=np.where(far[:,None],0,(V1-V0)[j]);P1=P+dP;P1[far]=slump.page(turned.turn(P[far],w[far]),w[far]);chp=ch[j]&~far;Q=Q.copy();pk=lambda a,v:((a.clip(0,1)*31).round().astype(int)<<3|(v.clip(0,1)*7).round().astype(int)).astype('u1');Q[chp,3]=pk(YA[j[chp]],YS[j[chp]]);NN=np.where(chp[:,None],N1[j],NN);gl_=np.isin(M[j],['hatb','hatg','hato','hatw','haty','eye','enamel','ceramic'])&~far&~felt;q_=(Q[:,:3]%4==[1,3,2]).all(1)&~felt;Q[q_,2]+=1;Q[gl_,:3]=np.minimum(Q[gl_,:3]//4*4+np.array([1,3,2],'u1'),255);print('varnished corners',int(gl_.sum())) # these mirror the sun as a point (shaders.js)
gone=(felt&~pplug)[T].any(1)|((M[j]=='blueprint')&~far&~felt)[T].all(1);print('page: moved corners',int(chp.sum()),'felt faces out',int(gone.sum()),'in',len(NT),'without a counterpart',int((far&~felt).sum()))
T=T[~gone];u=np.unique(T);mp=np.full(len(P1),-1);mp[u]=np.arange(len(u));T=mp[T];n0=len(u);qn=np.c_[NC,pk(ao,vs)].astype('u1');P2=np.vstack([P1[u],NV]);Q2=np.vstack([Q[u],qn]);B2=np.concatenate([B[u],NBo]);N2=np.vstack([NN[u],NNo]);T2=np.vstack([T,NT+n0])
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055);hc=(srgb(HC)*255).round().astype('u1');n1=len(P2);P2=np.vstack([P2,HV]);Q2=np.vstack([Q2,np.c_[np.tile(hc,(len(HV),1)),pk(aoh,vsh)].astype(Q2.dtype)]);B2=np.concatenate([B2,HB.astype(B2.dtype)]);N2=np.vstack([N2,HN]);T2=np.vstack([T2,HT+n1]);print('colour of the drawings',hc,hc%4)
if NEW5:
    n1=len(P2);lc=(srgb(LC)*255).round().clip(0,255).astype(int);bad=((lc%4==[2,1,3]).all(1))|((lc%4==[1,3,2]).all(1))|((lc%4==[3,3,0]).all(1));lc[bad,0]^=1;gh=np.char.startswith(LM,'hat');lc[gh]=np.minimum(lc[gh]//4*4+np.array([1,3,2]),255) # none of the marks for felt, varnish and clutter; the helmets are varnished
    P2=np.vstack([P2,LV]);Q2=np.vstack([Q2,np.c_[lc,pk(aol,vsl)].astype(Q2.dtype)]);B2=np.concatenate([B2,LB.astype(B2.dtype)]);N2=np.vstack([N2,LN]);T2=np.vstack([T2,LT+n1])
from lattice import pieces
if NEW5: # ropes and posts of the rail on the great cross: thin bars that are never thinner than a pixel (shaders.js)
    import barlight
    E_,t_,q_,b_,n_v,r_=crossnew.railparts()[0];q_=q_.astype('u1');lit=barlight.run({'crew':(E_,t_,q_,b_,n_v,r_)});q_[:,3]=pk(np.clip(lit['crew_ao'],0,1),np.clip(lit['crew_sun'],0,1));RB=pieces(E_,t_,q_,b_,n_v,62.,r_)[0]
    import oldbars;BARS,n_o=oldbars.out(BARS);BARS+=RB;print('ribs and posts of the old cross out of the thin bars:',n_o);print('rail of the cross: bars',len(RB),'pieces',sum(r['t'] for r in RB),'faces, sky %.2f sun %.2f'%(lit['crew_ao'].mean(),lit['crew_sun'].mean()))
X,mv=pieces(P2,T2,Q2,B2,np.ascontiguousarray((N2*127).round().clip(-127,127).astype('i1')),62.);b=dump('crew.json',X+BARS);np.savez('web/b_crew.npz',**Y2);J=json.load(open('web/out/scene.json'));[c_.update(legs=[list(v_) for v_ in dangle.A[k_]]) if dangle.on() else c_.pop('legs',0) for k_,c_ in enumerate(J['crew']) if k_ in dangle.A];J['files']['crew.json']=b;J['crew'][92]['p'][0]=-76.804;turned.yaws(J['crew']);[c_.pop('gone',0) for c_ in J['crew']];[J['crew'][i_].update(gone=1) for i_ in fewer.who()];J['crew'][soft.MASON]['a'][1],J['crew'][soft.MASON]['a'][3]=soft.ARM1;open('web/out/scene.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False))
print('crew.json',round(b/1e6,2),'MB',len(X),'pieces',sum(r['t'] for r in X),'faces, moved by rounding (mm)',(np.linalg.norm(mv,axis=1).max()*1000).round(2),round(time.time()-t0,1),'s')
