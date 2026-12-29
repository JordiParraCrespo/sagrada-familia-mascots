"""the bolted joint between the shaft of the great cross and its last piece, which hangs from the crane: flanges, stiffeners, studs and guide pins, instead of four plain feet.
old(corners of faces) -> faces of the feet;  web() for the page's model;  put() in the scene"""
import numpy as np,math
Z=165.2;TOP=163.70;pi=math.pi
def octa(R):b=np.array([pi/4+k*pi/2+s*.30 for k in range(4) for s in(-1,1)]);return np.c_[np.cos(b),np.sin(b)]*R
def flat(R):return R*math.cos(pi/4-.30),R*math.cos(.30) # distance of the long sides and of the short (corner) sides from the axis
def stack(rings,cap0=True,cap1=True):
    """rings: list of (n,3) from below upwards, counter-clockwise from above"""
    n=len(rings[0]);V=np.vstack(rings);T=[]
    for i in range(len(rings)-1):
        for k in range(n):l=(k+1)%n;a,b,c,d=i*n+k,i*n+l,(i+1)*n+l,(i+1)*n+k;T+=[(a,b,c),(a,c,d)]
    if cap0:T+=[(0,k+1,k) for k in range(1,n-1)]
    o=(len(rings)-1)*n
    if cap1:T+=[(o,o+k,o+k+1) for k in range(1,n-1)]
    return V,np.array(T)
def plate(R,z0,z1,b=.006):q=lambda r,z:np.c_[octa(r),np.full(8,z)];return stack([q(R-b,z0),q(R,z0+b),q(R,z1-b),q(R-b,z1)])
def rod(c,prof,n):
    """turned piece round a vertical axis: prof = [(radius, height) …] from below"""
    a=np.arange(n)*2*pi/n;return stack([np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,np.full(n,z)] for r,z in prof])
def spots(off):
    """places along the edge of the plate, off metres inside it: four on each long side, two on each short one; and the places between them"""
    R=1.42;C=octa(R);A,B=[],[]
    for k in range(8):
        a,b=C[k],C[(k+1)%8];m=(a+b)/2;m/=np.linalg.norm(m);long_=k%2==1;f=(.12,.373,.627,.88) if long_ else (.24,.76);g=(.247,.5,.753) if long_ else ()
        A+=[(a+(b-a)*t-m*off,m) for t in f];B+=[(a+(b-a)*t-m*off,m) for t in g]
    return A,B
def build(fine=True):
    G=[];add=lambda m,q:G.append((m,)+q);n=20 if fine else 7
    # what hangs: closing plate, collar, flange with its bare contact face
    add('steelB',plate(1.365,Z-.035,Z+.004));add('steelB',plate(1.185,Z-.26,Z-.03,.002));zf=Z-.31;add('steelB',plate(1.42,zf,zf+.055));add('galv',plate(1.395,zf-.004,zf+.002,.001))
    A,B=spots(.105);r=np.random.default_rng(4)
    for p,m in A: # studs through the flange, nut and washer on top
        l=r.uniform(.105,.135);add('galv',rod(p,[(.017,zf-l),(.021,zf-l+.008),(.021,zf+.125),(.017,zf+.13)],n if fine else 6));add('galv',rod(p,[(.046,zf+.055),(.046,zf+.062)],n if fine else 6));a=r.uniform(0,pi);h=np.arange(6)*pi/3+a
        q=[np.c_[p[0]+np.cos(h)*R_,p[1]+np.sin(h)*R_,np.full(6,z)] for R_,z in((.034,zf+.062),(.0385,zf+.066),(.0385,zf+.094),(.034,zf+.098))];add('galv',stack(q))
    for p,m in B+[(np.array([math.cos(a),math.sin(a)])*(1.42*math.cos(.30)-.105),np.array([math.cos(a),math.sin(a)])) for a in pi/4+np.arange(4)*pi/2]: # stiffeners
        s=np.array([-m[1],m[0]])*.010;o=p+m*.075;i=p-m*.115;b,t=zf+.055,Z-.034;L=[(i,b),(o,b),(o,b+.045),(i+m*.05,t),(i,t)];V=np.array([[*(q+s*e),z] for e in(-1,1) for q,z in L]);T=[(0,2,1),(0,3,2),(0,4,3),(5,6,7),(5,7,8),(5,8,9)]
        for k in range(5):l=(k+1)%5;T+=[(k,l,l+5),(k,l+5,k+5)]
        T=np.array(T);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);c=V.mean(0);T=np.where((((V[T].mean(1)-c)*f).sum(1)<0)[:,None],T[:,::-1],T);add('steelB',(V,T))
    P=[np.array([math.cos(a),math.sin(a)])*1.02 for a in pi/4+np.arange(4)*pi/2]
    for k,p in enumerate(P):l=(.60,.40)[k%2];add('galv',rod(p,[(.012,zf-l),(.022,zf-l+.012),(.046,zf-l+.16),(.048,zf-l+.18),(.048,zf-.03),(.066,zf-.03),(.066,zf)],28 if fine else 8)) # long pins find their holes first, short ones follow
    # what waits: the flange on the shaft, its holes, sleeves for the pins, a few packing plates
    add('steelB',plate(1.42,TOP-.004,TOP+.052));add('galv',plate(1.395,TOP+.045,TOP+.054,.001));zt=TOP+.054
    for p,m in A:add('dark',rod(p,[(.0255,zt-.002),(.0255,zt+.0012)],n if fine else 6))
    for p in P:add('dark',rod(p,[(.056,zt-.002),(.056,zt+.0014)],n if fine else 8))
    for k,(p,m) in enumerate(B[::3]):
        s=np.array([-m[1],m[0]])
        for j in range(2):
            c=p-m*(.10+.012*j)+s*(.02*j-.01);e=.075;z0=zt+.012*j;q=[np.array([*(c+m*e*a+s*e*b),0.]) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];w=np.cross(q[1]-q[0],q[2]-q[0])[2];q=q if w>0 else q[::-1];add('galv',stack([np.array(q)+[0,0,z0],np.array(q)+[0,0,z0+.012]]))
    return G
def old(A):A=np.asarray(A);return ((np.abs(A[...,:2])<.95).all(-1)&(A[...,2]>164.40)&(A[...,2]<165.24)).all(1)
COL=dict(steelB=(.352,.119,.058),galv=(.36,.38,.39),dark=(.010,.009,.008))
def web():
    from web7 import vn
    V,T,C,N,M=[],[],[],[],[];o=0
    for m,v,t in build(False):q=v[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);V.append(q);T.append(f+o);C.append(np.tile(COL[m],(len(q),1)));N.append(vn(q,f));M+=[m]*len(q);o+=len(q)
    V,T,C,N=(np.vstack(x) for x in(V,T,C,N));return V,T,C,N,np.zeros(len(V)),np.array(M)
def put():
    import bpy
    from views2 import link,mk
    from wallwin import arrays
    col=bpy.data.collections['site'];gone=0
    for o in list(col.objects):
        if o.name.startswith('site|joint|'):me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);continue
        if o.type!='MESH' or 'steelB' not in o.name or 'steelBl' in o.name:continue
        me=o.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
        if not ((np.abs(v[:,:2])<.95).all(1)&(v[:,2]>164.4)&(v[:,2]<165.24)).any():continue
        V,T,U,C_,oc,s=arrays(o);kill=old(V[T])
        if not kill.any():continue
        gone+=int(kill.sum());nm,mt=o.name,o.data.materials[0];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill]
        if len(Q):w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C_[w],mt,s,oc[w]),col=col)
    D={}
    for m,v,t in build(True):d=D.setdefault(m,[[],[],0]);d[0].append(v);d[1].append(t+d[2]);d[2]+=len(v)
    for m,(v,t,_) in D.items():link(mk('site|joint|'+m,np.vstack(v).astype('f4'),np.vstack(t).astype('i4'),None,None,m,0,None,35),col=col)
    print('joint of the great cross: old faces',gone,'new',{m:sum(len(t) for t in d[1]) for m,d in D.items()})
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');G=build();print('parts',len(G),'faces',sum(len(t) for _,_,t in G));bad=0
    for m,v,t in G:
        f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);vol=(v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()/6-0
        c=v.mean(0);w=v-c;vol=(w[t[:,0]]*np.cross(w[t[:,1]],w[t[:,2]])).sum()/6;bad+=vol<=0
    print('inside out',bad);v,t=web()[:2];print('page faces',len(t),v.min(0).round(2),v.max(0).round(2))
    import shapesee;V=[];T=[];C=[];o=0
    for m,a,b in G:V.append(a);T.append(b+o);C.append(np.tile(COL[m],(len(b),1)));o+=len(a)
    np.savez('jointsee.npz',V=np.vstack(V),T=np.vstack(T),C=np.vstack(C))
