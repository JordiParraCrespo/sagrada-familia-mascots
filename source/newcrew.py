# puts the second edition of the mascot's parts in place of the first
import bpy,numpy as np,math
from mathutils import Matrix as X
import clawd,crew,plush2
from plush2 import *
from scipy.ndimage import zoom,gaussian_filter
HELD=dict(bread=.086,apple=.018,mug=.022,radio=.018) # metres: what lies on a paw rests on its pile
RAISE=.19 # the helmet rests on the pile instead of cutting into the head
def vest(k,me0):
    """the simulated cloth on the old vest's own grid, with the folds it was packed in and the pull of its seams"""
    Z=np.load(D_+'studio/vest%d.npz'%k);Q=Z['Q'].astype('f8');MS,NS=Q.shape[:2];m,n=460,64
    V=np.zeros(len(me0.vertices)*3,'f4');me0.vertices.foreach_get('co',V);O=V.reshape(-1,3)[:m*n].reshape(m,n,3).astype('f8');E=np.stack([zoom(Q[...,c],(m/MS,n/NS),order=3,mode='nearest',grid_mode=False) for c in range(3)],-1)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O[:,20],axis=0),axis=1))][:,None];z=O[...,2];nn=np.cross(np.gradient(E,axis=0),np.gradient(E,axis=1));nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9;c=E-np.array([0,0,4.]);c[...,2]=0;nn*=np.sign((nn*c).sum(-1,keepdims=True)+1e-9)
    r=np.random.default_rng(40+k);d=0.
    for x in np.arange(1.35+r.uniform(-.3,.3),s[-1,0],2.55):d=d+(.030 if r.random()<.5 else -.026)*np.maximum(0,1-np.abs(s-x)/.16)**1.5 # creases from the packet
    for y in(2.18+r.uniform(-.1,.1),3.25+r.uniform(-.1,.1)):d=d+(.026 if r.random()<.5 else -.024)*np.maximum(0,1-np.abs(z-y)/.14)**1.5
    P=O*1.;f=(f3(P*np.array([2.6,2.6,1.5])+k*7.7,4)-.46)*.085;tape=np.exp(-((np.abs(z-2.42)-.23)/.045)**2);puck=.016*np.sin(s*21+2.*np.sin(s*3.1))*tape;d=d+f+puck
    E=E+nn*(d[...,None] if np.ndim(d)>1 else d);th=.028;return np.vstack([E.reshape(-1,3),(E-nn*th).reshape(-1,3)])
D_='./'
_done={}
def make():
    """all new shapes as plain arrays"""
    if _done:return _done
    P=clawd.parts();V,T,N=body(None);_done['body']=V;U0=arr(P['hivis']);vs=[vest(k,P['hivis']) for k in(1,2,3)];_done['vest']=vs
    q=tufts(V,T,900000,seams=True);_done['fz_body']=q
    for t,n,sd in(('leg',34000,2),('arm',60000,3)):v,f=arr(P[t]);_done['fz_'+t]=tufts(v,f,n,seed=sd)
    # no pile under the vest: the middle of its three shapes stands for all of them
    _done['fz_bodyv']=tufts(V,T,900000,seams=True,under=(vs[0],U0[1]));return _done
def swap(me,V):
    assert len(me.vertices)==len(V),(me.name,len(me.vertices),len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.update()
def parts():
    """for the studio: the kit of crew.py with the new shapes"""
    P=crew.parts();N=make();swap(P['body'][0][0],N['body'])
    for t,mat in(('body','fuzz'),('bodyv','fuzz'),('leg','fuzzl'),('arm','fuzza')):P['fz_'+t]=[(curves('fuzz_'+t,*N['fz_'+t],mat),X())]
    for k in('hivis','hiviso'):swap(P[k][0][0],N['vest'][0 if k=='hivis' else 1])
    for q in'yowbg':
        me=P['hat'+q][0][0];h=np.load(D_+'hat_new.npy').astype('f8').reshape(-1,3);h[:,2]+=RAISE;swap(me,h)
    for k,z in HELD.items():P['P:'+k]=[(me,X.Translation((0,0,z))@L) for me,L in P['P:'+k]]
    return P
