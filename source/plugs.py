"""the top of each head, raised into the helmet: closes the slit below the brim in the page's model. python3 plugs.py [dry]"""
import os;os.nice(5);open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,math,base64,shutil,pickle,numpy as np
from tint import unpack
from rays import scene
src='keepG2/crew_noplug.json'
if not os.path.exists(src) or 'fresh' in sys.argv:shutil.copy2('web/out/crew.json',src)
MT=pickle.load(open('crewmat.pkl','rb'));C=json.load(open('web/out/scene.json'))['crew'];P,T,Q,B,NN,BARS=[],[],[],[],[],[];o=0
for l in open(src).read().split('\n')[1:-2]:
    r=json.loads(l.rstrip(','))
    if r.get('w'):BARS.append(r);continue
    _,pos,tone,t=unpack(r);n=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1');b=np.cumsum(v[10*n:11*n].astype(np.uint16)+(v[11*n:12*n].astype(np.uint16)<<8)).astype(np.uint16);nor=np.stack([np.cumsum(v[(12+a)*n:(13+a)*n]).astype('u1').view('i1') for a in range(3)],1)/127.;P.append(pos);T.append(t+o);Q.append(tone.astype('u1'));B.append(b.astype('i4'));NN.append(nor);o+=n
P,T,Q,B,NN=(np.concatenate(x) for x in(P,T,Q,B,NN));felt=(Q[:,0]%4==2)&(Q[:,1]%4==1)&(Q[:,2]%4==3);who=np.where(B>=4,(B-4)//8,-1);bone=np.where(B>=4,(B-4)%8,-1);print('corners',len(P),'faces',len(T),'bars',len(BARS))
bk='keepG2/b_crew_noplug.npz'
if not os.path.exists(bk) or 'fresh' in sys.argv:shutil.copy2('web/b_crew.npz',bk)
Y=np.load(bk);Yw=np.where(Y['B']>=4,(Y['B'].astype(int)-4)//8,-1);Ym=np.char.startswith(Y['M'].astype(str),'hat')
hats={i:next((W for n,W,G in p if n[2:5]=='hat'),None) for i,p in MT.items()}
def first(V,F,c,D): # distance to the first face from inside
    u,i=np.unique(F,return_inverse=True);S=scene([(V[u],i.reshape(-1,3))])[0];h=S.run(np.repeat(np.asarray(c,'f4')[None],len(D),0),D.astype('f4'),output=1);t=h['tfar'].astype(float);t[h['primID']<0]=np.inf;return t
PV,PT,PQ,PB,PN=[],[],[],[],[];n=o;skip=[];hi=[];poke=[]
for i,W in hats.items():
    if W is None:continue
    I=np.linalg.inv(W[:3,:3]).T;h=(Yw==i)&Ym;ix=np.cumsum(h)-1;HV=(Y['V'][h]-W[:3,3])@I;HF=ix[Y['T'][h[Y['T']].all(1)]];b=felt&(who==i)&(bone==0)
    if not b.any() or len(HV)<45:skip.append(i);continue
    k=48 if len(HV)>500 else 20;A=np.linspace(0,2*math.pi,k,endpoint=False);ring=np.c_[np.cos(A),np.sin(A),0*A];c0=np.array([0,-.05,-.7]);BV=(P[b]-W[:3,3])@I;jx=np.cumsum(b)-1;BF=jx[T[b[T].all(1)]];rb=first(BV,BF,c0,ring)
    rb=np.where(np.isfinite(rb),rb,np.minimum(4/np.maximum(np.abs(ring[:,0]),1e-3),2.4/np.maximum(np.abs(ring[:,1]),1e-3)));rb=np.minimum.reduce([rb,np.roll(rb,1)+.15,np.roll(rb,-1)+.15])-.10
    # height of the helmet's lower side above each spot, from straight below; the lowest near by counts
    fine=np.linspace(0,2*math.pi,k*3,endpoint=False);G=[]
    for r in np.linspace(1.6,3.4,37):O=np.c_[r*np.cos(fine),r*np.sin(fine)-.05,np.full(len(fine),-3.)];G.append(O)
    G=np.concatenate(G);S=scene([(HV,HF)])[0];t=S.run(G.astype('f4'),np.repeat(np.array([[0,0,1.]],'f4'),len(G),0),output=1);z=np.where(t['primID']>=0,-3+t['tfar'].astype(float),np.inf).reshape(37,-1);z=np.minimum.reduce([z,np.roll(z,1,1),np.roll(z,-1,1)]);z=np.minimum(z,np.r_[z[1:],z[-1:]]);R=np.linspace(1.6,3.4,37)
    ru,zu=[],[]
    for a in range(k):
        q=z[:,a*3];fin=np.isfinite(q);ok=fin&(R<=rb[a])&(R<=(R[fin].max() if fin.any() else 0)-.32);j=np.where(ok)[0]
        if not len(j):ru.append(min(rb[a],2.2));zu.append(.2);continue
        j=j[-1];ru.append(R[j]);zu.append(min(q[j]-.015,.6))
    ru,zu=np.array(ru),np.array(zu);lo=c0+ring*np.minimum(rb,ru+.02)[:,None];up=c0*[1,1,0]+ring*ru[:,None]+np.c_[0*zu,0*zu,zu];top=np.array([[0,-.05,.45]]);V=np.r_[lo,up,top]@W[:3,:3].T+W[:3,3];nr=ring@W[:3,:3].T;nr/=np.linalg.norm(nr,axis=1,keepdims=True);u=W[:3,2]/np.linalg.norm(W[:3,2]);a=np.arange(k);e=(a+1)%k
    F=np.r_[np.c_[a,e,k+e],np.c_[a,k+e,k+a],np.c_[k+a,k+e,np.full(k,2*k)]];col,cnt=np.unique(Q[b][:,:3],axis=0,return_counts=True);col=col[cnt.argmax()];q=np.c_[np.repeat(col[None],2*k+1,0),np.r_[np.full(k,5<<3),np.full(k,2<<3),0]].astype('u1')
    m=np.r_[up,(up+np.roll(up,-1,0))/2,(up*2+top)/3,(up+top*2)/3];x=S.run(m.astype('f4'),np.repeat(np.array([[0,0,1.]],'f4'),len(m),0),output=1);bare=int((x['primID']<0).sum());side=S.run((up*[1,1,1]).astype('f4'),ring.astype('f4'),output=1);poke.append((i,bare,len(m)))
    PV.append(V);PT.append(F+n);PQ.append(q);PB.append(np.full(2*k+1,4+8*i));PN.append(np.r_[nr,nr,u[None]]);n+=2*k+1;hi.append((i,round(float(zu.min()),2),round(float(zu.max()),2),round(float(ru.min()),2),round(float(ru.max()),2)))
print('heads filled',len(PV),'left out',skip,'corners',n-o,'faces',sum(map(len,PT)));print(hi[::9]);print('spots not under their helmet',[p for p in poke if p[1]])
P=np.vstack([P]+PV);T=np.vstack([T]+PT);Q=np.vstack([Q]+PQ);B=np.concatenate([B]+PB);NN=np.vstack([NN]+PN)
if 'dry' in sys.argv:
    k=(who[T[:o*0+len(T)-sum(map(len,PT))][:,0]]==150);f=np.r_[k,(B[PT and np.vstack(PT)[:,0]]-4)//8==150];t=T[f];u,ii=np.unique(t,return_inverse=True);np.savez('web/t_plug.npz',P=P[u],T=ii.reshape(-1,3),Q=Q[u]);sys.exit()
from lattice import pieces
from web7 import dump
X,mv=pieces(P.astype('f8'),T,Q,B,np.ascontiguousarray((NN*127).round().clip(-127,127).astype('i1')),62.);print('moved by rounding (mm)',(np.linalg.norm(mv,axis=1).max()*1000).round(2),'pieces',len(X),'and tubes',len(BARS));b=dump('crew.json',X+BARS);print('crew.json',round(b/1e6,2),'MB',sum(r['t'] for r in X),'faces')
# the same fillings for the steps that fit the photographs to the model
z=dict(np.load(bk));n0=len(z['V']);v=np.vstack(PV);q=np.vstack(PQ);j=lambda k,b:np.concatenate([z[k],np.asarray(b).astype(z[k].dtype)]);lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);z.update(V=j('V',v),C=j('C',lin(q[:,:3]/255.)),N=j('N',np.vstack(PN)),ao=j('ao',(q[:,3]>>3)/31.),vis=j('vis',np.zeros(len(v))),B=j('B',np.concatenate(PB)),M=j('M',np.array(['felt']*len(v))),T=np.vstack([z['T'],(np.vstack(PT)-o+n0).astype(z['T'].dtype)]));np.savez('web/b_crew.npz',**z);print('b_crew',n0,'->',len(z['V']),'corners',len(z['T']),'faces')
