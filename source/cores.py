# the inner cores of nave and apse, set back behind the glass, and slim shafts that close the open joints at the corners of the apse
import numpy as np,math
pi=math.pi;AC=(20.,0.);N=7
def core(V,sel=None):
    """which corners belong to the old cores: 1 nave, 2 clerestory, 3 apse, 4 upper apse"""
    V=np.asarray(V,float);x,y,z=V.T;k=np.zeros(len(V),int);sel=np.ones(len(V),bool) if sel is None else sel;near=lambda a,*b:np.min([np.abs(a-q) for q in b],0)<.006
    r=np.hypot(x-AC[0],y-AC[1]);a=np.arctan2(y-AC[1],x-AC[0])/(2*pi/14);spoke=np.abs(a-np.round(a))<.004
    k[near(np.abs(y),21.8)&near(x,-65.7,-21.3)&near(z,.1,29.9)]=1;k[near(np.abs(y),8.9)&near(x,-65.7,-21.3)&near(z,28,48)]=2
    k[spoke&near(r,21.4)&near(z,0,30)]=3;k[spoke&near(r,10.7)&near(z,30,46)]=4
    k[~sel]=0;return k
def moved(V,k):
    P=np.array(V,float);x,y=P[:,0].copy(),P[:,1].copy()
    P[k==1,1]=np.sign(y[k==1])*21.1;P[k==2,1]=np.sign(y[k==2])*8.1
    c,s=math.cos(pi/14),math.sin(pi/14)
    for q,o,n in((3,21.4,21.15),(4,10.7,9.95)):i=k==q;u,v=(x[i]-AC[0])*n/o,(y[i]-AC[1])*n/o;P[i,0]=AC[0]+u*c-v*s;P[i,1]=AC[1]+u*s+v*c # turned by half a side: its corners then lie behind the corners of the wall
    return P
def spots():
    """where the shafts stand: radius of shaft, foot, top, x, y, direction"""
    o=[]
    for i in range(1,N):
        q=-pi/2+i*pi/N
        for R,r,z0,z1,m in((22,.52,0,30.2,'stoneold'),(11,.46,33.6,46.2,'stonemid')):d=R/math.cos(pi/14)+1.22;o.append((r,z0,z1,AC[0]+math.cos(q)*d,AC[1]+math.sin(q)*d,q,m))
    return o
def shafts(n=10):
    import geo2
    from geo2 import lathe,uvmode
    geo2.reset()
    for r,z0,z1,x,y,q,m in spots():
        P=[(r*1.45,z0),(r*1.45,z0+1.1),(r*1.12,z0+1.5),(r,z0+1.7)];step=(z1-z0)/ (4 if z1-z0>20 else 2)
        for k in range(1,4 if z1-z0>20 else 2):z=z0+k*step;P+=[(r,z-.34),(r*1.26,z-.2),(r*1.26,z+.2),(r,z+.34)] # rings
        P+=[(r,z1-1.3),(r*1.18,z1-.95),(r*1.5,z1-.45),(r*1.5,z1-.12),(r*.9,z1),(0,z1+.05)]
        with uvmode('cyl',x,y,r):lathe(m,P,n,(x,y,0),q+pi/n)
    return geo2.BUF
if __name__=='__main__':
    Z=np.load('web/b_stone.npz');V,T,M=Z['V'],Z['T'],Z['M'];k=core(V,M=='stonenew')
    for q in range(1,5):
        i=k==q;print(q,'corners',i.sum(),dict(zip(*np.unique(M[i],return_counts=True))),'triangles entirely in it',int((k[T]==q).all(1).sum()),V[i].min(0).round(2) if i.any() else '',V[i].max(0).round(2) if i.any() else '')
    B=shafts()
    for kk,q in B.items():print(kk,sum(len(v) for v in q['V']),sum(len(v) for v in q['T']))
