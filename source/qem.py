"""thins a mesh edge by edge, always the one that changes the shape least (quadric error); open edges stay where they are.  thin(V,T,faces) -> V,T"""
import numpy as np,heapq
def thin(V,T,target,edge=30.,skinny=.04):
    P=[tuple(p) for p in np.asarray(V,float).tolist()];T=np.asarray(T,int);F=[list(t) for t in T.tolist()];alive=[True]*len(F);A=np.asarray(V,float)[T];n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);ar=np.linalg.norm(n,axis=1);n/=ar[:,None]+1e-15;d=-(n*A[:,0]).sum(1)
    pl=np.c_[n,d];q=np.einsum('fi,fj->fij',pl,pl)*(ar/2+1e-12)[:,None,None];Q=np.zeros((len(P),4,4))
    for k in range(3):np.add.at(Q,T[:,k],q)
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);of=np.tile(np.arange(len(T)),3);u,first,cnt=np.unique(E,axis=0,return_index=True,return_counts=True)
    for (a,b),f in zip(u[cnt==1],of[first[cnt==1]]): # a plane that stands on the open edge
        e=np.subtract(P[b],P[a]);m=np.cross(e,n[f]);l=np.linalg.norm(m)
        if l>1e-12:m/=l;p=np.r_[m,-m@np.array(P[a])];w=np.outer(p,p)*edge*(e@e);Q[a]+=w;Q[b]+=w
    iu=[(0,0),(0,1),(0,2),(0,3),(1,1),(1,2),(1,3),(2,2),(2,3),(3,3)];Q=[tuple(r) for r in np.stack([Q[:,i,j] for i,j in iu],1).tolist()];vf=[set() for _ in P]
    for f,t in enumerate(F):
        for v in t:vf[v].add(f)
    ver=[0]*len(P);dead=[False]*len(P)
    def err(q,x,y,z):return q[0]*x*x+2*q[1]*x*y+2*q[2]*x*z+2*q[3]*x+q[4]*y*y+2*q[5]*y*z+2*q[6]*y+q[7]*z*z+2*q[8]*z+q[9]
    def cost(a,b):
        q=[x+y for x,y in zip(Q[a],Q[b])];A00,A01,A02,b0,A11,A12,b1,A22,b2,_=q;c0=A11*A22-A12*A12;c1=A02*A12-A01*A22;c2=A01*A12-A02*A11;det=A00*c0+A01*c1+A02*c2;pa,pb=P[a],P[b];l=sum((x-y)**2 for x,y in zip(pa,pb));best=None
        if abs(det)>1e-9*(A00+A11+A22+1e-30)**3:
            x=-(c0*b0+c1*b1+c2*b2)/det;y=-(c1*b0+(A00*A22-A02*A02)*b1+(A01*A02-A00*A12)*b2)/det;z=-(c2*b0+(A01*A02-A00*A12)*b1+(A00*A11-A01*A01)*b2)/det;m=[(s+t)/2 for s,t in zip(pa,pb)]
            if (x-m[0])**2+(y-m[1])**2+(z-m[2])**2<l:best=(err(q,x,y,z),(x,y,z))
        if best is None:best=min((err(q,*p),p) for p in(pa,pb,tuple((s+t)/2 for s,t in zip(pa,pb))))
        return max(best[0],0.)+1e-7*l,best[1]
    H=[]
    for a,b in u.tolist():c,p=cost(a,b);H.append((c,a,b,0,0,p))
    heapq.heapify(H);left=len(F)
    def nor(p,q,r):ux,uy,uz=q[0]-p[0],q[1]-p[1],q[2]-p[2];vx,vy,vz=r[0]-p[0],r[1]-p[1],r[2]-p[2];x,y,z=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx;l=(x*x+y*y+z*z)**.5;return x,y,z,l,max(ux*ux+uy*uy+uz*uz,vx*vx+vy*vy+vz*vz,sum((s-t)**2 for s,t in zip(q,r)))
    while left>target and H:
        c,a,b,va,vb,p=heapq.heappop(H)
        if dead[a] or dead[b] or ver[a]!=va or ver[b]!=vb:continue
        both=vf[a]&vf[b];na={v for f in vf[a] for v in F[f]};nb={v for f in vf[b] for v in F[f]}
        if len(na&nb)-2>len(both):continue # would fold the surface
        ok=True
        for v in(a,b):
            for f in vf[v]-both:
                t=F[f];o=nor(*(P[k] for k in t));m=nor(*(p if k==v else P[k] for k in t))
                if m[3]<1e-14 or (o[3]>1e-14 and (o[0]*m[0]+o[1]*m[1]+o[2]*m[2])<.35*o[3]*m[3]) or m[3]<skinny*m[4]*.5 and m[3]/m[4]<.8*o[3]/(o[4]+1e-30):ok=False;break
            if not ok:break
        if not ok:continue
        P[a]=p;Q[a]=tuple(x+y for x,y in zip(Q[a],Q[b]));dead[b]=True
        for f in both:
            alive[f]=False;left-=1
            for v in F[f]:vf[v].discard(f)
        for f in list(vf[b]):F[f]=[a if v==b else v for v in F[f]];vf[a].add(f)
        vf[b]=set();ver[a]+=1
        for v in {v for f in vf[a] for v in F[f]}-{a}:x,y=(a,v) if a<v else (v,a);c,p=cost(x,y);heapq.heappush(H,(c,x,y,ver[x],ver[y],p))
    T=np.array([t for t,k in zip(F,alive) if k]);u,i=np.unique(T,return_inverse=True);return np.array(P)[u],i.reshape(-1,3)
