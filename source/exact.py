"""every corner of the page's models matched to its exact original; checked triangle by triangle"""
import json,numpy as np
from scipy.spatial import cKDTree
from tj2 import unpack
def load(name,D='web/out/'):
    """merged corners of one family: exact place, place as stored, colour, part, direction, triangles"""
    files=dict(crew=['crew.json'],stone=['stone1.json','stone2.json'])[name];z=np.load('web/b_%s.npz'%name);V=z['V'].astype('f8');T=z['T'].astype('i8');bones=name=='crew'
    if bones:
        C=json.load(open(D+'scene.json'))['crew'];sz=np.array([c['s'] for c in C]);B=z['B'].astype('i8');who=np.where(B>=4,(B-4)//8,-1);N=z['N'].astype('f8');E=V-N*((z['M']=='felt')*.06*np.where(who>=0,np.minimum(sz[who],1.) if False else sz[who],0))[:,None]
    else:E=V
    P=[];Q=[];BB=[];NN=[];TT=[];G=[];PC=[];o=0;k=0
    for f in files:
        for r in json.load(open(D+f)):
            q,tone,b,nor,i=unpack(r,bones);P.append(q/65535.*np.array(r['s'])+np.array(r['lo']));Q.append(tone);TT.append(i+o);o+=len(q);G.append(np.repeat((np.array(r['s'])/65535)[None],len(q),0));PC.append(np.full(len(q),k));k+=1
            if bones:BB.append(b.astype('i8'));NN.append(nor.view('i1'))
    P,Q,TT,G,PC=(np.concatenate(x) for x in(P,Q,TT,G,PC));BB,NN=(np.concatenate(BB),np.concatenate(NN)) if bones else (None,None)
    if bones:K=cKDTree(np.c_[E,B*20.,N*.02]);d,j=K.query(np.c_[P,BB*20.,NN/127.*.02],workers=4)
    else:K=cKDTree(E);d,j=K.query(P,workers=4)
    e=np.abs(E[j]-P);far=(e>G*.55+2e-4).any(1);print(name,'corners',len(P),'half of them within %.2f mm'%(np.median(np.linalg.norm(e,axis=1))*1000),'largest %.2f mm'%(np.linalg.norm(e,axis=1).max()*1000),'further off than rounding explains:',int(far.sum()))
    # the triangles of the original, by place
    _,w=np.unique(np.c_[E,B] if bones else E,axis=0,return_inverse=True);w=w.ravel();key=lambda t:np.sort(t,1)@np.array([1,1<<21,1<<42],dtype='i8');a=np.sort(key(w[T]));t=key(w[j[TT]]);h=np.searchsorted(a,t).clip(0,len(a)-1);bad=a[h]!=t;print('  triangles',len(TT),'of',len(T),'not in the original:',int(bad.sum()));return dict(E=E,j=j,P=P,Q=Q,B=BB,N=NN,T=TT,G=G,far=far,w=w,bad=bad,T0=T,M=z['M'],piece=PC)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('900')
    for n in('crew','stone'):
        X=load(n);b=X['bad']
        if b.any():
            i=np.unique(X['T'][b]);u,c=np.unique(X['M'][X['j'][i]],return_counts=True);print('   materials',dict(zip(u,c)),'pieces',np.unique(X['piece'][i],return_counts=True));print('   far ones in them',int(X['far'][i].sum()))
