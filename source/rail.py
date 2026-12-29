"""the safety rail along the arms of the great cross: posts on foot plates bolted to the bevelled edge, two ropes with clamps, and a pair across the end of three arms"""
import geo2,math,numpy as np
from geo2 import *
A=.82                                   # how far the posts stand from the middle of an arm
#        along: height of the tiles under the post, height of the walkway, the way up from the tiles (along, outwards, up)
P1={2.0:(161.774,162.03,(.07,.71,.71)),4.0:(161.984,162.17,(-.22,.69,.69)),6.1:(162.991,162.991,(-.19,0.,.98))}
P2={2.0:(161.774,162.03,(.07,.71,.71)),3.6:(161.874,162.09,(-.17,.70,.70)),5.0:(162.497,162.50,(-.47,.62,.62))}  # the arm with somebody standing on its end
def parts(ends,light):
    n=(lambda a,b:a if light else b);P=P1 if ends else P2;t=sorted(P);H=(.55,1.0)
    def rope(a,b,sag,clamp=True):
        a,b=np.array(a,float),np.array(b,float);k=n(6,14);u=np.linspace(0,1,k+1)[:,None];c=a+(b-a)*u-np.array([0,0,1.])*sag*4*u*(1-u);tubes('cable',c[:-1],c[1:],.007,n(3,6))
        if clamp and not light:
            d=(b-a)/np.linalg.norm(b-a)
            for p,s in((a,1),(b,-1)):q=p+d*s*.05-np.array([0,0,.0]);tubes('galv',[q],[q+d*s*.045],.013,8);q=p+d*s*.13;tubes('galv',[q],[q+d*s*.03],.013,8)
    for sg in(-1,1):
        for x in t:
            z,f,N=P[x];N=np.array([N[0],sg*N[1],N[2]]);N/=np.linalg.norm(N);e=np.array([1.,0,0])-N*N[0];e/=np.linalg.norm(e);R=np.stack([e,np.cross(N,e),N],1);foot=np.array([x,sg*A,z]) # the plate lies on the tiles
            box('galv',foot+N*.008,(.21,.21,.016) if not light else (.21,.21,.02),R=R);top=np.array([x,sg*A,f+1.05]);tubes('galv',[foot-N*.0],[top],.0225,n(5,18))
            if light:continue
            tubes('galv',[foot],[foot+[0,0,.16]],.030,18);sphere('steelK',top,.0235,12,(1,1,.7))
            for a in(-.075,.075):
                for b in(-.075,.075):q=foot+R@np.array([a,b,.016]);tubes('galv',[q],[q+N*.012],.017,6);tubes('galv',[q+N*.010],[q+N*.026],.008,8)
            for h in H: # an eye for the rope on the inner side
                c=np.array([x,sg*(A-.0225-.014),f+h]);w=np.linspace(0,2*pi,13);p=np.stack([0*w+c[0],c[1]+.017*np.cos(w),c[2]+.017*np.sin(w)],1);tubes('galv',p[:-1],p[1:],.0045,6)
        for a,b in zip(t[:-1],t[1:]):
            for h in H:rope((a,sg*(A-.036),P[a][1]+h),(b,sg*(A-.036),P[b][1]+h),.035 if h>.8 else .05)
    if ends:
        x=t[-1]
        for h in H:rope((x+.03,-A+.02,P[x][1]+h),(x+.03,A-.02,P[x][1]+h),.03)
def build(light=False):
    """{(material, smooth): [V,T,U,C]}"""
    geo2.reset(5);R={}
    for k in range(4):
        geo2.BUF.clear();parts(k!=0,light);M=rz(k*pi/2)
        for (g,m,s),b in geo2.BUF.items():V,T,U,C=[np.concatenate(b[q]) for q in 'VTUC'];R.setdefault((m,s),[]).append(((V@M.T).astype('f4'),T,U,C))
    o={}
    for k,L in R.items():
        n=np.cumsum([0]+[len(q[0]) for q in L]);o[k]=[np.vstack([q[0] for q in L]),np.vstack([q[1]+n[i] for i,q in enumerate(L)]),np.vstack([q[2] for q in L]),np.vstack([q[3] for q in L])]
    geo2.reset();return o
def inside(V):
    """corners of the old rail"""
    V=np.asarray(V);r=np.zeros(len(V),bool)
    for x,y in((V[:,0],V[:,1]),(V[:,1],V[:,0])):r|=(np.abs(np.abs(x)-4.05)<2.25)&(np.abs(np.abs(y)-A)<.16)
    return r&(V[:,2]>161.9)&(V[:,2]<163.6)
if __name__=='__main__':
    for l in(0,1):print({k:(len(v[0]),len(v[1])) for k,v in build(l).items()})
