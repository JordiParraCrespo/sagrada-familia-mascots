"""cars of today for the streets: small hatchback, bigger hatchback, estate, saloon, two SUVs, a small and a larger van, and the black and yellow taxi.  Lofted along their length, with rounded corners,
wheel arches, lamps, grille, mirrors and door gaps.  python3 cars4.py -> cars4.pkl: {(kind,colour): [(material,V,T,colours,smooth),...]}; python3 cars4.py see out.jpg"""
import numpy as np,math,pickle,sys
D_='./'
CARC=[(.62,.62,.60),(.55,.56,.57),(.03,.03,.035),(.16,.17,.18),(.30,.31,.32),(.75,.74,.71),(.35,.03,.025),(.03,.07,.20),(.08,.10,.12),(.42,.38,.30)] # as in city2.py
# length, width, axle ahead of the middle, wheelbase, wheel radius; shoulder line and roof line as (distance from the front, height); windscreen foot, roof front, roof rear, rear screen foot; pillars; door gaps
S_={
 'small':dict(L=4.02,W=1.76,ax=.83,wb=2.55,rw=.312,hs=[(0,.66),(.02,.735),(.06,.785),(.14,.820),(.30,.852),(.55,.890),(.95,.950),(1.6,.965),(3.0,.99),(3.55,1.015),(3.86,.99),(3.95,.86),(4.00,.70),(4.02,.58)],roof=[(.98,.95),(1.83,1.385),(2.2,1.445),(2.7,1.445),(3.30,1.385),(3.50,1.345),(3.84,1.00)],pil=[(2.30,2.40),(3.18,3.60)],gap=[1.22,2.35,3.12]),
 'hatch':dict(L=4.28,W=1.80,ax=.86,wb=2.63,rw=.322,hs=[(0,.655),(.02,.725),(.06,.775),(.14,.808),(.30,.840),(.60,.885),(1.05,.950),(1.7,.97),(3.2,1.0),(3.8,1.03),(4.10,1.01),(4.20,.88),(4.26,.72),(4.28,.58)],roof=[(1.08,.95),(1.98,1.40),(2.35,1.455),(2.85,1.455),(3.55,1.39),(3.74,1.35),(4.10,1.01)],pil=[(2.42,2.52),(3.36,3.82)],gap=[1.32,2.47,3.30]),
 'estate':dict(L=4.62,W=1.82,ax=.88,wb=2.69,rw=.325,hs=[(0,.655),(.02,.725),(.06,.772),(.14,.805),(.30,.838),(.62,.885),(1.1,.950),(1.8,.97),(3.4,.995),(4.2,1.02),(4.46,1.0),(4.55,.88),(4.60,.72),(4.62,.58)],roof=[(1.13,.95),(2.05,1.40),(2.45,1.465),(3.1,1.47),(3.95,1.425),(4.16,1.39),(4.45,1.0)],pil=[(2.50,2.60),(3.50,3.58),(4.02,4.3)],gap=[1.38,2.55,3.42],rail=1),
 'sedan':dict(L=4.68,W=1.82,ax=.90,wb=2.72,rw=.325,hs=[(0,.645),(.02,.715),(.06,.765),(.14,.800),(.30,.835),(.62,.885),(1.1,.955),(1.8,.975),(3.3,1.0),(3.9,1.05),(4.45,1.06),(4.58,1.02),(4.65,.80),(4.68,.60)],roof=[(1.15,.955),(2.08,1.405),(2.5,1.455),(3.0,1.45),(3.42,1.39),(3.62,1.33),(4.18,1.065)],pil=[(2.54,2.64),(3.44,3.9)],gap=[1.40,2.59,3.38]),
 'suv':dict(L=4.42,W=1.84,ax=.87,wb=2.67,rw=.345,hs=[(0,.78),(.02,.870),(.06,.925),(.14,.960),(.30,.988),(.60,1.025),(1.05,1.080),(1.7,1.09),(3.2,1.12),(3.9,1.15),(4.24,1.12),(4.34,.98),(4.40,.80),(4.42,.64)],roof=[(1.08,1.08),(1.92,1.545),(2.3,1.615),(3.0,1.62),(3.70,1.565),(3.94,1.52),(4.25,1.13)],pil=[(2.44,2.55),(3.42,3.52),(3.82,4.1)],gap=[1.34,2.50,3.36],clad=1,rail=1),
 'suvs':dict(L=4.14,W=1.79,ax=.84,wb=2.56,rw=.335,hs=[(0,.74),(.02,.825),(.06,.880),(.14,.915),(.30,.944),(.56,.980),(1.0,1.035),(1.6,1.045),(3.0,1.085),(3.6,1.12),(3.97,1.08),(4.07,.94),(4.12,.78),(4.14,.62)],roof=[(1.03,1.035),(1.84,1.47),(2.2,1.535),(2.75,1.535),(3.42,1.465),(3.63,1.42),(3.98,1.09)],pil=[(2.32,2.43),(3.22,3.70)],gap=[1.27,2.38,3.16],clad=1),
 'van':dict(L=4.75,W=1.90,ax=.88,wb=2.98,rw=.33,hs=[(0,.62),(.03,.76),(.10,.90),(.22,.98),(.45,1.04),(.85,1.12),(1.5,1.14),(3.0,1.15),(4.60,1.15),(4.70,1.10),(4.74,.80),(4.75,.55)],roof=[(.88,1.125),(1.62,1.70),(2.0,1.815),(2.6,1.845),(4.0,1.835),(4.62,1.80),(4.715,1.15)],pil=[(2.42,4.9)],gap=[1.22,2.38,3.42],cargo=1),
 'vanl':dict(L=5.30,W=2.02,ax=.95,wb=3.35,rw=.345,hs=[(0,.62),(.03,.78),(.10,.96),(.22,1.06),(.45,1.13),(.85,1.24),(1.5,1.27),(3.0,1.28),(5.14,1.28),(5.24,1.22),(5.29,.85),(5.30,.55)],roof=[(.88,1.245),(1.72,1.98),(2.1,2.20),(2.8,2.28),(4.4,2.28),(5.14,2.24),(5.25,1.30)],pil=[(2.42,5.5)],gap=[1.24,2.40,3.62],cargo=1)}
def pchip(x,P):
    """smooth line through points without overshoot"""
    X=np.array([p[0] for p in P],float);Y=np.array([p[1] for p in P],float);h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0:a,b=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])
    x=np.clip(x,X[0],X[-1]);i=np.clip(np.searchsorted(X,x)-1,0,len(h)-1);t=(x-X[i])/h[i];return Y[i]*(1+2*t)*(1-t)**2+h[i]*m[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+h[i]*m[i+1]*t*t*(t-1)
def ball(c,s,n=10,k=6):
    a=np.arange(n)*2*math.pi/n;b=np.linspace(-1,1,k)*math.pi/2;V=np.array([[c[0]+s[0]*math.cos(q)*math.cos(p),c[1]+s[1]*math.cos(q)*math.sin(p),c[2]+s[2]*math.sin(q)] for q in b for p in a]);T=[]
    for j in range(k-1):
        for i in range(n):p,q=j*n+i,j*n+(i+1)%n;T+=[(p,q,q+n),(p,q+n,p+n)]
    return V,np.array(T)
def box(c,s):
    V=np.array([[c[0]+s[0]/2*a,c[1]+s[1]/2*b,c[2]+s[2]/2*d] for a in(-1,1) for b in(-1,1) for d in(-1,1)]);return V,np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])
def lathe(P,c,sy,n=28):
    """profile of (radius, y) turned round the axle"""
    a=np.arange(n)*2*math.pi/n;V=np.array([[c[0]+r*math.cos(q),c[1]+sy*y,c[2]+r*math.sin(q)] for r,y in P for q in a]);T=[]
    for j in range(len(P)-1):
        for i in range(n):p,q=j*n+i,j*n+(i+1)%n;T+=[(p,q,q+n),(p,q+n,p+n)] if sy>0 else [(p,q+n,q),(p,p+n,q+n)]
    return V,np.array(T)
def car(kind,col):
    taxi=kind=='taxi';s=S_['sedan' if taxi else kind];L,W=s['L'],s['W'];R=s['roof'];ends=np.array([0,.012,.03,.06,.10,.15,.22,.30,.40,.52]);g=np.array(s['gap']);keys=[p[0] for p in R]+[q for p in s['pil'] for q in p if q<L-.1]
    X=np.unique(np.round(np.r_[ends,L-ends,np.arange(.62,L-.55,.105),keys,g-.007,g+.007],4));keep=np.ones(len(X),bool)
    for i in range(1,len(X)-1): # no slivers except at the gaps and the ends
        if X[i]-X[i-1]<.03 and not any(abs(X[i]-q)<.009 for q in g) and .5<X[i]<L-.5 and not any(abs(X[i]-q)<1e-6 for q in keys):keep[i]=False
    X=X[keep];n=len(X);hs=pchip(X,s['hs']);zr=np.where((X>=R[0][0])&(X<=R[-1][0]),pchip(X,R),0.);zr=np.maximum(zr,hs);gh=zr-hs;e0=np.minimum(X,L-X)
    w=W/2*pchip(e0,[(0,.70),(.012,.775),(.03,.830),(.06,.878),(.10,.914),(.15,.942),(.22,.965),(.30,.980),(.45,.992),(.7,1.),(3.,1.)]);zb=.185+(.05 if s.get('clad') else 0)+.15*np.clip(1-e0/.45,0,1)**2;bow=.13
    P=np.zeros((n,18,3))
    for i in range(n):
        a,b,h=w[i],zb[i],hs[i];d=h-b;low=[(0,b),(.80*a,b),(.93*a,b+.02),(.975*a,b+min(.09,.2*d)),(.992*a,b+.35*d),(1.*a,b+.55*d),(.992*a,b+.73*d),(.984*a,h-min(.07,.16*d)),(.968*a,h-.026),(.945*a,h-.006),(.915*a,h+.004)]
        c=.045*np.clip(e0[i]/.5,0,1)+.006;hood=[(y*a,h+.004+c*(1-(y/.915)**2)) for y in(.90,.86,.74,.62,.42,.21,0)]
        q=gh[i];yb=.905*a;yt=yb-.20*q/(.46 if q<.6 else .9)*(.72 if s.get('cargo') else 1);z=zr[i];m=lambda t:(yb+(yt-yb)*t,h+q*t)
        green=[(yb,h+.012),(m(.09)[0],h+.055*min(1,q/.12)),(m(.86)[0],h+q*.84),(yt-.022,z-.03*min(1,q/.2)),(yt-.10,z-.002),(.5*yt,z+.012),(0,z+.017)];u=np.clip(q/.05,0,1);u=u*u*(3-2*u)
        P[i,:11]=[(X[i],y,v) for y,v in low];P[i,11:]=[(X[i],y0*(1-u)+y1*u,z0*(1-u)+z1*u) for (y0,z0),(y1,z1) in zip(hood,green)]
        f0,f1=R[0][0],R[2][0];r0,r1=R[-4][0] if len(R)>4 else R[-3][0],R[-1][0];k=(1-np.clip(P[i,11:,1]/(.8*a),0,1)**2);P[i,11:,0]-=bow*k*np.clip((X[i]-f0+.12)/.12,0,1)*np.clip((f1-X[i])/(f1-f0),0,1)*u;P[i,11:,0]+=.06*k*np.clip((X[i]-r0)/(r1-r0),0,1)*u
    m=18;Y=P.copy();Y[...,1]*=-1;V=np.concatenate([P,Y[:,::-1]],1);N=2*m;V[...,0]=L/2-V[...,0];xm=(X[:-1]+X[1:])/2;I=np.arange(n*N).reshape(n,N);out=[];mat=np.full((n-1,N),'carp',dtype=object);sg=lambda j:(j,N-2-j) # the strip between points j and j+1, left and right
    A,B_=R[0][0],R[1][0];wind=(xm>A+.05)&(xm<R[1][0]-.015);rear=(xm>R[-2][0]+.03)&(xm<R[-1][0]-.03);isg=np.array([any(abs(a-(q-.007))<1e-3 and abs(b-(q+.007))<1e-3 for q in g) for a,b in zip(X[:-1],X[1:])])
    side=(xm>A+.20)&(xm<R[-2][0]+.10)&(gh[:-1]>.12)&(gh[1:]>.12);pil=np.zeros(n-1,bool)
    for a,b in s['pil']:pil|=(xm>a)&(xm<b)
    for j in sg(12):mat[:,j]=np.where(side&~pil,'carg',np.where(side&(xm<s['pil'][0][1])|side&(xm<s['pil'][0][1]+.01),'rubberc',mat[:,j]))
    if s.get('cargo'):
        for j in sg(12):mat[side&(xm>s['pil'][0][0]),j]='carp'
    for j in sg(14)+sg(15)+sg(16)+(m-1,N-1):
        if j in(m-1,N-1):continue
        mat[wind|(rear&(not s.get('cargo'))),j]='carg'
    if s.get('cargo'):
        for j in sg(15)+sg(16):mat[rear&(xm>R[-1][0]-.09),j]='carp'
    for j in range(2,10):
        for q in sg(j):mat[isg,q]='rubberc'
    for j in(1,2,3):
        for q in sg(j):
            if s.get('clad'):mat[:,q]='rubberc'
    for j in(6,7):
        for q in sg(j):mat[(xm<.46)&(xm>.02),q]='lampw'
    for j in((7,8) if not s.get('cargo') else(6,7,8)):
        for q in sg(j):mat[(xm>L-(.24 if not s.get('cargo') else .10))&(xm<L-.008),q]='lampr'
    tint=np.tile(np.asarray(col,float),(n*N,1))
    if taxi:
        tint[:]=(.012,.012,.014);J=np.arange(N);jj=np.minimum(J,N-1-J);door=(X>g[0])&(X<g[2]);tint=tint.reshape(n,N,3);tint[np.ix_(door,(jj>=2)&(jj<=10))]=(.80,.46,.02);tint=tint.reshape(-1,3)
    F=[];VV=V.reshape(-1,3)
    a,b=I[:-1],I[1:];a2,b2=np.roll(I,-1,1)[:-1],np.roll(I,-1,1)[1:];tri=np.stack([np.stack([a,b2,b],-1),np.stack([a,a2,b2],-1)],2) # (n-1,N,2,3)
    def add(mt,V,T,C=None,sm=1):V=np.asarray(V,float);F.append((mt,V.astype('f4'),np.asarray(T,'i4'),np.tile((1.,1.,1.),(len(V),1)).astype('f4') if C is None else (np.tile(C,(len(V),1)) if np.ndim(C)==1 else C).astype('f4'),sm))
    for mt in('carp','carg','rubberc','lampw','lampr'):
        T=tri[mat==mt].reshape(-1,3)
        if len(T):u,inv=np.unique(T,return_inverse=True);add(mt,VV[u],inv.reshape(-1,3),tint[u])
    for e,o in((0,1),(n-1,0)):T=[(I[e][0],I[e][k+1],I[e][k]) if o else (I[e][0],I[e][k],I[e][k+1]) for k in range(1,N-1)];u,inv=np.unique(np.array(T),return_inverse=True);add('carp',VV[u],inv.reshape(-1,3),tint[u],0)
    xf,xr=L/2-s['ax'],L/2-s['ax']-s['wb'];rw=s['rw'];wy=W/2
    for x in(xf,xr):
        for sy in(-1,1):
            c=(x,0,rw);q=np.linspace(-.30,math.pi+.30,26);ar=rw+(.075 if s.get('clad') else .055);A_=np.vstack([[x,sy*(wy+.004),rw+.02]]+[[x+ar*math.cos(t),sy*(wy+.004),max(rw+.015+ar*math.sin(t),.17)] for t in q]);T=[(0,k,k+1) if sy<0 else (0,k+1,k) for k in range(1,len(q))];add('rubberc',A_,T,None,0)
            add('rubberc',*lathe([(.62*rw,wy-.20),(.93*rw,wy-.20),(rw,wy-.17),(rw,wy-.005),(.965*rw,wy+.018),(.80*rw,wy+.022),(.70*rw,wy+.014),(.69*rw,wy-.03),(.02,wy-.035)],c,sy));r1=.69*rw
            add('galvp',*lathe([(r1,wy-.02),(r1,wy+.016),(r1*.90,wy+.013),(r1*.88,wy-.02)],c,sy));add('galvp',*lathe([(r1*.26,wy-.03),(r1*.24,wy+.008),(.002,wy+.011)],c,sy,12))
            for k in range(5):
                t=k*2*math.pi/5+.3*x;d=np.array([math.cos(t),0,math.sin(t)]);e=np.array([-math.sin(t),0,math.cos(t)]);a0,a1=r1*.18,r1*.93;h0,h1=.030,.021;Q=np.array([np.array(c)+d*r+e*h_*q_+np.array([0,sy*(wy+y_),0]) for r,h_ in((a0,h0),(a1,h1)) for q_ in(-1,1) for y_ in(-.03,.007)]);add('galvp',Q,[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(1,5,7),(1,7,3)],None,0)
    blk=(.012,.012,.013);h0=float(pchip(np.array([.03]),s['hs'])[0]);add('plastic',*box((L/2+.002,0,h0-.045),(.03,W*.50,.075)),blk,0);add('plastic',*box((L/2-.012,0,.385),(.05,W*.60,.12)),blk,0);add('plastic',*box((L/2+.020,0,.50),(.012,.52,.11)),(.80,.80,.78),0)
    rb=.90 if not s.get('cargo') else .72;add('plastic',*box((-L/2-.006,0,.36),(.04,W*.56,.12)),blk,0);add('plastic',*box((-L/2+(.055 if not s.get('cargo') else .02)-.02,0,.73 if not s.get('cargo') else .66),(.05,.52,.11)),(.80,.80,.78),0)
    xm_=L/2-A-.22;hz=float(pchip(np.array([A+.25]),s['hs'])[0])
    for sy in(-1,1):
        V_,T_=ball((xm_,sy*(wy*.985+.085),hz+.10),(.075,.105,.075));add('carp' if not s.get('cargo') else 'plastic',V_,T_,(np.asarray(col,float) if not taxi else np.array([.012,.012,.014])) if not s.get('cargo') else np.array(blk));add('plastic',*box((xm_+.0,sy*(wy*.965),hz+.045),(.05,.09,.03)),blk,0)
        for a_ in(g[1]-.22,g[2]-.22):
            if s.get('cargo') and a_>g[1]:continue
            add('galvp' if not taxi else 'plastic',*box((L/2-a_,sy*(wy*.984+.006),hz-.135),(.17,.030,.026)),None if not taxi else np.array(blk),0)
        if s.get('rail'):
            x0,x1=L/2-R[2][0],L/2-R[-3][0]-.05;zz=float(pchip(np.array([(R[2][0]+R[-3][0])/2]),R)[0]);add('galvp',*box(((x0+x1)/2,sy*(wy*.905-.215),zz-.022),(x0-x1-.25,.03,.028)),None,0)
    if taxi:add('plastic',*box((.05,0,1.52),(.12,.34,.11)),(.15,.75,.25),0)
    return F
def hull(kind,col):
    """the same car with few faces, for the page: body and the glazed part with the roof"""
    taxi=kind=='taxi';s=S_['sedan' if taxi else kind];L,W=s['L'],s['W'];R=s['roof'];wy=W/2;hz=lambda q:float(pchip(np.array([q]),s['hs'])[0]);zc=(.012,.012,.014) if taxi else tuple(col);O=[]
    def strip(rings,top,cols,mat):
        """rings of half outlines (y,z) from the bottom outside to the top, mirrored; the colour of each strip; the ends closed"""
        k=len(rings[0][1])
        for i in range(len(rings)-1):
            x0,a=rings[i];x1,b=rings[i+1]
            for sy in(1,-1):
                for j in range(k-1):
                    if cols[j] is not None:O.append((mat[j],[(x0,sy*a[j][0],a[j][1]),(x0,sy*a[j+1][0],a[j+1][1]),(x1,sy*b[j+1][0],b[j+1][1]),(x1,sy*b[j][0],b[j][1])],cols[j]))
            m,c=top(i);O.append((m,[(x0,a[-1][0],a[-1][1]),(x0,-a[-1][0],a[-1][1]),(x1,-b[-1][0],b[-1][1]),(x1,b[-1][0],b[-1][1])],c))
        for i in(0,-1):
            x,a=rings[i]
            for j in range(k-1):O.append(('carp',[(x,a[j][0],a[j][1]),(x,-a[j][0],a[j][1]),(x,-a[j+1][0],a[j+1][1]),(x,a[j+1][0],a[j+1][1])],zc))
    low=[]
    for q,f in((.02,.72),(.22,.945),(R[0][0],1.),(R[-1][0]-.05,1.),(L-.22,.945),(L-.02,.72)):h=hz(q);low.append((L/2-q,[(wy*f*.95,.21),(wy*f,.30+.25*(h-.2)),(wy*f*.985,h-.07),(wy*f*.93,h+.005)]))
    door=(.80,.46,.02) if taxi else zc;strip(low,lambda i:('carp',zc),[(.02,.02,.021) if s.get('clad') else zc,door if taxi else zc,zc],['carp']*3)
    up=[];tum=.20*(.72 if s.get('cargo') else 1)
    for q in(R[0][0]+.05,R[1][0],R[3][0] if len(R)>5 else R[2][0],R[-2][0],R[-1][0]-.02):z=float(pchip(np.array([q]),R)[0]);h=hz(q);g=max(z-h,.004);yb=.905*wy;yt=yb-tum*g/(.46 if g<.6 else .9);up.append((L/2-q,[(yb,h),(yt+.03*min(1,g/.3),h+g*.86),(yt-.05*min(1,g/.3),z)]))
    gl=(.02,.022,.024);car_=s.get('cargo');n=len(up)
    strip(up,lambda i:('carg',gl) if i==0 or (i==n-2 and not car_) else ('carp',zc),[zc if car_ else gl,zc],['carp' if car_ else 'carg','carp']);G={}
    for m,q,c in O:G.setdefault(m,[]).append((q,c))
    out=[]
    for m,L_ in G.items():
        V=np.array([p for q,_ in L_ for p in q],float);T=np.array([t for i in range(len(L_)) for t in((4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3))]);C=np.array([c for _,c in L_ for _ in range(4)],float);ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1);T=T[ar>1e-4];n_=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);f=((V[T].mean(1)-[0,0,.55])*n_).sum(1)<0;T[f]=T[f][:,::-1];u,inv=np.unique(T,return_inverse=True);out.append((m,V[u],inv.reshape(-1,3),C[u]))
    return out
KINDS={'hatch':['small','hatch','suvs'],'sedan':['sedan','estate'],'suv':['suv','suvs'],'van':['van','vanl'],'taxi':['taxi']}
def choose(kind,c,x,y):
    """which of the shapes stands for a car of the old kind: always the same one at the same place"""
    k=KINDS[kind];h=int(abs(math.sin(x*12.9898+y*78.233)*43758.5453)*997);s=k[h%len(k)]
    if s in('van','vanl'):c=(0,5,0,1,5)[h//7%5]
    return s,(0 if s=='taxi' else c)
if __name__=='__main__':
    if len(sys.argv)<2:
        out={}
        for k in list(S_)+['taxi']:
            for c in(range(10) if k!='taxi' else [0]):
                if k in('van','vanl') and c not in(0,1,5):continue
                F=car(k,CARC[c]);G={}
                for mt,V,T,C,sm in F:G.setdefault((mt,sm),[]).append((V,T,C))
                O=[]
                for (mt,sm),L in G.items():
                    o=0;v,t,q=[],[],[]
                    for V,T,C in L:v.append(V);t.append(T+o);q.append(C);o+=len(V)
                    O.append((mt,np.vstack(v),np.vstack(t),np.vstack(q),sm))
                out[(k,c)]=O
        pickle.dump(out,open(D_+'cars4.pkl','wb'),protocol=4);print(len(out),'cars',sum(len(t) for O in out.values() for _,_,t,_,_ in O),'faces; one has',sum(len(t) for _,_,t,_,_ in out[('hatch',0)]))
