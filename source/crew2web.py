# the second edition of the mascots in the page's light model: vests that hang, helmets on the pile, food on the paws, waders on the pond's floor
import json,time,base64,shutil,os,math,pickle;t0=time.time()
from web7 import *
from tint import unpack
from scipy.spatial import cKDTree
import gen3
os.makedirs('keepG2',exist_ok=True)
for a in('web/out/crew.json','web/b_crew.npz','web/out/scene.json','keepNap/b_crew.npz','web/out/stone1.json','web/out/stone2.json','web/b_stone.npz'):
    b='keepG2/'+a.replace('/','_')
    if not os.path.exists(b):shutil.copy2(a,b)
S2=np.load('crew2.npz');MT=pickle.load(open('crewmat.pkl','rb'));RAISE=.19;HELD=dict(crust=.086,crumb=.086,ham=.086,appler=.018,enamel=.022,coffee=.022,plastic=.018)
J=json.load(open('keepG2/web_out_scene.json'));C=J['crew'];NW={int(k):v for k,v in json.load(open('crewnew2.json')).items()};DZ={k:NW[k][2]-C[k]['p'][2] for k in range(144,150)};DX={92:NW[92][0]-C[92]['p'][0]};print('one worker steps aside',DX,'waders go down',{k:round(v,2) for k,v in DZ.items()})
KV=cKDTree(S2['hivis0'].astype('f8'))
def move(V,N,B,M):
    V=V.astype('f8').copy();B=B.astype(int);who=np.where(B>=4,(B-4)//8,-1);b=np.where(B>=4,(B-4)%8,-1);ch=np.zeros(len(V),bool);n={}
    for i,parts in MT.items():
        dz=DZ.get(i,0.);dx=DX.get(i,0.);w=who==i
        if not w.any():continue
        for name,W,G in parts:
            W=W.copy();W[2,3]-=dz;W[0,3]-=dx # where it stood when the page's copy was made
            k=name[2:]
            if k in('hivis','hiviso'):
                q=np.where(w&(M==k))[0]
                if not len(q):continue
                L=(V[q]-W[:3,3])@np.linalg.inv(W[:3,:3]).T;d,j=KV.query(L,k=16,workers=4);D=(S2['vest%d'%(i%3)]-S2['hivis0'])[j];g=np.exp(-(d/.10)**2)+1e-9;D=(D*g[...,None]).sum(1)/g.sum(1,keepdims=True);n['far']=max(n.get('far',0),float(d[:,0].max()));V[q]+=D@W[:3,:3].T;ch[q]=1;n['vest']=n.get('vest',0)+1
            elif k=='P:plan' or name=='c_P:plan':
                q=np.where(w&(M=='blueprint'))[0]
                if len(q) and not os.environ.get('OLDPLAN'):L=gen3.bend((V[q]-W[:3,3])@np.linalg.inv(W[:3,:3]).T);W2=gen3.plan(W,C[i]['s']);V[q]=L@W2[:3,:3].T+W2[:3,3];ch[q]=1;n['plan']=n.get('plan',0)+1
            elif k[:3]=='hat':q=np.where(w&(M==k))[0];V[q]+=W[:3,:3]@np.array([0,0,RAISE]);ch[q]=1;n['hat']=n.get('hat',0)+(len(q)>0)
        for m,z in HELD.items():q=np.where(w&(b==6)&(M==m))[0];V[q,2]+=z;ch[q]=1;n[m]=n.get(m,0)+(len(q)>0)
        q=np.where(w&(b==6)&(M=='timber'))[0]
        if len(q):V[q,2]+=HELD['appler'];ch[q]=1
        if dz:V[w,2]+=dz;ch[w]=1
        if dx:V[w,0]+=dx;ch[w]=1
    return V,ch,n
def normals(V,T,N0,who):
    """smooth again across every fold, but not across the edges that were sharp"""
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);q=np.round(V*2000).astype(np.int64);_,g=np.unique(np.c_[q,who],axis=0,return_inverse=True);g=g.ravel();acc=np.zeros((g.max()+1,3));own=np.zeros_like(V)
    for a in range(3):np.add.at(acc,g[T[:,a]],f);np.add.at(own,T[:,a],f)
    s=acc[g];ln=lambda x:x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-20);s,own=ln(s),ln(own);bad=(s*own).sum(1)<.45;s[bad]=own[bad];return s
if __name__=='__main__':
    S=dict(np.load('web/b_stone.npz'));Y=dict(np.load('keepG2/web_b_crew.npz'));V0=Y['V'].astype('f8');M=Y['M'].astype(str);who=np.where(Y['B']>=4,(Y['B'].astype(int)-4)//8,-1);V1,ch,n=move(V0,Y['N'],Y['B'],M);print(n,'corners moved',int(ch.sum()),'by at most',np.linalg.norm(V1-V0,axis=1).max().round(3))
    N1=Y['N'].astype('f8').copy();ve=np.isin(M,['hivis','hiviso']);f=ve[Y['T']].all(1);u,i=np.unique(Y['T'][f],return_inverse=True);nn=normals(V1[u],i.reshape(-1,3),N1[u],who[u]);fl_=(nn*N1[u]).sum(1);print('vest normals agree with the old',np.percentile(fl_,[1,10,50]).round(2));N1[u]=nn
    pl=M=='blueprint';f=pl[Y['T']].all(1);u,i=np.unique(Y['T'][f],return_inverse=True);N1[u]=normals(V1[u],i.reshape(-1,3),N1[u],who[u])
    cz=np.zeros(len(M),bool) # corners of the chisels: dark steel
    for i_,parts in MT.items():
        for name,W,G in parts:
            if name=='c_P:chisel':W=W.copy();W[2,3]-=DZ.get(i_,0.);q=np.where((who==i_)&(M=='galv'))[0];L=(V0[q]-W[:3,3])@np.linalg.inv(W[:3,:3]).T;cz[q[(np.abs(L-[.035,.01,-.016])<[.16,.06,.10]).all(1)]]=1
    print('chisel corners',int(cz.sum()));Y['C']=Y['C'].copy();Y['C'][cz]=(.085,.082,.079)
    SC=scene([(S['V'],S['T']),(V1,Y['T'])])[0];near=np.isin(who,np.unique(who[ch]))&(who>=0);f=near[Y['T']].all(1);u,i=np.unique(Y['T'][f],return_inverse=True);_,a2,v2,_=light(SC,V1[u],i.reshape(-1,3).astype('i4'),[SD],ns=64,drop=False);v2=v2[:,0];ao,vs=Y['ao'].copy(),Y['vis'].copy();print('sky',ao[u].mean().round(3),'->',a2.mean().round(3),'sun',vs[u].mean().round(3),'->',v2.mean().round(3),round(time.time()-t0,1),'s');k=ch[u]|(np.abs(a2-ao[u])>.12);ao[u[k]]=a2[k];vs[u[k]]=v2[k]
    P,T,Q,B,NN,BARS=[],[],[],[],[],[];o=0
    for r in[json.loads(l.rstrip(',')) for l in open('keepG2/web_out_crew.json').read().split('\n')[1:-2]]:
        if r.get('w'):BARS.append(r);continue # tubes and ropes with a width of their own; none hangs on a mascot
        _,pos,tone,t=unpack(r);n=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1');b=np.cumsum(v[10*n:11*n].astype(np.uint16)+(v[11*n:12*n].astype(np.uint16)<<8)).astype(np.uint16);nor=np.stack([np.cumsum(v[(12+a)*n:(13+a)*n]).astype('u1').view('i1') for a in range(3)],1)/127.;P.append(pos);T.append(t+o);Q.append(tone.astype('u1'));B.append(b.astype('i4'));NN.append(nor);o+=n
    P,T,Q,B,NN=(np.concatenate(x) for x in(P,T,Q,B,NN));sz=np.array([c['s'] for c in C]);fl=(M=='felt')[:,None]*(.06*np.where(who>=0,sz[who],0))[:,None];E0=V0-Y['N']*fl;E1=V1-N1*fl
    K=cKDTree(np.c_[E0,Y['B'].astype(int)*20.,Y['N']*.02]);d,j=K.query(np.c_[P,B*20.,NN*.02]);e=np.linalg.norm(E0[j]-P,axis=1);print('page corners found within %.4f m, half of them within %.4f'%(e.max(),np.median(e)));lost=e>.006;w=np.where(B>=4,(B-4)//8,-1);print('without a counterpart',int(lost.sum()),'of',len(e),'bones',sorted({(int(q),int((c-4)%8) if c>=4 else int(c)) for q,c in zip(w[lost],B[lost])})[:20],'at',P[lost].min(0).round(1) if lost.any() else '',P[lost].max(0).round(1) if lost.any() else '')
    P=P+np.where(lost[:,None],0,E1[j]-E0[j]);pk=pack(np.zeros((len(j),3)),ao[j],vs[j]);q=(ch[j]|(np.abs(ao[j]-Y['ao'][j])>1e-4))&~lost;Q[q,3]=pk[q,3];NN=np.where(((ve|pl)[j]&~lost)[:,None],N1[j],NN);Q[cz[j]&~lost,:3]=(84,83,80)
    from lattice import pieces;X,mv=pieces(P.astype('f8'),T,Q,B,np.ascontiguousarray((NN*127).round().clip(-127,127).astype('i1')),62.);print('moved by rounding (mm)',(np.linalg.norm(mv,axis=1).max()*1000).round(2),'pieces',len(X),'and tubes',len(BARS));X=X+BARS;J['files']['crew.json']=dump('crew.json',X);print('crew.json',round(J['files']['crew.json']/1e6,2),'MB',len(X),'pieces',sum(r['t'] for r in X),'faces')
    Y['V']=V1.astype('f4');Y['N']=N1.astype('f4');Y['ao']=ao;Y['vis']=vs;np.savez('web/b_crew.npz',**Y);W=dict(np.load('keepG2/keepNap_b_crew.npz'));a,_,_=move(W['V'],W['N'],W['B'],W['M'].astype(str) if 'M' in W else np.full(len(W['V']),'felt'));W['V']=a.astype('f4');np.savez('keepNap/b_crew.npz',**W)
    J2=json.load(open('web/out/scene.json'));J2['files']['crew.json']=J['files']['crew.json']
    for k,z in DZ.items():J2['crew'][k]['p'][2]=round(J['crew'][k]['p'][2]+z,3)
    for k,x_ in DX.items():J2['crew'][k]['p'][0]=round(J['crew'][k]['p'][0]+x_,3)
    open('web/out/scene.json','w').write(json.dumps(J2,separators=(',',':'),ensure_ascii=False));print('done',round(time.time()-t0,1),'s')
