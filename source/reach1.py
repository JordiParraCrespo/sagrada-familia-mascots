# tries arm positions until the tip of the chisel touches the stone
import json,numpy as np,math
from rays import scene
m=json.load(open('web/out/scene.json'));c=m['crew'][150];Z=np.load('web/b_stone.npz');V,T,M=Z['V'].astype('f8'),Z['T'],Z['M'];tl=T[M[T[:,0]]=='lion'];S=scene([(V,tl)])[0]
def Tm(x,y,z):A=np.eye(4);A[:3,3]=x,y,z;return A
def R(a,k):
    A=np.eye(4);i,j={'X':(1,2),'Y':(2,0),'Z':(0,1)}[k];A[i,i]=A[j,j]=math.cos(a);A[j,i]=math.sin(a);A[i,j]=-math.sin(a);return A
lift=lambda a:(lambda u:u*u*(3-2*u))(min(1,max(0,a/1.2)))
W=Tm(*c['p'])@R(c['yaw'],'Z')@np.diag([c['s']]*3+[1]);B=R(c['lean'],'X')@R(c['tilt'],'Y')
def AL(l,fl):b=lift(l);return W@B@Tm(-3.75-.55*b,-.3-.35*fl,3.6+b)@R(l,'Y')@R(math.pi,'Z')@R(fl,'Z')
r,l0,fr,f0=c['a'];tip=np.array([-4.842,-58.04,1.041,1]);A0=AL(l0,f0);loc=np.linalg.inv(A0)@tip;print('tip in the arm',loc.round(3),'scale',c['s']);ax=np.array([1.,0,0,0])
C=np.load('web/b_crew.npz');k=C['B']==4+8*150+7;q=(np.c_[C['V'][k],np.ones(k.sum())])@np.linalg.inv(A0).T;print('arm piece in its own frame',q.min(0).round(2),q.max(0).round(2));g=np.isin(C['M'][k],['galv','steelBl','steelK']);print('chisel',q[g].min(0).round(3),q[g].max(0).round(3))
best=[]
for l in np.arange(l0-.35,l0+.36,.05):
    for f in np.arange(f0,-1.2,-.02):
        A=AL(l,f);t=(A@loc)[:3];d=(A@ax)[:3];d/=np.linalg.norm(d);h=S.run((t-d*.45)[None].astype('f4'),d[None].astype('f4'),output=1)
        if h['primID'][0]>=0:
            e=h['tfar'][0]-.45;n=np.cross(V[tl[h['primID'][0]]][1]-V[tl[h['primID'][0]]][0],V[tl[h['primID'][0]]][2]-V[tl[h['primID'][0]]][0]);n/=np.linalg.norm(n);best.append((abs(e+.008),round(l,2),round(f,2),round(float(e),3),t.round(3).tolist(),d.round(2).tolist(),round(abs(float(n@d)),2)))
best.sort();seen=0
for b in best:
    if b[0]<.012:print(b[1:]);seen+=1
    if seen>24:break
