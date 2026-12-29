"""the natural bank of the pond (bank.py) for the page.  old(P): which faces make way; web(): ground and stones; as a script: the water's outline, the lawn map and the lists of plants (python3 bankweb.py)"""
import numpy as np,json,math,os,shutil,base64,pickle
from bank import *
import bank
OLD=lambda d:np.interp(d,[-3.2,-.69,0,1.38,4.6],[-.35,-.02,.12,.20,.17])
def old(P):
    """P (n,3,3): faces of the ground between the water and the lawn, and the stones that lay right at its edge"""
    q=((P[...,0]>-38)&(P[...,0]<21)&(P[...,1]>-192)&(P[...,1]<-171)&(np.abs(P[...,2])<1.2)).all(1);o=np.zeros(len(P),bool);i=np.where(q)[0]
    if not len(i):return o
    s,d=sd(P[i][...,0],P[i][...,1]);z=P[i][...,2];ins=((s>SPAN[0]-.01)&(s<SPAN[1]+.01)&(d>-3.45)&(d<1.62)).all(1);ground=(z<=OLD(d)+.045).all(1);rock=((s>SPAN[0])&(s<SPAN[1])&(d<.8)&(d>-1.5)).all(1)&(z.max(1)>OLD(d).max(1)+.045)&(z.min(1)<.05);o[i]=(ins&ground)|rock;return o
def web(step=.15):
    from web7 import vn
    s=np.arange(SPAN[0],SPAN[1]+1e-6,step);b,w,l=lines(s);one=np.ones(len(s));R=np.stack([-2.9*one,-1.7*one,-.95*one,w-.28,w-.05,w+.004,w+.5*(l-w),l-.012,l+.036,l+.36,np.maximum(1.95,l+.5),2.8*one,3.5*one,4.5*one],1);S=np.repeat(s[:,None],R.shape[1],1);p,n=at(s);P=np.dstack([p[:,None]+n[:,None]*R[...,None],z_of(S,R)]);P[...,2]-=end(R)
    m,k=R.shape;I=np.arange(m*k).reshape(m,k);a,b_,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a,b_,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);V=P.reshape(-1,3)
    if np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])[2]<0:T=T[:,::-1]
    h=(V[:,2]-WATER)/.05;wet=1-sm(.3,1.15,h);under=1-sm(-.3,.0,h);C=np.array([.150,.114,.072])*(1-wet[:,None])+np.array([.046,.036,.024])*wet[:,None];C=C*(1-under[:,None])+np.array([.030,.028,.014])*under[:,None];g=sm(0,.03,(R-l[:,None]).ravel())[:,None];C=C*(1-g)+np.array([.070,.078,.024])*g
    A=[(V,T,C,vn(V,T),np.ones(len(V)),'soil')]
    if False: # the photographs show no stones there: the grass hides them
        z=np.load('rocks.npz')
        for o in stones():
            M=seat(o,z['dims'],z['low'],z['hi']);v=z['V%d'%o[0]].astype('f8')@M[:3,:3].T+M[:3,3];t=z['T%d'%o[0]];N=vn(v,t);f=(N*(v-v.mean(0))).sum(1).mean();N*=1 if f>0 else -1;wt=(1-sm(WATER+.022,WATER+.06,v[:,2]))[:,None];up=(sm(.55,.9,N[:,2])*sm(.05,.2,v[:,2]-WATER))[:,None];c=np.array([.215,.198,.165])*(1-up*.55)+np.array([.085,.095,.034])*up*.55;A.append((v,t,c*(1-wt*.6),N,np.zeros(len(v)),'carved'))
    V=[];T=[];C=[];N=[];F=[];M=[];o=0
    for v,t,c,n_,f,m_ in A:V.append(v);T.append(t+o);C.append(c);N.append(n_);F.append(f);M+=[m_]*len(v);o+=len(v)
    T=np.vstack(T);V=np.vstack(V);N=np.vstack(N);nf=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);fl=(nf*N[T].mean(1)).sum(1)<0;T[fl]=T[fl][:,::-1];return V,T,np.vstack(C),N,np.concatenate(F),np.array(M,dtype='U20')
def keep(f,to):
    if not os.path.exists(to):shutil.copy2(f,to)
def save(J,F='web/out/scene.json'):open(F,'w').write('{\n'+',\n'.join('"%s":%s'%(a,json.dumps(b,separators=(',',':'),ensure_ascii=False)) for a,b in J.items())+'\n}\n')
def pond():
    """the water reaches further in where the bank is low"""
    from pagegeo import unpack;from web7 import dump;from lattice import pieces
    keep('web/out/far.json','keepJ/far.before_bank.json');rd=lambda f:[json.loads(l.rstrip(',')) for l in open(f).read().split('\n')[1:-2]];wh=lambda L:[k for k,r in enumerate(L) if r.get('k')=='pond'][0];L=rd('web/out/far.json');old=rd('keepJ/far.before_bank.json');i=wh(L);P,Q,T=unpack(old[wh(old)]);P=np.asarray(P,'f8');s,d=sd(P[:,0],P[:,1]);k=(s>SPAN[0])&(s<SPAN[1])&(np.abs(d)<.6);p,q=at(s[k]);f=fade(s[k])[:,None];P[k,:2]=(p+q*1.2)*f+P[k,:2]*(1-f)
    from web7 import chunks
    m=np.round(P.mean(0));n,=chunks(P-m,T,np.asarray(Q,'u1'));n['lo']=[float(a+b) for a,b in zip(n['lo'],m)];n['k']='pond' # one piece: what lies further than 150 m from the middle of the page would be split off otherwise
    L[i]=n;m=dump('far.json',L);print('water: corners moved',int(k.sum()),'file',m);return m
def lawnmap(k=2):
    from PIL import Image
    import cv2
    keep('web/out/lawn-map.png','keepJ/lawn-map.before_bank.png');W=json.load(open('web/out/scene.json'))['lawn'];a=np.asarray(Image.open('keepJ/lawn-map.before_bank.png').convert('RGB'))[::-1].astype('f4');a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR);ny,nx=a.shape[:2];x,y=np.meshgrid(W['x'][0]+(np.arange(nx)+.5)*(W['x'][1]-W['x'][0])/nx,W['y'][0]+(np.arange(ny)+.5)*(W['y'][1]-W['y'][0])/ny)
    q=(x>-38)&(x<21)&(y>-192)&(y<-171);s,d=sd(x[q],y[q]);b,w,l=lines(s);ins=(s>SPAN[0]+.3)&(s<SPAN[1]-.3)&(d>-2.5)&(d<2.6);v=a[q];g=np.clip((d-l-.02)/.12,0,1)*255;z=z_of(s,d);v[:,1]=np.where(ins,np.where(d>l+.3,np.maximum(v[:,1],g),g),v[:,1]);v[:,0]=np.where(ins,(z+.1)/.5*255,v[:,0])
    # light close to the water: that of the lawn behind it
    s2,d2=s[ins],np.maximum(d[ins],1.9);p,n=at(s2);p=p+n*d2[:,None];u=((p[:,0]-W['x'][0])/(W['x'][1]-W['x'][0])*nx-.5).astype('f4');t=((p[:,1]-W['y'][0])/(W['y'][1]-W['y'][0])*ny-.5).astype('f4');b_=cv2.remap(a[...,2],u[:,None],t[:,None],cv2.INTER_LINEAR)[:,0];v[ins,2]=b_;a[q]=v;Image.fromarray(a.clip(0,255).round().astype('u1')[::-1]).save('web/out/lawn-map.png',optimize=True);print('lawn map',a.shape,int(ins.sum()),'cells of the bank',os.path.getsize('web/out/lawn-map.png'))
KIND={**{i:('sedge',i,6) for i in range(6)},**{i:('iris',i-6,7) for i in range(6,9)}}
def lists():
    """sedge and iris join the page's plants (kinds 6 and 7), what stood there already moves with the ground"""
    F='web/s_static.pkl';keep(F,'keepJ/s_static.before_bank.pkl');keep('web/out/scene.json','keepJ/scene.before_bank.json');keep('web/seen.json','keepJ/seen.before_bank.json');keep('web/imp/info.json','keepJ/info.before_bank.json');S=list(pickle.load(open('keepJ/s_static.before_bank.pkl','rb')));TR=[list(e) for e in S[1]];n0=len(TR);X=np.array([e[2:4] for e in TR]);s,d=sd(X[:,0],X[:,1]);k=(s>SPAN[0])&(s<SPAN[1])&(d<3.4)&(d>-1.5);dz=np.where(k,(height(s,d)-OLD(d))*fade(s),0);low=[i for i in np.where(k)[0] if TR[i][0] in('shrub','fern')]
    for i in low:TR[i][4]=float(TR[i][4]+dz[i])
    P=plants();TR+=[[KIND[o[0]][0],KIND[o[0]][1],o[1],o[2],o[3],o[5],o[4]] for o in P];S[1]=[tuple(e) for e in TR];pickle.dump(tuple(S) if isinstance(pickle.load(open('keepJ/s_static.before_bank.pkl','rb')),tuple) else S,open(F,'wb'))
    inf=json.load(open('keepJ/info.before_bank.json'))[:6]+json.load(open('web/imp/bank.json'));json.dump(inf,open('web/imp/info.json','w'))
    J=json.load(open('web/out/scene.json'));T=J['trees'][:n0]
    for i in low:T[i][3]=round(TR[i][4],3)
    T+=[[KIND[o[0]][2],round(o[1],3),round(o[2],3),round(o[3],3),round(o[4],3)] for o in P];J['trees']=T;J['treeSize']=[[q['D'],q['h']] for q in inf];sh=np.frombuffer(base64.b64decode(J['shade']),'u1');rest=sh[n0:] if len(J.get('_bank',[]))==0 else sh[J['_bank'][0]:];near=np.median([sh[i] for i in low if TR[i][3]<-181]);J['shade']=base64.b64encode(np.concatenate([sh[:n0],np.full(len(P),int(near),'u1'),rest]).tobytes()).decode();J['_bank']=[n0+len(P)]
    sn=json.load(open('keepJ/seen.before_bank.json'));sn['seen']=sn['seen']+list(range(n0,n0+len(P)));json.dump(sn,open('web/seen.json','w'));J['cutout']['seen']=sn['seen'];save(J);print('plants',n0,'->',len(T),'moved',len(low),'sunlight there',near,'sizes',J['treeSize'][6:])
if __name__=='__main__':
    m=pond();J=json.load(open('web/out/scene.json'));J['files']['far.json']=m if not isinstance(m,dict) else J['files']['far.json'];save(J);lawnmap();lists()
