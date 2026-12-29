"""the near bank of the pond as nature leaves it: a ragged edge of lawn with a lip of earth, places where the bank is trodden down to wet mud and pebbles, mossy stones at the waterline, sedge and iris hanging over the water.
bank.put() in the renderer's scene; bank.ground(), bank.PLANTS … for the page"""
import math,numpy as np
D_='./';pi=math.pi;WATER=.06
def rim(k,a):
    w=1+.05*np.sin(a*3+.6)+.035*np.sin(a*7+2.)+.02*np.sin(a*13);e=.62;return np.stack([-8+np.sign(np.cos(a))*np.abs(np.cos(a))**e*35*k*w,-140+np.sign(np.sin(a))*np.abs(np.sin(a))**e*46*k*w],-1)
def _curve():
    """the near shore as the scene has it: straight pieces between the 220 corners of the pond, walked from left to right"""
    a=np.linspace(0,2*pi,221)[:-1];E=rim(1.,a);n=len(a);i=[j for j in range(n) if pi<=a[j]<2*pi and E[j,1]<-172];return np.array(i),E[i]
IDX,EDGE=_curve();SEG=np.linalg.norm(np.diff(EDGE,axis=0),axis=1);S0=np.r_[0,np.cumsum(SEG)] # length along the shore
def at(s):
    """point of the shore and the direction inland there"""
    p=np.stack([np.interp(s,S0,EDGE[:,k]) for k in(0,1)],-1);q=np.stack([np.interp(s+.6,S0,EDGE[:,k]) for k in(0,1)],-1)-np.stack([np.interp(s-.6,S0,EDGE[:,k]) for k in(0,1)],-1);q/=np.linalg.norm(q,axis=-1,keepdims=True);return p,np.stack([q[...,1],-q[...,0]],-1)
def sd(x,y):
    """length along the shore and distance inland of a point (metres; behind the shore line it is positive)"""
    P=np.stack([np.asarray(x,float).ravel(),np.asarray(y,float).ravel()],1);best=np.full(len(P),1e9);s=np.zeros(len(P));d=np.zeros(len(P))
    for i in range(len(EDGE)-1):
        a,b=EDGE[i],EDGE[i+1];u=(b-a)/SEG[i];t=((P-a)@u).clip(0,SEG[i]);q=P-a-t[:,None]*u;l=np.hypot(*q.T);m=l<best;best[m]=l[m];s[m]=S0[i]+t[m];d[m]=(l*np.sign(q@np.array([u[1],-u[0]])))[m]
    return s.reshape(np.shape(x)),d.reshape(np.shape(x))
def wave(s,l,seed):
    g=np.random.default_rng(seed).random(4096);x=np.asarray(s,float)/l+50;i=np.floor(x).astype(int);f=x-i;f=f*f*(3-2*f);return g[i]*(1-f)+g[i+1]*f
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def s_of(x):return float(np.interp(x,EDGE[:,0],S0)) # the shore runs from left to right
BEACH=[(.75,1.75,1.),(8.3,1.5,.85),(-14.,1.3,.9),(-17.9,1.0,.7)] # where people and dogs go down to the water: x, half its width, how far it is trodden down
def beach(s):
    b=np.zeros(np.shape(s));x=np.interp(s,S0,EDGE[:,0])
    for c,w,k in BEACH:b=np.maximum(b,k*(1-sm(w*.45,w*1.25,np.abs(x-c+.5*(wave(s,1.3,5)-.5)))))
    return b
def lines(s):
    """where along the shore the water begins and where the lawn ends, in metres inland of the old edge"""
    b=beach(s);w=-.24+.44*b+.26*(wave(s,1.05,1)-.5)+.10*(wave(s,.33,2)-.5)+.05*(wave(s,.12,3)-.5);l=w+.20+1.02*b+.30*(wave(s,1.6,4)-.5)*(1+b)+.14*(wave(s,.41,6)-.5)+.07*(wave(s,.14,7)-.5);return b,w,np.maximum(l,w+.07)
def height(s,d):
    """ground at a place: below the water it falls away gently, then wet earth, a lip under the turf, the lawn"""
    b,w,l=lines(s);old=np.interp(d,[-3.2,-.69,0,1.38,4.6],[-.35,-.02,.12,.20,.17]);e=.052*(1-.55*b)*(1+.7*(wave(s,.27,8)-.5));zl=.095+.012*b+.02*(wave(s,.8,9)-.5) # the lip; height of the earth at its foot
    mud=WATER+(zl-WATER)*((d-w)/np.maximum(l-w,.05)).clip(0,1)**.8+np.minimum(d-w,0)*.26;z=np.where(d<l,mud,zl+e*sm(0,.035,d-l)+(old-zl-e)*sm(.0,1.9,d-l));return np.where(d>3.4,old,np.where(d<-2.6,old,z))+(0 if np.ndim(s)==0 else 0)
SPAN=(S0[0]+1.5,S0[-1]-1.5)
def fade(s):return sm(SPAN[0],SPAN[0]+2.5,s)*(1-sm(SPAN[1]-2.5,SPAN[1],s)) # at both ends the old bank goes on
def z_of(s,d):
    old=np.interp(d,[-3.2,-.69,0,1.38,4.6],[-.35,-.02,.12,.20,.17]);f=fade(s);return old+(height(s,d)-old)*f
def lower(V):
    """the lawn's old ground begins at a ring of corners 1.4 m inland, higher than the new bank where that is trodden down: those corners go under it. V (n,3) -> the same with new heights"""
    V=np.array(V,copy=True);i=np.where((V[:,0]>-38)&(V[:,0]<21)&(V[:,1]>-192)&(V[:,1]<-171)&(np.abs(V[:,2]-.2)<.0015))[0]
    if len(i):
        s,d=sd(V[i,0],V[i,1]);k=(s>SPAN[0])&(s<SPAN[1])&(d>.7)&(d<1.75);i,s=i[k],s[k]
        if len(i):V[i,2]=np.min([z_of((s+a).clip(*SPAN),np.full(len(s),1.38)) for a in np.linspace(-1.6,1.6,17)],axis=0)-.014
    return V
def end(d):return .012*sm(3.0,4.4,d) # there the new ground slips under the old one
# ------------------------------------------------------------------ what lies and grows there: fixed lists, the same for the scene and the page
def stones(seed=21):
    """kind, x, y, z, scale, turn, tilt: singly, and in groups beside the trodden places"""
    r=np.random.default_rng(seed);O=[];C=[(-2.6,.8,9,.30),(-.9,.5,5,.22),(3.0,.5,5,.20),(5.6,.9,8,.28),(10.3,.8,7,.32),(-7.2,1.1,8,.36),(-11.6,1.,7,.34),(-17.,1.3,8,.36),(13.2,.8,6,.32),(17.,1.,6,.34),(-25.,1.4,7,.36)]
    P=[(c+r.normal()*w,h*(.32+.68*r.random()**1.7)) for c,w,n,h in C for _ in range(n)]+[(r.uniform(-28,19),r.uniform(.05,.15)) for _ in range(46)]
    for x,h in sorted(P,key=lambda p:-p[1]):
        s=s_of(x)
        if not SPAN[0]+1<s<SPAN[1]-1:continue
        b,w,l=[float(v) for v in lines(np.array(s))];d=w+r.normal()*.10+(.02 if h>.16 else .08*r.random());p,n=at(np.array(s));q=p+n*d
        if any(math.hypot(q[0]-o[1],q[1]-o[2])<(h+o[7])*.52 for o in O):continue
        O.append((int(r.integers(6)),float(q[0]),float(q[1]),float(max(z_of(np.array(s),np.array(d)),WATER-.10)),h,float(r.uniform(0,6.28)),float(r.normal()*.22),h))
    return O
def pebbles(seed=22):
    r=np.random.default_rng(seed);O=[]
    for c,w,k in BEACH:
        for _ in range(int(230*w)):
            s=s_of(c+r.normal()*w*.62);b,wl,l=[float(v) for v in lines(np.array(s))];d=wl-.10+(l-wl+.10)*r.random()**1.3
            p,n=at(np.array(s));q=p+n*d;O.append((int(r.integers(5)),float(q[0]),float(q[1]),float(z_of(np.array(s),np.array(d))),float(np.exp(r.normal(math.log(.013),.45))),float(r.uniform(0,6.28))))
    return O
def plants(seed=23):
    """sedge (kind 0-5) and iris (6-8): x, y, z, scale, turn"""
    r=np.random.default_rng(seed);O=[];C=[(-5.9,.8,4,.85),(-3.2,.35,2,.62),(3.3,.35,2,.50),(4.6,.4,3,.52),(6.5,.4,3,.62),(10.9,.7,5,.95),(12.6,.6,4,1.),(-9.3,.9,5,1.),(-12.2,.7,4,1.),(-16.6,1.,5,1.05),(-19.6,1.,5,1.05),(-24.,1.2,5,1.),(14.0,.6,3,1.),(17.4,.8,4,1.)]
    for c,w,n,k in C:
        for j in range(n):
            s=s_of(c+r.normal()*w)
            if not SPAN[0]+1<s<SPAN[1]-1:continue
            b,wl,l=[float(v) for v in lines(np.array(s))]
            if b>.5:continue
            iris=r.random()<.22 and k>.8;d=wl-r.uniform(.02,.16) if iris else l+r.normal()*.05-.02;p,q=at(np.array(s));x,y=p+q*d
            if any(math.hypot(x-o[1],y-o[2])<.20 for o in O):continue
            O.append((int(r.integers(6,9)) if iris else int(r.integers(6)),float(x),float(y),float(z_of(np.array(s),np.array(d)))-.01,float(k*r.uniform(.8,1.15)),float(r.uniform(0,6.28))))
    return O
def sedge(r,n=84,L=.52,w=.0034):
    """a tuft: channelled leaves rise from one root, bend over and hang; a few are dry; now and then a brown flower stalk"""
    m=9;t=np.linspace(0,1,m);V=[];T=[];C=[];o=0
    for i in range(n):
        a=r.uniform(0,2*pi);e=np.array([math.cos(a),math.sin(a)]);l=L*np.clip(r.normal(.86,.2),.35,1.25);el=r.uniform(.95,1.5);bend=r.uniform(.9,2.3)*(1.55-el*.5);q=el-bend*t**1.5;st=l/(m-1);dx=np.r_[0,np.cumsum(np.cos(q[:-1])*st)];dz=np.r_[0,np.cumsum(np.sin(q[:-1])*st)];root=r.normal(0,.028,2);tw=r.normal()*.5
        ww=w*r.uniform(.75,1.35)*np.minimum(1,(1-t)*2.6+.05)**.7*(.55+.45*np.minimum(1,t*6));sd_=np.array([-e[1]*math.cos(tw)+e[0]*math.sin(tw)*.4,e[0]*math.cos(tw)+e[1]*math.sin(tw)*.4]);c=np.array([[.050,.092,.020],[.066,.108,.024],[.085,.118,.028],[.046,.082,.030]])[r.integers(4)]*r.uniform(.75,1.3);dry=r.random()<.13
        if dry:c=np.array([.27,.20,.095])*r.uniform(.6,1.15)
        for j in range(m):
            p=root+e*dx[j];tip=sm(.55,1.,t[j])*(0 if dry else r.uniform(.2,.9));cc=(c*(1-tip*.45)+np.array([.20,.16,.06])*tip*.45)*(.42+.58*min(1,t[j]*2.6))
            for k,(g,h) in enumerate(((-1,.30),(0,0),(1,.30))):V.append((*(p+sd_*g*ww[j]),dz[j]+.012+h*ww[j]));C.append(cc*(.86 if k==1 else 1.))
        for j in range(m-1):
            for k in(0,1):u=o+j*3+k;T+=[(u,u+1,u+4),(u,u+4,u+3)]
        o+=3*m
    return np.array(V),np.array(T),np.array(C)
def iris(r,n=17,L=.66):
    """sword leaves in fans, the odd one snapped over"""
    m=8;t=np.linspace(0,1,m);V=[];T=[];C=[];o=0
    for i in range(n):
        f=i//6;ax=f*2.1+.4;base=np.array([math.cos(f*2.4)*.07,math.sin(f*2.4)*.07])*(f>0);e=np.array([math.cos(ax),math.sin(ax)]);u=(i%6-2.5)/2.5;l=L*(1-.28*abs(u))*r.uniform(.8,1.15);lean=u*.42+r.normal()*.05;bend=u*r.uniform(.1,.55);q=lean+bend*t**2;snap=r.random()<.12;q=q+(1.7*np.sign(u if u else 1)*(t>.62) if snap else 0);st=l/(m-1);dx=np.r_[0,np.cumsum(np.sin(q[:-1])*st)];dz=np.r_[0,np.cumsum(np.cos(q[:-1])*st)];ww=.0125*r.uniform(.8,1.2)*np.sin(np.clip(t*.80+.20,0,1)*pi)**.6;s=np.array([-e[1],e[0]]);c=np.array([.058,.098,.036])*r.uniform(.8,1.25)
        for j in range(m):
            p=base+e*dx[j]+s*r.normal()*.002;tip=sm(.8,1.,t[j])
            for k,(g,h) in enumerate(((-1,0),(0,.16),(1,0))):V.append((*(p+(e*math.cos(q[j])*g)*ww[j]+s*h*ww[j]),dz[j]-math.sin(q[j])*g*ww[j]));C.append((c*(1-tip*.6)+np.array([.24,.18,.07])*tip*.6)*(.5+.5*min(1,t[j]*2.2))*(1.1 if k==1 else 1))
        for j in range(m-1):
            for k in(0,1):u_=o+j*3+k;T+=[(u_,u_+1,u_+4),(u_,u_+4,u_+3)]
        o+=3*m
    return np.array(V),np.array(T),np.array(C)
def fringe(r,n=54,L=.105):
    """grass at the lip, longer than the lawn and leaning out over the edge (towards -y before it is turned)"""
    p=np.c_[r.normal(0,.075,n),r.normal(.0,.022,n)];yaw=r.normal(-pi/2,.62,n);l=np.exp(r.normal(math.log(L),.38,n));lean=np.abs(r.normal(.45,.28,n));cur=r.uniform(.3,1.15,n);w=r.uniform(.0012,.0022,n);t=np.linspace(0,1,7);V=np.zeros((n,14,3));C=np.zeros((n,14,3));d=np.stack([np.cos(yaw),np.sin(yaw)],1);s=np.stack([-np.sin(yaw),np.cos(yaw)],1)
    g=np.array([[.085,.125,.022],[.115,.150,.030],[.070,.112,.026],[.140,.160,.040]])[r.integers(0,4,n)]*r.uniform(.7,1.2,(n,1));dry=r.random(n)<.12;g[dry]=np.array([.30,.235,.105])*r.uniform(.6,1.1,(dry.sum(),1))
    th=lean[:,None]+cur[:,None]*1.9*t[None]**1.3;st=l[:,None]/6;X_=np.c_[np.zeros(n),np.cumsum(np.sin(th[:,:-1])*st,1)];Z=np.c_[np.zeros(n),np.cumsum(np.cos(th[:,:-1])*st,1)]
    for i,a in enumerate(t):
        h=w*(1-a**2.2*.92);c=p+d*X_[:,i:i+1]
        for j,sg in enumerate((-1,1)):V[:,i*2+j,:2]=c+s*(h*sg)[:,None];V[:,i*2+j,2]=Z[:,i];C[:,i*2+j]=g*(.40+.60*min(1,a*1.7))
    T=np.concatenate([np.array([[i*2,i*2+1,i*2+3],[i*2,i*2+3,i*2+2]]) for i in range(6)]);T=(T[None]+np.arange(n)[:,None,None]*14).reshape(-1,3);return V.reshape(-1,3),T,C.reshape(-1,3)
def stone(r,res=3):
    """a pebble"""
    p=(1+5**.5)/2;V=np.array([(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)],float);T=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    for _ in range(res-1):
        P=V[T];A=np.concatenate([P,(P[:,[0,1,2]]+P[:,[1,2,0]])/2],1);T=(np.array([(0,3,5),(3,1,4),(5,4,2),(3,4,5)])[None]+np.arange(len(T))[:,None,None]*6).reshape(-1,3);V,i=np.unique(A.reshape(-1,3).round(6),axis=0,return_inverse=True);T=i.ravel()[T]
    V/=np.linalg.norm(V,axis=1,keepdims=True);a=np.zeros(len(V))
    for f in(1.2,2.3):
        for _ in range(3):a+=np.sin(V@(r.normal(size=3)*f*1.6)+r.uniform(0,6.28))*.055/f
    return V*(1+a)[:,None]*np.array([1.,r.uniform(.6,.85),r.uniform(.42,.65)]),T
def grid_of(ds,dd,lo=-2.7,hi=3.5):
    """the bank as a net of squares; dd is a list of distances inland"""
    s=np.arange(SPAN[0],SPAN[1]+1e-6,ds);d=np.asarray(dd,float);S,DD=np.meshgrid(s,d,indexing='ij');p,n=at(s);P=p[:,None]+n[:,None]*DD[...,None];Z=z_of(S,DD);return S,DD,np.dstack([P,Z])
def seat(o,dims,low,hi):
    """how one of the kit's stones is put down: 4 x 4"""
    k,x,y,z,h,a,tl,_=o;sc=h/dims[k]*1.75;c,s=math.cos(a),math.sin(a);ct,st=math.cos(tl),math.sin(tl);M=np.eye(4);M[:3,:3]=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[1,0,0],[0,ct,-st],[0,st,ct]])*sc;M[:3,3]=(x,y,z-low[k]*sc-(hi[k]-low[k])*sc*.30);return M
if __name__=='__main__':
    print('shore',len(EDGE),'corners',S0[-1].round(1),'m from',EDGE[0].round(1),'to',EDGE[-1].round(1),'span',np.round(SPAN,1));s=np.linspace(*SPAN,9);b,w,l=lines(s);print('water begins',w.round(2),'lawn ends',l.round(2),'trodden',b.round(2))
    a=stones();q=plants();f=pebbles();print('stones',len(a),'plants',len(q),'iris',sum(o[0]>5 for o in q),'pebbles',len(f));r=np.random.default_rng(1);V,T,C=sedge(r);print('sedge',len(T),V.min(0).round(2),V.max(0).round(2));V,T,C=iris(r);print('iris',len(T),V.min(0).round(2),V.max(0).round(2));V,T,C=fringe(r);print('fringe',len(T),V.min(0).round(3),V.max(0).round(3));V,T=stone(r);print('pebble',len(T))
    x,y=np.array([3.,-1.,8.]),np.array([-186.,-187.,-185.5]);print('along, inland',[v.round(2) for v in sd(x,y)])
