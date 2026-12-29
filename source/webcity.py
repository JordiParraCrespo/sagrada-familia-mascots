# massing-only version of the Eixample blocks: same random draws, facades and ironwork left to the projected photographs
import geo2,numpy as np,math,pickle,time
import web2,city2
from city2 import *
F0,R0,C0,ST0,CAR0,BUS0=city2.facade,city2.roofs,city2.clump,city2.street,city2.car,city2.bus
class Nul(Acc):
    def quad(s,*a,**k):0
    def box(s,*a,**k):0
    def flush(s):0
class Sift(Acc):
    """distant blocks: walls and roofs of real size only"""
    def quad(s,m,a,b,c,d,col=(1,1,1)):
        ar=np.linalg.norm(np.cross(np.subtract(c,a),np.subtract(d,b)))/2;zt=max(a[2],b[2],c[2],d[2])
        zb=min(a[2],b[2],c[2],d[2])
        if LV[0]==0 and (m=='wallt' or (m=='wall' and zb>10)):return
        if ar>(12 if LV[0]==1 else 24) and zt>3.7:super().quad(m,a,b,c,d,col)
    def box(s,m,c,sz,yaw=0.,col=(1,1,1)):
        if sz[0]*sz[1]*sz[2]>(14 if LV[0]==1 else 260) and m!='carp':super().box(m,c,sz,yaw,col)
A0=city2.Acc
NUL=Nul();LV=[0];TREES=[];CARS=[0]
class Big(Acc):
    """keeps only what changes the silhouette"""
    def __init__(s,A,lv):s.A=A;s.lv=lv
    def quad(s,m,a,b,c,d,col=(1,1,1)):
        if m in('wall','rooff','sheet','win') and np.linalg.norm(np.cross(np.subtract(c,a),np.subtract(d,b)))/2>(5 if s.lv==2 else 14):s.A.quad(m,a,b,c,d,col)
    def box(s,m,c,sz,yaw=0.,col=(1,1,1)):
        q=sorted(sz)
        if m in('wall','rooff','sheet','awning') and ((s.lv==2 and q[2]>2 and q[1]>.7) or (s.lv==1 and q[0]*q[1]*q[2]>14)):s.A.box(m,c,sz,yaw,col)
def facade(A,p,q,z0,fl,fh,st,col,r,det,rear=False,shop=True):
    H=F0(NUL,p,q,z0,fl,fh,st,col,r,det,rear,shop);A.quad('wall',(*p,z0),(*q,z0),(*q,H),(*p,H),col*(1 if not rear else .97))
    if LV[0]==2 and not rear: # the cornice and the ground floor read as separate bands
        u=np.subtract(q,p);w=np.linalg.norm(u);u=u/w;n=np.array([u[1],-u[0]]);yaw=math.atan2(u[1],u[0]);c=(np.array(p)+q)/2
        if st=='A':A.box('cornice',(*(c+n*.28),H-.2),(w,.75,.4),yaw,np.minimum(col*1.12+.02,1))
        if shop:A.quad('shop',(*(np.array(p)+n*.02),z0),(*(np.array(q)+n*.02),z0),(*(np.array(q)+n*.02),z0+3.4),(*(np.array(p)+n*.02),z0+3.4),(1,1,1))
    return H
def roofs(A,p,q,qi,pi_,H,col,r,det):R0(Big(A,LV[0]),p,q,qi,pi_,H,col,r,det)
def clump(A,c,s,n,r,m='leafc',flat=.8):
    C0(NUL,c,s,n,r,m,flat)
    if s in(2.3,2.9):TREES.append((*map(float,c),float(s)))
def tubes0(mat,A,B,*a,**k):
    if mat!='iron':web2.tubes(mat,A,B,*a,**k)
city2.tubes=tubes0
def car(kind,col,o,yaw,A2):
    if LV[0]<2:return
    L,W,h=dict(hatch=(4.05,1.78,1.46),sedan=(4.6,1.82,1.42),suv=(4.5,1.86,1.64),van=(5.2,2.,2.),taxi=(4.6,1.82,1.44))[kind];A2.box('carp',(o[0],o[1],o[2]+.55),(L,W,.70),yaw,col if kind!='taxi' else (.02,.02,.02));CARS[0]+=1
    c,s=math.cos(yaw),math.sin(yaw);A2.box('carg',(o[0]-c*.25,o[1]-s*.25,o[2]+(h+.9)/2),(L*(.52 if kind!='van' else .8),W*.82,h-.9),yaw,(1,1,1))
def street(A,r,det,h2=56.5):
    class K(Nul):
        def quad(s,*a,**k):A.quad(*a,**k)
        def box(s,m,c,sz,yaw=0.,col=(1,1,1)):
            if m in('carp','carg') and LV[0]==2:A.box(m,c,sz,yaw,col)
    k=K();ST0(k,r,det,h2)
city2.facade,city2.roofs,city2.clump,city2.street,city2.car=facade,roofs,clump,street,car
city2.bus=lambda *a,**k:None
def pack(names):
    O=web2.buf();R={}
    for k,(V,T,C) in O.items():
        R.setdefault(k[0],[]).append((k[1],V,T,C))
    return R
if __name__=='__main__':
    t=time.time();T_={};geo2.reset(31)
    for K,n,s0,det in(('N',7,100,2),('M',6,200,1),('F',6,300,0)):
        LV[0]=det;city2.Acc=A0 if det==2 else Sift
        for i in range(n):TREES.clear();city2.block('blk%s%d'%(K,i),s0+i,det);n_={2:0,1:5,0:3}[det];T_['blk%s%d'%(K,i)]=[tuple(np.mean([TREES[j+g][:2] for g in range(n_)],0))+(TREES[j][2]/.62,) for j in range(0,len(TREES)-n_+1,n_)] if n_ else []
    city2.Acc=A0;LV[0]=1;bl=city2.block;city2.block=lambda *a:None;city2.city();R=pack(None)
    for g in sorted(R):print(g,sum(len(b[2]) for b in R[g]),{b[0]:len(b[2]) for b in R[g]},len(T_.get(g,[])))
    pickle.dump((R,T_),open('web/r_city.pkl','wb'),protocol=4);print(round(time.time()-t,1),'s')
