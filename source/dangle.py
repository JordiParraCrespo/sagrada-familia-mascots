"""the lunch party on the beam lets its legs hang over the edge, every leg its own way (they used to stick out to the front, 68 degrees up, and looked like balls sewn to the belly).
hang(j,k) -> matrix of leg j of mascot k as its body sees it, in the units of the mascot.   put(): the renderer's scene;   parts(k,P): the page's list of parts.   Switched on by dangle.on"""
import os,math,numpy as np
D_='./';X0=(-3.35,-1.85,1.85,3.35);HIP=(-1.62,1.78)
#      degrees forward from straight down, outwards, and turned about itself; from the left of the mascot's own body (its x) to the right
A={0:((15,7,-6),(24,-2,5),(10,3,-4),(18,8,8)),1:((21,5,6),(12,1,-5),(31,2,4),(25,9,-3)),2:((9,8,-4),(17,-3,3),(13,-1,6),(6,6,-5)),
   3:((27,9,5),(35,2,-3),(19,-2,4),(12,7,-6)),4:((13,6,3),(8,-2,-4),(21,3,5),(29,8,2)),5:((18,8,-5),(10,2,4),(15,-3,-3),(23,6,6))}
def on():return os.path.exists(D_+'dangle.on')
def rot(a,ax):
    c,s=math.cos(a),math.sin(a);M=np.eye(4);i,j={'X':(1,2),'Y':(2,0),'Z':(0,1)}[ax];M[i,i]=M[j,j]=c;M[i,j]=-s;M[j,i]=s;return M
def hang(j,k):
    f,o,t=(math.radians(v) for v in A[k][j]);x=X0[j];M=np.eye(4);M[:3,3]=(x*.985,*HIP);out=-1 if x>0 else 1
    return M@rot(out*o,'Y')@rot(-f,'X')@rot(t,'Z')
def which(L):
    """number of the leg whose matrix, seen from the body, is L"""
    return int(np.argmin([abs(L[0,3]/1.-x) for x in X0]))
def parts(k,P):
    """P: [(name, matrix, group)] of mascot k in the world, before the bodies slump; the same with hanging legs"""
    if not on() or k not in A:return P
    P=list(P);W=next(np.asarray(w,'f8') for n,w,*_ in P if n=='c_body');n_=0
    for i,(n,w,*r) in enumerate(P):
        if n in('c_leg','fz_leg'):j=which(np.linalg.inv(W)@np.asarray(w,'f8'));P[i]=(n,W@hang(j,k),*r);n_+=1
    return P
def put():
    import bpy
    from mathutils import Matrix as X
    if not on():return
    B={};G=[]
    for o in bpy.data.objects:
        if 'who1' in o and int(o['who1']) in A:
            t=o.name.split('.')[0]
            if t=='c_body':B[int(o['who1'])]=np.array(o.matrix_basis,'f8')
            elif t in('c_leg','fz_leg') and not o.get('hung'):G.append(o)
    c={}
    for o in G:
        k=int(o['who1'])
        if k not in B:continue
        L=np.linalg.inv(B[k])@np.array(o.matrix_basis,'f8');j=which(L);o.matrix_basis=X((B[k]@hang(j,k)).tolist());o['hung']=1;c[(o.name[:2],k,j)]=c.get((o.name[:2],k,j),0)+1
    bpy.context.view_layer.update();print('legs hanging',len(c),'of 48, each',set(c.values()),'; bodies',len(B))
if __name__=='__main__':
    for k in(0,3):
        for j in range(4):print(k,j,hang(j,k).round(2).tolist())
