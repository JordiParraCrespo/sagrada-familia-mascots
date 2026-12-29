# the far landmarks, the hill by the sea and the plain in the page's model, the same shapes that the photographs were taken of (starts from the saved copies, so it can be run again)
import json,time,os,pickle;t0=time.time()
open('/proc/self/oom_score_adj','w').write('900')
from web7 import *
from tint import unpack,lin as slin
from web3 import deci
from scipy.spatial import cKDTree
R,ins=pickle.load(open('web/r_city.old.pkl','rb'));Z=np.load('land.npz');H=np.load('hillsnow2.npz')['V'];L=[]
for i,k in enumerate(Z['M']):
    m=str(k).split('|')[0];V,T,C=Z['V%d'%i],Z['T%d'%i],Z['C%d'%i];n0=len(T)
    if m in('lpine','lplain','hills'):V,T,C=deci(V,T,C,dict(lpine=9000,lplain=3500,hills=5000)[m],agg=4.,q=.05)
    L.append((m,V.astype('f4'),T.astype('i4'),C.astype('f4')));print(m,n0,'->',len(T),end='; ')
old=json.loads(open('keepL/far.json').read().split('\n')[1].rstrip(','));pond=json.loads(open('keepL/far.json').read().split('\n')[2].rstrip(','));_,P,t,F=unpack(old);col0=slin(t[:,:3]/255.);S=[b for b in R['static'] if b[0]!='asphalt'];K=cKDTree(np.vstack([b[1] for b in S]));lab=np.concatenate([[b[0]]*len(b[1]) for b in S]);om=lab[K.query(P)[1]];om[P[:,2]<-1.5]='sea'
st=[]
for b in R['static']:
    if b[0]=='hills' and os.path.exists('hills.on'): # with ravines (hills4.py)
        import hillthin;z=np.load('hillsfine.npz');V,T=hillthin.thin(z['V'].astype('f8'),z['T'],60000);hc=col0[om=='hills'][cKDTree(P[om=='hills'][:,:2]).query(V[:,:2])[1]];b=(b[0],V.astype('f4'),T.astype('i4'),b[3][cKDTree(H[:,:2]).query(V[:,:2])[1]]);print('hills with ravines',len(T),'faces')
    elif b[0]=='hills':V=H.copy();T=b[2];hc=col0[om=='hills'][cKDTree(P[om=='hills'][:,:2]).query(V[:,:2])[1]];u,i=np.unique(T,return_inverse=True);b=(b[0],V[u],i.reshape(-1,3).astype('i4'),b[3][u]);hc=hc[u]
    st.append(b)
now=pickle.load(open('web/r_city.pkl','rb'))[0];kept=[k for k,v in now.items() if k.startswith('blkN') and any(b[0]=='car4' for b in v)];R.update({k:now[k] for k in kept});print('blocks that keep their new cars',len(kept));del now
R['static']=st+L;pickle.dump((R,ins),open('web/r_city.pkl','wb'),protocol=4)
sea=np.median(col0[om=='sea'],0);hm=np.median(col0[om=='hills'],0)
def colour(m,V,C):
    if m=='sea':return np.tile(sea,(len(V),1))
    if m=='hills':return np.tile(hm,(len(V),1))
    if m=='lpine':return np.tile([.072,.085,.040],(len(V),1))
    if m=='lplain':return np.where(C[:,2:]>.8,[[.19,.18,.12]],C*.9)
    if m=='lglass':return C*.35
    if m=='lagbar':k=np.clip(V[:,2:]/144,0,1);return (1-k)*np.array([.22,.10,.08])+k*np.array([.16,.24,.32])
    return C*.95
G=[[],[],[]] # the sea and the plain; hills, towers and what stands on the ridge; the coast
hb=[b for b in st if b[0]=='hills'][0];G[1].append((hb[1],hb[2],hc));q=np.isin(om,['wall','rooff']);f=q[F].all(1);u,i=np.unique(F[f],return_inverse=True);G[1].append((P[u],i.reshape(-1,3),col0[u]))
seaV=np.array([[-46000,-46000,-2.],[-2740,-46000,-2],[-2740,46000,-2],[-46000,46000,-2]]);G[0].append((seaV,np.array([[0,1,2],[0,2,3]]),np.tile(sea,(4,1))))
for m,V,T,C in L:
    c=colour(m,V,C)
    if m in('sea','lplain','hills'):G[0].append((V,T,c));continue
    x=V[T].mean(1);near=(x[:,0]>-4900)&(x[:,0]<-500)
    for g,s in((2,near),(1,~near)):
        if s.any():u,i=np.unique(T[s],return_inverse=True);G[g].append((V[u],i.reshape(-1,3),c[u]))
O=[]
for g in G:
    o=np.r_[0,np.cumsum([len(q[0]) for q in g])[:-1]];V=np.vstack([q[0] for q in g]).astype('f8');T=np.vstack([q[1]+b for q,b in zip(g,o)]).astype('i4');C=np.vstack([q[2] for q in g]);p=pack(np.clip(C,0,1),np.full(len(V),.8),np.ones(len(V)));p[:,2]&=254;O+=chunks(V,T,p)
print('\nfar.json',round(dump('far.json',O+[pond])/1e6,2),'MB',[(r['n'],r['t']) for r in O])
keep,out,new=pickle.load(open('landblocks.pkl','rb'));lay=keep+new;pickle.dump(lay,open('g_city_layout.pkl','wb'),protocol=4)
s=json.load(open('web/out/scene.json'));s0=json.load(open('keepL/scene.json'));B={(b[0],b[1],b[2]):b for b in s0['blocks']};nb=[B.get(('%s%d'%(k,v),round(x,1),round(y,1))) or ['%s%d'%(k,v),round(float(x),1),round(float(y),1),round(float(t),3)] for k,v,x,y,t in lay];print('blocks',len(s0['blocks']),'->',len(nb),'known',sum(tuple(b[:3]) in B for b in nb));s['blocks']=nb;json.dump(s,open('web/out/scene.json','w'),separators=(',',':'));print(round(time.time()-t0,1),'s')
