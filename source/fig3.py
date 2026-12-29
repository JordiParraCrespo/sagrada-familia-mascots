"""stone figures: a posed body, real hanging cloth (tunic, belt, sleeves, cloak or mantle, veil), carved head and hands, a rough base.  human units (1.75 m tall, feet at z=0, facing -y), scaled to 2.2 m at the end"""
import numpy as np,math,time
from sdf import cone,ell,rough,_n,mesh,rot,I3
from drape import cloth,shell,solid,samp
from scipy.ndimage import gaussian_filter
A=lambda *a:np.array(a,float)
nrm=lambda a:np.asarray(a,float)/(np.linalg.norm(a)+1e-12)
PL_=.075 # height of the base
K=2.2/(1.75+PL_)
class Vol:
    def __init__(s,lo,hi,v):s.v=v;s.o=np.array(lo,float);s.F=np.full([int((h-l)/v)+1 for l,h in zip(lo,hi)],9.,'f4')
    def c(s,a,b,ra,rb=None,k=.02,sub=False):cone(s.F,s.o,s.v,A(*a),A(*b),float(ra),float(ra if rb is None else rb),float(k),sub)
    def e(s,c,r,R=I3,k=.02,sub=False):ell(s.F,s.o,s.v,A(*c),A(*r),np.asarray(R,float).T.copy(),float(k),sub)
    def chain(s,P,r,k=.01):
        r=np.broadcast_to(np.asarray(r,float),len(P)) if np.ndim(r) else np.full(len(P),float(r))
        for a,b,p,q in zip(P[:-1],P[1:],r[:-1],r[1:]):s.c(a,b,p,q,k)
    def mesh(s):
        F=s.F;F[0]=F[-1]=1;F[:,0]=F[:,-1]=1;F[:,:,0]=F[:,:,-1]=1;return mesh(F,s.o,s.v)
def deep(P,closed,k=.55,n=9,F=None,o=None,v=None,eps=.008):
    P=P.copy()
    for _ in range(3): # buckling as fine as the grid itself is no fold
        if closed:P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
        else:P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        P[:,1:-1]=(P[:,:-2]+2*P[:,1:-1]+P[:,2:])/4
    a=np.ones(n)/n;h=n//2;Q=np.concatenate([P[-h:],P,P[:h]]) if closed else np.concatenate([2*P[:1]-P[1:h+1][::-1],P,2*P[-1:]-P[-h-1:-1][::-1]]);M=np.stack([np.apply_along_axis(lambda c:np.convolve(c,a,'valid'),0,Q[:,j]) for j in range(P.shape[1])],1);D=P-M
    if not closed:e=np.minimum(np.arange(len(P)),np.arange(len(P))[::-1]);D*=np.clip(e/h,0,1)[:,None,None]
    D*=np.clip(np.arange(P.shape[1])/8,0,1)[None,:,None];return P+D*k
def ik(S,H,hint,l1=.285,l2=.255):
    S,H=A(*S),A(*H);d=H-S;L=min(np.linalg.norm(d),l1+l2-.004);n=nrm(d);a=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-a*a,1e-6));e=A(*hint)-n*np.dot(hint,n);return S+n*a+nrm(e)*h,S+n*L
def head(seed,hair='long',beard=0.,female=False,v=.006):
    r=np.random.default_rng(seed+77);U=r.uniform;q=Vol((-.15,-.165,-.30),(.15,.17,.165),v);w=.94 if female else 1.
    q.e((0,.018,.025),(.074*w,.092,.088));q.e((0,-.022,-.028),(.057*w,.068,.080),k=.03);q.e((0,-.036,-.072),(.040*w,.043,.034),k=.025);q.e((0,-.070,-.098),(.017,.015,.013),k=.02)
    for s in(-1,1):
        q.c((s*.006,-.0865,.012),(s*.044*w,-.070,.012),.009,.007,.012);q.e((s*.046*w,-.058,-.030),(.018,.018,.015),k=.02) # brow, cheekbone
        q.e((s*.0290,-.093,-.006),(.019,.017,.0125),k=.008,sub=True);q.e((s*.0285,-.0775,-.007),(.0145,.0115,.0095),k=.003);q.c((s*.016,-.0885,.0035),(s*.043,-.076,.001),.0042,.0035,.004) # eye and lid
    q.c((0,-.083,.006),(0,-.1085,-.031),.0075,.0105,.010)
    for s in(-1,1):q.e((s*.0105,-.0965,-.0345),(.008,.010,.0075),k=.006)
    q.e((0,-.0925,-.0560),(.021,.010,.0062),k=.005);q.e((0,-.0905,-.0690),(.016,.010,.0075),k=.005);q.c((-.021,-.099,-.0625),(.021,-.099,-.0625),.0028,.0028,.003,True)
    if hair in('short','curly'):
        for s in(-1,1):q.e((s*.076*w,.006,-.012),(.008,.017,.027),k=.008)
    if beard:
        for i in range(15):
            a=(i/14-.5)*2;x=.050*math.sin(a*1.45);y=-.030-.050*math.cos(a*1.45);p=A(x,y,-.060-.036*math.cos(a*1.2));L=beard*(.045+.055*math.cos(a*1.3))*U(.8,1.15);t=A(x*.45+.006*math.sin(i*2.1),y-.012,p[2]-L);m=(p+t)/2+A(.005*math.sin(i*1.7),-.010,0);q.chain([p,m,t],[.015,.0125,.007],.007)
        for s in(-1,1):q.chain([(s*.003,-.102,-.047),(s*.020,-.098,-.053),(s*.034,-.086,-.072)],[.0075,.0085,.006],.006)
    if hair=='long':
        n=26
        for i in range(n):
            a=math.radians(-28+236*i/(n-1));ca,sa=math.cos(a),math.sin(a);ph=U(0,6);ln=U(.15,.215);P=[A(ca*.012,.012+sa*.012,.108)]
            for zz,rr in((.095,.60),(.055,.98),(.010,1.10),(-.035,1.13)):P.append(A(ca*.077*w*rr,.018+sa*.094*rr,zz))
            for k in range(1,5):t=k/4;P.append(A(ca*(.087-.018*t)+.008*math.sin(ph+t*7),.022+sa*(.106-.018*t)-.012*t*(ca*ca)+.006*math.cos(ph+t*6),-.035-ln*t))
            q.chain(P,[.016,.017,.017,.017,.016,.016,.015,.013,.008],.008)
    elif hair in('short','curly'):
        for i in range(150 if hair=='curly' else 90):
            z=1-2*(i+.5)/(150 if hair=='curly' else 90);ph=i*2.399963;x,y=math.sqrt(1-z*z)*math.cos(ph),math.sqrt(1-z*z)*math.sin(ph);p=A(x*.080*w,.020+y*.099,.026+z*.094)
            if (p[1]<-.045 and p[2]<.062) or p[2]<-.055 or (p[1]<.0 and p[2]<-.002):continue
            q.e(p,(.0155,.0155,.0145) if hair=='curly' else (.017,.012,.020),rot('z',U(-.6,.6))@rot('x',U(-.5,.5)),.004)
    elif hair=='parted': # drawn back under a veil, parted in the middle
        for s in(-1,1):
            for i in range(6):
                f=i/5;P=[A(0,-.062+.03*f,.092+.018*f),A(s*(.036+.01*f),-.066+.035*f,.066+.03*f),A(s*(.066+.012*f),-.036+.04*f,.020+.03*f),A(s*(.074+.010*f),.004+.03*f,-.040+.02*f)];q.chain(P,[.011,.013,.013,.011],.006)
    rough(q.F,_n,q.o,q.v,.0022,38.,2,.05,seed*1.3);return q.mesh()
def hand(curl=.25,spread=.12,seed=0,side=1,v=.006):
    """wrist at the origin, fingers along +z, palm facing -y, thumb to +x*side"""
    q=Vol((-.08,-.09,-.05),(.08,.05,.20),v);q.c((0,.002,-.04),(0,0,.01),.024,.026,.02);q.e((0,0,.045),(.037,.0155,.046),k=.02)
    for i in range(4):
        x=(i-1.5)*.0185;a=(i-1.5)*spread*.35;L=(.068,.077,.074,.058)[i if side<0 else 3-i];p=A(x,0,.082-.004*abs(i-1.5));d=A(math.sin(a),0,math.cos(a));c=curl;m=p+(d*math.cos(c)-A(0,math.sin(c),0))*L*.5;t=m+(d*math.cos(c*2.4)-A(0,math.sin(c*2.4),0))*L*.5;q.chain([p,m,t],[.0105,.0098,.0082],.006)
    q.chain([(side*.026,-.004,.018),(side*.050,-.016,.052),(side*.056,-.024,.084)],[.015,.0125,.009],.010);return q.mesh()
def place(m,c,R):return m[0]@np.asarray(R).T+np.asarray(c),m[1]
def frame(z,y): # rotation whose columns are x,y,z with the given z and nearly y
    z=nrm(z);x=nrm(np.cross(y,z));return np.stack([x,np.cross(z,x),z],1)
def ellipse(a,b,n,ph=0):t=np.arange(n)*2*math.pi/n+ph;return np.stack([a*np.cos(t),b*np.sin(t)],1)
def circ(a,b):return math.pi*(3*(a+b)-math.sqrt((3*a+b)*(a+3*b)))
def figure(seed,pose='pray',kneel=0,hair='long',beard=0.,female=False,over='cloak',belt=True,hem=0.,halo=False,wind=0.,v=.0155,tilt=None,timing=False):
    t0=time.time();r=np.random.default_rng(seed);U=r.uniform;w=1. if seed%2 else -1.;B=Vol((-.80,-.86,-PL_-.045),(.80,.72,2.22 if pose in('raise','both','staff','trumpet') else 2.0),v);F0=B
    # ---- body
    if kneel:pel=A(w*.01,.10,.53);kn=[A(-.11,-.17,.075),A(.12,-.15,.075)];an=[A(-.12,.24,.05),A(.12,.25,.05)];dz=-.40;lean=-.05
    else:pel=A(w*.030,.005,.93);kn=[None,None];an=[None,None];i=1 if w>0 else 0;kn[i]=A(w*.075,-.012,.49);an[i]=A(w*.058,.030,.075);kn[1-i]=A(-w*.135,-.105,.50);an[1-i]=A(-w*.150,U(.02,.07),.085);dz=0.;lean=0.
    che=A(-w*.012,.012+lean*.5,1.27+dz);nek=A(-w*.004,.012+lean,1.475+dz);hp=[pel+A(q*.092,0,(.012 if q==w else -.012)-.02) for q in(-1,1)];sh=[A(-w*.006+q*.180,.012+lean*.9,1.412+dz+(-.014 if q==w else .014)) for q in(-1,1)]
    def body(Q):
        for i in range(2):Q.c(hp[i],kn[i],.088,.060,.03);Q.c(kn[i],an[i],.054,.036,.03)
        Q.e(pel+A(0,.02,.0),(.150,.118,.125),k=.04);Q.c(pel+A(0,.0,.06),che+A(0,0,-.10),.112,.112,.05);Q.e(che,(.150,.112,.175),k=.05)
        if female:
            for q in(-1,1):Q.e(che+A(q*.068,-.092,.0),(.056,.048,.056),k=.03)
        for q in(0,1):Q.c(che+A(0,0,.12),sh[q],.075,.062,.04)
        Q.c(che+A(0,.005,.12),nek+A(0,-.012,.075),.062,.050,.04)
    for i in range(2):
        if kneel:B.e(an[i]+A(0,.075,-.012),(.038,.085,.034),k=.02)
        else:q=-1 if i==0 else 1;to=q*.28+U(-.1,.1);R=rot('z',to);B.e(an[i]+R@A(0,-.080,-.040),(.040,.118,.034),R,.025);B.e(an[i]+A(0,.015,-.03),(.036,.04,.05),k=.02)
    body(B)
    # ---- the base: a rough block
    m=.33 if not kneel else .40
    for q in range(9):a=q*2*math.pi/9+U(-.2,.2);B.e((math.cos(a)*m*.58,math.sin(a)*m*.58+(.03 if not kneel else .05),-PL_/2-.004),(m*.52,m*.52,PL_*.62),rot('z',a),.03)
    gz=B.o[2]+np.arange(B.F.shape[2])*v;B.F=np.maximum(B.F,np.where(True,-(gz+PL_),0)[None,None].astype('f4'))
    # ---- arms
    H=[None,None];hint=[A(-.5,.5,-.7),A(.5,.5,-.7)];hd=[None,None];pn=[None,None];top=1.40+dz;cy=lean
    if pose=='pray':H=[A(-.022,-.285+cy,1.275+dz),A(.022,-.285+cy,1.275+dz)];hint=[A(-.75,.0,-.6),A(.75,.0,-.6)];hd=[A(.10,-.35,.93),A(-.10,-.35,.93)];pn=[A(1,0,0),A(-1,0,0)]
    elif pose=='book':H=[A(-.10,-.285+cy,1.13+dz),A(.13,-.27+cy,1.09+dz)];hd=[A(.85,-.25,.15),A(-.55,-.55,.35)];pn=[A(.1,-.3,-1),A(0,.35,1)]
    elif pose=='hold':H=[A(.02,-.27+cy,1.09+dz),A(.0,-.30+cy,1.17+dz)];hd=[A(.95,-.1,.1),A(-.8,-.1,.3)];pn=[A(0,.3,1),A(.2,.8,.5)]
    elif pose=='staff':H=[A(-.315,-.235+cy,1.20+dz),A(.06,-.235+cy,1.10+dz)];hd=[A(.35,-.75,.45),A(-.80,-.25,.35)];pn=[A(.9,.3,.1),A(.1,.95,.1)]
    elif pose=='raise':H=[A(-.33,-.20+cy,1.60+dz),A(.10,-.25+cy,1.15+dz)];hint=[A(-.8,.2,-.4),A(.5,.4,-.7)];hd=[A(-.15,-.15,1),A(-.8,-.3,.3)];pn=[A(.2,-1,-.1),A(.1,.95,.2)]
    elif pose=='both':H=[A(-.37,-.22+cy,1.58+dz),A(.39,-.20+cy,1.53+dz)];hint=[A(-.8,.2,-.5),A(.8,.2,-.5)];hd=[A(-.25,-.2,1),A(.3,-.2,1)];pn=[A(.35,-1,0),A(-.35,-1,0)]
    elif pose=='down':H=[A(-.285,-.14+cy,.90+dz),A(.285,-.15+cy,.92+dz)];hint=[A(-.5,.8,0),A(.5,.8,0)];hd=[A(-.25,-.35,-.9),A(.25,-.35,-.9)];pn=[A(.2,-1,.3),A(-.2,-1,.3)]
    elif pose=='trumpet':pass
    elif pose=='harp':H=[A(-.04,-.32+cy,1.20+dz),A(.20,-.36+cy,1.25+dz)];hint=[A(-.8,.1,-.6),A(.8,.1,-.6)];hd=[A(.75,-.35,.4),A(-.65,-.4,.45)];pn=[A(.3,.3,.9),A(-.3,.3,-.9)]
    elif pose=='violin':H=[A(.33,-.33+cy,1.395+dz),A(-.10,-.335+cy,1.23+dz)][::-1];hint=[A(-.8,.1,-.6),A(.5,-.1,-.8)];hd=[A(.75,-.25,.45),A(-.1,-.35,.85)];pn=[A(-.2,.2,-1),A(-.9,.1,.1)]
    # ---- head
    nod=U(.10,.28) if tilt is None else tilt;turn=U(-.45,.45);RH=rot('z',turn)@rot('x',nod if pose not in('raise','both','trumpet') else -.12)@rot('y',U(-.10,.10));hc=nek+A(0,-.010,.045)+RH@A(0,-.010,.115)
    if pose=='trumpet':
        f=RH@A(0,-1,0);mo=hc+RH@A(0,-.092,-.060);dr=nrm(f*A(1,1,0)+A(0,0,U(-.38,-.05)));sd=np.cross(dr,A(0,0,1));H=[mo+dr*.17+A(0,0,-.03)-sd*0,mo+dr*.36+A(0,0,-.03)];hint=[A(-.8,.1,-.6),A(.8,.1,-.6)];hd=[A(.7,-.2,.5),A(-.7,-.2,.5)];pn=[A(.2,.3,1),A(-.2,.3,1)]
    el=[None,None]
    for i in range(2):el[i],H[i]=ik(sh[i],H[i],hint[i])
    # ---- tunic: collides with body and floor, not with the arms
    n0=78;Z=[(1.482,.066,.064),(1.462,.105,.080),(1.436,.155,.100),(1.405,.196,.118),(1.365,.218,.134)];zz=1.33;bz=1.045 if not female else 1.15
    fl=(hem if hem>0 else -.03)
    while zz>fl+dz*-0:t=(1.33-zz)/1.33;Z.append((zz,.224+.065*t,.146+.105*t));zz-=.034
    Z=np.array(Z);Z[:,0]+=dz if kneel else 0;top3=5
    if kneel:Z=Z[Z[:,0]>-.07];Z[:,1]=np.minimum(Z[:,1],np.interp(Z[:,0],[0,.5],[.262,.245]));Z[:,2]+=np.interp(Z[:,0],[0,.45,.75],[.085,.045,0])
    ax=lambda z:np.stack([np.interp(z,[pel[2],che[2],nek[2]],[pel[0],che[0],nek[0]]),np.interp(z,[pel[2],che[2],nek[2]],[pel[1]+(.03 if kneel else 0),che[1],nek[1]])],-1)
    P=np.zeros((n0,len(Z),3));g=np.interp(Z[:,0]-dz,[0,.55,bz-.03,bz+.02,1.30,1.40],[1.55,1.60,1.52,1.44,1.32 if over is None else 1.2,1.06])*(.86 if kneel else 1);Lu=np.zeros(len(Z))
    for j,(z,a,b) in enumerate(Z):P[:,j,:2]=ax(z)+ellipse(a,b,n0);P[:,j,2]=max(z,.012+.004*j%3);Lu[j]=circ(a,b)*g[j]/n0
    Lv=np.linalg.norm(np.diff(np.stack([Z[:,1],Z[:,0]],1),axis=0),axis=1);zm=(Z[:-1,0]+Z[1:,0])/2-dz;Lv=Lv*np.where((zm<1.40)&(zm>bz+.02),1.13 if belt else 1.03,1.);W=np.ones((n0,len(Z)));W[:,:3]=0;bj=int(np.argmin(np.abs(Z[:,0]-(bz+dz)))) if belt else -1
    Q=cloth(P,W,Lu,Lv,True,B.F,B.o,v,seed,belt=bj,bc=ax(bz+dz),br=(.150,.122) if not female else (.146,.120),wind=(wind*U(.5,1)*w,wind*.3,0),kb=(.10,.045));shell(B.F,B.o,v,deep(Q,True),True,.013)
    if belt: # a cord with hanging ends
        c=ax(bz+dz);E=ellipse(.160,.132,40);z=bz+dz-.008
        for i in range(40):B.c((*(c+E[i]),z),(*(c+E[(i+1)%40]),z),.0165,.0165,.004)
        if seed%3:
            x=c[0]+w*.05
            for q in(0,1):B.chain([(x+q*.02,c[1]-.140,z),(x+q*.03,c[1]-.172,z-.12),(x+q*.035+.01,c[1]-.18,z-.26-.05*q)],[.0165,.0155,.018],.004)
    B.F=solid(B.F,v)
    if timing:print('  tunic',round(time.time()-t0,1),end=' ')
    # ---- arms and sleeves
    G=Vol(B.o,B.o+(np.array(B.F.shape)-1)*v,v);G.F=np.full(B.F.shape,9.,'f4')
    for i in range(2):G.c(sh[i],el[i],.052,.043,.02);G.c(el[i],H[i],.042,.028,.02)
    F1=np.minimum(B.F,G.F);sl=[]
    for i in range(2):
        wide=(.105 if pose not in('down',) else .085)*U(.85,1.15);a=np.linalg.norm(el[i]-sh[i]);b=np.linalg.norm(H[i]-el[i]);s=np.arange(0,a+b-.035,.030);n=30;C=np.where((s<a)[:,None],sh[i]+(el[i]-sh[i])*(s/a)[:,None],el[i]+(H[i]-el[i])*((s-a)/b)[:,None]);C=np.stack([np.convolve(np.pad(C[:,k],2,'edge'),np.ones(5)/5,'valid') for k in range(3)],1);T=np.gradient(C,axis=0);rad=np.interp(s,[0,.08,a,a+b],[.066,.080,.082,wide]);P=np.zeros((n,len(s),3));ref=A(0,0,1.) if abs(nrm(T[0])[2])<.9 else A(0,1.,0)
        for j in range(len(s)):
            t=nrm(T[j]);x=nrm(np.cross(ref,t));ref=np.cross(t,x);e=ellipse(1,1,n);P[:,j]=C[j]+rad[j]*(e[:,:1]*x+e[:,1:]*ref)
        W=np.ones((n,len(s)));W[:,:2]=0;Q=cloth(P,W,2*math.pi*rad/n*1.22,np.full(len(s)-1,.030*1.16),True,F1,B.o,v,seed+5+i,steps=(260,200),iters=(8,10),kb=(.10,.05),noise=.004,pinrow=0,wind=(wind*w*.5,0,0));sl.append(Q)
    for Q in sl:shell(B.F,B.o,v,deep(Q,True,.5,7),True,.012)
    m=B.F>G.F;B.F=np.minimum(B.F,G.F)
    if timing:print('sleeves',round(time.time()-t0,1),end=' ')
    # ---- props that the cloak must respect
    ex=[]
    if pose=='hold':
        c=A(.02,-.265+cy,1.20+dz);d=nrm(A(.86,-.05,.42));R=frame(d,A(0,1,0));B.c(c-d*.12,c+d*.09,.066,.060,.03);B.c(c-d*.17,c-d*.10,.040,.060,.03)
        for q in range(7):p=c+d*(-.15+.042*q);e=ellipse(.069,.069,16);B.chain([p+R@A(x*1.0,y*1.0,.02*math.sin(3*k)) for k,(x,y) in enumerate(e)]+[p+R@A(*e[0],0)],.0065,.004)
        hv,ht=head(seed+9,'none',0,True,.008);ex.append((hv*.78@(rot('z',.35)@rot('x',-.25)@rot('y',.45)).T+c+d*.165+A(0,-.012,.012),ht))
    # ---- over-garment
    F2=solid(B.F.copy(),v)
    if over=='cloak' and pose not in('raise','both'):
        n=66;a=np.radians(np.linspace(-148,148,n));nk=np.stack([.092*np.sin(a),.012+.080*np.cos(a)+lean,np.full(n,1.478+dz)-.022*np.cos(a*.5+math.pi/2)**2*0-.030*(np.abs(a)/2.58)**2],1)+A(nek[0],0,0);out=np.stack([np.sin(a),np.cos(a),0*a],1);L=(1.17 if not kneel else .98)*U(.9,1.08);m=int(L/.036);s=np.arange(m)*L/(m-1);P=nk[:,None]+out[:,None]*(s*.93)[None,:,None]+A(0,0,1)*(s*.36)[None,:,None];Lu=(np.radians(296)*.09+1.85*s)/(n-1);W=np.ones((n,m));W[:,0]=0
        Q=cloth(P,W,Lu,np.full(m-1,L/(m-1)),False,F2,B.o,v,seed+31,steps=(620,300),iters=(9,11),kb=(.14,.07),eps=.016,mu=.45,noise=.008,wind=(wind*w*1.2,wind*.5,0));shell(B.F,B.o,v,deep(Q,False),False,.0135)
        B.e(nk[0]*.5+nk[-1]*.5+A(0,-.012,-.012),(.026,.012,.026),k=.01);B.c(nk[0],nk[-1],.012,.012,.008)
    elif over=='mantle': # from the right hip across the body and over the left shoulder
        pt=np.array([(.02,.17,.99),(-.13,.13,.985),(-.20,.0,.98),(-.13,-.15,1.0),(.01,-.19,1.09),(.12,-.165,1.24),(.165,-.085,1.40),(.160,.02,1.462),(.12,.115,1.39),(.03,.15,1.27)])+A(0,lean,dz);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))];n=84;q=np.linspace(0,s[-1],n);C=np.stack([np.interp(q,s,pt[:,k]) for k in range(3)],1);C=np.stack([np.convolve(np.pad(C[:,k],4,'edge'),np.ones(9)/9,'valid') for k in range(3)],1)
        from drape import samp
        for _ in range(6): # onto the cloth below
            for i in range(n):
                h=.012;d=samp(F2,B.o,v,*C[i]);gr=nrm([samp(F2,B.o,v,*(C[i]+A(*e)*h))-samp(F2,B.o,v,*(C[i]-A(*e)*h)) for e in((1,0,0),(0,1,0),(0,0,1))])
                if d<.5:C[i]-=gr*(d-.020)
        ce=ax(C[:,2]);o_=C-np.c_[ce,C[:,2]];o_[:,2]=0;o_/=np.linalg.norm(o_,axis=1,keepdims=True);C+=o_*(.010*np.sin(np.arange(n)*1.45+seed)[:,None]+.006);hemz=.30+.10*np.sin(np.linspace(0,3.0,n)+seed);L=np.maximum(C[:,2]-hemz-(dz if kneel else 0)*0,.35);m=30;s=np.linspace(0,1,m);P=C[:,None]+np.stack([o_*.035*np.sqrt(k)+A(0,0,-1)*k*L[:,None] for k in s],1);W=np.ones((n,m));W[:,0]=0
        base=np.linalg.norm(np.diff(C,axis=0,append=C[-1:]+C[-1:]-C[-2:-1]),axis=1);Q=cloth(P,W,(base[:,None]*(1.22+.28*s)[None]),(L/(m-1))[:,None]*np.ones((1,m)),False,F2,B.o,v,seed+31,steps=(520,300),iters=(10,12),kb=(.12,.06),eps=.016,mu=.4,noise=.007,wind=(wind*w,0,0));shell(B.F,B.o,v,deep(Q,False,.6),False,.0135)
        B.chain(C,.016,.012)
    if timing:print('over',round(time.time()-t0,1),end=' ')
    # ---- head, neck and veil
    hv,ht=head(seed,hair,beard,female);hv=hv*1.09@RH.T+hc;ex.append((hv,ht));B.c(nek+A(0,-.002,-.02),hc+RH@A(0,.012,-.05),.052,.047,.02)
    if hair=='parted' or over=='veil':
        S=Vol(B.o,B.o+(np.array(B.F.shape)-1)*v,v);S.F=np.full(B.F.shape,9.,'f4');S.e(hc+RH@A(0,.012,.018),(.087,.103,.102),RH,.02);S.e(hc+RH@A(0,-.022,-.03),(.062,.070,.080),RH,.03);F3=solid(np.minimum(B.F,S.F),v);n=40;m=36;wd,ln=.98,(1.10 if over=='veil' else .72);u_=np.linspace(-.5,.5,n)*wd;s=np.linspace(0,1,m)*ln
        P=np.zeros((n,m,3))
        for i in range(n):
            for j in range(m):P[i,j]=hc+RH@A(u_[i],-.074+s[j],.124+.02*0)+A(0,0,.012)
        W=np.ones((n,m));k=np.abs(u_)<.070
        for i in np.where(k)[0]:a=u_[i]/.087;P[i,0]=hc+RH@A(.090*math.sin(a),-.070+.030*(a*a),.018+.088*math.cos(a)+.004)
        W[k,0]=0;Q=cloth(P,W,np.full(m,wd/(n-1)),np.full(m-1,ln/(m-1)),False,F3,B.o,v,seed+51,steps=(560,320),iters=(9,11),kb=(.14,.07),eps=.014,mu=.5,noise=.004,pinrow=None);shell(B.F,B.o,v,deep(Q,False,.4),False,.0115)
    if timing:print('veil',round(time.time()-t0,1),end=' ')
    # ---- hands and what they hold
    for i in range(2):
        if hd[i] is None:continue
        c={'pray':.06,'down':.18,'both':.15,'raise':.10}.get(pose,.55);R=frame(hd[i],-nrm(pn[i]));hv,ht=place(hand(c,.12,seed+i,-1 if i==0 else 1),H[i],R);ex.append((hv,ht))
    if pose=='book':
        c=A(.03,-.325+cy,1.165+dz);R=rot('x',-.75)
        for s_ in(-1,1):
            q=rot('y',s_*.16)
            for k in np.linspace(.012,.112,7):B.c(c+R@q@A(s_*k,0,-.078),c+R@q@A(s_*k,0,.078),.0205,.0205,.004)
    elif pose=='staff':
        for t in(.45,.8,1.02):B.e((H[0][0]*t,(H[0][1]-.045)*t,-PL_/2-.004),(.13,.13,PL_*.60),k=.03)
        B.F=np.maximum(B.F,np.where(True,-(gz+PL_),0)[None,None].astype('f4'))
        a=A(H[0][0]-.012,H[0][1]-.045,-.01);b=A(a[0]+.02,a[1]+.02,1.86+dz);P=[a+(b-a)*t+A(.006*math.sin(t*9+seed),.005*math.cos(t*7),0) for t in np.linspace(0,1,10)];B.chain(P,np.linspace(.0235,.0205,10),.006);B.chain([b,b+A(.02,0,.05),b+A(.06,0,.085),b+A(.105,0,.07),b+A(.12,0,.02),b+A(.09,0,-.015)],.0200,.006) if seed%2 else B.e(b+A(0,0,.02),(.036,.036,.04),k=.01)
    elif pose=='trumpet':
        B.c(mo,mo+dr*.80,.0185,.0235,.004);e=mo+dr*.80
        for k in range(6):t=k/5;B.c(e+dr*.13*t,e+dr*(.13*t+.03),.024+.062*t**2.0,.024+.062*min(1,t+.2)**2.0,.004)
        B.e(e+dr*.20,(.066,.066,.066),k=.01,sub=True)
        for k in(.30,.55):B.c(mo+dr*k,mo+dr*(k+.02),.031,.031,.004)
    elif pose=='harp':
        q=A(.075,-.300+cy,.86+dz);a=q+A(-.055,.085,.62);b=q+A(.27,-.13,.46);B.chain([q,q+A(-.045,.04,.31),a],[.040,.036,.030],.01);B.chain([q,q+A(.15,-.07,.19),b],[.034,.030,.027],.01);B.chain([a,a+A(.09,-.045,.055),a+A(.20,-.13,-.05),b],[.030,.030,.027,.027],.01);B.e(a+A(-.012,0,.03),(.038,.038,.042),k=.01)
        for k in range(1,5):t=k/5.2;p=q*(1-t)+a*t;n_=q*(1-t)+b*t;B.c(p,n_+(a-q)*.0,.0165,.0165,.003)
    elif pose=='violin':
        c=A(.115,-.205+cy,1.415+dz);d=nrm(A(.80,-.50,.05));R=frame(d,A(-.1,.25,-.95));B.e(c,(.074,.030,.078),R,.01);B.e(c+d*.115,(.060,.028,.062),R,.012);B.c(c+d*.15,c+d*.33,.0205,.0185,.006);B.e(c+d*.345,(.026,.028,.03),k=.006);n_=R@A(0,-1,0);h_=H[0]+nrm(hd[0])*.06;e=c+d*.055+n_*.034;g_=nrm(e-h_);B.c(h_-g_*.05,h_+g_*.50,.0165,.0150,.003)
    if halo:
        c=hc+RH@A(0,.105,.050);B.e(c,(.200,.034,.200),RH,.004);e=ellipse(.182,.182,36)
        for i in range(36):a,b=e[i],e[(i+1)%36];B.c(c+RH@A(a[0],-.012,a[1]),c+RH@A(b[0],-.012,b[1]),.019,.019,.004)
        for i in range(18):a=ellipse(1,1,18)[i];B.c(c+RH@A(a[0]*.11,-.030,a[1]*.11),c+RH@A(a[0]*.155,-.026,a[1]*.155),.008,.011,.004,True)
    B.F=solid(B.F,v);B.F=gaussian_filter(B.F,.55);rough(B.F,_n,B.o,v,.006,13.,3,.08,seed*3.7);V,T=B.mesh();ms=[(V,T)]+ex;o=0;VV=[];TT=[]
    for a,b in ms:VV.append(a);TT.append(b+o);o+=len(a)
    V=np.vstack(VV);V[:,2]+=PL_
    if timing:print('all',round(time.time()-t0,1),len(V),sum(map(len,TT)))
    return V*K,np.vstack(TT)
def clay(ms,W=420,H=560,yaw=0,sun=(-.62,-.55,.62),cam=(0,-7.5,2.0),tgt=(0,0,1.12),fov=.36,ns=20):
    from rays import scene;from PIL import Image
    out=[]
    for V,T in ms:
        c,s=math.cos(yaw),math.sin(yaw);V=V@np.array([[c,s,0],[-s,c,0],[0,0,1]]);S=scene([(V,T),(np.array([[-9,.75,-9],[9,.75,-9],[9,.75,9],[-9,.75,9]],float),np.array([[0,1,2],[0,2,3]]))])[0];f=nrm(A(*tgt)-A(*cam));rg=nrm(np.cross(f,A(0,0,1)));u=np.cross(rg,f);x=(np.arange(W)+.5-W/2)/H*fov;y=-(np.arange(H)+.5-H/2)/H*fov;X,Y=np.meshgrid(x,y);D=(f+X[...,None]*rg+Y[...,None]*u).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True);O=np.tile(A(*cam),(len(D),1));h=S.run(O.astype('f4'),D.astype('f4'),output=1);p=h['primID'];t=h['tfar'];VA=np.vstack([V,[[-9,.75,-9],[9,.75,-9],[9,.75,9],[-9,.75,9]]]);TA=np.vstack([T,np.array([[0,1,2],[0,2,3]])+len(V)]);fn=np.cross(VA[TA[:,1]]-VA[TA[:,0]],VA[TA[:,2]]-VA[TA[:,0]]);vn=np.zeros_like(VA)
        for k in range(3):np.add.at(vn,TA[:,k],fn)
        vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12;ok=p>=0;Q=O+D*t[:,None];b=np.stack([1-h['u']-h['v'],h['u'],h['v']],1);N=(vn[TA[np.maximum(p,0)]]*b[...,None]).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;N*=np.where((N*D).sum(1)>0,-1,1)[:,None];sd=nrm(sun);L=np.maximum((N*sd).sum(1),0)
        Q0=(Q+N*.006).astype('f4');sv=S.run(Q0,np.tile(sd,(len(Q),1)).astype('f4'),query='OCCLUDED');L*=(sv<0);r=np.random.default_rng(1);ao=np.zeros(len(Q))
        for _ in range(ns):e=r.normal(size=(len(Q),3));e/=np.linalg.norm(e,axis=1,keepdims=True);e=N+e*.98;e/=np.linalg.norm(e,axis=1,keepdims=True);h2=S.run(Q0,e.astype('f4'),np.full(len(Q),2.,'f4'),query='OCCLUDED') if False else S.run(Q0,e.astype('f4'),query='INTERSECT',output=1)['tfar'];ao+=(np.asarray(h2)>1.2)
        ao/=ns;col=(L[:,None]*A(1.0,.86,.66)*.62+ao[:,None]*A(.42,.52,.70)*.30+.04*A(1,.8,.6))*A(.80,.70,.54);col[~ok]=.1;out.append((np.clip(col,0,1)**(1/2.2)*255).astype('u1').reshape(H,W,3))
    return Image.fromarray(np.hstack(out))
CAST=[ # the fourteen parts, twice each
 dict(seed=1,pose='pray',hair='long',beard=1.,over='cloak'),dict(seed=2,pose='book',hair='short',beard=.8,over='mantle'),dict(seed=3,pose='hold',hair='parted',female=True,over='veil',halo=True),dict(seed=4,pose='staff',hair='long',beard=1.,over='cloak'),dict(seed=5,pose='raise',hair='curly',over=None),dict(seed=6,pose='down',hair='parted',female=True,over='veil'),dict(seed=7,pose='pray',kneel=1,hair='parted',female=True,over='veil'),dict(seed=8,pose='both',kneel=1,hair='short',beard=.6,over=None),
 dict(seed=9,pose='trumpet',hair='long',over=None,wind=1.2),dict(seed=10,pose='harp',hair='curly',over='mantle',wind=.8),dict(seed=11,pose='violin',hair='long',over=None,wind=1.),dict(seed=12,pose='pray',hair='curly',over='mantle',wind=.8),dict(seed=13,pose='both',hair='long',over=None,wind=1.2),dict(seed=14,pose='book',hair='curly',female=True,over=None),
 dict(seed=21,pose='pray',hair='short',over='mantle'),dict(seed=22,pose='book',hair='long',beard=1.1,over='cloak'),dict(seed=23,pose='hold',hair='parted',female=True,over='veil',halo=True),dict(seed=24,pose='staff',hair='curly',beard=.5,over='mantle',hem=.0),dict(seed=25,pose='raise',hair='long',beard=1.,over=None),dict(seed=26,pose='down',hair='long',beard=.7,over='cloak'),dict(seed=27,pose='pray',kneel=1,hair='parted',female=True,over='mantle'),dict(seed=28,pose='both',kneel=1,hair='long',over=None),
 dict(seed=29,pose='trumpet',hair='curly',over='mantle',wind=1.),dict(seed=30,pose='harp',hair='long',over=None,wind=1.),dict(seed=31,pose='violin',hair='curly',over='mantle',wind=.8),dict(seed=32,pose='pray',hair='long',over=None,wind=1.2),dict(seed=33,pose='both',hair='curly',over=None,wind=1.),dict(seed=34,pose='book',hair='long',over='cloak')]
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('900')
    import sys
    for k in map(int,sys.argv[1:]):
        t0=time.time()
        try:V,T=figure(**CAST[k])
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',k,flush=True);continue
        np.savez('figs/%d.npz'%k,V=V.astype('f4'),T=T.astype('i4'));clay([(V,T)]).save('figs/%d_a.png'%k);clay([(V,T)],yaw=-.75).save('figs/%d_b.png'%k);print(k,CAST[k]['pose'],len(V),round(time.time()-t0,1),'s',flush=True)
