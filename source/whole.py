"""closes the holes in the page's mascots: faces that were left out although some allowed camera sees them. Every mascot lost different ones, so all of them together know the complete shapes.
After plugs.py. python3 whole.py [dry]"""
import os;os.nice(3);open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,math,base64,pickle,time,numpy as np;t0=time.time()
from collections import defaultdict
from scipy.spatial import cKDTree
from tint import unpack
from rays import scene
MT=pickle.load(open('crewmat.pkl','rb'));J=json.load(open('web/out/scene.json'));CR=J['crew'];Y=dict(np.load('web/b_crew.npz'));V,N,T=Y['V'].astype('f8'),Y['N'].astype('f8'),Y['T'];M=Y['M'].astype(str);B=Y['B'].astype(int);who=np.where(B>=4,(B-4)//8,-1);bone=np.where(B>=4,(B-4)%8,-1)
S=dict(np.load('web/b_stone.npz'));tw,tb,tm=who[T[:,0]],bone[T[:,0]],M[T[:,0]];hat=np.char.startswith(tm,'hat');tm=np.where(T[:,0]>=len(np.load('keepG2/b_crew_noplug.npz')['V']),'plug',tm) # the fillings under the helmets differ from head to head
def parts(i):
    """(kind, matrix, faces) of one mascot"""
    n=defaultdict(list)
    for a,W,_ in MT[i]:n[a[2:]].append(W)
    w=tw==i
    for j,W in enumerate(n['leg'][:4]):yield 'leg',W,np.where(w&(tm=='felt')&(tb==1+j))[0]
    for j,W in enumerate(n['arm'][:2]):yield 'arm%d'%j,W,np.where(w&(tm=='felt')&(tb==6+j))[0]
    for j,W in enumerate(n['boot'][:4]):yield 'boot',W,np.where(w&(tm=='rubber')&(tb==1+j))[0]
    if n['body']:yield 'body',n['body'][0],np.where(w&(tm=='felt')&(tb==0))[0]
    for k in n:
        if k[:3]=='hat':yield 'hat',n[k][0],np.where(w&hat&(tb==0))[0]
        if k in('hivis','hiviso'):yield 'vest%s%d'%(k[5:],i%3),n[k][0],np.where(w&(tm==k)&(tb==0))[0]
    if n['belt']:yield 'belt',n['belt'][0],np.where(w&(tm=='leather')&(tb==0))[0]
P0=defaultdict(list)
for i in MT:
    for k,W,q in parts(i):
        if len(q):I=np.linalg.inv(W[:3,:3]);L=(V[T[q]]-W[:3,3])@I.T;n=N[T[q]]@W[:3,:3];n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12;P0[k].append((i,W,q,L,n))
key=lambda L:np.c_[L.mean(1),np.sqrt(np.linalg.norm(np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0]),axis=1)/2)*.5]
ADD=[];rep=[]
for k,X in P0.items():
    X=sorted(X,key=lambda x:-len(x[2]));left=X;cls=0
    while left and cls<4: # one round for each level of detail
        U=[left[0][3]];UN=[left[0][4]];US=[left[0][2]];kd=key(left[0][3]);mine=[left[0]];rest=[]
        for x in left[1:]:
            c=key(x[3]);d,_=cKDTree(kd).query(c);hit=(d<.02).mean()
            if hit<(.5 if len(mine)<6 else .8):rest.append(x);continue
            mine.append(x);new=d>.03
            if new.any():U.append(x[3][new]);UN.append(x[4][new]);US.append(x[2][new]);kd=np.r_[kd,c[new]]
        U,UN,US=np.concatenate(U),np.concatenate(UN),np.concatenate(US);nadd=0
        if len(mine)>2:
            for i,W,q,L,n in mine:
                d,_=cKDTree(key(L)).query(key(U));m=np.where(d>.03)[0]
                if len(m):ADD.append((i,k,W,U[m],UN[m],US[m],q));nadd+=len(m)
        rep.append((k,cls,len(mine),len(left[0][2]),len(U),nadd));left=rest;cls+=1
print('kind, level, mascots, most faces, all faces together, missing:',rep)
# which of them can any allowed camera see?
R=math.radians;CAM=[]
for v in J['views']:
    p,t=np.array(v['p'],float),np.array(v['t'],float);d=p-t;a0=math.atan2(d[1],d[0]);az=np.arange(*v['az'],5.4) if v['az'] else np.arange(0,360,11.)
    for a in az:
        for q in np.linspace(*v['polar'],5):
            for r in np.geomspace(*v['dist'],4):CAM.append(t+r*np.array([math.sin(R(q))*math.cos(a0+R(a)),math.sin(R(q))*math.sin(a0+R(a)),math.cos(R(q))]))
CAM=np.array(CAM);g=np.random.default_rng(3);CP,CN,CI=[],[],[]
for j,(i,k,W,L,n,src,q) in enumerate(ADD):
    v=L@W[:3,:3].T+W[:3,3];x=n.mean(1)@np.linalg.inv(W[:3,:3]);f=(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])*x).sum(1)<0
    for z in(v,L,n):z[f]=z[f][:,[0,2,1]]
    t=T[src];t[f]=t[f][:,[0,2,1]];ADD[j]=(i,k,W,L,n,t,q);CP.append(v);CI+=[j]*len(v)
CP=np.concatenate(CP);CI=np.array(CI);cn=np.cross(CP[:,1]-CP[:,0],CP[:,2]-CP[:,0]);ar=np.linalg.norm(cn,axis=1);cn/=ar[:,None]+1e-20;print('candidates',len(CP),'cameras',len(CAM),round(time.time()-t0,1),'s')
SC=scene([(S['V'],S['T']),(V,T),(CP.reshape(-1,3),np.arange(len(CP)*3).reshape(-1,3))])[0];tree=cKDTree(CAM);seen=np.zeros(len(CP),int);NS=10
for s in range(NS):
    u=g.random((len(CP),2));f=u.sum(1)>1;u[f]=1-u[f];o=CP[:,0]+(CP[:,1]-CP[:,0])*u[:,:1]+(CP[:,2]-CP[:,0])*u[:,1:]+cn*.004
    near=tree.query_ball_point(o,42.)
    A=np.concatenate([np.full(min(len(c),60),e) for e,c in enumerate(near) if len(c)]) if any(near) else np.zeros(0,int);C=np.concatenate([np.asarray(c)[g.permutation(len(c))[:60]] for c in near if len(c)]) if len(A) else np.zeros(0,int)
    d=CAM[C]-o[A];l=np.linalg.norm(d,axis=1);d/=l[:,None];front=((d*cn[A]).sum(1)>.05)&(np.sqrt(ar[A]/2)/l>.0004);A,d,l=A[front],d[front],l[front]
    if len(A):h=np.asarray(SC.run(o[A].astype('f4'),d.astype('f4'),l.astype('f4'),query='OCCLUDED'));seen+=np.bincount(A[h!=0],minlength=len(CP)) # a miss is reported as non-zero
keep=seen>0;print('seen by some camera',int(keep.sum()),round(time.time()-t0,1),'s')
by=defaultdict(int)
for j in CI[keep]:by[ADD[j][0]]+=1
print('most of them on mascots',sorted(by.items(),key=lambda x:-x[1])[:24],'and',len(by),'in all')
if 'dry' in sys.argv:np.savez('web/t_whole.npz',CP=CP[keep],who=np.array([ADD[j][0] for j in CI[keep]]));sys.exit()
from web7 import dump,light,SD
P,TT,Q,BB,NN,BARS=[],[],[],[],[],[];o=0
for l in open('web/out/crew.json').read().split('\n')[1:-2]:
    r=json.loads(l.rstrip(','))
    if r.get('w'):BARS.append(r);continue
    _,pos,tone,t=unpack(r);n=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1');b=np.cumsum(v[10*n:11*n].astype(np.uint16)+(v[11*n:12*n].astype(np.uint16)<<8)).astype(np.uint16);nor=np.stack([np.cumsum(v[(12+a)*n:(13+a)*n]).astype('u1').view('i1') for a in range(3)],1)/127.;P.append(pos);TT.append(t+o);Q.append(tone.astype('u1'));BB.append(b.astype('i4'));NN.append(nor);o+=n
P,TT,Q,BB,NN=(np.concatenate(x) for x in(P,TT,Q,BB,NN));lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
nv,nn,nc,nb,nm=[],[],[],[],[];off=np.cumsum([0]+[len(a[3]) for a in ADD])
for j,(i,k,W,L,n,src,q) in enumerate(ADD):
    m=keep[off[j]:off[j+1]]
    if not m.any():continue
    c=src[m].ravel();own=T[q].ravel();G=np.linalg.inv(W[:3,:3]);x=n[m].reshape(-1,3)@np.linalg.inv(W[:3,:3]);x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-12;col=Y['C'][c].copy();mt=M[c].copy()
    if k[:4]!='vest' and k!='belt':a,cnt=np.unique(Y['C'][own].round(5),axis=0,return_counts=True);col[:]=a[cnt.argmax()];mt[:]=M[own[0]]
    nv.append((L[m]@W[:3,:3].T+W[:3,3]).reshape(-1,3));nn.append(x);nc.append(col);nb.append(np.full(len(c),B[own[0]]));nm.append(mt)
nv,nn,nc,nb,nm=(np.concatenate(x) for x in(nv,nn,nc,nb,nm));_,u,inv=np.unique(np.c_[np.round(nv*4000),np.round(nn*20),nb,np.round(nc*500)],axis=0,return_index=True,return_inverse=True);nv,nn,nc,nb,nm=nv[u],nn[u],nc[u],nb[u],nm[u];nt=inv.ravel().reshape(-1,3).astype('i4');nt=nt[(nt[:,0]!=nt[:,1])&(nt[:,1]!=nt[:,2])&(nt[:,0]!=nt[:,2])]
SC=scene([(S['V'],S['T']),(V,T),(nv,nt)])[0];_,ao,vs,_=light(SC,nv,nt,[SD],ns=64,drop=False);vs=vs[:,0]
j=lambda a,b:np.concatenate([a,np.asarray(b).astype(a.dtype)]);n0=len(V);Y.update(V=j(Y['V'],nv),N=j(Y['N'],nn),C=j(Y['C'],nc),B=j(Y['B'],nb),M=np.concatenate([M,nm]),ao=j(Y['ao'],ao),vis=j(Y['vis'],vs),T=np.vstack([T,(nt+n0).astype(T.dtype)]))
felt=nm=='felt';sz=np.array([c['s'] for c in CR]);e=nv-nn*(.06*felt*sz[(nb-4)//8])[:,None]
# colours as the page keeps them: exactly those of the same mascot's other corners of the same kind
rgb=(srgb(nc.astype(float)).clip(0,1)*255).round();q=np.zeros((len(nv),4),'u1');pf=(Q[:,0]%4==2)&(Q[:,1]%4==1)&(Q[:,2]%4==3);pw=np.where(BB>=4,(BB-4)//8,-1)
for i in np.unique((nb-4)//8):
    for f in(True,False):
        s=np.where(((nb-4)//8==i)&(felt==f))[0];o_=np.where((pw==i)&(pf==f))[0];o_=o_ if len(o_) else np.where(pf==f)[0]
        if len(s):d,a=cKDTree(Q[o_][:,:3].astype(float)).query(rgb[s]);q[s,:3]=Q[o_][a][:,:3]
q[:,3]=((ao.clip(0,1)*31).round().astype(int)<<3|(vs.clip(0,1)*7).round().astype(int)).astype('u1');fe=(q[:,0]%4==2)&(q[:,1]%4==1)&(q[:,2]%4==3);print('felt marked as felt',float((fe==felt).mean()))
from lattice import pieces
n0=len(P);P=np.vstack([P,e]);TT=np.vstack([TT,nt+n0]);Q=np.vstack([Q,q]);BB=np.concatenate([BB,nb]);NN=np.vstack([NN,nn]);X,mv=pieces(P.astype('f8'),TT,Q,BB,np.ascontiguousarray((NN*127).round().clip(-127,127).astype('i1')),62.);b=dump('crew.json',X+BARS);np.savez('web/b_crew.npz',**Y)
print('crew.json',round(b/1e6,2),'MB',sum(r['t'] for r in X),'faces, added',len(nt),'moved by rounding (mm)',(np.linalg.norm(mv,axis=1).max()*1000).round(2),round(time.time()-t0,1),'s')
