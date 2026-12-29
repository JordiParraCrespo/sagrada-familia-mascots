"""what stands on Barcelona's horizon, at its true place and size: x points inland (north-west), y down the coast (south-west), origin at the basilica. python3 land.py -> land.npz"""
import numpy as np,math
P=[];r=np.random.default_rng(12)
def geo(lat,lon):N=(lat-41.40363)*111100;E=(lon-2.17436)*83500;return (N-E)*.70711,(-E-N)*.70711
def put(m,V,T,c,sm=0):V=np.asarray(V,'f8');P.append((m,V,np.asarray(T,'i4'),np.broadcast_to(np.asarray(c,'f8'),V.shape).copy(),sm))
def tri(Q): # ear clipping for simple outlines
    Q=[tuple(q) for q in Q];I=list(range(len(Q)));T=[];cr=lambda a,b,c:(Q[b][0]-Q[a][0])*(Q[c][1]-Q[a][1])-(Q[b][1]-Q[a][1])*(Q[c][0]-Q[a][0])
    while len(I)>3:
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(a,b,c)<=1e-9:continue
            if any(cr(a,b,d)>=0 and cr(b,c,d)>=0 and cr(c,a,d)>=0 for d in I if d not in(a,b,c)):continue
            T.append((a,b,c));I.pop(k);break
        else:break
    return T+[tuple(I)]
def slab(m,Q,z0,z1,c,ct=None,mt=None):
    Q=np.asarray(Q,'f8')[:,:2];a=np.roll(Q,-1,0)
    if (Q[:,0]*a[:,1]-Q[:,1]*a[:,0]).sum()<0:Q=Q[::-1]
    V=[];T=[];n=len(Q)
    for i in range(n):j=(i+1)%n;b=len(V);V+=[(*Q[i],z0),(*Q[j],z0),(*Q[j],z1),(*Q[i],z1)];T+=[(b,b+1,b+2),(b,b+2,b+3)]
    put(m,V,T,c);put(mt or m,np.c_[Q,np.full(n,z1)],tri(Q),c if ct is None else ct)
def turn(Q,yaw,c):s,k=math.sin(yaw),math.cos(yaw);Q=np.asarray(Q,'f8');return Q@np.array([[k,s],[-s,k]])+np.asarray(c,'f8')[:2]
def box(m,c,z0,s,yaw,col,ct=None,mt=None):slab(m,turn([(-s[0]/2,-s[1]/2),(s[0]/2,-s[1]/2),(s[0]/2,s[1]/2),(-s[0]/2,s[1]/2)],yaw,c),z0,z0+s[2],col,ct,mt)
def beam(m,p,q,w,c,n=4):
    p,q=np.array(p,'f8'),np.array(q,'f8');d=q-p;d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.] if abs(d[2])<.95 else [1.,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u);a=np.arange(n)*2*math.pi/n+math.pi/n;R=(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*w*(.7071 if n==4 else .5);V=np.vstack([p+R,q+R]);T=[]
    for i in range(n):j=(i+1)%n;T+=[(i,j,n+j),(i,n+j,n+i)]
    put(m,V,T+[(0,k+1,k) for k in range(1,n-1)]+[(n,n+k,n+k+1) for k in range(1,n-1)],c)
def lathe(m,prof,n,c,col,sm=1):
    prof=np.asarray(prof,'f8');a=np.arange(n)*2*math.pi/n;V=np.stack([c[0]+prof[:,0,None]*np.cos(a),c[1]+prof[:,0,None]*np.sin(a),np.repeat(prof[:,1,None]+c[2],n,1)],-1).reshape(-1,3);T=[]
    for i in range(len(prof)-1):
        for j in range(n):k=(j+1)%n;A,B,C,D=i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j;T+=[(A,B,C),(A,C,D)]
    put(m,V,T,col,sm)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def vn(x,y,seed):
    g=np.random.default_rng(seed).random((257,257));i,j=np.floor(x).astype(int),np.floor(y).astype(int);f,h=x-i,y-j;f=f*f*(3-2*f);h=h*h*(3-2*h);i%=256;j%=256;return (g[i,j]*(1-f)+g[i+1,j]*f)*(1-h)+(g[i,j+1]*(1-f)+g[i+1,j+1]*f)*h
def fbm(x,y,o=5,seed=1):return sum(vn(x*2**k+17*k,y*2**k+31*k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def grid(m,X,Y,Z,c,sm=1,keep=None):
    n,k=X.shape;I=np.arange(n*k).reshape(n,k);a,b,c_,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a,b,c_],-1).reshape(-1,3),np.stack([a,c_,d],-1).reshape(-1,3)])
    if keep is not None:T=T[keep.ravel()[T].any(1)];u,i=np.unique(T,return_inverse=True);put(m,np.stack([X,Y,Z],-1).reshape(-1,3)[u],i.reshape(-1,3),c,sm)
    else:put(m,np.stack([X,Y,Z],-1).reshape(-1,3),T,c,sm)
MP,MQ=np.array([-2830.,3440.]),np.array([-700.,4980.]);ML=np.linalg.norm(MQ-MP);MD=(MQ-MP)/ML;ME=np.array([-MD[1],MD[0]])
def mont(s,t):
    w=np.where(t<0,700+130*np.sin(np.clip(s/ML,0,1)*math.pi),560+90*np.sin(np.clip(s/ML,0,1)*math.pi));A=ss(-60,250,s)*(1-.47*ss(620,1500,s))*(1-ss(1750,2700,s));q=np.clip(np.abs(t)/w,0,1);B=(1-q**2.1)**1.25;z=184*A*B;big=fbm(s/420+3,t/420+9,4,5)-.5;return np.maximum(z*(1+.55*big)+np.minimum(z/30,1)*9*(fbm(s/70,t/70,4,40)-.5),0)-1.5
st=lambda x,y:((x-MP[0])*MD[0]+(y-MP[1])*MD[1],(x-MP[0])*ME[0]+(y-MP[1])*ME[1])
hz=lambda x,y:float(mont(*[np.array([q]) for q in st(x,y)])[0])
def blocks():
    """city blocks that make way for the hill and the towers, and those that fill the old gap"""
    import pickle
    L=pickle.load(open('g_city_layout.pkl','rb')) if not __import__('os').path.exists('g_city_layout.old.pkl') else pickle.load(open('g_city_layout.old.pkl','rb'));out=[];keep=[]
    for b in L:
        k,v,x,y,t=b;h=max(hz(x+a,y+c) for a in(-40,0,40) for c in(-40,0,40)) if -3000<x<-300 and 2600<y<6000 else 0
        (out if h>7 or (abs(x+2680)<30 and -170<y<40) else keep).append(b)
    r=np.random.default_rng(5);new=[]
    for i in range(-20,40):
        for j in range(30,39):
            x,y=-20+i*133.,j*133.
            if y>4100 and -1950<x<150 and y<5300 and max(hz(x+a,y+c) for a in(-40,0,40) for c in(-40,0,40))<=7:new.append(('F',int(r.integers(6)),x,y,int(r.integers(4))))
    return keep,out,new
if __name__=='__main__':
    WHITE,STONE,CONC=(.72,.71,.68),(.50,.42,.31),(.46,.44,.41)
    # ---- Torre Glòries
    lathe('lagbar',[(17.2,0),(18.3,18),(19.1,42),(19.5,66),(19.2,86),(18.0,102),(15.8,115),(12.6,126),(9.2,134),(5.8,139.6),(2.8,143),(0,144.4)],48,(-951,-931,0),(1,1,1))
    # ---- the two towers at the beach: Hotel Arts, a glass box in a white steel frame, and Torre Mapfre with its slanting bands of glass
    cx,cy=-2680.,0.;box('lglass',(cx,cy),0,(30,30,150),0,(.30,.36,.36))
    for k in range(1,44):box('ltint',(cx,cy),k*3.4,(30.7,30.7,.75),0,(.36,.37,.36))
    for s in range(4):
        a=s*math.pi/2;R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);at=lambda u,z:(*(R@np.array([u,-17.6])+[cx,cy]),z)
        for u in(-17.6,-5.9,5.9,17.6):beam('ltint',at(u,0),at(u,154),1.1,WHITE)
        for k in range(12):beam('ltint',at(-17.6,k*14),at(17.6,k*14),.8,WHITE)
        for k in range(11):
            for u in(-17.6,-5.9,5.9):beam('ltint',at(u,k*14),at(u+11.75,k*14+14),.62,WHITE);beam('ltint',at(u+11.75,k*14),at(u,k*14+14),.62,WHITE)
    cy=-133.;V=[];T=[]
    for k in range(43):
        z=k*3.55
        for q,h,w in(('lglass',2.35,0.),('ltint',1.2,1.)):
            z0=z+(2.35 if w else 0);a,b=(20.6,19.5) if not w else (20.9,20.9);c=[(-1,-1),(1,-1),(1,1),(-1,1)];V=[(cx+a*x,cy+a*y,z0) for x,y in c]+[(cx+b*x,cy+b*y,z0+h) for x,y in c];put(q,V,[t for i in range(4) for j in[(i+1)%4] for t in((i,j,4+j),(i,4+j,4+i))]+[(4,5,6),(4,6,7)],(.30,.37,.42) if not w else (.55,.56,.55))
    box('ltint',(cx,cy),43*3.55,(26,26,5),0,(.45,.45,.44))
    # ---- the sail at the harbour mouth
    hx,hy=geo(41.36840,2.19010);u=np.linspace(0,1,15);out=[(-36,0)]+[(-36,99)]+[(-36+72*q**.9,99*math.sqrt(max(1-(q*.985)**2.3,0))) for q in u[1:]]+[(36,0)];n=len(out);yaw=math.atan2(-.45,.89);A=[np.r_[turn([(x,w)],yaw,(hx,hy))[0],z+3] for w in(-10.5,10.5) for x,z in out];T=[]
    for i in range(n):j=(i+1)%n;T+=[(i,j,n+j),(i,n+j,n+i)]
    f=tri([(x,z) for x,z in out][::-1]);T+=[(n-1-a,n-1-c,n-1-b) for a,b,c in f]+[(2*n-1-a,2*n-1-b,2*n-1-c) for a,b,c in f];put('lglass',A,T,(.42,.50,.56));box('ltint',(hx,hy),0,(120,46,16),yaw,(.55,.55,.53))
    # ---- the old fishermen's quarter, the beaches, the breakwater, the freight harbour
    L=[(-2745,280),(-3000,560),(-3400,1180),(-3760,1740),(-3800,1960),(-3620,1980),(-3380,1700),(-3050,1480),(-2745,1400)];slab('lsand',[(-2745,190),(-3050,520),(-3465,1140),(-3830,1700),(-3870,1960),(-3620,1980),(-3380,1700),(-3050,1480),(-2745,1400)],-4,.6,(.62,.53,.40));slab('ltint',L,-3,1.6,CONC)
    inside=lambda x,y:sum(((L[i][1]>y)!=(L[i-1][1]>y)) and x<(L[i-1][0]-L[i][0])*(y-L[i][1])/(L[i-1][1]-L[i][1])+L[i][0] for i in range(len(L)))%2
    for i in range(30):
        for j in range(12):
            x,y=turn([(-900+j*58,-500+i*58)],math.radians(-29),(-2700,900))[0]
            if inside(x,y) and inside(x-24,y-10) and inside(x+24,y+10) and math.hypot(x-hx,y-hy)>95:box('ltint',(x+r.normal()*2,y),1,(44,r.uniform(17,30),r.uniform(12,24)),math.radians(-29),np.array([(.55,.47,.38),(.62,.56,.48),(.52,.36,.28),(.66,.62,.56)][r.integers(4)])*r.uniform(.8,1.1),(.40,.26,.20) if r.random()<.6 else (.5,.48,.45))
    slab('lsand',[(-2745,-5200),(-2745,300),(-2800,240),(-2806,-1200),(-2796,-2600),(-2812,-4000),(-2800,-5200)],-4,.5,(.62,.53,.40))
    for y in range(-4900,200,430):box('lrock',(-2850+r.normal()*8,y+r.normal()*40),-4,(150,14,6.5),r.normal()*.12,(.20,.18,.155))
    B=[(-3780,1950),(-3900,2080),(-4380,3000),(-4720,4200),(-4660,5700)];n_=[np.array([b[1]-a[1],-(b[0]-a[0])])/math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(B,B[1:])];n_=[n_[0]]+[(a+b)/np.linalg.norm(a+b) for a,b in zip(n_,n_[1:])]+[n_[-1]]
    slab('ltint',[np.array(b)+n*34 for b,n in zip(B,n_)]+[np.array(b)-n*34 for b,n in zip(B,n_)][::-1],-4,4.,CONC);sd=1 if (np.array(B[2])+n_[2]*50)[0]<B[2][0] else -1;slab('lrock',[np.array(b)+sd*n*34 for b,n in zip(B,n_)]+[np.array(b)+sd*n*58 for b,n in zip(B,n_)][::-1],-4,8.5,(.24,.22,.19))
    H=[(-2745,4330),(-3300,4480),(-3900,5150),(-4050,6400),(-3700,7000),(-2745,7100)];slab('ltint',H,-4,2.2,CONC)
    COL=[(.42,.10,.06),(.08,.16,.34),(.50,.30,.08),(.10,.28,.20),(.52,.51,.48),(.30,.31,.33)]
    for i in range(70):x,y=r.uniform(-3780,-2900),r.uniform(5150,6800);box('ltint',(x,y),2,(r.choice([36,48,60]),12.5,r.choice([5.2,7.8,10.4])),0,COL[r.integers(6)])
    for i,(x,y) in enumerate([(-3560,4830),(-3640,4925),(-3725,5020),(-3890,5230),(-3905,5340),(-3925,5470),(-3945,5600)]):
        c=[(.10,.20,.42),(.45,.09,.06)][i>3];d=np.array([-.75,-.66]) if i<3 else np.array([-1.,.1]);d/=np.linalg.norm(d);e=np.array([-d[1],d[0]]);o=np.array([x,y])-d*22;p=lambda a,b,z:(*(o+d*a+e*b),z)
        for a in(0,30):
            for b in(-9,9):beam('ltint',p(a,b,2),p(a,b,44),2.,c)
        for b in(-9,9):beam('ltint',p(0,b,24),p(30,b,24),1.6,c)
        for b in(-5,5):beam('ltint',p(-22,b,46),p(34,b,46),3.,c);beam('ltint',p(34,b,46),p(34+58*(.2 if i%3 else .95),b,46+58*(.98 if i%3 else .3)),2.4,c)
        beam('ltint',p(30,0,44),p(24,0,70),2.4,c);beam('ltint',p(24,0,70),p(-18,0,48),1.1,c)
    # ---- ships
    def hull(c,yaw,l,b,z,col):slab('ltint',turn([(-l/2,-b/2),(l*.36,-b/2),(l*.46,-b*.28),(l/2,0),(l*.46,b*.28),(l*.36,b/2),(-l/2,b/2)],yaw,c),-3,z,col)
    c=(-4330+sd*-70,3130);y_=math.atan2(B[3][1]-B[2][1],B[3][0]-B[2][0]);hull(c,y_,318,37,14,(.70,.70,.69))
    for k in range(9):box('ltint',turn([(-6-k*1.6,0)],y_,c)[0],14+k*2.9,(262-k*7,35.4,2.9),y_,(.74,.74,.73));box('lglass',turn([(-6-k*1.6,0)],y_,c)[0],14.9+k*2.9,(260-k*7,36.,1.25),y_,(.10,.12,.14))
    box('ltint',turn([(-70,0)],y_,c)[0],40,(22,12,16),y_,(.05,.10,.24));box('ltint',turn([(92,0)],y_,c)[0],40,(18,24,5),y_,(.7,.7,.69))
    for c,y_,l,kind in(((-6400,-1650),.35,235,1),((-8300,1500),-.2,290,1),((-9800,-4700),.9,180,0),((-7100,-3300),1.25,150,0),((-12500,-300),.1,330,1),((-7600,3900),.5,205,0),((-5200,650),2.2,120,2)):
        b=l*.13;hull(c,y_,l,b,l*.05,[(.30,.06,.04),(.05,.08,.13),(.70,.70,.69)][kind]);at=lambda u:turn([(u,0)],y_,c)[0];box('ltint',at(-l*.40),l*.05,(l*.075,b*.86,l*(.12 if kind<2 else .07)),y_,(.72,.72,.70))
        if kind==1:
            for k in range(11):box('ltint',at(-l*.31+k*l*.062),l*.05,(l*.055,b*.92,l*r.uniform(.045,.085)),y_,COL[r.integers(5)])
        elif kind==2:box('ltint',at(-4),l*.05,(l*.6,b*.9,8),y_,(.72,.72,.7))
        else:
            for k in range(4):beam('ltint',(*at(-l*.2+k*l*.15),l*.05),(*at(-l*.2+k*l*.15),l*.17),1.6,(.65,.63,.55))
    # ---- Montjuïc: 184 m, a cliff to the sea, long and flat inland
    S,U=np.meshgrid(np.arange(-150,2790,14.),np.arange(-930,760,14.),indexing='ij');Z=mont(S,U);X=MP[0]+S*MD[0]+U*ME[0];Y=MP[1]+S*MD[1]+U*ME[1];grid('lpine',X,Y,Z,(1,1,1),1,Z>-1.4)
    yw=math.atan2(MD[1],MD[0])
    s0=max(((mont(np.array([a]),np.array([b]))[0],a,b) for a in range(200,700,20) for b in range(-200,220,20)));cs=MP+MD*s0[1]+ME*s0[2];z=s0[0];star=[(-95,-60),(-38,-44),(0,-74),(38,-44),(95,-60),(74,0),(95,60),(38,46),(0,74),(-38,46),(-95,60),(-74,0)];slab('ltint',turn(star,yw,cs),z-16,z+7,(.44,.36,.26),(.30,.29,.17));box('ltint',cs,z+6,(74,58,9),yw,(.50,.42,.31));box('ltint',cs,z+14,(13,13,13),yw,(.52,.44,.33))
    x,y=geo(41.3684,2.1536);z=hz(x,y)-4;yw=math.atan2(-y,-x)+math.pi/2;q=lambda a,b:turn([(a,b)],yw,(x,y))[0];box('ltint',(x,y),z-14,(150,62,40),yw,(.58,.50,.38),(.36,.26,.19));box('ltint',q(0,0),z+24,(46,46,14),yw,(.60,.52,.40));lathe('ltint',[(17,0),(17,8),(16,15),(12.5,21.5),(7,26),(3,28),(2.4,33),(0,40)],20,(x,y,z+38),(.42,.40,.36))
    for a in(-1,1):
        for b in(-1,1):box('ltint',q(a*40,b*18),z+24,(9,9,24),yw,(.58,.50,.38));lathe('ltint',[(4.6,0),(3.6,5),(0,11)],8,(*q(a*40,b*18),z+48),(.42,.40,.36),0)
    x,y=geo(41.36414,2.15033);z=hz(x,y);lathe('ltint',[(2.6,0),(2.2,40),(1.9,80),(1.2,104),(.5,136)],10,(x,y,z),WHITE);a=np.linspace(-.35*math.pi,1.25*math.pi,15);R=[(x+13*math.cos(q),y+2.*math.sin(q),z+82+13*math.sin(q)) for q in a]
    for i in range(14):beam('ltint',R[i],R[i+1],2.6,WHITE)
    x,y=geo(41.36486,2.15562);z=hz(x,y);a=np.arange(28)*2*math.pi/28;k=[(x+128*math.cos(q),y+94*math.sin(q)) for q in a];slab('ltint',k,z-12,z+15,(.52,.45,.35),(.45,.44,.42));k=[(x+92*math.cos(q),y+58*math.sin(q)) for q in a];slab('ltint',k,z+15,z+15.3,(.10,.16,.05))
    for i in range(150): # houses and halls along its foot
        s,t=r.uniform(500,2300),r.uniform(-800,-430);x,y=MP+MD*s+ME*t;z=hz(x,y)
        if 5<z<26:box('ltint',(x,y),z-9,(r.uniform(12,30),r.uniform(10,16),r.uniform(16,25)),yw+r.normal()*.4,np.array([(.50,.43,.35),(.56,.50,.43),(.44,.32,.25),(.40,.36,.31)][r.integers(4)])*r.uniform(.8,1.08),(.38,.25,.19))
    # ---- on the ridge inland: the church on Tibidabo and the Collserola mast (drawn a sixth larger, as the ridge stands that much further away here)
    k=1.16;x,y,z=5596.,1879.,640.;G=(.50,.48,.44);box('ltint',(x,y),z-14,(46*k,42*k,14+13*k),.4,(.47,.40,.31));box('ltint',(x,y),z+13*k,(30*k,30*k,12*k),.4,G);lathe('ltint',[(9*k,0),(8.4*k,9*k),(5*k,16*k),(2.2*k,20*k),(1.6*k,26*k),(0,34*k)],12,(x,y,z+25*k),G)
    for a in range(4):q=turn([(17*k*math.cos(a*math.pi/2+.785),17*k*math.sin(a*math.pi/2+.785))],.4,(x,y))[0];lathe('ltint',[(3.*k,0),(2.7*k,16*k),(1.5*k,20*k),(0,29*k)],8,(*q,z+13*k),G)
    box('ltint',(x-70,y+70),z-26,(70,30,24),.9,(.55,.36,.26));lathe('ltint',[(9,0),(9,24),(7,28),(0,34)],14,(x+36,y-88,z-22),WHITE)
    x,y,z=5291.,2690.,632.;lathe('ltint',[(3.*k,-10),(2.5*k,60*k),(2.4*k,205*k)],12,(x,y,z),(.60,.59,.57))
    for j in range(13):
        h=(84+j*5.4)*k;w=(15.5 if j<11 else 11)*k;a0=.6;Q=[(x+w*math.cos(a0+q)*f,y+w*math.sin(a0+q)*f) for i in range(3) for q,f in((i*2.094-.32,.98),(i*2.094+.32,.98))];slab('lglass' if j%2 else 'ltint',Q,z+h,z+h+(3.2 if j%2 else 1.6)*k,(.36,.40,.43) if j%2 else (.62,.62,.60))
    for a in range(4):q=(x+1.3*k*math.cos(a*1.571),y+1.3*k*math.sin(a*1.571));beam('ltint',(*q,z+205*k),(x+(q[0]-x)*.4,y+(q[1]-y)*.4,z+288*k),.7*k,(.60,.16,.10) if a%2 else WHITE)
    for a in range(3):beam('ltint',(x+15*k*math.cos(.6+a*2.094),y+15*k*math.sin(.6+a*2.094),z+90*k),(x+92*k*math.cos(.6+a*2.094),y+92*k*math.sin(.6+a*2.094),z-40),.5,(.3,.3,.3))
    # ---- up the coast: the three chimneys by the river
    x,y=geo(41.4278,2.2303);box('ltint',(x,y),0,(150,40,62),.1,(.42,.40,.37))
    for i in(-1,0,1):lathe('ltint',[(9.5,0),(8.4,60),(6.6,200),(5.6,200)],12,(x+i*46,y+i*4.6,0),(.50,.47,.43))
    # ---- the plain on both sides of the city, with its shore, and the hills behind it
    def shore(y):a=np.abs(y);return np.where(y>0,-2740-3700*ss(6000,11500,a)*(1-.9*ss(13000,17500,a))-700*ss(16000,30000,a),-2740+500*ss(6000,12000,a)+2600*ss(12000,46000,a))+130*(fbm(a/2300,a*0+2.5,3,77)-.5)*ss(5200,6500,a)
    for sg in(-1,1):
        a=5190*(46000/5190.)**np.linspace(0,1,64);f=np.r_[0,.0012,.002,.0026,np.linspace(.03,1,46)**1.9];y=sg*a[:,None]*np.ones(len(f));x0=shore(sg*a)[:,None];X=x0+(46000-x0)*f;Z=np.where(f<.0005,-2.6,-1.1)*np.ones_like(X);C=np.where((f<.0021)[None,:,None],(.62,.53,.40),(1,1,1))*np.ones(X.shape+(1,));q=1 if sg>0 else -1;grid('lplain',X[::q],y[::q],Z[::q],C[::q].reshape(-1,3),0)
        put('sea',[(-2740,sg*5190,-2.3),(46000,sg*5190,-2.3),(46000,sg*46000,-2.3),(-2740,sg*46000,-2.3)],[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],(1,1,1))
    def ridge(pts,h,wd,seed,n=120,m=24):
        pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];t=np.linspace(0,L[-1],n);c=np.stack([np.interp(t,L,pts[:,k]) for k in(0,1)],1);tn=np.gradient(c,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);nn=np.stack([-tn[:,1],tn[:,0]],1);s=np.linspace(-1,1,m);X=c[:,None]+nn[:,None]*(s[None,:,None]*wd);q=np.clip(np.minimum(t/L[-1],1-t/L[-1])*4,0,1)[:,None]**.8;Z=h*np.clip(1-np.abs(s)**1.35,0,1)[None]*q*(.45+1.05*fbm(X[...,0]/1400+40,X[...,1]/1400+40,5,seed));grid('hills',X[...,0],X[...,1],Z-6,(1,1,1),1)
    ridge([(2300,-7800),(3000,-9800),(4600,-12500),(7600,-15500),(11500,-19000)],470,2300,300);ridge([(7200,-6200),(8800,-9500),(12500,-13500)],620,2500,310)
    a=np.arange(121)*2*math.pi/120;R=np.array([45000,48500,52000,55000.]);H=np.array([-2.3,60,230,480.]);grid('sea',R[None]*np.cos(a)[:,None],R[None]*np.sin(a)[:,None],H[None]*np.ones((121,1)),(1,1,1),0)
    M=[];G={}
    for m,V,T,C,sm in P:G.setdefault((m,sm),[]).append((V,T,C))
    out={}
    for i,((m,sm),L) in enumerate(G.items()):o=np.r_[0,np.cumsum([len(q[0]) for q in L])[:-1]];out['V%d'%i]=np.vstack([q[0] for q in L]);out['T%d'%i]=np.vstack([q[1]+b for q,b in zip(L,o)]);out['C%d'%i]=np.vstack([q[2] for q in L]).astype('f4');M.append('%s|%d'%(m,sm));print(m,sm,len(out['V%d'%i]),'points',len(out['T%d'%i]),'faces')
    np.savez('land.npz',M=np.array(M),**out)
