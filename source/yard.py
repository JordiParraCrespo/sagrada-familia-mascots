"""what stands about in the stone yard in front of the church: lorry with its crane, concrete mixer, telehandler, containers, silo, bays of sand and gravel, skips, bulk bags, bricks on pallets, scaffold
tubes in racks, reinforcement cages, reels, barrows, barriers, toilets.  put(K) adds it to the clutter, so that the renderer and the page get the same yard (K.f: fine for the photographs, coarse for the page).
Nothing between x -30 and 14 (the background of the carver) except flat things along the hoarding."""
import numpy as np,math
pi=math.pi;G0=.165 # the ground
def hx(h):return np.array([x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in[int(h[i:i+2],16)/255 for i in(0,2,4)]])
DUST=hx('B9AB90');W1=np.ones(3)
def dusty(c,k):return np.asarray(c)*(1-k)+DUST*k
class At:
    """a frame on the ground: a along, b across, h up"""
    def __init__(s,K,x,y,yaw,z=G0):s.K,s.x,s.y,s.yaw,s.z=K,x,y,yaw,z;s.c,s.s=math.cos(yaw),math.sin(yaw)
    def P(s,a,b,h):return np.array([s.x+a*s.c-b*s.s,s.y+a*s.s+b*s.c,s.z+h])
    def Q(s,V):V=np.asarray(V,float);return np.stack([s.x+V[...,0]*s.c-V[...,1]*s.s,s.y+V[...,0]*s.s+V[...,1]*s.c,s.z+V[...,2]],-1)
    def box(s,m,c,sz,col,yaw=0.,roll=0.,pitch=0.,taper=0.):s.K.box(m,s.P(*c),sz,s.yaw+yaw,col,roll,pitch,taper)
    def tube(s,m,P,r,n,col,closed=False):s.K.tube(m,s.Q(P),r,n,col,closed)
    def sheet(s,m,G,col):s.K.sheet(m,s.Q(G),col)
    def add(s,m,V,T,col):s.K.add(m,s.Q(V),T,col)
def ears(P):
    """triangles of a simple outline"""
    P=np.asarray(P,float);n=len(P);I=list(range(n));A=.5*sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));T=[]
    if A<0:I=I[::-1]
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3:
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(P[a],P[b],P[c])<=1e-12:continue
            if any(cr(P[a],P[b],P[q])>=0 and cr(P[b],P[c],P[q])>=0 and cr(P[c],P[a],P[q])>=0 for q in I if q not in(a,b,c)):continue
            T.append((a,b,c));I.pop(k);break
        else:break
    T.append(tuple(I));return T,A>0
def prism(F,m,prof,b0,b1,col,bev=0.,lean=0.):
    """a side view (a,h) drawn out across from b0 to b1; bev: chamfer along both outlines"""
    P=np.asarray(prof,float);T,ccw=ears(P);P=P if ccw else P[::-1];T,_=ears(P);n=len(P);c=P.mean(0)
    def inset(d):
        if d<=0:return P
        e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-9;nn=np.c_[-e[:,1],e[:,0]];m_=nn+np.roll(nn,1,0);m_/=np.maximum((m_*nn).sum(1,keepdims=True),.35);return P+m_*d
    L=[(b0,inset(bev)),(b0+bev,P),(b1-bev,P),(b1,inset(bev))] if bev>0 else [(b0,P),(b1,P)]
    for i in range(len(L)-1):
        for j in range(n):
            k=(j+1)%n;q=[(L[i][1][j],L[i][0]),(L[i][1][k],L[i][0]),(L[i+1][1][k],L[i+1][0]),(L[i+1][1][j],L[i+1][0])];F.add(m,[(p[0],b,p[1]) for p,b in q],[(0,2,1),(0,3,2)],col)
    a,b=L[0],L[-1];F.add(m,[(p[0],a[0],p[1]) for p in a[1]],[(i,j,k) for i,j,k in T],col);F.add(m,[(p[0],b[0],p[1]) for p in b[1]],[(i,k,j) for i,j,k in T],col)
def lathe(F,m,p0,p1,prof,n,col,cap=True):
    """turned about the line p0-p1: prof=[(radius, share of the way)…]; col: one colour or one per ring"""
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;L=np.linalg.norm(d);d/=L;u=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);v=np.cross(d,u);w=np.arange(n)*2*pi/n;R=[p0+d*L*t+r*(np.cos(w)[:,None]*u+np.sin(w)[:,None]*v) for r,t in prof];C=np.asarray(col,float);many=C.ndim>1
    for i in range(len(R)-1):V=np.vstack([R[i],R[i+1]]);j=np.arange(n);k=(j+1)%n;F.add(m,V,np.vstack([np.c_[j,k,k+n],np.c_[j,k+n,j+n]]),C[i] if many else C)
    if cap:
        for r,(rr,t),sg in((R[0],prof[0],-1),(R[-1],prof[-1],1)):
            if rr>.01:T=[(0,i,i+1) for i in range(1,n-1)];F.add(m,r,T if sg>0 else [(a,c,b) for a,b,c in T],C[0 if sg<0 else -1] if many else C)
def wheel(F,a,b,r,w,sg,rim=(.52,.52,.50),dual=False,turn=0.):
    """tyre and rim; sg: which side shows"""
    f=F.K.f;n=34 if f else 9;y0,y1=(b-w/2,b+w/2) if sg>0 else(b+w/2,b-w/2);T=hx('1B1A19');D=dusty(T,.30);c=lambda y:(a,y,r)
    if not f:lathe(F,'plastic',c(y0),c(y1),[(r*.94,0),(r,.2),(r,.8),(r*.94,1)],n,dusty(T,.18));F.add('plastic',[(a+r*.52*math.cos(q),y1+sg*.004,r+r*.52*math.sin(q)) for q in np.arange(8)*pi/4],[(0,i,i+1) if sg<0 else(0,i+1,i) for i in range(1,7)],np.array(rim)*.8);return
    lathe(F,'plastic',c(y0),c(y1),[(r*.60,0),(r*.90,.0),(r*.975,.10),(r,.2),(r,.8),(r*.975,.90),(r*.90,1.),(r*.60,1.)],n,[T,T,D,D,D,T,T],False)
    for i in range(int(r*44)):q=2*pi*i/int(r*44);F.box('plastic',(a+math.cos(q)*(r+.004),b,r+math.sin(q)*(r+.004)),(.030,w*.80,.014),D*.9,0,0,-q-pi/2+ (0)) # tread
    s=y1-y0;lathe(F,'plastic',(a,y1-s*.02,r),(a,y1-s*.42,r),[(r*.61,0),(r*.57,.06),(r*.53,.5),(r*.30,.62 if not dual else .95),(r*.24,.35 if not dual else .8),(r*.14,.30 if not dual else .75)],26,np.array(rim)*.9);lathe(F,'galv',(a,y1-s*.13,r),(a,y1-s*.40,r),[(.02,0),(r*.15,.03),(r*.16,1.)],14,(.8,.8,.8))
    for i in range(8):q=i*pi/4;lathe(F,'galv',(a+math.cos(q)*r*.235,y1-s*(.14 if not dual else .33),r+math.sin(q)*r*.235),(a+math.cos(q)*r*.235,y1-s*(.24 if not dual else .42),r+math.sin(q)*r*.235),[(.017,0),(.017,1)],6,(.7,.7,.7))
def cab(F,x,col,g,deep=1.75,H=2.86,W=2.36):
    """driver's cab, front at x+deep"""
    f=F.K.f;dk=hx('1D1E20');b=W/2;z0=.72;fr=x+deep
    P=[(x,z0+.10),(x+.35,z0+.10),(x+.42,z0-.12),(fr-.02,z0-.12),(fr+.06,z0+.05),(fr+.07,z0+.95),(fr-.02,1.78),(fr-.20,H-.16),(fr-.34,H),(x+.10,H+.03),(x,H-.06)];prism(F,'carp',P,-b,b,col,.055 if f else 0.)
    e=.006
    F.add('carg',[(fr-.01+e,-b+.14,1.80),(fr-.01+e,b-.14,1.80),(fr-.185+e,b-.19,H-.20),(fr-.185+e,-b+.19,H-.20)],[(0,1,2),(0,2,3)],(1,1,1)) # windscreen
    F.box('plastic',(fr-.02,0,H-.09),(.34,W*.86,.05),dk) # visor
    for sg in(-1,1):
        q=[(x+.52,1.70),(fr-.20,1.70),(fr-.335,H-.27),(x+.52,H-.27)];V=[(a,sg*(b+e),z) for a,z in q];F.add('carg',V,[(0,1,2),(0,2,3)] if sg<0 else [(0,2,1),(0,3,2)],(1,1,1))
        F.box('plastic',(fr-.05,sg*(b-.33),z0+.17),(.24,.40,.17),dk);F.box('lampw' if f else 'plastic',(fr+.065,sg*(b-.33),z0+.20),(.03,.30,.13),(1,1,1) if f else(.75,.75,.72))
        # arch and steps
        w_=np.linspace(0,pi,13 if f else 5);A=[(x+.88+.60*math.cos(t),.52+.60*math.sin(t)) for t in w_];V=[(a,sg*(b+.012),z) for a,z in A];F.add('plastic',V,[(0,i,i+1) if sg<0 else(0,i+1,i) for i in range(1,len(V)-1)],dk*.6)
        if f:
            for a in(x+.46,fr-.10):F.box('plastic',(a,sg*(b+.002),1.72),(.014,.012,H-1.05-.4),dk) # door gaps
            F.box('plastic',(x+.60,sg*(b+.02),1.50),(.17,.03,.035),dk);F.tube('steelK',[(fr-.10,sg*(b-.02),2.62),(fr+.12,sg*(b+.20),2.60),(fr+.12,sg*(b+.20),1.86),(fr-.03,sg*(b-.02),1.84)],.013,6,W1)
        F.box('plastic',(fr+.10,sg*(b+.20),2.26),(.11,.20,.48),dk,0,0,0)
        for z in(.36,.62):F.box('plastic',(x+.26 if 0 else fr-.33,sg*(b-.02),z),(.42,.16,.05),dk) if f else None
    F.box('plastic',(fr+.07,0,z0-.08),(.16,W*.985,.30),dusty(dk,.12));F.box('plastic',(fr+.075,0,1.30),(.02,W*.70,.46),dk)
    if f:
        for i in range(5):F.box('plastic',(fr+.088,0,1.12+.09*i),(.02,W*.68,.035),col)
        F.box('plastic',(fr+.158,0,z0-.06),(.01,.52,.11),(.86,.86,.84));F.box('galv',(fr+.092,0,1.36),(.02,.20,.10),W1);[F.tube('steelK',[(fr-.02,s_*.55,1.80),(fr-.05,s_*.55+.42,1.98)],.010,5,W1) for s_ in(-1,1)]
        F.box('plastic',(fr-.55,0,H+.06),(.16,.9,.09),hx('C9691C'))
def chassis(F,x0,x1,z=.80):
    f=F.K.f;k=hx('242527')
    for sg in(-1,1):F.box('plastic',((x0+x1)/2,sg*.42,z),(x1-x0,.09,.26),dusty(k,.2))
    if f:
        for a in np.arange(x0+.3,x1,1.1):F.box('plastic',(a,0,z),(.12,.84,.16),dusty(k,.2))
def lorry(F,g,col):
    """flatbed with a folded loading crane; blocks of stone on the bed"""
    f=F.K.f;chassis(F,-4.45,3.0);cab(F,2.62,col,g);red=hx('A8321F')
    for sg in(-1,1):
        wheel(F,3.50,sg*1.02,.50,.30,sg)
        for a in(-1.75,-3.10):wheel(F,a,sg*.90,.50,.56,sg,dual=True)
        F.box('plastic',(-2.42,sg*.93,1.06),(2.75,.60,.035),hx('1E1F21')) # mudguard
        F.box('plastic',(.55,sg*1.10,.62),(2.4,.04,.34),dusty(hx('8C9094'),.25)) # side guard
    if f:lathe(F,'galv',(-.35,-.88,.72),(.75,-.88,.72),[(.02,0),(.29,.01),(.31,.04),(.31,.96),(.29,.99),(.02,1)],22,W1);lathe(F,'plastic',(-.2,.88,.72),(.35,.88,.72),[(.02,0),(.19,.02),(.20,.06),(.20,.94),(.19,.98),(.02,1)],20,hx('2A2C2E'))
    zb=1.16;F.box('timber',(-1.55,0,zb),(5.85,2.42,.09),W1);F.box('plastic',(-1.55,0,zb-.10),(5.85,2.44,.12),dusty(hx('3A3D40'),.2))
    al=dusty((.55,.56,.57),.15)
    for sg in(-1,1):
        for i in range(3):F.box('galv',(-3.48+1.95*i+.02,sg*1.225,zb+.24),(1.90,.035,.40),al*1.4);f and [F.box('galv',(-3.48+1.95*i+.02,sg*1.247,zb+.10+.13*j),(1.88,.012,.02),al*1.6) for j in range(3)]
        for i in range(4):F.box('galv',(-4.45+1.95*i,sg*1.235,zb+.22),(.07,.07,.52),W1)
    F.box('galv',(-4.47,0,zb+.24),(.035,2.40,.40),al*1.4);F.box('galv',(1.36,0,zb+.42),(.05,2.42,.76),al*1.4)
    # crane: column, folded arms
    F.box('plastic',(2.0,0,1.05),(.62,1.5,.42),red);F.box('plastic',(2.0,0,1.95),(.34,.38,1.5),red,0,0,0,.15);F.box('plastic',(2.02,-.42,2.62),(.24,1.75,.26),red,0,-.16);F.box('plastic',(1.78,-.30,2.40),(.17,1.70,.19),red*1.1,0,.10);F.box('plastic',(2.22,-.18,2.52),(.13,1.45,.14),hx('D9D6CC'),0,.05)
    for sg in(-1,1):F.box('plastic',(2.0,sg*1.12,.70),(.16,.16,.95),hx('D9D6CC'));F.box('plastic',(2.0,sg*1.12,.20),(.34,.34,.04),hx('2A2A2A'))
    if f:lathe(F,'galv',(2.0,.25,1.7),(2.02,-.55,2.45),[(.055,0),(.055,.6),(.032,.6),(.032,1)],12,W1);[F.tube('cable',[(1.9+.03*i,.2,1.3),(1.84,.32+.03*i,1.9),(1.88+.02*i,0,2.45)],.012,6,W1) for i in range(3)]
    # what it brings
    for a,b,l,w,h in((-3.35,-.45,1.35,.95,.72),(-3.30,.62,1.20,.80,.58),(-1.60,.05,1.50,1.35,.80),(.15,-.40,1.10,.90,.62),(.20,.58,1.05,.72,.50)):
        q=g.uniform(-.05,.05);[F.box('timber',(a+u*l*.32,b,zb+.09),(.11,w*.96,.09),W1,q) for u in(-1,1)];F.box('stonenew',(a,b,zb+.135+h/2),(l,w,h),W1 if f else(.62,.53,.37),q)
        if f:[F.box('plastic',(a+u*l*.30,b,zb+.137+h),(.05,w+.02,.006),hx('C9691C'),q) for u in(-1,1)];[F.box('plastic',(a+u*l*.30,b+v*(w/2+.004),zb+.135+h/2),(.05,.006,h),hx('C9691C'),q) for u in(-1,1) for v in(-1,1)]
    for sg in(-1,1):F.box('plastic',(-4.52,sg*.95,.92),(.05,.36,.13),hx('8E1712'))
    F.box('plastic',(-4.53,0,.90),(.03,.52,.11),(.86,.86,.84))
def mixer(F,g,col):
    """concrete mixer lorry: the drum leans forward"""
    f=F.K.f;chassis(F,-4.3,3.0);cab(F,2.62,col,g);n=52 if f else 12;wh=dusty((.80,.79,.76),.10);re=dusty(hx('B23A25'),.08)
    for sg in(-1,1):
        wheel(F,3.50,sg*1.02,.50,.30,sg)
        for a in(-1.35,-2.70):wheel(F,a,sg*.90,.50,.56,sg,dual=True)
        F.box('plastic',(-2.02,sg*.93,1.06),(2.75,.60,.035),hx('1E1F21'))
    p0,p1=(1.95,0,1.78),(-3.35,0,2.72);pr=[(.55,.00),(.80,.03),(1.02,.10),(1.13,.20),(1.17,.32),(1.17,.52),(1.10,.62),(.93,.76),(.74,.90),(.60,1.0)];co=[wh,wh,wh,re,wh,re,wh,wh,dusty(wh,.3)]
    lathe(F,'plastic',p0,p1,pr,n,co)
    if f: # the blades show as a weld line that winds round the drum
        d=np.array(p1)-np.array(p0);L=np.linalg.norm(d);d/=L;u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);t=np.linspace(.12,.97,260);r=np.interp(t,[q[1] for q in pr],[q[0] for q in pr]);w=t*2*pi*3.2
        for o in(0,pi):F.tube('plastic',np.array(p0)+d*(t*L)[:,None]+(r+.004)[:,None]*(np.cos(w+o)[:,None]*u+np.sin(w+o)[:,None]*v),.011,5,wh*.92)
    gy=dusty(hx('4B4F53'),.25);F.box('plastic',(1.95,0,1.36),(.55,1.1,.75),gy);F.box('plastic',(2.25,0,1.95),(.32,1.9,.62),(.72,.73,.72))
    for sg in(-1,1):F.tube('plastic',[(-2.9,sg*.62,.95),(-3.05,sg*.50,2.15)],.055,8 if f else 4,gy);F.tube('plastic',[(-3.7,sg*.62,.95),(-3.45,sg*.46,2.25)],.055,8 if f else 4,gy)
    # hopper and chute
    lathe(F,'plastic',(-3.55,0,2.70),(-3.62,0,3.36),[(.28,0),(.62,.85),(.66,1)],24 if f else 8,gy*1.1,False);m=22 if f else 5;w=np.linspace(pi*1.05,pi*1.95,m);G=np.stack([np.stack([np.full(m,a),.24*np.cos(w),h+.24*np.sin(w)],-1) for a,h in((-3.55,2.10),(-4.25,1.62),(-4.95,1.15))]);F.sheet('plastic',G,gy);F.sheet('plastic',G[::-1]+[0,0,.012],dusty((.5,.49,.46),.4))
    if f:
        for i in range(8):F.box('galv',(-3.95,.86,1.0+.30*i),(.03,.40,.03),W1)
        for sg in(-1,1):F.tube('galv',[(-3.95,.86+sg*.2,.8),(-3.95,.86+sg*.2,3.6)],.018,7,W1)
        F.tube('galv',[(-3.95,.66,3.6),(-3.4,.66,3.62),(-3.4,1.06,3.62),(-3.95,1.06,3.6)],.018,7,W1)
    for sg in(-1,1):F.box('plastic',(-4.32,sg*.95,.92),(.05,.36,.13),hx('8E1712'))
def telehandler(F,g):
    f=F.K.f;y=dusty(hx('D79A1E'),.10);k=hx('26272A')
    for a in(-1.15,1.25):
        for sg in(-1,1):wheel(F,a,sg*.98,.58,.40,sg,rim=(.62,.60,.55))
    prism(F,'plastic',[(-2.2,.62),(1.75,.62),(1.95,.80),(1.75,1.02),(-.9,1.06),(-1.4,1.42),(-2.25,1.38)],-.62,.55,y,.03 if f else 0);F.box('plastic',(-.05,0,.60),(3.5,.7,.35),k)
    # cab on the left, boom on the right
    c0,c1=-.62,.62;b0,b1=.05,1.02
    for a in(c0,c1):
        for b in(b0,b1):F.box('plastic',(a+(.18 if a>0 and 0 else 0),b,1.72),(.07,.07,1.35),k)
    F.box('plastic',(0,(b0+b1)/2,2.42),(1.42,1.08,.07),k);F.box('plastic',(0,(b0+b1)/2,1.05),(1.36,1.02,.14),y)
    for b in(b0,b1):F.box('carg',(0,b,1.78),(1.14,.015,1.16),W1)
    for a in(c0,c1):F.box('carg',(a,(b0+b1)/2,1.78),(.015,.86,1.16),W1)
    F.box('plastic',(-.15,.52,1.42),(.42,.42,.55),k)
    q=.17;F.box('plastic',(.25,-.36,1.55),(4.3,.34,.36),y,0,0,q);F.box('plastic',(2.30,-.36,1.20),(1.3,.26,.28),y*.92,0,0,q);p=(2.98,-.36,.80);F.box('plastic',p,(.20,.95,.55),k)
    for sg in(-1,1):F.box('steelK',(3.55,-.36+sg*.33,.55),(1.15,.11,.045),W1)
    if f:lathe(F,'galv',(-1.4,-.36,1.02),(.6,-.36,1.30),[(.075,0),(.075,.55),(.045,.55),(.045,1)],14,W1);F.box('lampw',(1.93,.42,.86),(.03,.20,.12),W1);[F.box('plastic',(-1.75,-.625,.86+.07*i),(.6,.02,.03),k) for i in range(5)];F.box('plastic',(-.2,-.625,.88),(.8,.012,.16),k)
def container(F,col,g):
    """twenty foot sea container"""
    f=F.K.f;L,W,H=6.06,2.44,2.59;c=dusty(col,.12)
    if not f:F.box('plastic',(0,0,H/2+.05),(L,W,H),c*.93);return
    n=int(L/.069);t=np.arange(n+1)/n;o=np.array([0,0,1,1])[np.arange(n+1)%4]*.034
    for sg in(-1,1):
        G=np.stack([np.stack([-L/2+.08+t*(L-.16),sg*(W/2-.045+o),np.full(n+1,h)],-1) for h in np.linspace(.17,H-.06,8)]);j=np.linspace(0,1,8)[:,None];C=np.clip(1-.22*np.exp(-((j-.0)/.12)**2)-.10*np.random.default_rng(int(abs(F.x)*7)+sg).random((8,n+1)),.4,1)[...,None]*c;F.sheet('plastic',G if sg<0 else G[::-1],C)
    m=int(W/.069);t=np.arange(m+1)/m;o=np.array([0,0,1,1])[np.arange(m+1)%4]*.034;G=np.stack([np.stack([-(L/2-.045+o),-W/2+.08+t*(W-.16),np.full(m+1,h)],-1) for h in(.17,H-.06)]);F.sheet('plastic',G[::-1],c)
    F.box('plastic',(0,0,H-.01+.05-.03),(L-.1,W-.1,.05),c*.85)
    for a in(-1,1):
        for b in(-1,1):F.box('plastic',(a*(L/2-.05),b*(W/2-.05),H/2+.05),(.10,.10,H),c*.9);[F.box('steelK',(a*(L/2-.08),b*(W/2-.08),h),(.18,.17,.12),W1) for h in(.11,H-.01)]
        F.box('plastic',(a*(L/2-.04),0,.13),(.08,W,.15),c*.85);F.box('plastic',(a*(L/2-.04),0,H-.01),(.08,W,.12),c*.9)
    for b in(-1,1):F.box('plastic',(0,b*(W/2-.03),.13),(L,.06,.15),c*.85);F.box('plastic',(0,b*(W/2-.03),H),(L,.06,.09),c*.9)
    for b in(-1,1): # doors
        F.box('plastic',(L/2-.03,b*.585,H/2+.05),(.05,1.14,H-.28),c*1.02)
        for u in(.25,.85):F.tube('galv',[(L/2+.03,b*u,.22),(L/2+.03,b*u,H-.10)],.017,8,W1);F.box('galv',(L/2+.045,b*u,1.12),(.03,.05,.09),W1)
        F.box('plastic',(L/2+.003,b*.62,1.95),(.006,.55,.20),dusty((.8,.8,.78),.1))
def silo(F,col,g):
    f=F.K.f;n=48 if f else 12;c=dusty(col,.12);z0,z1=3.1,8.9;r=1.25
    lathe(F,'plastic',(0,0,1.55),(0,0,z1+.55),[(.16,0),(r,(z0-1.55)/(z1+.55-1.55)),(r,(z1-1.55)/(z1+.55-1.55)),(.35,.985),(.05,1.)],n,[c*.95,c,c,c]);bl=hx('2D5A94')
    lathe(F,'plastic',(0,0,6.1),(0,0,7.3),[(r+.006,0),(r+.006,1)],n,bl,False)
    for q in np.arange(4)*pi/2+pi/4:F.tube('plastic',[(math.cos(q)*1.32,math.sin(q)*1.32,0),(math.cos(q)*1.24,math.sin(q)*1.24,4.2)],.075,8 if f else 4,c*.8);F.box('plastic',(math.cos(q)*1.32,math.sin(q)*1.32,.02),(.4,.4,.05),c*.7,q)
    for h in(.9,2.2):
        for k in range(4):q=k*pi/2+pi/4;p=q+pi/2;F.tube('plastic',[(math.cos(q)*1.31,math.sin(q)*1.31,h),(math.cos(p)*1.31,math.sin(p)*1.31,h+(.9 if h<2 else 0))],.035,6 if f else 3,c*.8)
    F.box('plastic',(0,0,1.05),(.62,.50,.62),hx('B5531E'));F.box('plastic',(.55,0,.75),(1.1,.32,.32),hx('B5531E'),0,0,.35)
    if f:
        for z in np.arange(3.2,8.9,.75):lathe(F,'plastic',(0,0,z),(0,0,z+.03),[(r+.012,0),(r+.012,1)],n,c*.9,False)
        for sg in(-1,1):F.tube('galv',[(r+.16,sg*.2,2.2),(r+.16,sg*.2,z1+1.0)],.020,7,W1)
        for z in np.arange(2.4,z1+.9,.3):F.tube('galv',[(r+.16,-.2,z),(r+.16,.2,z)],.012,5,W1)
        for z in np.arange(4.5,z1+.6,.9):w=np.linspace(-pi/2,pi/2,14);F.tube('galv',np.c_[r+.16+.62*np.cos(w),.36*np.sin(w),np.full(14,z)],.012,5,W1)
        F.tube('galv',[(.9,.9,.4),(.92,.92,z1),(.5,.5,z1+.75),(.2,.2,z1+.5)],.045,9,W1)
        w=np.arange(40)*2*pi/40
        for z in(.5,1.0):F.tube('galv',np.c_[(r-.06)*np.cos(w),(r-.06)*np.sin(w),np.full(40,z1+z)],.016,5,W1,True)
        for q in w[::5]:F.tube('galv',[((r-.06)*math.cos(q),(r-.06)*math.sin(q),z1),((r-.06)*math.cos(q),(r-.06)*math.sin(q),z1+1.)],.016,5,W1)
def heap(K,x,y,rx,ry,h,m,col,seed,z=G0,steep=1.):
    """a tipped heap: ridged top, runs of loose grain at the foot"""
    n=74 if K.f else 9;q=np.random.default_rng(seed).uniform(0,7,8);u=np.linspace(-1.12,1.12,n);X,Y=np.meshgrid(u,u,indexing='ij');A=np.arctan2(Y,X);r=np.hypot(X,Y)*(1+.10*np.sin(A*2+q[0])+.06*np.sin(A*5+q[1])+.03*np.sin(A*9+q[2]));zz=np.clip(1-r,0,None);zz=zz-.12*np.exp(-(r/.18)**2);b=.035*np.sin(X*9+q[3])*np.sin(Y*8+q[4])+.018*np.sin(X*23+Y*9+q[5])+.012*np.sin(Y*31-X*13+q[6]);Z=h*np.clip(zz*steep+b*(r<1.02)*np.clip(zz*6,0,1),0,1)-.03;C=(1-.10*(np.sin(X*7+Y*3+q[7])*.5+.5))[...,None]*np.asarray(col);K.sheet(m,np.stack([x+X*rx,y+Y*ry,z+Z],-1),C)
def lego(K,x,y,yaw,h,g):
    """interlocking concrete block 1.6 x .8 x .8"""
    F=At(K,x,y,yaw);c=np.array([1.,.98,.94])*g.uniform(.80,1.08);F.box('concrete',(0,0,h+.4),(1.585,.785,.785),c)
    if K.f:[F.box('concrete',(a,b,h+.83),(.30,.30,.09),c,0,0,0,.25) for a in(-.6,-.2,.2,.6) for b in(-.2,.2)]
def bay(K,x,y,n,h,g):
    """a row of n bays, open towards +y, backs at y"""
    w=4.0
    for r in range(h):
        for i in range(int(n*w/1.6)+1):lego(K,x+.8+i*1.6-(.8 if r%2 else 0)*0,y,0,r*.8,g)
        for i in range(n+1):
            for j in range(2 if r else 3):lego(K,x+i*w+(.0),y+1.2+j*1.6,pi/2,r*.8,g)
def bulkbag(K,x,y,g,full=1.,col=None):
    """bulk bag of a cubic metre: bulging sides, loops at the corners"""
    f=K.f;h=.92*full;s=.46;yaw=g.uniform(-.3,.3);F=At(K,x,y,yaw);c=np.array([.80,.79,.75])*g.uniform(.9,1.05) if col is None else col;n=11 if f else 5;q=g.uniform(0,7,4)
    m=4*n;t=np.arange(m+1)/m*4;P=[]
    for v in np.linspace(0,1,15 if f else 8):
        b=.075*math.sin(pi*v)**.6+.02;row=[]
        for a in t:
            k=int(a)%4;e=a-int(a)*1.;l=2*e-1;o=b*(1-l**4)+.012*math.sin(a*9+v*7+q[0])+.008*math.sin(a*21-v*13+q[1]);p=[(l,-1),(1,l),(-l,1),(-1,-l)][k];nn=[(0,-1),(1,0),(0,1),(-1,0)][k];row.append((p[0]*s+nn[0]*o,p[1]*s+nn[1]*o,v*h+.012*math.sin(a*5+q[2])*v))
        P.append(row)
    P=np.array(P);F.sheet('awning',P.transpose(1,0,2),dusty(c,.10));u=np.linspace(-1,1,16 if f else 7);X,Y=np.meshgrid(u,u,indexing='ij');F.sheet('concrete',np.stack([X*.44,Y*.44,h-.10+.16*np.exp(-(X**2+Y**2)*1.6)+.02*np.sin(X*7+q[3])*np.sin(Y*6)],-1),hx(('B59A6A','9A9488','A9593B')[int(g.integers(3))])*1.35)
    for a in(-1,1):
        for b in(-1,1):w=np.linspace(0,pi,11 if f else 7);F.tube('plastic',np.c_[a*(s-.02)-a*.10*(1-np.cos(w)),np.full(len(w),b*(s+.02)),h-.02+.23*np.sin(w)*g.uniform(.7,1.1)],.013,5 if f else 4,hx('2F5F9C'))
def pallet(F,a=0.,b=0.,yaw=0.,L=1.2,W=1.0,h=0.):
    c,s=math.cos(yaw),math.sin(yaw);p=lambda u,v:(a+u*c-v*s,b+u*s+v*c)
    if not F.K.f:F.box('woodnew',(a,b,h+.07),(L,W,.13),(.8,.8,.8),yaw);return
    for v in np.linspace(-W/2+.05,W/2-.05,6):x,y=p(0,v);F.box('timber',(x,y,h+.125),(L,.10,.022),W1,yaw)
    for u in(-L/2+.06,0,L/2-.06):x,y=p(u,0);F.box('timber',(x,y,h+.055),(.10,W,.09),W1*.9,yaw)
def brickpallet(K,x,y,yaw,g,wrap=False):
    F=At(K,x,y,yaw);pallet(F);c=hx(('A9593B','B4654A','9C4F35','B98A62')[int(g.integers(4))]);n=int(g.integers(6,10))
    if not K.f:F.box('plastic',(0,0,.14+.055*n),(1.06,.92,.11*n),c*(.9 if not wrap else 1.1));return
    for l in range(n):
        for i in range(4):
            for j in range(3):
                if l==n-1 and g.random()<.3:continue
                F.box('concrete',(-.40+.265*i+g.normal()*.004,-.31+.31*j+g.normal()*.004,.195+.11*l),(.255,.300,.103),c*1.55*g.uniform(.82,1.15),g.normal()*.01)
    [F.box('plastic',(u,0,.14+.055*n),(.02,.955,.11*n+.01),hx('1D1D1F')) for u in(-.3,.3)]
def tubes(K,x,y,yaw,L,g,nx=9,ny=7,m='galv',r=.0242):
    """scaffold tubes in a cradle"""
    F=At(K,x,y,yaw);w=nx*2*r
    if K.f:
        for j in range(ny):
            for i in range(nx-(j%2)):o=g.normal()*.05*L*.2;F.tube(m,[(-L/2+o,(i-(nx-1)/2+.5*(j%2))*2.05*r,.12+r+j*1.76*r),(L/2+o,(i-(nx-1)/2+.5*(j%2))*2.05*r,.12+r+j*1.76*r)],r,9,W1*g.uniform(.75,1.1))
    else:F.box(m if m=='galv' else 'plastic',(0,0,.12+ny*.88*r),(L,w,ny*1.76*r),(1,1,1) if m=='galv' else hx('6A4433'))
    for a in(-L*.33,L*.33):F.box('timber',(a,0,.06),(.10,w+.3,.10),W1);[F.box('steelY' if K.f else 'plastic',(a,s*(w/2+.03),.12+.26),(.05,.05,.56),W1 if K.f else(.62,.36,.06)) for s in(-1,1)]
def planks(K,x,y,yaw,L,W,n,g,m=('timber','woodnew')):
    F=At(K,x,y,yaw)
    for a in(-L*.35,0,L*.35):F.box('timber',(a,0,.05),(.10,W+.05,.10),W1)
    if not K.f:F.box('woodnew',(0,0,.10+n*.025),(L,W,n*.05),(.9,.9,.9));return
    k=max(1,int(W/.21))
    for j in range(n):
        for i in range(k):F.box(m[int(g.random()<.35)],(g.normal()*.03,(i-(k-1)/2)*.212+g.normal()*.004,.125+.050*j),(L*g.uniform(.96,1.),.20,.044),W1*g.uniform(.75,1.12),g.normal()*.004)
def cage(K,x,y,yaw,L,s,g,z=0.):
    """reinforcement for a column"""
    F=At(K,x,y,yaw);ru=hx('6B4030')
    if not K.f:[F.tube('plastic',[(-L/2,a*s/2,z+.12+s/2+b*s/2),(L/2,a*s/2,z+.12+s/2+b*s/2)],.022,3,ru) for a in(-1,1) for b in(-1,1)];[F.box('plastic',(q,0,z+.12+s/2),(.035,s,s*.99),ru) if 0 else F.tube('plastic',[(q,-s/2,z+.12),(q,s/2,z+.12),(q,s/2,z+.12+s),(q,-s/2,z+.12+s)],.016,3,ru,True) for q in np.linspace(-L/2+.3,L/2-.3,5)];return
    for a in(-1,0,1):
        for b in(-1,0,1):
            if a or b:F.tube('plastic',[(-L/2+g.normal()*.05,a*s/2,z+.12+s/2+b*s/2),(L/2+g.normal()*.05,a*s/2,z+.12+s/2+b*s/2)],.012,7,ru*g.uniform(.8,1.2))
    for q in np.arange(-L/2+.15,L/2-.1,.18):q=q+g.normal()*.01;F.tube('plastic',[(q,-s/2-.016,z+.104),(q,s/2+.016,z+.104),(q,s/2+.016,z+.136+s),(q,-s/2-.016,z+.136+s)],.0055,5,ru*.9,True)
def skip(K,x,y,yaw,col,g,fill='rubble'):
    F=At(K,x,y,yaw);f=K.f;Lb,Lt,W,H=2.4,3.5,1.72,1.22;c=dusty(col,.14);q=[(-Lb/2,.10),(Lb/2,.10),(Lt/2,H),(-Lt/2,H)]
    for sg in(-1,1):
        F.add('plastic',[(a,sg*W/2,h) for a,h in q],[(0,1,2),(0,2,3)] if sg<0 else [(0,2,1),(0,3,2)],c);F.add('plastic',[(a*.985,sg*(W/2-.02),h) for a,h in q],[(0,2,1),(0,3,2)] if sg<0 else [(0,1,2),(0,2,3)],c*.55)
        for u in((-1.1,-.4,.4,1.1) if f else(-.8,.8)):F.box('plastic',(u,sg*(W/2+.03),.66),(.07,.06,1.08),c*.93)
        F.box('plastic',(0,sg*(W/2+.02),H),(Lt+.04,.10,.08),c*1.05);e=[(sg*Lb/2,-W/2,.10),(sg*Lb/2,W/2,.10),(sg*Lt/2,W/2,H),(sg*Lt/2,-W/2,H)];F.add('plastic',e,[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],c);F.add('plastic',np.array(e)-[sg*.02,0,0],[(0,2,1),(0,3,2)] if sg>0 else [(0,1,2),(0,2,3)],c*.55);F.box('plastic',(sg*Lt/2,0,H),(.10,W+.1,.08),c*1.05)
        if f:[lathe(F,'steelK',(sg*Lt*.40,b*(W/2+.02),H*.80),(sg*Lt*.40,b*(W/2+.17),H*.80),[(.045,0),(.045,1)],10,W1) for b in(-1,1)]
    n=(34,18) if f else(7,4);X,Y=np.meshgrid(np.linspace(-1,1,n[0]),np.linspace(-1,1,n[1]),indexing='ij');h=.72+.38*np.exp(-((X*1.5)**2+(Y*1.1)**2))+.05*np.sin(X*9+Y*4)*np.sin(Y*7+1);F.sheet('concrete',np.stack([X*1.52,Y*(W/2-.02),h],-1),hx('A79A84')*1.35)
    for i in range((110 if fill=='rubble' else 46) if f else 8):
        a,b=g.normal()*.62,g.normal()*.34
        if abs(a)>1.3 or abs(b)>.74:continue
        hh=.72+.38*math.exp(-((a/1.52*1.5)**2+(b/.84*1.1)**2));s=g.uniform(.06,.22) if f else .22
        if fill=='wood':F.box('woodnew' if g.random()<.4 else 'timber',(a*.7,b*.7,hh+.05+g.random()*.18),(g.uniform(.6,2.0) if f else 1.4,g.uniform(.05,.20),g.uniform(.02,.09)),W1*g.uniform(.7,1.1),g.uniform(-.9,.9),0,g.uniform(-.22,.22))
        else:F.box(('concrete','stonemid','concrete','stonenew')[int(g.integers(4))] if f else 'concrete',(a,b,hh+s*.2),(s*g.uniform(.8,1.6),s*g.uniform(.6,1.1),s*g.uniform(.4,.9)),BRICK()*1.6 if g.random()<.25 else np.array([1.,.97,.9])*g.uniform(.8,1.15),g.uniform(0,pi),g.uniform(-.6,.6),g.uniform(-.6,.6),.2)
def BRICK():return hx('A9593B')
def toilet(K,x,y,yaw,col):
    F=At(K,x,y,yaw);f=K.f;c=dusty(col,.07);w=1.12;H=2.12;F.box('plastic',(0,0,.08),(w,w,.16),hx('303336'));F.box('plastic',(0,0,.16+H/2-.1),(w-.05,w-.05,H-.2),c);prism(F,'plastic',[(-.58,H),(.58,H),(.55,H+.10),(.30,H+.20),(-.30,H+.20),(-.55,H+.10)],-.58,.58,(.78,.78,.76),.03 if f else 0)
    if f:
        for a in(-1,1):
            for b in(-1,1):F.box('plastic',(a*(w/2-.045),b*(w/2-.045),1.1),(.10,.10,H-.12),c*1.05)
        F.box('plastic',(0,-w/2+.012,1.08),(.72,.03,1.84),c*1.1);F.box('plastic',(0,-w/2-.006,1.62),(.30,.01,.38),(.80,.80,.78));F.box('plastic',(.29,-w/2-.012,1.06),(.06,.03,.13),(.75,.75,.73))
        for s in(-1,1):[F.box('plastic',(s*(w/2-.02),0,1.72+.05*i),(.012,.62,.022),c*.55) for i in range(5)];[F.box('plastic',(s*(w/2-.018),u,.9),(.02,.03,1.3),c*.92) for u in(-.3,-.1,.1,.3)]
        lathe(F,'plastic',(.35,.40,H+.1),(.35,.40,H+.42),[(.055,0),(.055,.8),(.075,.82),(.075,1)],12,c*.7)
    else:F.box('plastic',(0,-w/2+.012,1.08),(.72,.03,1.84),c*1.15)
def barrier(K,x,y,yaw,g,col=None):
    """the yellow steel barrier of the city works"""
    F=At(K,x,y,yaw);c=dusty(hx('D8A21C') if col is None else col,.06);L=2.3;lean=g.uniform(-.03,.03);p=lambda a,h:(a,lean*h,h)
    # the page gets the same bars and the same sign: what its model lacks is taken for a stray line in the photographs and painted over
    w=np.linspace(0,pi/2,6);r=.12;A=[(-L/2,.22),(L/2,.22)]+[(L/2-r+r*math.cos(q),1.05-r+r*math.sin(q)) for q in w]+[(-L/2+r-r*math.sin(q),1.05-r+r*math.cos(q)) for q in w];F.tube('plastic',[p(*q) for q in A],.017,8 if K.f else 5,c,True)
    for a in np.linspace(-L/2+.12,L/2-.12,17):F.tube('plastic',[p(a,.22),p(a,1.05)],.0065,5 if K.f else 3,c)
    for s in(-1,1):F.tube('plastic',[(s*.8,-.30,.015),(s*.8,-.05,.06),p(s*.8,.24)],.015,7 if K.f else 4,c);F.tube('plastic',[(s*.8,.30,.015),(s*.8,.05,.06),p(s*.8,.24)],.015,7 if K.f else 4,c)
    F.box('plastic',(0,lean*.75-.022,.74),(.62,.006,.26),(.82,.81,.78));F.box('plastic',(0,lean*.75-.0265,.80),(.60,.004,.07),hx('B3282A'))
def fence(K,x,y,yaw,g):
    """site fence panel on concrete feet"""
    F=At(K,x,y,yaw);L=3.4;H=1.95
    if not K.f:[F.box('galv',(0,0,h),(L,.035,.04),W1) for h in(.15,1.1,H)];[F.box('galv',(a,0,1.05),(.045,.04,1.8),W1) for a in(-L/2,-L/6,L/6,L/2)];return
    F.tube('galv',[(-L/2,0,.12),(L/2,0,.12),(L/2,0,H),(-L/2,0,H)],.020,8,W1,True)
    for a in np.arange(-L/2+.1,L/2,.10):F.tube('galv',[(a,0,.12),(a,0,H)],.0022,3,W1)
    for h in(.3,.6,1.0,1.35,1.7):F.tube('galv',[(-L/2,.004,h),(L/2,.004,h)],.0022,3,W1)
    for s in(-1,1):F.box('concrete',(s*L/2,0,.06),(.24,.70,.13),W1)
def reel(K,x,y,yaw,r,w,g,col='2A2A2C',lying=False):
    F=At(K,x,y,yaw);n=30 if K.f else 18;a,b=((0,0,.02),(0,0,.02+w)) if lying else((0,-w/2,r),(0,w/2,r));lathe(F,'timber',a,b,[(r,0),(r,.05)],n,W1*.9);lathe(F,'timber',a,b,[(r,.95),(r,1.)],n,W1*.9);lathe(F,'plastic',a,b,[(r*.72,.05),(r*.72,.95)],n,hx(col),False)
    if K.f and not lying:
        for i in range(int(w*.9/.045)):t=np.arange(26)*2*pi/26;F.tube('plastic',np.c_[r*.73*np.cos(t),np.full(26,-w*.45+.0225+.045*i),r+r*.73*np.sin(t)],.022,6,hx(col),True)
def barrow(K,x,y,yaw,g,col,full):
    F=At(K,x,y,yaw);c=dusty(hx(col),.18);k=hx('3A3C3E')
    if not K.f:F.box('plastic',(.05,0,.47),(.85,.60,.26),c,0,0,0,-.25);wheelb(F,.62,.17);[F.box('plastic',(-.55,s*.27,.52),(.75,.035,.035),k,0,0,.10) for s in(-1,1)];return
    b=[(-.30,.20,.36),(.28,.17,.36)];t=[(-.44,.31,.64),(.52,.27,.60)];V=[(b[0][0],-b[0][1],b[0][2]),(b[1][0],-b[1][1],b[1][2]),(b[1][0],b[1][1],b[1][2]),(b[0][0],b[0][1],b[0][2]),(t[0][0],-t[0][1],t[0][2]),(t[1][0],-t[1][1],t[1][2]),(t[1][0],t[1][1],t[1][2]),(t[0][0],t[0][1],t[0][2])];Q=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0)]
    for q in Q:v=[V[i] for i in q];F.add('plastic',v,[(0,1,2),(0,2,3)],c);v=[(p[0]*.985,p[1]*.985,p[2]+.004) for p in v];F.add('plastic',v,[(0,2,1),(0,3,2)],c*.6)
    F.tube('plastic',[V[4],V[5],V[6],V[7]],.012,7,c,True)
    for s in(-1,1):F.tube('plastic',[(.66,s*.06,.19),(.25,s*.17,.33),(-.35,s*.22,.36),(-.62,s*.27,.56),(-.98,s*.28,.60)],.016,8,k);F.tube('plastic',[(-.86,s*.28,.585),(-.99,s*.28,.602)],.021,8,hx('1B1B1B'));F.tube('plastic',[(-.30,s*.21,.35),(-.38,s*.23,.02),(-.20,s*.23,.02),(-.12,s*.20,.35)],.013,7,k)
    wheelb(F,.66,.19)
    if full:X,Y=np.meshgrid(np.linspace(-1,1,20),np.linspace(-1,1,14),indexing='ij');F.sheet('concrete',np.stack([.04+X*.44,Y*.27,.60+.13*np.exp(-(X**2+Y**2)*1.5)+.012*np.sin(X*9)*np.sin(Y*8)],-1),hx(full)*1.4)
def wheelb(F,a,r):n=22 if F.K.f else 7;lathe(F,'plastic',(a,-.04,r),(a,.04,r),[(r*.86,0),(r,.25),(r,.75),(r*.86,1)],n,hx('1B1A19'));lathe(F,'plastic',(a,-.043,r),(a,.043,r),[(r*.55,0),(r*.55,1)],n,hx('B0ADA4'))
def tilter(K,x,y,yaw,g):
    """small drum mixer"""
    F=At(K,x,y,yaw);n=28 if K.f else 8;o=dusty(hx('C9581C'),.25);p0,p1=(-.12,0,.62),(.42,0,1.22);lathe(F,'plastic',p0,p1,[(.12,0),(.36,.14),(.42,.42),(.40,.58),(.26,.92),(.27,1.)],n,o,False);lathe(F,'plastic',p0,p1,[(.24,1.0),(.38,.60),(.38,.3),(.05,.2)],n,dusty((.45,.44,.41),.4),False)
    for s in(-1,1):F.tube('plastic',[(-.55,s*.40,.03),(-.05,s*.46,.92),(.50,s*.40,.03)],.024,8 if K.f else 4,o*.8);wheelb2(F,-.55,s*.40,.17)
    F.tube('plastic',[(-.05,-.46,.92),(-.05,.46,.92)],.022,7 if K.f else 4,o*.8);F.box('plastic',(-.42,0,.86),(.34,.26,.30),o)
    if K.f:t=np.arange(24)*2*pi/24;F.tube('plastic',np.c_[-.05+.24*np.cos(t),np.full(24,.56),.92+.24*np.sin(t)],.012,6,hx('2A2A2A'),True)
def wheelb2(F,a,b,r):lathe(F,'plastic',(a,b-.035,r),(a,b+.035,r),[(r*.88,0),(r,.3),(r,.7),(r*.88,1)],18 if F.K.f else 6,hx('1B1A19'))
def tank(K,x,y,yaw,g):
    """white tank in a cage on a pallet"""
    F=At(K,x,y,yaw);pallet(F,L=1.2,W=1.);F.box('plastic',(0,0,.14+.50),(1.12,.92,1.0),(.70,.71,.69));F.box('plastic',(.565,0,.26),(.10,.10,.08),hx('B02A20'))
    if K.f:
        for h in np.linspace(.18,1.14,7):F.tube('galv',[(-.59,-.49,h),(.59,-.49,h),(.59,.49,h),(-.59,.49,h)],.009,6,W1,True)
        for a in np.linspace(-.59,.59,7):[F.tube('galv',[(a,s*.49,.16),(a,s*.49,1.15)],.009,6,W1) for s in(-1,1)]
        for b in np.linspace(-.35,.35,5):[F.tube('galv',[(s*.59,b,.16),(s*.59,b,1.15)],.009,6,W1) for s in(-1,1)]
        lathe(F,'plastic',(0,0,1.14),(0,0,1.20),[(.11,0),(.11,1)],18,hx('B02A20'))
def generator(K,x,y,yaw,g,col='C98A2C'):
    F=At(K,x,y,yaw);f=K.f;c=dusty(hx(col),.10);k=hx('27282A');prism(F,'plastic',[(-1.15,.42),(1.15,.42),(1.18,.75),(1.02,1.32),(-1.02,1.38),(-1.18,.80)],-.62,.62,c,.05 if f else 0);F.box('plastic',(0,0,.36),(2.3,1.1,.12),k)
    for s in(-1,1):wheelc(F,-.15,s*.72,.30,.18,s)
    F.tube('steelK',[(1.15,0,.40),(2.05,0,.44),(2.05,0,.05)],.035,8 if f else 4,W1)
    if f:[F.box('plastic',(-.55+.09*i,s*.625,.95),(.05,.02,.36),k) for i in range(7) for s in(-1,1)];F.box('plastic',(.55,-.625,.92),(.5,.02,.42),c*.92);lathe(F,'galv',(-.7,.2,1.34),(-.7,.2,1.58),[(.045,0),(.045,1)],10,W1);F.box('plastic',(.62,.63,1.0),(.62,.012,.16),(.8,.8,.77))
def wheelc(F,a,b,r,w,sg):wheel(F,a,b,r,w,sg)
def forms(K,x,y,yaw,n,g,col='D19A22'):
    """formwork panels in a stack: painted frames, brown ply"""
    F=At(K,x,y,yaw);c=dusty(hx(col),.18)
    for a in(-.9,.9):F.box('timber',(a,0,.05),(.10,1.25,.10),W1)
    if not K.f:F.box('plastic',(0,0,.10+n*.065),(2.70,1.20,n*.13),c*.85);return
    for i in range(n):
        o,b,q=g.normal()*.02,g.normal()*.02,g.normal()*.01;z=.10+.13*i+.06
        for s in(-1,1):F.box('plastic',(o,b+s*.58,z),(2.70,.05,.115),c,q);F.box('plastic',(o+s*1.325,b,z),(.05,1.12,.115),c,q)
        for u in(-.8,-.27,.27,.8):F.box('plastic',(o+u,b,z-.01),(.04,1.10,.08),c*.9,q)
        F.box('timber',(o,b,z+.045),(2.62,1.12,.018),(.8,.62,.5),q)
def steelplate(K,x,y,yaw,L,W,g):F=At(K,x,y,yaw);F.box('plastic',(0,0,.012),(L,W,.03),dusty(hx('5B4A3E'),.30)*g.uniform(.85,1.1))
def cone(K,x,y,g):
    F=At(K,x,y,g.uniform(0,3));n=20 if K.f else 6;o=hx('D2491E');w=(.82,.81,.78);F.box('plastic',(0,0,.02),(.38,.38,.04),o*.8);lathe(F,'plastic',(0,0,.04),(0,0,.72),[(.145,0),(.108,.34),(.108,.34),(.076,.62),(.076,.62),(.030,1.)],n,[o,w,w,o,o],True)
def hose(K,P,r,col,g):
    """a hose or cable that lies on the ground, through these points"""
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float);t=np.arange(len(P));n=len(P)*(16 if K.f else 4);u=np.linspace(0,len(P)-1,n);Q=CubicSpline(t,P)(u);K.tube('plastic',np.c_[Q,np.full(n,G0+r*.8)],r,7 if K.f else 3,col)
def van(K,x,y,yaw,kind,col):
    """one of the vans that stand in the streets as well"""
    if K.f:
        import pickle;J=pickle.load(open('./cars4.pkl','rb'));q=next((v for k,v in J.items() if k[0]==kind and k[1]==col),None) or next(v for k,v in J.items() if k[0]==kind);F=At(K,x,y,yaw)
        for m,V,T,C,_ in q:F.add(m,np.asarray(V),np.asarray(T),np.asarray(C) if np.ndim(C)>1 and len(C)==len(V) else(C if np.ndim(C)==1 else W1))
    else:
        F=At(K,x,y,yaw);w=np.array((.62,.62,.60))*.9;L=5.3;prism(F,'plastic',[(L/2,.32),(L/2-.02,.95),(L/2-.45,1.15),(L/2-.85,1.26),(L/2-1.72,2.02),(L/2-2.3,2.24),(-L/2+.1,2.24),(-L/2,1.2),(-L/2,.32)],-1.,1.,w);k=(.035,.04,.045);F.add('plastic',[(L/2-.88,-.85,1.32),(L/2-.88,.85,1.32),(L/2-1.68,.80,2.0),(L/2-1.68,-.80,2.0)],[(0,1,2),(0,2,3)],k)
        for s in(-1,1):F.box('plastic',(L/2-1.95,s*1.005,1.58),(.95,.012,.52),k);[wheel(F,a,s*.92,.345,.22,s) for a in(L/2-.95,L/2-4.30)]
def blocks(K,x,y,yaw,n,g):
    """sawn blocks of sandstone waiting for the masons, two abreast on squared timbers, more of them on battens on top"""
    F=At(K,x,y,yaw);h=.11;c=lambda:W1*g.uniform(.90,1.08) if K.f else np.array([.62,.53,.37])*g.uniform(.94,1.05)
    for a in(-.55,.55):F.box('timber' if K.f else 'woodnew',(a,0,.055),(.11,2.0,.11),W1 if K.f else(.8,.8,.8))
    for l in range(1+(n>2)):
        H=g.uniform(.52,.70);k=2 if (l==0 or n>3) else 1
        for i in range(k):
            L=g.uniform(1.35,1.75);W=g.uniform(.78,.90);b=(i-(k-1)/2)*1.0+g.normal()*.025;hh=H*(1 if i==0 else g.uniform(.86,1.));F.box('stonenew',(g.normal()*.06,b,h+hh/2),(L,W,hh),c(),g.normal()*.022)
        if l==0 and n>2:
            for a in(-.45,.45):F.box('timber' if K.f else 'woodnew',(a,0,h+H+.035),(.08,1.8,.07),W1 if K.f else(.8,.8,.8))
        h+=H+.07
def emptypallets(K,x,y,yaw,n,g):
    F=At(K,x,y,yaw)
    if not K.f:F.box('woodnew',(0,0,.07*n),(1.2,1.0,.14*n),(.62,.60,.56));return
    for i in range(n):pallet(F,g.normal()*.02,g.normal()*.02,g.normal()*.03,h=.142*i)
def build(K,seed=19):
    g=np.random.default_rng(seed);R=lambda:np.random.default_rng(int(g.integers(1<<31))) # every thing its own dice, so that both models stay in step
    # left: delivery in front of the nave scaffold
    lorry(At(K,-50.5,-36.6,pi+.06),R(),dusty(hx('E3E1DA'),.06));telehandler(At(K,-41.2,-43.2,2.35),R());e=R();F=At(K,-43.35,-41.05,2.35);pallet(F,0,0,pi/2,h=.42);F.box('stonenew',(0,0,.56+.29),(.95,.82,.56),W1 if K.f else(.62,.53,.37),.04)
    container(At(K,-69.6,-31.2,.02),hx('2C5684'),R());container(At(K,-69.2,-34.2,-.015),hx('9C4A2E'),R());silo(At(K,-85.2,-57.6,.6),(.74,.74,.71),R());hose(K,[(-84.6,-56.4),(-82,-54.6),(-77,-53.6),(-72.6,-55.5),(-70.8,-58.2)],.035,hx('3A3A3C'),g)
    bay(K,-79.6,-64.9,3,2,R());e=R();heap(K,-77.6,-62.9,1.95,2.3,1.35,'concrete',hx('C2A56E')*1.35,3);heap(K,-73.6,-62.7,1.95,2.5,1.45,'concrete',hx('8E8B84')*1.45,4);heap(K,-69.6,-62.9,1.90,2.2,1.05,'concrete',hx('D2C6AC')*1.35,5);tilter(K,-71.2,-58.6,2.2,R())
    for i,(x,y) in enumerate(((-61.4,-62.6),(-60.0,-62.5),(-61.3,-61.2),(-58.6,-62.6),(-57.2,-62.4),(-55.7,-62.6),(-55.8,-61.3))):brickpallet(K,x,y,R().normal()*.05+(pi/2 if i%3==0 else 0),R())
    e=R();[bulkbag(K,x,y,R(),h) for x,y,h in((-42.0,-29.4,1.),(-40.85,-29.2,.95),(-41.6,-30.5,1.02),(-39.6,-29.5,.8),(-52.4,-62.5,1.),(-51.3,-62.3,.9),(-52.0,-61.2,1.05))]
    tubes(K,-37.4,-62.2,.02,6.,R(),11,8);tubes(K,-37.2,-60.9,-.02,4.,R(),9,7);planks(K,-44.4,-62.3,.0,4.6,1.1,9,R());planks(K,-44.6,-60.8,.03,3.0,.9,6,R());skip(K,-35.2,-30.6,.08,hx('C99A1E'),R(),'wood');forms(K,-60.4,-49.4,1.50,6,R());forms(K,-62.1,-49.3,1.55,4,R(),'B23A25')
    reel(K,-47.6,-57.0,.5,.62,.62,R());reel(K,-46.2,-57.6,1.1,.48,.50,R(),'B5531E');tank(K,-72.2,-52.2,.2,R());tank(K,-70.8,-52.0,.15,R());van(K,-73.6,-41.2,-1.35,'vanl',0);generator(K,-56.6,-31.0,.1,R());barrow(K,-55.6,-52.6,.8,R(),'3F6B45','A79A84');barrow(K,-41.4,-55.0,-2.2,R(),'B5531E',None)
    for i,(x,y,w) in enumerate(((-46.7,-31.4,.0),(-49.2,-31.3,.05),(-38.0,-32.9,-.1),(-64.4,-43.0,1.5),(-64.5,-40.5,1.62))):barrier(K,x,y,w,R())
    # right: concrete for the crane side
    mixer(At(K,23.6,-62.4,pi-.03),R(),dusty(hx('D8D4C8'),.05));skip(K,18.6,-44.4,1.45,hx('3E5A45')*.95,R());[toilet(K,41.0-1.45*i,-64.3,pi,hx(c)) for i,c in enumerate(('2C6A9A','2C6A9A','3E7F5B'))];van(K,40.3,-59.6,.06,'van',0) if 0 else None
    cage(K,31.6,-60.6,.03,6.2,.42,R());cage(K,31.4,-60.0,.02,6.0,.42,R());cage(K,31.5,-60.3,.025,5.8,.40,R(),.46);tubes(K,32.6,-55.2,.0,5.5,R(),14,3,'plastic' if 1 else 'galv',.012) if 0 else None;forms(K,33.4,-52.0,.06,7,R());brickpallet(K,20.2,-49.4,.1,R());brickpallet(K,21.7,-49.2,-.06,R())
    bulkbag(K,29.0,-46.3,R());bulkbag(K,30.2,-46.5,R(),.9);bulkbag(K,24.0,-44.6,R(),.95);generator(K,37.6,-40.6,1.62,R(),'E0DDD3');reel(K,36.2,-43.2,.4,.55,.55,R());tank(K,24.4,-34.8,.05,R());barrow(K,17.4,-52.6,2.6,R(),'35618F','C2A56E');tilter(K,22.9,-46.9,.4,R());planks(K,20.6,-38.2,1.5,4.0,1.0,8,R())
    for i,(x,y,w) in enumerate(((25.6,-33.2,pi/2),(25.6,-35.7,pi/2+.03),(25.55,-38.2,pi/2),(25.6,-40.7,pi/2-.04),(27.0,-42.3,0),(29.5,-42.35,.02),(32.0,-42.3,0),(34.3,-42.25,-.03))):barrier(K,x,y,w,R())
    [cone(K,x,y,R()) for x,y in((17.6,-60.4),(18.2,-64.2),(29.4,-64.0),(-56.8,-39.4),(-44.6,-34.0),(-57.0,-34.4),(16.6,-47.2))]
    # flat things, also where the carver works
    [steelplate(K,x,y,w,6.0,2.0,R()) for x,y,w in((-29.6,-62.9,.01),(-23.5,-62.8,-.01),(15.6,-62.7,.02))];hose(K,[(-56.6,-32.2),(-54.8,-34.0),(-49,-33.2),(-43,-33.6),(-39.2,-36.2),(-34.4,-35.4),(-31.6,-31.2)],.022,hx('B5531E'),g);hose(K,[(37.0,-41.8),(34,-44.6),(28,-48.6),(24.6,-47.6),(23.2,-47.2)],.02,hx('26272A'),g)
    # the middle, in front of the portals: the store of sawn stone, a row of barriers along the steps, what the masons need at hand
    g=np.random.default_rng(seed+58)
    for x,y,w,n in((-33.4,-46.5,.02,4),(-30.1,-46.3,-.03,4),(-26.8,-46.4,.01,3),(-23.5,-46.2,.04,4),(-20.2,-46.5,-.02,2),(-32.1,-49.7,.03,3),(-28.8,-49.5,-.01,4),(3.4,-46.0,.05,3),(6.8,-45.8,-.02,4),(10.3,-46.1,.02,2)):blocks(K,x,y,pi/2+w,n,R())
    for i in range(11):
        if i not in(4,5):barrier(K,-15.6+2.42*i,-43.8+.06*math.sin(i*2.3),.03*math.sin(i*1.7),R())
    emptypallets(K,-17.4,-62.8,.03,9,R());emptypallets(K,-15.9,-62.6,-.05,5,R());bulkbag(K,-13.8,-62.7,R());bulkbag(K,-12.5,-62.4,R(),.9);reel(K,-20.6,-62.3,.3,.56,.55,R());tilter(K,-18.6,-52.4,1.0,R());bulkbag(K,-20.3,-52.9,R(),.8)
    barrow(K,-16.2,-50.8,.6,R(),'3F6B45','A79A84');barrow(K,2.2,-49.0,-1.2,R(),'8A8C8E',None);[cone(K,x,y,R()) for x,y in((-6.0,-46.6),(-3.4,-46.4),(-35.4,-44.7))];brickpallet(K,-13.7,-47.0,.04,R());brickpallet(K,-12.1,-46.9,-.05,R())
def slab(V):
    """the base of the tall crane: five metres wide instead of seven, so that nobody is cast into it. V (n,3) -> the same with its corners moved"""
    V=np.array(V,copy=True);k=(np.abs(np.abs(V[:,0]-30.)-3.5)<.004)&(np.abs(np.abs(V[:,1]+38.)-3.5)<.004)&(V[:,2]<1.61)&(V[:,2]>-.01);V[k,0]=30+(V[k,0]-30)*(2.45/3.5);V[k,1]=-38+(V[k,1]+38)*(2.45/3.5);return V
def slabput():
    """the same in the renderer's scene"""
    import bpy
    n=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith('site|') or 'clutter' in o.name:continue
        me=o.data;A=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',A);A=A.reshape(-1,3);B=slab(A);d=int((np.abs(B-A).max(1)>0).sum())
        if d:me.vertices.foreach_set('co',B.ravel());me.update();n+=d;print('crane base',o.name,d,'corners')
    return n
# things whose outline tells what they are stand in the page exactly as they were photographed: the page takes whatever its model lacks for a stray line and paints it over
WHOLE=('barrow','cone','tilter','emptypallets','pallet','planks','tubes','forms','toilet')
def whole(f):
    def g(K,*a,**k):
        q=K.K if isinstance(K,At) else K;o,q.f=q.f,True
        try:return f(K,*a,**k)
        finally:q.f=o
    g.coarse=f;return g
for n_ in WHOLE:globals()[n_]=whole(globals()[n_])
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    from clutter import Kit
    for f in(True,False):
        K=Kit(f);build(K);print('fine' if f else 'page',{m:sum(len(t) for t in v[1]) for m,v in K.q.items()},'all',sum(sum(len(t) for t in v[1]) for v in K.q.values()),'bad',sum(int((~np.isfinite(np.vstack(v[0]))).sum()) for v in K.q.values()))
