"""the painted steel of gen5.py for the page's model, with as few faces as it takes to look the same from where people stand.
masts() -> sleeves and pins where the sections of the crane masts meet (stand still, finelight.py);
hang(bone) -> what hangs from a crane and sways with it (crew3web.py): 1 the last arm of the great cross with its flange, 2 the steel beam.   Both: (V,T,colour,normal,flag,material), three corners of its own for every face"""
import numpy as np,math
from gen5 import Geo,pi
COL=dict(steelY=(.700,.330,.020),steelR=(.330,.040,.022),steelB=(.235,.082,.048),galv=(.36,.38,.39),steelK=(.030,.030,.032),hole5=(.010,.009,.008))
HANG=164.45 # above this height the joint of the cross hangs from the crane, below it stands on the shaft
def _out(parts):
    from web7 import vn
    V,T,C,N,M=[],[],[],[],[];o=0
    for m,v,t,c in parts:q=np.asarray(v,float)[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);V.append(q);T.append(f+o);C.append(np.tile(c,(len(q),1)) if np.ndim(c)==1 else c);N.append(vn(q,f));M+=[m]*len(q);o+=len(q)
    V,T,C,N=(np.vstack(x) for x in(V,T,C,N));return V,T,C,N,np.zeros(len(V)),np.array(M)
def flat(G,m,c,h,skip=()):
    """a plain box without bevels, open at the sides named in skip ('+x' …)"""
    c=np.asarray(c,float);h=np.asarray(h,float)/2;V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*h+c;S={'-x':(0,1,3,2),'+x':(4,6,7,5),'-y':(0,4,5,1),'+y':(2,3,7,6),'-z':(0,2,6,4),'+z':(1,5,7,3)};T=[]
    for k,(a,b,d,e) in S.items():
        if k not in skip:T+=[(a,b,d),(a,d,e)]
    G.add(m,V,T)
def pin(G,m,p,ax,r,l,n):
    """a round end that stands out of a plate: sides and front, no back"""
    ax=np.asarray(ax,float);u=np.cross(ax,[.3,.4,.86]);u/=np.linalg.norm(u);v=np.cross(ax,u);a=np.arange(n)*2*pi/n;R=(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*r;V=np.vstack([p+R,p+R*.88+ax*l]);T=[]
    for k in range(n):j=(k+1)%n;T+=[(k,j,n+j),(k,n+j,n+k)]
    G.add(m,V,T+[(n,n+k,n+k+1) for k in range(1,n-1)])
def masts():
    G=Geo()
    for x,y,h,a,m in((30.,-38.,190.,2.3,'steelY'),(-94.,-34.,104.,2.3,'steelR'),(-44.,40.,92.,2.3,'steelY')):
        for z in np.arange(6.6,h-1.5,5.76):
            for sx in(-1,1):
                for sy in(-1,1):
                    c=np.array([x+sx*a/2,y+sy*a/2,z]);flat(G,m,c,(.150,.150,.46));flat(G,m,c,(.185,.185,.030))
                    for dz in(-.13,.13):
                        for ax in((1.,0,0),(0,1.,0)):
                            for w in(-1,1):A=np.array(ax)*w;pin(G,'steelK',c+[0,0,dz]+A*.0745,A,.030,.025,5)
    return _out([(m,np.vstack(v),np.vstack(t),COL[m]) for m,(v,t,_,_) in G.q.items()])
def beam(bc=(-62.18,-22.02,78.74),BL=17.4):
    G=Geo();bc=np.asarray(bc,float);hw,hh,tf,tw,rf=.17,.20,.024,.0135,.020
    q=[(-hw,hh),(hw,hh),(hw,hh-tf),(tw+rf,hh-tf),(tw,hh-tf-rf),(tw,-hh+tf+rf),(tw+rf,-hh+tf),(hw,-hh+tf),(hw,-hh),(-hw,-hh),(-hw,-hh+tf),(-tw-rf,-hh+tf),(-tw,-hh+tf+rf),(-tw,hh-tf-rf),(-tw-rf,hh-tf),(-hw,hh-tf)]
    q=np.array(q);n=len(q);xs=np.linspace(-BL/2,BL/2,13);V=np.vstack([np.c_[np.full(n,x),q] for x in xs])+bc;T=[]
    for i in range(len(xs)-1):
        for k in range(n):l=(k+1)%n;T+=[(i*n+k,(i+1)*n+l,i*n+l),(i*n+k,(i+1)*n+k,(i+1)*n+l)]
    T=np.array(T);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);k=np.abs(V[T].mean(1)[:,2]-bc[2]-hh)<1e-4;T=T if f[k][:,2].sum()>0 else T[:,::-1];G.add('steelB',V,T);y=np.array([0,1.,0]);r=np.random.default_rng(5)
    for s in(-1,1):
        x0=s*(BL/2-.36)
        for w in(-1,1):flat(G,'steelB',bc+[x0,w*(tw+.007),0],(.40,.014,.27),('-y' if w>0 else '+y',))
        for i in range(3):
            for z in(-.08,.08):
                p=bc+[x0+s*(.11*(i-1)-.02),0,z]
                if i==2 or (s>0 and i==1 and z>0):
                    for w in(-1,1):pin(G,'hole5',p+y*w*(tw+.0140),y*w,.0135,.0012,8)
                    continue
                w=1 if r.random()<.5 else -1;r.uniform(0,pi);o=tw+.014 # the same way round as in gen5.py
                pin(G,'galv',p-y*w*o,-y*w,.0225,.004,10);pin(G,'galv',p-y*w*(o+.004),-y*w,.0198,.0140,6);pin(G,'galv',p+y*w*o,y*w,.0225,.004,10);pin(G,'galv',p+y*w*(o+.004),y*w,.0198,.0180,6);pin(G,'galv',p+y*w*(o+.020),y*w,.0112,.018,8)
        flat(G,'steelB',bc+[s*(BL/2+.010),0,0],(.020,.36,.46))
        for yy in(-.11,.11):
            for z in(-.15,.15):pin(G,'hole5',bc+[s*(BL/2+.0201),yy,z],np.array([s*1.,0,0]),.0135,.0012,8)
        for x in(s*(BL/2-.60),s*2.9):
            for w in(-1,1):flat(G,'steelB',bc+[x,w*(tw+.071),0],(.012,.142,2*(hh-tf)-.001),('-y' if w>0 else '+y','+z','-z'))
    return [(m,np.vstack(v),np.vstack(t),COL[m]) for m,(v,t,_,_) in G.q.items()]
def split(W,z=HANG):
    """the parts of a page model that lie above and below a height: (above, below)"""
    V,T,C,N,F,M=W;up=V[T].mean(1)[:,2]>z;out=[]
    for k in(up,~up):q=T[k].ravel();out.append((V[q],np.arange(len(q)).reshape(-1,3),C[q],N[q],F[q],M[q]))
    return out
def cross():
    """(what hangs, what stands) of the great cross with its bolted joint"""
    import crossnew,joint
    a=split(crossnew.web());b=split(joint.web());add=lambda p,q:(np.vstack([p[0],q[0]]),np.vstack([p[1],q[1]+len(p[0])]),np.vstack([p[2],q[2]]),np.vstack([p[3],q[3]]),np.r_[p[4],q[4]],np.r_[p[5].astype('U20'),q[5].astype('U20')])
    return add(a[0],b[0]),add(a[1],b[1])
def hang(bone):return cross()[0] if bone==1 else _out(beam())
def oldbeam(A,bc=(-62.18,-22.02,78.74)):A=np.asarray(A)-np.asarray(bc);return ((np.abs(A[...,0])<8.75)&(np.abs(A[...,1])<.19)&(np.abs(A[...,2])<.215)).all(1)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    for n,W in(('masts',masts()),('beam',hang(2)),('hanging arm',cross()[0]),('standing cross',cross()[1])):
        V,T=W[:2];f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);u,c=np.unique(W[5][T[:,0]],return_counts=True);print(n,len(T),'faces',V.min(0).round(2),V.max(0).round(2),dict(zip(u.tolist(),c.tolist())))
