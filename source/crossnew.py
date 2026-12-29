"""the great cross, clad anew.  Each arm ends in a square and turns into an octagon on its way to the core (the double twist of Gaudí's columns); the core is
what six octagons span between them.  White glazed pieces, each cut as a low pyramid, sit in steel frames with open joints; long strips of curved panes run along
the sides; every end is closed by two rows of glazed pieces round a faceted window.  A runner of felt lies where people walk.
build(fine) -> [(material, V, T, colour)];  web() for the page's model;  old(corners of faces) -> faces of the cross as it was;  put() in the scene"""
import numpy as np,math
pi=math.pi;O=np.array([0,0,161.]);LH,WH=6.7,1.62;LD,WD=5.,1.6;LU,WU=5.6,1.62;ZU=165.2
PROF=[(0,.62),(.16,.55),(.35,.50),(.52,.53),(.68,.64),(.80,.84),(.88,1.0),(.94,1.0),(1.,.86)]
K_=1.414/math.cos(.30)*.94*math.cos(pi/4-.30) # width of the old arms: what stands on them keeps its height
A0=1.625                                    # where the arms leave the core
DN=.028                                     # the ground on which the pieces sit lies this much below the old tiles
def _tab(L,W):
    t=np.linspace(0,1,15);r=np.interp(t,[q[0] for q in PROF],[q[1] for q in PROF])*W*K_;x=np.linspace(-.6,L+.6,1441);y=np.interp(x,t*L,r);d=x[1]-x[0];k=np.exp(-.5*(np.arange(-40,41)*d/.055)**2);k/=k.sum();return x,np.convolve(np.pad(y,40,'edge'),k,'valid')
TAB={k:_tab(L,W) for k,(L,W) in dict(h=(LH,WH),d=(LD,WD),u=(LU,WU)).items()}
F0=float(np.interp(A0,*TAB['h']))
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
class Arm:
    def __init__(s,kind,p,d,x0,L):
        s.kind=kind;s.p=np.array(p,float);s.d=np.array(d,float);s.u=np.array([0,0,1.]) if abs(s.d[2])<.5 else np.array([1.,0,0]);s.v=np.cross(s.d,s.u);s.x0,s.L=x0,L;s.sq=.94*L
    def f(s,x):
        y=np.interp(x,*TAB[s.kind])
        if s.kind=='d':y=F0+(y-F0)*ss(A0,A0+.8,np.asarray(x,float))
        return y
    def g(s,x):return s.f(x)*np.tan(pi/8+pi/8*np.clip((np.asarray(x,float)-s.x0)/(s.sq-s.x0),0,1))
    def ax(s,k):c,n=[(1,0),(0,1),(-1,0),(0,-1)][k%4];return s.u*c+s.v*n # outward direction of wide face k
    def wide(s,k,x,q):
        """point on wide face k: x along the arm, q from -1 to 1 across"""
        x,q=np.broadcast_arrays(np.asarray(x,float),np.asarray(q,float));return s.p+x[...,None]*s.d+s.f(x)[...,None]*s.ax(k)+(q*s.g(x))[...,None]*s.ax(k+1)
    def corner(s,k,x,q):
        """point on the face between wide faces k and k+1: q from 0 to 1"""
        x,q=np.broadcast_arrays(np.asarray(x,float),np.asarray(q,float));a=s.wide(k,x,1.);b=s.wide(k+1,x,-1.);return a+(b-a)*q[...,None]
    def ring(s,x,off=0.):
        P=[]
        for k in range(4):
            for q in(-1.,1.):P.append(s.wide(k,x,q))
        P=np.array(P);c=s.p+s.d*x;r=P-c;return c+r*(1+off/np.linalg.norm(r,axis=1,keepdims=True))
class Geo:
    def __init__(s,fine,seed=11):s.f=fine;s.q={};s.r=np.random.default_rng(seed)
    def add(s,m,V,T,C):
        V=np.asarray(V,float).reshape(-1,3);T=np.asarray(T,int).reshape(-1,3);C=np.broadcast_to(np.asarray(C,float),(len(V),3));d=s.q.setdefault(m,[[],[],[],0]);d[0].append(V);d[1].append(T+d[3]);d[2].append(np.array(C));d[3]+=len(V)
    def pieces(s,Q,out,H=.13,gap=.0045,keep=None,tone=1.):
        """glazed pieces: Q (n,4,3) corners on the ground surface, going round; out (3,) or (n,3): which way is outside"""
        Q=np.asarray(Q,float).reshape(-1,4,3);n=len(Q);nr=np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1]);l=np.linalg.norm(nr,axis=1,keepdims=True);ok=l[:,0]>.004
        if keep is not None:ok&=keep
        nr=nr/np.maximum(l,1e-9);sg=(nr*np.broadcast_to(out,(n,3))).sum(1);Q=np.where((sg<0)[:,None,None],Q[:,::-1],Q);nr=np.where((sg<0)[:,None],-nr,nr)
        r=s.r;lift=r.normal(0,.0007,n);tilt=r.normal(0,.0085,(n,2));k=r.random((n,3));col=(1+.045*(k[:,:1]-.5)*2)*np.where(k[:,1:2]>.95,[[.97,.945,.89]],np.where(k[:,1:2]<.05,[[.94,.965,.98]],[[1.,1.,1.]]))*tone # drawn for all, so that the page gets the same ones
        Q,nr,lift,tilt,col=Q[ok],nr[ok],lift[ok],tilt[ok],col[ok];n=len(Q)
        if not n:return
        c=Q.mean(1);e=np.linalg.norm(Q-np.roll(Q,-1,1),axis=2);a,b=(e[:,0]+e[:,2])/2,(e[:,1]+e[:,3])/2;h=H*np.minimum(np.minimum(a,b),.34);h=np.minimum(h,.040)
        if not s.f:
            V=np.concatenate([Q,(c+nr*(h+lift)[:,None])[:,None]],1);T=np.array([(k_,(k_+1)%4,4) for k_ in range(4)]);s.add('glaze',V,T[None]+np.arange(n)[:,None,None]*5,np.repeat(col,5,0));return
        # fine: eight corners at the foot, eight at the tip: the ridges are planed off 4 mm wide, the foot goes 13 mm down into the joint
        B=[]
        for k_ in range(4):
            P0,P1=Q[:,k_],Q[:,(k_+1)%4];w=P1-P0;L=np.linalg.norm(w,axis=1,keepdims=True);w=w/L;inn=np.cross(nr,w) # into the piece
            for t in(1,-1):B.append((P0 if t==1 else P1)+w*t*(gap+.0032)+inn*gap)
        B=np.stack(B,1);tip=c[:,None]+(B-c[:,None])*(.0095/np.maximum(np.minimum(a,b)/2,.02))[:,None,None]
        dx=(B-c[:,None]);u=Q[:,1]-Q[:,0];u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(nr,u);z=lift[:,None]+(dx*u[:,None]).sum(2)*tilt[:,:1]+(dx*v[:,None]).sum(2)*tilt[:,1:]
        B0=B+nr[:,None]*z[...,None];tp=tip+nr[:,None]*(h+lift)[:,None,None];lo=B0-nr[:,None]*.013;V=np.concatenate([B0,tp,lo],1);T=[]
        for k_ in range(8):j=(k_+1)%8;T+=[(k_,j,8+j),(k_,8+j,8+k_),(16+k_,16+j,j),(16+k_,j,k_)]
        T+=[(8,8+k_,9+k_) for k_ in range(1,7)];T=np.array(T);s.add('glaze',V,T[None]+np.arange(n)[:,None,None]*24,np.repeat(col,24,0))
    def bars(s,m,A,B,w,h,up,col=1.):
        """flat bars from A to B, w wide, h high along 'up'"""
        A=np.asarray(A,float).reshape(-1,3);B=np.asarray(B,float).reshape(-1,3);n=len(A);up=np.broadcast_to(np.asarray(up,float),(n,3));d=B-A;d=d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);y=up-d*(up*d).sum(1,keepdims=True);y=y/np.maximum(np.linalg.norm(y,axis=1,keepdims=True),1e-9);x=np.cross(d,y)
        b=min(.004,h/3) if s.f else 0.;R=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2-b),(w/2-b,h/2),(-w/2+b,h/2),(-w/2,h/2-b)] if s.f else [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];k=len(R);R=np.array(R)
        V=np.concatenate([P[:,None]+x[:,None]*R[None,:,:1]+y[:,None]*R[None,:,1:] for P in(A,B)],1);T=[]
        for i in range(k):
            j=(i+1)%k
            if i==0 and not s.f:continue # the page never sees the back of a bar
            T+=[(i,j,k+j),(i,k+j,k+i)]
        T+=[(0,i+1,i) for i in range(1,k-1)]+[(k,k+i,k+i+1) for i in range(1,k-1)];T=np.array(T);f=np.cross(V[0,T[0,1]]-V[0,T[0,0]],V[0,T[0,2]]-V[0,T[0,0]]);ctr=V[0].mean(0)
        if (f*(V[0,T[0]].mean(0)-ctr)).sum()<0:T=T[:,::-1]
        s.add(m,V,T[None]+np.arange(n)[:,None,None]*2*k,np.repeat(np.broadcast_to(np.asarray(col,float),(n,3)),2*k,0))
    def sheet(s,m,G,out,col):
        nu,nv=G.shape[:2];I=np.arange(nu*nv).reshape(nu,nv);a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);P=G.reshape(-1,3);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]).sum(0)
        if (f*np.asarray(out)).sum()<0:T=T[:,::-1]
        s.add(m,P,T,col)
    def bolts(s,P,N,r=.013,h=.011):
        P=np.asarray(P,float).reshape(-1,3);N=np.broadcast_to(np.asarray(N,float),P.shape);k=6 if s.f else 4;a=np.arange(k)*2*pi/k
        for p,n in zip(P,N):
            n=n/np.linalg.norm(n);u=np.cross(n,[.31,.52,.79]);u/=np.linalg.norm(u);v=np.cross(n,u);t=s.r.uniform(0,1);q=(np.cos(a+t)[:,None]*u+np.sin(a+t)[:,None]*v)*r;V=np.vstack([p+q,p+q+n*h]);T=[(i,(i+1)%k,k+(i+1)%k) for i in range(k)]+[(i,k+(i+1)%k,k+i) for i in range(k)]+[(k,k+i,k+i+1) for i in range(1,k-1)];s.add('inox',V,T,1.)
def lerp(a,b,t):return a+(b-a)*t
def cells(P,xs,qs):
    """corners of the pieces between the lines xs (along) and qs (across) of a surface P(x,q); qs may be a function of x"""
    q=qs if callable(qs) else(lambda x:np.asarray(qs,float));R=[]
    for a,b in zip(xs[:-1],xs[1:]):
        qa,qb=q(a),q(b);A=P(np.full(len(qa),a),qa);B=P(np.full(len(qb),b),qb)
        for i in range(len(qa)-1):R.append([A[i],B[i],B[i+1],A[i+1]])
    return np.array(R)
def arm(G,a,cuts,walk=None,missing=0):
    """cladding of one arm between the ring frames at 'cuts'"""
    r=G.r;xs=np.linspace(a.x0,a.L,13 if not G.f else 40)
    # the ground the pieces sit on, a little lower still
    n=len(xs);core=np.array([a.ring(x,-DN-.014-.040*float(np.exp(-((x-a.sq)/.55)**2)+.25)) for x in xs]);T=[]
    for i in range(n-1):
        for k in range(8):j=(k+1)%8;T+=[(i*8+k,(i+1)*8+j,(i+1)*8+k),(i*8+k,i*8+j,(i+1)*8+j)]
    T=np.array(T);P_=core.reshape(-1,3);f_=np.cross(P_[T[:,1]]-P_[T[:,0]],P_[T[:,2]]-P_[T[:,0]]);m_=P_[T].mean(1)-a.p;m_=m_-(m_@a.d)[:,None]*a.d;T=np.where(((f_*m_).sum(1)<0)[:,None],T[:,::-1],T)
    G.add('back',P_,T,1.)
    grounded=lambda P,nn:(lambda x,q:P(x,q)-np.asarray(nn)*DN)
    for c0,c1 in zip(cuts[:-1],cuts[1:]):
        m=(c0+c1)/2;e=.030;x0,x1=c0+e,c1-e;gm=float(a.g(m));rim=c0>=a.sq-.05;nr=max(1,round((x1-x0)/.262));xr=np.linspace(x0,x1,nr+1);miss=lambda k:None
        for k in range(4):
            nn=a.ax(k);P=grounded(lambda x,q,k=k:a.wide(k,x,q),nn);top=walk is not None and nn[2]>.9;edge=lambda x:1-.012/np.maximum(a.g(x),.05)
            if rim or top: # glazed all across
                nc=max(2,2*round(gm/.27));Q=cells(P,xr,lambda x:np.linspace(-1,1,nc+1)*edge(x));G.pieces(Q,nn)
            else:
                gw=.37;nc=max(1,round(gm*(1-gw)/.262)) # share of the width that is glass
                for sg in(-1,1):Q=cells(P,xr,lambda x:sg*np.linspace(gw+.020/a.g(x),edge(x),nc+1));kp=np.ones(len(Q),bool);G.pieces(Q,nn,keep=kp)
                strip(G,a,k,x0-.010,x1+.010,gw)
        for k in range(4):
            nn=a.ax(k)+a.ax(k+1);nn=nn/np.linalg.norm(nn);w=lambda x:math.sqrt(2)*(a.f(x)-a.g(x));P=grounded(lambda x,q,k=k:a.corner(k,x,q),nn);wm=float(w(m))
            if wm<.10:continue
            nc=max(1,round(wm/.262));lim=[x for x in xr if w(x)>.085]
            if len(lim)>1:G.pieces(cells(P,np.array(lim),lambda x:np.linspace(0,1,nc+1)*(1-2*.012/w(x))+.012/w(x)),nn)
        # steel along the edges, where the pieces of two faces meet
        for k in range(4):
            for q in(-1.,1.):
                xe=np.linspace(x0,x1,(4 if not G.f else 9));E=a.wide(k,xe,q);nn=a.ax(k)*1.+q*a.ax(k+1)*(1 if a.g(m)/a.f(m)>.9 else .42);nn=nn/np.linalg.norm(nn)
                if q==1. and a.g(m)/a.f(m)>.985:continue # one bar is enough where two edges have become one
                G.bars('inox',E[:-1]-nn*.030,E[1:]-nn*.030,.026,.05,nn)
    for i,c in enumerate(cuts): # ring frames; the first one is the joint of the piece and has bolts
        big=i==0;w,h=(.10,.050) if big else(.058,.040);R=a.ring(c+(.05 if big else -.029 if i==len(cuts)-1 else 0.),-.018 if not big else -.012);A,B=R,np.roll(R,-1,0);mid=(A+B)/2-(a.p+a.d*c);mid-=a.d*(mid@a.d)[:,None];up=mid/np.linalg.norm(mid,axis=1,keepdims=True);ln=np.linalg.norm(B-A,axis=1);k=ln>.03;d=(B-A)/np.maximum(ln,1e-6)[:,None]
        G.bars('inox',(A-d*.012)[k],(B+d*.012)[k],w,h,up[k])
        if big:
            for p,q,u_,l in zip(A,B,up,ln):
                nb=max(2,int(l/.21));t=(np.arange(nb)+.5)/nb;G.bolts(p+(q-p)*t[:,None]+u_*h/2,u_)
    if walk:runner(G,a,*walk)
def strip(G,a,k,x0,x1,gw):
    """curved panes between slender bars, along the middle of a wide face"""
    nn=a.ax(k);n=max(1,round((x1-x0)/.62));xs=np.linspace(x0,x1,n+1);r=G.r;m=9 if G.f else 5;L=6 if G.f else 2
    for i in range(n):
        x=np.linspace(xs[i]+.016,xs[i+1]-.016,L);q=np.linspace(-1,1,m);X,Q=np.meshgrid(x,q,indexing='ij');hw=gw*a.g(X);b=.115*hw*(1-Q**2)-.030;t=r.normal(0,.0045,2);S=a.wide(k,X,Q*(gw-.016/a.g(X)))+nn*(b+(X-x.mean())*t[0]+Q*hw*t[1])[...,None];v=r.uniform(.86,1.12);G.sheet('pane',S,nn,(v,v*r.uniform(.985,1.01),v*r.uniform(.97,1.02)))
    mm=np.linspace(-1,1,13 if G.f else 5)
    for x in xs: # glazing bars follow the bulge
        hw=gw*float(a.g(x));P=a.wide(k,np.full(len(mm),x),mm*gw)+nn*(.115*hw*(1-mm**2)-.026)[:,None];G.bars('inox',P[:-1],P[1:],.034,.026,nn)
    for sg in(-1,1):
        xe=np.linspace(x0,x1,3 if not G.f else 9);P=a.wide(k,xe,np.full(len(xe),sg*(gw+.004)))-nn*.022;G.bars('inox',P[:-1],P[1:],.036,.044,nn)
def facets(G,c,n,P,rise,bars=True,rows=2,cols=3):
    """a faceted window: outline P (m,3) round its centre c, looking along n, rising towards the middle"""
    m=len(P);tip=c+n*rise;r=G.r
    for i in range(m):
        A,B=P[i],P[(i+1)%m];lv=np.linspace(0,1,rows+1)
        for j in range(rows):
            a0,b0=lerp(A,tip,lv[j]),lerp(B,tip,lv[j]);a1,b1=lerp(A,tip,lv[j+1]),lerp(B,tip,lv[j+1]);nc=max(1,round(cols*(1-lv[j])))if j<rows-1 else 1
            for k in range(nc):
                q=[lerp(a0,b0,k/nc),lerp(a0,b0,(k+1)/nc),lerp(a1,b1,(k+1)/nc),lerp(a1,b1,k/nc)];q=np.array(q);u=q[1]-q[0];w=np.cross(n,u);w/=np.linalg.norm(w);t=r.normal(0,.004,2);z=((q-q.mean(0))@w)*t[0]+((q-q.mean(0))@(u/np.linalg.norm(u)))*t[1];q=q+n*z[:,None];v=r.uniform(.86,1.12);G.add('pane',q,[(0,1,2),(0,2,3)] if np.cross(q[1]-q[0],q[2]-q[0])@n>0 else [(0,2,1),(0,3,2)],(v,v,v*r.uniform(.97,1.02)))
                if bars and k:G.bars('inox',[lerp(a0,b0,k/nc)+n*.004],[lerp(a1,b1,k/nc)+n*.004],.028,.024,n)
            if bars and j:G.bars('inox',[a0+n*.004],[b0+n*.004],.028,.024,n)
        if bars:G.bars('inox',[A+n*.006],[tip+n*.006],.040,.030,n);G.bars('inox',[A],[B],.050,.050,n)
    if bars:
        k=8;u=np.cross(n,[.3,.5,.8]);u/=np.linalg.norm(u);v=np.cross(n,u);a=np.arange(k)*2*pi/k;R=(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v);V=np.vstack([tip+R*.085-n*.010,tip+R*.085+n*.020,tip+R*.045+n*.034]);T=[]
        for i in range(2):
            for j in range(k):l=(j+1)%k;T+=[(i*k+j,i*k+l,(i+1)*k+l),(i*k+j,(i+1)*k+l,(i+1)*k+j)]
        T+=[(2*k,2*k+j,2*k+j+1) for j in range(1,k-1)];G.add('inox',V,T,1.)
def cap(G,a,glass=True):
    """the square end of an arm"""
    n=a.d;c=a.p+n*a.L;f=float(a.f(a.L));u,v=a.ax(0),a.ax(1);sq=lambda h:np.array([c+u*x*h+v*y*h for x,y in((1,-1),(1,1),(-1,1),(-1,-1))])
    s0=f-.036;w=.285;hs=[s0,s0-w,s0-2*w];G.sheet('back',np.array([[c+u*i*f+v*j*f-n*(DN+.014) for j in(-1,1)] for i in(-1,1)]),n,1.)
    for lv in range(2):
        A,B=sq(hs[lv]),sq(hs[lv+1]);nc=round(2*hs[lv]/.285)
        for k in range(4):
            p,q,r_,t=A[k],A[(k+1)%4],B[(k+1)%4],B[k];ts=np.linspace(0,1,nc+1);G.pieces([[lerp(p,q,ts[i]),lerp(p,q,ts[i+1]),lerp(t,r_,ts[i+1]),lerp(t,r_,ts[i])] for i in range(nc)],n)
    R=sq(f-.016);G.bars('inox',R-n*.004,np.roll(R,-1,0)-n*.004,.040,.05,n)
    if glass:facets(G,c-n*.012,n,sq(s0-2*w-.032),.21,rows=2,cols=3)
def core(G,dirs):
    f,g,a=F0,F0*math.tan(pi/8),A0;E=np.eye(3);kn=lambda nn:nn/np.linalg.norm(nn)
    for i in range(3): # strips between two arms
        for j in range(i+1,3):
            k=3-i-j
            for si in(-1,1):
                for sj in(-1,1):
                    n=kn(E[i]*si+E[j]*sj);p=lambda s,t:O+E[i]*si*lerp(a,f,s)+E[j]*sj*lerp(f,a,s)+E[k]*t*g;e=.055/(math.sqrt(2)*(a-f));xs=np.linspace(e,1-e,4);ys=np.linspace(-1,1,4)*(1-.022/g);G.pieces([[p(xs[x],ys[y])-n*DN,p(xs[x+1],ys[y])-n*DN,p(xs[x+1],ys[y+1])-n*DN,p(xs[x],ys[y+1])-n*DN] for x in range(3) for y in range(3)],n);G.sheet('back',np.array([[p(s,t)-n*(DN+.014) for t in(-1,1)] for s in(0,1)]),n,1.)
                    for t in(-1,1):G.bars('inox',[p(0,t)-n*.022],[p(1,t)-n*.022],.030,.046,n)
    for s in np.array(np.meshgrid((-1,1),(-1,1),(-1,1))).reshape(3,-1).T: # and the corners between three
        n=kn(s*1.);P=O+np.array([(a,g,f),(a,f,g),(f,a,g),(g,a,f),(g,f,a),(f,g,a)])*s;c=P.mean(0);R0=c+(P-c)*(1-.030/.72);R1=c+(P-c)*.56
        for k in range(6):
            A,B,C,D=R0[k],R0[(k+1)%6],R1[(k+1)%6],R1[k];t=np.linspace(0,1,4);G.pieces([[lerp(A,B,t[i])-n*DN,lerp(A,B,t[i+1])-n*DN,lerp(D,C,t[i+1])-n*DN,lerp(D,C,t[i])-n*DN] for i in range(3)],n)
        G.add('back',np.vstack([c-n*(DN+.014),P-n*(DN+.014)]),[(0,1+k,1+(k+1)%6) if np.cross(P[0]-c,P[1]-c)@n>0 else (0,1+(k+1)%6,1+k) for k in range(6)],1.)
        facets(G,c-n*.012,n,c+(P-c)*.525-n*.012,.075,rows=1,cols=1)
def runner(G,a,x0,x1,w):
    """felt laid out for the boots: it follows the arm, and has seen some use"""
    r=G.r;nx,ny=(90,26) if G.f else (12,3);X,Q=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(-1,1,ny),indexing='ij');p=r.uniform(0,6.28,6);wob=.012*np.sin(X*3.1+p[0])+.010*np.sin(X*7.3+p[1]);Y=Q*w/2*(1+.012*np.sin(X*5+p[2]))+wob
    z=a.p[2]+a.f(X)+.021;z=z-np.maximum(np.abs(Y)-a.g(X),0)*.9 # where the arm is narrower than the runner its sides hang down
    ed=np.minimum(X-x0,x1-X);z=z+.0035*np.sin(X*21+p[3]+2*np.sin(Y*6+p[4]))*(np.abs(Q)>.55)+(.020*np.exp(-ed/.05)*(1+.8*np.sin(Y*9+p[5])) if G.f else 0.)
    S=a.p+X[...,None]*a.d+Y[...,None]*a.v;S[...,2]=z;G.sheet('runner',S,(0,0,1),(1,1,1))
def neck(G):
    """the foot of the cross on the stone: a square neck, glazed like the rest"""
    lv=[(154.02,1.697),(154.35,1.62),(154.70,1.545),(155.05,1.475),(155.40,1.414),(155.75,1.395),(156.02,1.385)];f=lambda z:np.interp(z,[q[0] for q in lv],[q[1] for q in lv]);u=[np.array(q,float) for q in((1,0,0),(0,1,0),(-1,0,0),(0,-1,0))]
    for k in range(4):
        n,t=u[k],u[(k+1)%4];P=lambda z,q:np.array([0,0,1.])*np.asarray(z)[...,None]+n*f(z)[...,None]+t*(np.asarray(q)*f(z))[...,None];zs=np.linspace(154.03,156.0,8);G.pieces(cells(P,zs,lambda z:np.linspace(-1,1,11)*(1-.014/f(z))),n);E=P(np.array([q[0] for q in lv]),np.ones(len(lv)));e=(n+t)/math.sqrt(2);G.bars('inox',E[:-1]-e*.010,E[1:]-e*.010,.030,.04,e)
        S=P(np.array([[154.02]*2,[155.2]*2,[156.02]*2]),np.array([[-1.,1.]]*3));G.sheet('back',S-n*.016,n,1.)
def stub(G):
    """what the last piece will stand on: an octagonal steel collar with stiffeners under its flange"""
    z0,z1=O[2]+A0,163.70;R=lambda f,z:np.array([(f*math.cos(q)/math.cos(pi/8),f*math.sin(q)/math.cos(pi/8),z) for q in pi/8+np.arange(8)*pi/4]);A,B=R(1.02,z0-.03),R(1.02,z1);V=np.vstack([A,B]);T=[]
    for k in range(8):j=(k+1)%8;T+=[(k,j,8+j),(k,8+j,8+k)]
    G.add('primer',V,T,1.);f=F0
    P,Q=R(f-.05,z0-.004),R(1.0,z0-.004);T=[]
    for k in range(8):j=(k+1)%8;T+=[(k,j,8+j),(k,8+j,8+k)]
    G.add('primer',np.vstack([P,Q]),T,.92);G.bars('primer',P,np.roll(P,-1,0),.05,.05,(0,0,1))
    for k in range(8): # stiffeners: three-cornered plates, with a hole's worth cut off the inner corner
        a=pi/8+k*pi/4
        for da,ro in((0.,1.02/math.cos(pi/8)),(pi/8,1.02)):
            q=a+da;n=np.array([math.cos(q),math.sin(q),0]);t=np.array([-n[1],n[0],0])*.008;L=[(ro-.01,z1-.42),(ro+.03,z1-.42),(ro+.30-.0*da,z1-.05),(ro+.30-.0*da,z1-.004),(ro-.01,z1-.004)];V=np.array([n*x+np.array([0,0,z])+t*e for e in(-1,1) for x,z in L]);m=len(L);T=[(0,i,i+1) for i in range(1,m-1)]+[(m,m+i+1,m+i) for i in range(1,m-1)]
            for i in range(m):j=(i+1)%m;T+=[(i,m+j,j),(i,m+i,m+j)]
            T=np.array(T);c=V.mean(0);fc=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);T=np.where((((V[T].mean(1)-c)*fc).sum(1)<0)[:,None],T[:,::-1],T);G.add('primer',V,T,1.)
    for z in(163.05,):P=R(1.022,z);G.bars('primer',P,np.roll(P,-1,0),.012,.010,R(1.,0)*0+(P+np.roll(P,-1,0))/2*np.array([1,1,0]),.9) # a weld all round
def eyes(G,a):
    """lifting eyes on the shoulders of an arm: how it came up here"""
    for sg in(-1,1):
        x=5.35;n=np.array([-.55,0,.835]);c=a.p+a.d*x+a.v*sg*1.05;fz=float(a.f(x));base=a.p+a.d*x+a.v*sg*min(1.05,float(a.g(x))-.12)+np.array([0,0,fz-.02]);k=14 if G.f else 7;t=a.d;w=.075;L=[(-w,0),(w,0)]+[(w*math.cos(q),.13+w*math.sin(q)) for q in np.linspace(0,pi,k)];V=np.array([base+t*p+np.array([0,0,1.])*z+a.v*e*.011 for e in(-1,1) for p,z in L]);m=len(L);T=[(0,i,i+1) for i in range(1,m-1)]+[(m,m+i+1,m+i) for i in range(1,m-1)]
        for i in range(m):j=(i+1)%m;T+=[(i,m+j,j),(i,m+i,m+j)]
        T=np.array(T);cc=V.mean(0);fc=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);T=np.where((((V[T].mean(1)-cc)*fc).sum(1)<0)[:,None],T[:,::-1],T);G.add('inox',V,T,1.)
        for e in(-1,1):
            q=np.arange(12)*2*pi/12;V=[base+t*.030*math.cos(z)+np.array([0,0,.13+.030*math.sin(z)])+a.v*e*.0118 for z in q];f=np.cross(V[1]-V[0],V[2]-V[0])@(a.v*e);G.add('hole',V,[(0,i,i+1) if f>0 else (0,i+1,i) for i in range(1,11)],1.)
        G.bars('inox',[base-t*.13+np.array([0,0,.004])],[base+t*.13+np.array([0,0,.004])],.16,.030,(0,0,1))
def arms():
    H=[Arm('h',O,d,A0,LH) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))];return H,Arm('d',O,(0,0,-1),A0,LD),Arm('u',(0,0,ZU),(0,0,1),0.,LU)
def build(fine=True):
    G=Geo(fine);H,D,U=arms();ch=[A0,3.02,4.46,.94*LH-.02,LH]
    for i,a in enumerate(H):arm(G,a,ch,walk=(1.80,6.42 if i==0 else 5.02,.92));cap(G,a);eyes(G,a)
    arm(G,D,[A0,2.75,3.85,.94*LD-.02,LD]);arm(G,U,[0.,1.32,2.55,3.80,.94*LU-.02,LU]);cap(G,U);core(G,None);neck(G);stub(G)
    return [(m,np.vstack(v),np.vstack(t),np.vstack(c)) for m,(v,t,c,_) in G.q.items()]
def rails():
    """how high the tiles are under the posts of the rail, and which way is up there"""
    a=arms()[0][0];A=.82;R={}
    for x in(2.0,3.6,4.0,5.0,6.1):
        f,g=float(a.f(x)),float(a.g(x));df,dg=(float(a.f(x+.01))-f)/.01,(float(a.g(x+.01))-g)/.01
        if A<=g:z,n=f,np.array([-df,0.,1.])
        else:z,n=f+g-A,np.array([-(df+dg)/2*1.0,.7071,.7071])
        R[x]=(161+z+.004,tuple(n/np.linalg.norm(n)))
    return R
def rail_():
    import rail
    R=rails()
    for P in(rail.P1,rail.P2):
        for x in list(P):P[x]=(R[x][0],P[x][1],R[x][1])
    return rail
def old(A):
    """faces of the cross as it was, with its rail"""
    A=np.asarray(A,float);r=np.abs(A[...,:2]).max(-1);z=A[...,2];return ((r<7.1)&(z>158.95)&(z<163.695)).all(1)|((r<2.35)&(z>153.98)&(z<=163.695)&~((r>1.0)&(z<154.0))).all(1)
def oldup(A):A=np.asarray(A,float);return ((np.abs(A[...,:2]).max(-1)<2.1)&(A[...,2]>165.19)&(A[...,2]<170.95)).all(1)
FLAT=dict(glaze=(.74,.725,.685),pane=(.055,.062,.066),inox=(.60,.59,.56),back=(.13,.125,.115),runner=(.105,.105,.098),primer=(.58,.565,.53),hole=(.01,.01,.01))
def railparts():
    """the rail of the page's cross in two: its ropes and posts as thin bars (corners, triangles, colours, bones, directions, thickness), and the plates they stand on: [(material,V,T)]"""
    import lattice,geo2;rl=rail_();real=rl.tubes;L=[];P,T,M,Q=[],[],[],[];o=0;tone=(26<<3)|5
    def only(m,a,b,r,n,**k): # the ropes are kept as lines
        if m=='cable':L.append((np.vstack([a,np.asarray(b)[-1:]]),r))
        else:real(m,a,b,r,n,**k)
    R={};ropes=[]
    try:
        rl.tubes=only;geo2.reset(5)
        for k in range(4):
            geo2.BUF.clear();L.clear();rl.parts(k!=0,True);X=geo2.rz(k*math.pi/2);ropes+=[(p@X.T,r) for p,r in L]
            for (g,m,q),b in geo2.BUF.items():v,t=np.concatenate(b['V']),np.concatenate(b['T']);P.append(v@X.T);T.append(t+o);M+=[m]*len(v);Q.append(np.tile((138,140,141,tone),(len(v),1)));o+=len(v)
    finally:rl.tubes=real;geo2.reset()
    P,T,Q,M=np.vstack(P),np.vstack(T),np.vstack(Q).astype('u1'),np.array(M,'U20');k,(e,t,q,b,n,r),_=lattice.bars(P,T,Q,None,None,M);plates=[(m,P[u],i.reshape(-1,3)) for m in np.unique(M[T[~k][:,0]]) for u,i in [np.unique(T[~k&(M[T[:,0]]==m)],return_inverse=True)]]
    E_,T_,Q_,N_,R_=[e],[t],[q],[n],[r];o=len(e);c=4
    for p,h in ropes:
        d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(u,d);a=np.arange(c)*2*math.pi/c+.4;nn=np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None];V=(p[:,None]+nn*h).reshape(-1,3);g=np.arange((len(p)-1)*c).reshape(-1,c);n1=np.roll(g,-1,1);f=np.concatenate([np.stack([g,n1,n1+c],-1),np.stack([g,n1+c,g+c],-1)]).reshape(-1,3);z=np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]]);f=f if z@nn.reshape(-1,3)[f[0]].sum(0)>0 else f[:,::-1]
        E_.append(V);T_.append(f+o);Q_.append(np.tile((48,47,46,tone),(len(V),1)).astype(q.dtype));N_.append((nn.reshape(-1,3)*127).round().astype('i1'));R_.append(np.full(len(V),h*c*math.sin(math.pi/c)/math.pi));o+=len(V)
    return (np.vstack(E_),np.vstack(T_),np.vstack(Q_),np.zeros(o,'i8'),np.vstack(N_),np.concatenate(R_)),plates
def web():
    from web7 import vn
    V,T,C,N,M=[],[],[],[],[];o=0
    for m,v,t,c in build(False):q=v[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);V.append(q);T.append(f+o);C.append((c*np.array(FLAT[m]))[t].reshape(-1,3).clip(.005,.9));N.append(vn(q,f) if m not in('runner',) else vn(v,t)[t].reshape(-1,3));M+=['cr_'+m]*len(q);o+=len(q)
    for m,v,t in railparts()[1]:q=np.asarray(v,float)[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);V.append(q);T.append(f+o);C.append(np.tile(dict(galv=(.36,.37,.375)).get(m,(.03,.03,.03)),(len(q),1)));N.append(vn(q,f));M+=['cr_'+m]*len(q);o+=len(q)
    V,T,C,N=(np.vstack(x) for x in(V,T,C,N));return V,T,C,N,np.zeros(len(V)),np.array(M)
def materials():
    from mats import reg,lin,surf
    @reg('glaze')
    def _(g,n):
        # white glaze, new from the kiln: under a clear skin of glass that mirrors the sky; each piece sits a hair out of true, so that some of them catch the sun; a little dust where it can lie
        P=g.pos();ge=g.n('ShaderNodeNewGeometry').outputs;w=g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(ge['Random Per Island'],713.)},noise_dimensions='1D').outputs['Color'];v=g.sep(w);nz=g.sep(ge['Normal'])[2]
        c=g.mix(v[0],lin('EDEBE4'),lin('F6F4EE'));c=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY');run=g.noise(g.vm('MULTIPLY',P,(7.,7.,.45)),1.,6,.62);old_=g.noise(P,.55,5);c=g.mix(g.mul(g.rng(run,.54,.78),g.rng(old_,.42,.66,0.,.16)),c,lin('BDB6A8'))
        dust=g.mul(g.rng(nz,.45,.98),g.rng(g.noise(P,3.2,6,.66),.44,.74,.0,.20));c=g.mix(dust,c,lin('CFC6B4'));sp=g.rng(g.noise(P,38.,3,.7),.74,.78,0.,.22);c=g.mix(g.mul(sp,v[1]),c,lin('A59B89'))
        wave=g.add(g.mul(g.noise(P,2.2,2),.0016),g.mul(g.noise(P,15.,2),.00011));tip=g.n('ShaderNodeVectorMath',{0:g.vm('ADD',g.bump(wave,1.,1.),g.vm('MULTIPLY',g.vm('SUBTRACT',w,(.5,.5,.5)),(.030,.030,.030)))},operation='NORMALIZE').outputs[0]
        g.set(Base_Color=c,Roughness=g.add(g.rng(v[2],0.,1.,.16,.30),g.mul(dust,.8)),Coat_Weight=g.rng(dust,0.,.30,1.,.6),Coat_Roughness=.012,Coat_IOR=1.66,Normal=tip);g.b.inputs['Coat Normal'].default_value=(0,0,0);g.L.new(tip,g.b.inputs['Coat Normal'])
    @reg('pane')
    def _(g,n):
        # three sheets bent and glued together: the sky and the roofs, clear, on the outside; a pale room with its steel behind
        P=g.pos();b=g.bump(g.add(g.mul(g.noise(P,1.1,2),.0021),g.mul(g.noise(P,5.,2),.00016)),1.,1.);T=g.sep(g.attr('tint').outputs[0])[0];s=g.sep(P)
        room=g.mix(g.rng(g.noise(P,.55,2),.35,.68),(.040,.041,.041),(.092,.090,.084));rib=g.m('MINIMUM',g.m('PINGPONG',g.add(s[0],s[1]),.62),g.m('PINGPONG',g.add(s[2],.31),.93));room=g.mix(g.rng(rib,.035,.055,1.,0.),room,(.21,.205,.19));room=g.n('ShaderNodeVectorMath',{0:room,'Scale':T},operation='SCALE').outputs[0]
        dust=g.rng(g.noise(g.vm('MULTIPLY',P,(5.,5.,.6)),1.,6,.62),.55,.85,0.,.07);d=g.n('ShaderNodeBsdfDiffuse',{0:g.mix(dust,room,(.42,.40,.36))}).outputs[0];gl=g.n('ShaderNodeBsdfGlossy',{'Color':(.86,.91,.93,1),'Roughness':g.add(.004,g.mul(dust,.12)),'Normal':b}).outputs[0];f=g.n('ShaderNodeFresnel',{'IOR':1.6,'Normal':b}).outputs[0]
        surf(g,g.n('ShaderNodeMixShader',{0:g.m('MINIMUM',g.add(g.mul(f,.93),.16),1.),1:d,2:gl}).outputs[0])
    @reg('inox')
    def _(g,n):
        # the thin frames between the pieces: aluminium, painted a pale grey, clean
        P=g.pos();s=g.noise(P,1.7,4);c=g.mix(g.rng(s,.35,.70),lin('D6D4CD'),lin('C9C6BE'));dust=g.mul(g.rng(g.sep(g.nrm())[2],.5,1.),.18);c=g.mix(dust,c,lin('BDB2A0'));g.set(Base_Color=c,Metallic=0.,Roughness=g.add(.34,g.mul(dust,.6)),Coat_Weight=.35,Coat_Roughness=.12)
    @reg('back')
    def _(g,n):P=g.pos();g.set(Base_Color=g.mix(g.rng(g.noise(P,6.,5),.35,.7),(.045,.043,.040),(.115,.108,.096)),Roughness=.9)
    @reg('hole')
    def _(g,n):g.set(Base_Color=(.006,.006,.006,1),Roughness=1.)
    @reg('runner')
    def _(g,n):
        # needle felt, grey, trodden: stone dust in the prints of boots
        P=g.pos();v=g.n('ShaderNodeTexVoronoi',{'Vector':g.vm('MULTIPLY',P,(1.,1.,.1)),'Scale':5.2,'Randomness':.85},feature='SMOOTH_F1').outputs['Distance'];pr=g.mul(g.rng(v,.42,.30),g.rng(g.noise(P,2.1,4),.40,.62));c=g.mix(g.rng(g.noise(P,130.,2),.3,.7),(.040,.041,.040),(.088,.089,.084));c=g.mix(g.add(g.mul(pr,.42),g.rng(g.noise(P,.9,6,.65),.42,.75,0.,.42)),c,lin('B4A78D'));g.set(Base_Color=c,Roughness=1.,Sheen_Weight=.25,Normal=g.bump(g.noise(P,160.,3),.0022))
    @reg('primer')
    def _(g,n):
        # shop primer: off-white, chalked marks, scratches down to the steel, rust where the water stands and below the welds
        P=g.pos();s=g.sep(P);n1=g.noise(P,3.1,7,.68);dr=g.noise(g.vm('MULTIPLY',P,(9.,9.,.6)),1.,5,.6);c=g.mix(g.noise(P,.8,4),lin('D3CEC2'),lin('BDB6A7'));c=g.mix(g.rng(dr,.52,.74,0.,.62),c,lin('97683F'));sc=g.rng(g.noise(g.vm('MULTIPLY',P,(3.,3.,40.)),1.,4,.7),.66,.70);c=g.mix(g.mul(sc,.55),c,(.20,.195,.19));c=g.mix(g.rng(n1,.665,.70),c,lin('74401F'));c=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY');g.set(Base_Color=c,Roughness=g.rng(n1,.3,.7,.45,.75),Normal=g.bump(n1,.0016))
SMOOTH=dict(pane=1,runner=1)
def put():
    import bpy
    from mats import mk,link
    from wallwin import arrays
    materials()
    for o in [o for o in bpy.data.objects if o.name.startswith('site|cross|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    gone={}
    for cn in('church','site'):
        col=bpy.data.collections[cn]
        for o in list(col.objects):
            if o.type!='MESH' or o.name.startswith('site|joint|') or o.name.startswith('site|clutter|') or not o.data.materials or not o.data.materials[0]:continue
            mt=o.data.materials[0].name.split('.')[0];rail=mt in('steelY','cable','galv','steelK')
            if mt not in('ceramic','glassx','steelW','steelY','cable','galv','steelK'):continue
            me=o.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
            if o.matrix_world.translation.length>1e-4 or v[:,2].max()<153.9:continue
            V,T,U,C_,oc,s=arrays(o);A=V[T]
            if rail:
                if not o.name.startswith('rail|'):continue
                kill=np.ones(len(T),bool)
            else:kill=old(A)|oldup(A)
            if not kill.any():continue
            gone[o.name]=int(kill.sum());nm,mat=o.name,o.data.materials[0];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill]
            if len(Q):w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C_[w],mat,s,oc[w]),col=col)
    col=bpy.data.collections['site'];n={}
    for m,v,t,c in build(True):link(mk('site|cross|'+m,v.astype('f4'),t.astype('i4'),None,c.astype('f4'),m,SMOOTH.get(m,0),None,35),col=col);n[m]=len(t)
    for (m,s),(V,T,U,C) in rail_().build().items():link(mk('rail|%s|%d'%(m,s),V,T,U,C,m,s,None,35),col=col)
    print('the cross clad anew: old faces out',gone,'new',n)
def reput():
    """the cross and its rail once more, in a scene that already has them: after a change of shape or material"""
    import bpy,numpy as np
    from mats import mk,link
    for n in('glaze','pane','inox'):
        m=bpy.data.materials.get(n)
        if m:m.name='was_'+n
    materials();k=0
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('site|cross|','rail|'))]:
        me=o.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v)
        if len(v) and v[2::3].max()>153.9:bpy.data.objects.remove(o);bpy.data.meshes.remove(me);k+=1
    col=bpy.data.collections['site'];n={}
    for m,v,t,c in build(True):link(mk('site|cross|'+m,v.astype('f4'),t.astype('i4'),None,c.astype('f4'),m,SMOOTH.get(m,0),None,35),col=col);n[m]=len(t)
    for (m,s),(V,T,U,C) in rail_().build().items():link(mk('rail|%s|%d'%(m,s),V,T,U,C,m,s,None,35),col=col);n['rail '+m]=len(T)
    print('the cross once more: parts out',k,'in',n)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    for f in(True,False):
        B=build(f);print('fine' if f else 'page',sum(len(t) for _,_,t,_ in B),{m:(len(v),len(t)) for m,v,t,_ in B},'invalid',sum(int((~np.isfinite(v)).sum()) for _,v,_,_ in B))
    print(rails());import rail;print(rail.P1,rail.P2)
