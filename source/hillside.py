"""the houses where the city climbs the wooded hills behind it: rows of flats along streets that follow the foot of the slope, thinning into villas with gardens, in place of the squares that were only painted on.
python3 hillside.py -> hillside.npz (V,T,C in 'ltint'; U: how much town there is at each corner of the hills), landblocks.pkl loses the city blocks that the slope buries"""
import numpy as np,math,pickle,os,sys
from land import vn,fbm,ss
D='./'
H=8. # metres to a dot of the height map
X0,X1,Y0,Y1=2100.,6000.,-6600.,8200.
def heights():
    import embreex.rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    z=np.load(D+'hillsfine.npz');V,T=z['V'].astype('f4'),z['T'].astype('i4');S=rs.EmbreeScene();TriangleMesh(S,V,T);x=np.arange(X0,X1,H);y=np.arange(Y0,Y1,H);A,B=np.meshgrid(x,y,indexing='ij');o=np.stack([A.ravel(),B.ravel(),np.full(A.size,3000.)],1).astype('f4');d=np.tile(np.array([[0,0,-1.]],'f4'),(len(o),1));h=S.run(o,d,output=1);Z=np.where(h['primID']>=0,3000.-h['tfar'],-6.).reshape(A.shape);return x,y,Z,V,T
def town(z,x,y):
    """how built up it is: full at the foot, villas higher up, woods that come down between them"""
    n=fbm(x/900+3,y/900+7,4,11)-.5;m=fbm(x/260+1,y/260+2,3,17)-.5;q=z+n*210+m*60;return np.clip(ss(215,20,q) if False else 1-ss(20,205,q),0,1)
WALLS=np.array([(.62,.55,.45),(.58,.47,.36),(.66,.62,.55),(.50,.36,.27),(.60,.42,.31),(.68,.66,.61),(.46,.42,.37),(.56,.50,.40)])
ENDS=np.array([(.30,.17,.115),(.36,.265,.18),(.32,.30,.275),(.41,.35,.28),(.25,.15,.11),(.45,.41,.36)]) # the windowless end walls: brick, ochre render, cement
def build(seed=8):
    import cv2
    from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
    x,y,Z,HV,HT=heights();r=np.random.default_rng(seed);Zs=gaussian_filter(Z,6);at=lambda G,p:map_coordinates(G,[np.atleast_1d((p[...,0]-X0)/H),np.atleast_1d((p[...,1]-Y0)/H)],order=1,mode='nearest')
    A,B=np.meshgrid(x,y,indexing='ij');foot=gaussian_filter((Zs>5).astype('f4'),14)>.5;d=distance_transform_edt(foot)*H-distance_transform_edt(~foot)*H;d=gaussian_filter(d,3)+26*(fbm(A/330,B/330,3,31)-.5);F=town(Zs,A,B)
    V,T,C=[],[],[];o=0;kinds=dict(flats=0,villas=0,slabs=0)
    def add(v,t,c):
        nonlocal o
        V.append(np.asarray(v,'f8'));T.append(np.asarray(t,'i4')+o);C.append(np.asarray(c,'f8'));o+=len(v)
    def block(c,u,l,b,z0,z1,wall,top,rim=.8,end=None):
        n=np.array([-u[1],u[0]]);q=[c+u*a*l/2+n*e*b/2 for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4):p,s=q[k],q[(k+1)%4];add([(*p,z0),(*s,z0),(*s,z1),(*p,z1)],[(0,1,2),(0,2,3)],np.tile(wall if k%2==0 or end is None else end,(4,1)))
        add([(*p,z1-(rim if rim else 0)) for p in q],[(0,1,2),(0,2,3)],np.tile(top,(4,1)))
    def villa(c,u,l,b,z0,z1,wall,roof,rise):
        n=np.array([-u[1],u[0]]);q=[c+u*a*l/2+n*e*b/2 for a,e in((-1,-1),(1,-1),(1,1),(-1,1))];w=[c+u*a*(l/2+.6)+n*e*(b/2+.6) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))];g=max(l-b,0)/2
        for k in range(4):p,s=q[k],q[(k+1)%4];add([(*p,z0),(*s,z0),(*s,z1),(*p,z1)],[(0,1,2),(0,2,3)],np.tile(np.asarray(wall)*(1. if k%2==0 else .62),(4,1)))
        e=[c-u*g,c+u*g];add([(*p,z1) for p in w]+[(*p,z1+rise) for p in e],[(0,1,5),(0,5,4),(2,3,4),(2,4,5),(1,2,5),(3,0,4)],np.tile(roof,(6,1)))
    lev=0;taken=[]
    for lv in np.r_[np.arange(-70,330,26.),np.arange(330,620,32.),np.arange(620,1000,39.)]:
        lev+=1;cs,_=cv2.findContours((d>lv).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
        for c in cs:
            c=c[:,0,::-1].astype('f8') # rows are x here
            if len(c)<40:continue
            brk=np.flatnonzero((c[:,0]<2)|(c[:,1]<2)|(c[:,0]>d.shape[0]-3)|(c[:,1]>d.shape[1]-3));e=np.ones(len(c),bool);e[brk]=0;p=np.stack([X0+c[:,0]*H,Y0+c[:,1]*H],1);p=np.stack([np.convolve(np.r_[p[-9:,k],p[:,k],p[:9,k]],np.ones(9)/9,'same')[9:-9] for k in(0,1)],1);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=r.uniform(0,20);cross=t+r.uniform(70,130)
            while t<s[-1]-20:
                g0=np.array([np.interp(t,s,p[:,k]) for k in(0,1)]);z_=float(at(Zs,g0)[0]);f=float(at(F,g0)[0]);dense=f>.36 or lv<330;l=r.uniform(12,30) if dense else r.uniform(9,15);a,b=[np.array([np.interp(t+w,s,p[:,k]) for k in(0,1)]) for w in(0,l)];m=(a+b)/2;u=b-a;L=np.linalg.norm(u);i=int(np.interp(t+l/2,s,np.arange(len(s))));gap=0. if dense and r.random()<.86 else r.uniform(2,9) if dense else r.uniform(9,34)
                if t+l>cross:t=cross+13;cross=t+r.uniform(70,130);continue
                t+=l+gap
                if L<l*.8 or not e[i] or z_<1.5 or z_>290 or r.random()>(max(f**.5,.93) if lv<330 else f**.8*1.05):continue
                u/=L;n=np.array([-u[1],u[0]]);b_=r.uniform(10,14) if dense else r.uniform(8,11.5);m=m+n*r.normal()*(1. if dense else 5.);q=np.array([m+u*g*l/2+n*h*b_/2 for g in(-1,0,1) for h in(-1,0,1)]);zz=at(Z,q)
                if zz.min()<1.2:continue
                taken.append(m)
                if dense and r.random()<.9:
                    fl=int(np.clip(r.normal(4.5-2.4*(1-f),1.35),2,8));tall=r.random()<.006;fl=int(r.uniform(10,14)) if tall else fl;w=WALLS[r.integers(len(WALLS))]*r.uniform(.62,1.02);en=ENDS[r.integers(len(ENDS))]*r.uniform(.75,1.15) if r.random()<.8 else w*.8;top=[(.36,.17,.11),(.42,.21,.14),(.40,.38,.35),(.52,.49,.45)][r.choice(4,p=[.38,.27,.2,.15])];z1=zz.max()+fl*3.05;block(m,u,l,b_,zz.min()-2,z1+.9,w,np.array(top)*r.uniform(.85,1.12),end=en);kinds['slabs' if tall else 'flats']+=1
                    if r.random()<.75:c2=m+u*r.uniform(-.25,.25)*l+n*r.uniform(-.15,.15)*b_;block(c2,u,r.uniform(3,6),r.uniform(3,4.5),z1-.5,z1+r.uniform(2.2,3.4),w*r.uniform(.9,1.05),np.array(top),0)
                else:
                    w=WALLS[r.choice(len(WALLS),p=[.2,.1,.24,.04,.08,.2,.04,.1])]*r.uniform(.66,1.0);z1=zz.mean()+r.uniform(5.5,8.5)
                    if r.random()<.72:villa(m,u,l,b_,zz.min()-2,z1,w,np.array([(.40,.18,.10),(.46,.23,.14),(.33,.15,.09)][r.integers(3)])*r.uniform(.85,1.1),b_*.24)
                    else:block(m,u,l,b_,zz.min()-2,z1+.8,w,(.56,.53,.48))
                    kinds['villas']+=1
    U=town(at(Zs,HV[:,:2].astype('f8')),HV[:,0].astype('f8'),HV[:,1].astype('f8'))*((HV[:,0]>X0)&(HV[:,0]<X1)&(HV[:,1]>Y0)&(HV[:,1]<Y1));print(kinds,'triangles',sum(len(q) for q in T));return np.vstack(V),np.vstack(T),np.vstack(C),U,(x,y,Z)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    V,T,C,U,(x,y,Z)=build();np.savez(D+'hillside.npz',V=V.astype('f4'),T=T.astype('i4'),C=C.astype('f4'),U=U.astype('f4'))
    from scipy.ndimage import map_coordinates
    if not os.path.exists(D+'keepP/landblocks.before_slope.pkl'):import shutil;shutil.copy2(D+'landblocks.pkl',D+'keepP/landblocks.before_slope.pkl')
    keep,out,new=pickle.load(open(D+'keepP/landblocks.before_slope.pkl','rb'));K=[];B=[]
    for b in keep:
        q=np.array([(b[2]+a,b[3]+c) for a in(-50,0,50) for c in(-50,0,50)]);h=map_coordinates(Z,[(q[:,0]-X0)/H,(q[:,1]-Y0)/H],order=1,mode='constant',cval=-6.);(B if np.sort(h)[4]>2.5 else K).append(b)
    print('city blocks under the slope',len(B),'of',len(keep),{k:sum(b[0]==k for b in B) for k in 'NMF'});pickle.dump((K,out+B,new),open(D+'landblocks.pkl','wb'),protocol=4)
