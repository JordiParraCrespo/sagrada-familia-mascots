# measures how far every foot on the great cross is above its tile
import sys,json
from seat import *
from rays import *
z=np.load('web/b_stone.npz');V,T,M=z['V'],z['T'],z['M'];mt=M[T[:,0]];S=scene([(V,T[np.isin(mt,['steelW','ceramic'])])])[0];y=np.load('keepNap/b_crew.npz');B,W=y['B'],y['V'].astype('f8')
def top(P,h=164.4):o=np.c_[P[:,:2],np.full(len(P),h)].astype('f4');t=S.run(o,np.repeat(np.array([[0,0,-1.]],'f4'),len(o),0),query='DISTANCE');return np.where(t>1e20,np.nan,h-t)
R={}
for k in NEW:
    D=delta(k);b=4+8*k;q=(B>=b)&(B<b+8);P=W[q]@D[:3,:3].T+D[:3,3];bb=B[q]-b;P[:,2]+=np.r_[0,LEG[k],0,0,0][np.minimum(bb,7)]*((bb>0)&(bb<5));g=[];h=[]
    for l in(1,2,3,4):p=P[bb==l];f=p[p[:,2]<p[:,2].min()+.012];d=top(f)-f[:,2];g.append((round(float(np.nanmin(d)),3),round(float(np.nanmax(d)),3)));h.append(float(np.nanpercentile(d,75))-.012)
    print(k,'root %.3f'%NEW[k][0][2],'feet',np.round(LEG[k],3).tolist(),'sole above(-)/in(+) the tiles',g);R[k]=(round(NEW[k][0][2]+min(h),4),[round(x-min(h),4) for x in h])
if 'fit' in sys.argv:json.dump(R,open('seat.json','w'));print(R)
