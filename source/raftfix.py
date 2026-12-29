"""the raft put right: its boards lie over the whole length of the logs, the upper stone is as long as the one standing on it needs, and the tow rope is made fast to a post"""
import geo2,math,numpy as np
from geo2 import *
YW=.10;C0=np.array([-2.75,-177.2]);R_=rz(YW)
f=lambda a,b,z:np.array([*(C0+(R_@np.array([a,b,0]))[:2]),z])
def loc(V):V=np.asarray(V,'f8');q=np.zeros_like(V);d=V[:,:2]-C0;c,s=math.cos(YW),math.sin(YW);q[:,0]=d[:,0]*c+d[:,1]*s;q[:,1]=-d[:,0]*s+d[:,1]*c;q[:,2]=V[:,2];return q
def old(V,mat):
    """corners of what is replaced: the boards, and the upper of the three stones"""
    q=loc(V)
    if mat=='plank':return (q[:,0]>-4.06)&(q[:,0]<1.06)&(np.abs(q[:,1])<1.65)&(q[:,2]>.48)&(q[:,2]<.56)
    if mat=='stonenew':return (np.abs(q[:,0]-.10)<.72)&(np.abs(q[:,1]-.56)<.50)&(q[:,2]>1.185)&(q[:,2]<1.83)
    return np.zeros(len(V),bool)
def build(light=False):
    geo2.reset(12);n=(lambda a,b:a if light else b)
    boxes('plank',[f(-.10+(.05 if k%2 else -.04),b,.52) for k,b in enumerate(np.arange(-1.45,1.5,.29))],(5.9,.27,.045),YW,var=.22)
    cboxes('stonenew',[f(.08,.56,1.50)],[(1.80,.76,.60)],.022,yaw=[YW-.02],var=.1,rough=.004)
    tubes('timber',[f(2.6,.2,.30)],[f(2.6,.2,.98)],.070,n(9,22));tubes('timber',[f(2.6,.2,.98)],[f(2.6,.2,1.0)],.060,n(9,22))
    t=np.linspace(0,2*pi*3.2,n(27,86));C=np.array([f(2.6+.090*math.cos(x),.2+.090*math.sin(x),.655+.0405*x/(2*pi)) for x in t]);tubes('rope',C[:-1],C[1:],.0215,n(5,7))
    R={}
    for (g,m,s),b in geo2.BUF.items():R[(m,s)]=[np.concatenate(b[q]) for q in 'VTUC']
    geo2.reset();return R
