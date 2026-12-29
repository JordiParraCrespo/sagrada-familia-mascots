# signed-distance sculpting: numba stamps into a voxel field, meshed with marching cubes
import numpy as np,math
from numba import njit,prange
_n=np.random.default_rng(11).random((64,64,64)).astype(np.float32)
@njit(cache=True,fastmath=True)
def sm(a,b,k):
    h=max(k-abs(a-b),0.)/k
    return min(a,b)-h*h*k*.25
@njit(cache=True,fastmath=True)
def nz(N,x,y,z):
    i=math.floor(x);j=math.floor(y);k=math.floor(z);f=x-i;g=y-j;h=z-k;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);i=int(i);j=int(j);k=int(k);s=0.
    for a in range(2):
        for b in range(2):
            for c in range(2):
                s+=N[(i+a)&63,(j+b)&63,(k+c)&63]*(f if a else 1-f)*(g if b else 1-g)*(h if c else 1-h)
    return s
@njit(cache=True,fastmath=True)
def cone(F,o,v,a,b,ra,rb,k,sub=False):
    """round cone a(ra)->b(rb), smooth union (or subtraction)"""
    R=max(ra,rb)+k+2*v;n=F.shape;lo=[0,0,0];hi=[0,0,0]
    for q in range(3):lo[q]=max(0,int((min(a[q],b[q])-R-o[q])/v));hi[q]=min(n[q],int((max(a[q],b[q])+R-o[q])/v)+2)
    d0=b[0]-a[0];d1=b[1]-a[1];d2=b[2]-a[2];L=d0*d0+d1*d1+d2*d2+1e-9
    for i in range(lo[0],hi[0]):
        x=o[0]+i*v-a[0]
        for j in range(lo[1],hi[1]):
            y=o[1]+j*v-a[1]
            for l in range(lo[2],hi[2]):
                z=o[2]+l*v-a[2];t=(x*d0+y*d1+z*d2)/L;t=min(1.,max(0.,t));e=math.sqrt((x-t*d0)**2+(y-t*d1)**2+(z-t*d2)**2)-(ra+(rb-ra)*t)
                F[i,j,l]=-sm(-F[i,j,l],e,k) if sub else sm(F[i,j,l],e,k)
@njit(cache=True,fastmath=True)
def ell(F,o,v,c,r,M,k,sub=False):
    """rotated ellipsoid; M rows = local axes"""
    R=max(r[0],r[1],r[2])+k+2*v;n=F.shape;lo=[0,0,0];hi=[0,0,0]
    for q in range(3):lo[q]=max(0,int((c[q]-R-o[q])/v));hi[q]=min(n[q],int((c[q]+R-o[q])/v)+2)
    for i in range(lo[0],hi[0]):
        x=o[0]+i*v-c[0]
        for j in range(lo[1],hi[1]):
            y=o[1]+j*v-c[1]
            for l in range(lo[2],hi[2]):
                z=o[2]+l*v-c[2];a=(M[0,0]*x+M[0,1]*y+M[0,2]*z)/r[0];b=(M[1,0]*x+M[1,1]*y+M[1,2]*z)/r[1];g=(M[2,0]*x+M[2,1]*y+M[2,2]*z)/r[2]
                k0=math.sqrt(a*a+b*b+g*g);k1=math.sqrt((a/r[0])**2+(b/r[1])**2+(g/r[2])**2)+1e-9;e=k0*(k0-1)/k1
                F[i,j,l]=-sm(-F[i,j,l],e,k) if sub else sm(F[i,j,l],e,k)
@njit(cache=True,fastmath=True,parallel=True)
def rough(F,N,o,v,amp,fr,octs,lim,off):
    n=F.shape
    for i in prange(n[0]):
        for j in range(n[1]):
            for l in range(n[2]):
                if abs(F[i,j,l])<lim:
                    x=(o[0]+i*v)*fr+off;y=(o[1]+j*v)*fr+off*1.7;z=(o[2]+l*v)*fr+off*.6;s=0.;a=.5
                    for q in range(octs):s+=a*(nz(N,x,y,z)-.5);x=x*2.03+7.1;y=y*2.03+3.3;z=z*2.03+5.7;a*=.55
                    F[i,j,l]+=amp*s*2
def mesh(F,o,v,level=0.):
    from skimage.measure import marching_cubes
    V,T,_,_=marching_cubes(F,level,allow_degenerate=False);return V*v+np.array(o),T[:,::-1]
I3=np.eye(3)
def rot(ax,a):
    c,s=math.cos(a),math.sin(a);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
f3=lambda *a:np.array(a,float)
def figure(seed,wings=0,pose='pray',kneel=0,veil=None,v=.027,lean=0.,H=2.2,halo=False,child=False):
    """robed stone figure ~2.2 m tall facing -y, base at z=0"""
    r=np.random.default_rng(seed);U=r.uniform;o=(-1.5 if wings else -.95,-.85,-.06);sz=(3.0 if wings else 1.9,1.75,H+.75);n=[int(s/v)+1 for s in sz];X,Y,Z=np.meshgrid(*[np.arange(n[q],dtype='f4')*v+o[q] for q in range(3)],indexing='ij')
    h=H*(.74 if kneel else 1.);s=H/2.2;sway=.07*s*np.sin(Z/h*2.6+seed)
    x=X-sway*(1-Z/h);y=Y-lean*Z*Z/h*.4;th=np.arctan2(x,-y);t=np.clip(Z/(h*.80),0,1)
    # robe: flared hem, waist, chest, shoulders
    w=np.interp(t,[0,.12,.35,.55,.68,.86,.96,1],np.array([.47,.42,.35,.285,.27,.335,.30,.13])*s*(1.12 if kneel else 1));dp=np.interp(t,[0,.12,.35,.55,.68,.86,.96,1],np.array([.40,.35,.29,.235,.215,.225,.19,.12])*s*(1.35 if kneel else 1))
    nf=int(r.integers(9,14));ph=U(0,6);fold=(.050*np.abs(np.sin(th*nf*.5+ph+1.3*np.sin(Z*2.2+ph)))+.028*np.sin(th*nf*1.7+Z*4*np.sign(np.sin(seed))+ph))*s*np.clip(1.25-t*1.15,.12,1)
    dg=.03*s*np.sin((Z*7.5+np.abs(x)*9*(1 if seed%2 else -1))+ph)*np.clip(1-np.abs(t-.62)/.34,0,1)
    k0=np.sqrt((x/w)**2+(y/dp)**2);F=((k0-1)*np.minimum(w,dp)*.85-fold-dg).astype('f4');F=np.maximum(F,-Z);F=np.maximum(F,Z-h*.815)
    top=float(h*.80);sx=float(.07*s*math.sin(top/h*2.6+seed)*(1-top/h));ly=lean*top*top/h*.4
    C=lambda a,b,ra,rb,k=.05,sub=False:cone(F,o,v,f3(*a),f3(*b),ra*s,rb*s,k,sub);E=lambda c,rr,R=I3,k=.05,sub=False:ell(F,o,v,f3(*c),f3(*[q*s for q in rr]),np.asarray(R).T.copy(),k,sub)
    # feet
    for q in(-1,1):E((q*.13*s,-.33*s,.05),(.08,.16,.06),k=.03)
    # neck + head, bowed a little
    nod=U(.05,.4);tr=U(-.35,.35);hx,hy,hz=sx+.03*math.sin(tr),ly-.05*s-.12*s*nod,top+.235*s;C((sx,ly,top-.04),(hx,hy+.02,hz-.08),.078,.07,.05)
    R=rot('z',tr)@rot('x',nod);E((hx,hy,hz),(.108,.128,.148),R,.03);f=R@np.array([0,-1,0.]);u=R@np.array([0,0,1.]);c0=np.array([hx,hy,hz]);sd=R@np.array([1.,0,0])
    E(c0+f*.125*s-u*.02*s,(.024,.032,.036),R,.02);E(c0+f*.085*s-u*.098*s,(.05,.045,.035),R,.03)
    for q in(-1,1):E(c0+f*.125*s+sd*q*.045*s+u*.022*s,(.026,.020,.016),R,.012,True)
    E(c0+f*.128*s-u*.066*s,(.036,.014,.009),R,.01,True)
    veil=r.random()<.4 if veil is None else veil
    if veil: # hood falling onto the shoulders
        E(c0-f*.045*s+u*.03*s,(.145,.150,.165),R,.03);C(c0-f*.09*s,(sx,ly+.17*s,top-.32*s),.135,.19,.08)
        for q in(-1,1):C(c0+sd*q*.10*s-u*.02*s,(sx+q*.17*s,ly-.10*s,top-.22*s),.05,.06,.04)
    else:
        E(c0-f*.05*s+u*.045*s,(.128,.135,.138),R,.03)
        for q in range(9):a=q/8*math.pi*1.25-.2;p=c0-f*.075*s+sd*math.cos(a)*.125*s-u*(.01+.05*(q%2))*s;C(p,p-u*U(.10,.20)*s-f*.03*s,.042,.028,.03)
        if r.random()<.45:C(c0+f*.095*s-u*.10*s,c0+f*.13*s-u*U(.20,.32)*s,.062,.03,.04)
    if halo:
        R2=R@rot('x',.15)
        for q in range(26):a0,a1=q*2*math.pi/26,(q+1)*2*math.pi/26;e=lambda a:c0-f*.10*s+u*.05*s+(sd*math.cos(a)+u*math.sin(a))*.24*s;C(e(a0),e(a1),.022,.022,.02)
    # arms with wide sleeves
    sh=[np.array([sx+q*.255*s,ly,top-.085*s]) for q in(-1,1)]
    def arm(q,el,ha,rs=.105):
        S=sh[q];el=np.array(el)*s+np.array([sx,ly,top]);ha=np.array(ha)*s+np.array([sx,ly,top]);C(S,el,.088,.092,.06);C(el,el+(ha-el)*.78,.090,rs,.04);C(el+(ha-el)*.62,el+(ha-el)*.62+np.array([0,.02,-.17*s]),.062,.03,.05);C(el+(ha-el)*.8,ha,.045,.038,.02);E(ha,(.045,.045,.05),k=.025);return ha
    if pose=='pray':arm(0,(-.36,-.12,-.36),(-.025,-.36,-.15));arm(1,(.36,-.12,-.36),(.025,-.36,-.15));C((sx,ly-.36*s,top-.15*s),(sx,ly-.40*s,top+.02*s),.04,.015,.02)
    elif pose=='book':arm(0,(-.36,-.10,-.38),(-.09,-.33,-.36));arm(1,(.36,-.10,-.38),(.11,-.32,-.33));E((sx+.01,ly-.37*s,top-.27*s),(.15,.035,.11),rot('x',-.6),.01)
    elif pose=='raise':arm(0,(-.40,-.08,-.12),(-.46,-.20,.30));arm(1,(.35,-.12,-.38),(.10,-.32,-.28))
    elif pose=='both':arm(0,(-.44,-.10,-.10),(-.55,-.24,.28));arm(1,(.44,-.10,-.10),(.55,-.24,.28))
    elif pose=='trumpet':h_=arm(1,(.34,-.24,-.16),(.10,-.46,.05));arm(0,(-.32,-.26,-.22),(.02,-.62,-.02));C(c0+f*.12*s-u*.07*s,c0+f*.98*s-u*.02*s,.02,.028,.01);C(c0+f*.90*s-u*.02*s,c0+f*1.06*s,.03,.10,.03)
    elif pose=='harp':
        arm(0,(-.36,-.14,-.30),(-.06,-.40,-.10));arm(1,(.38,-.14,-.34),(.20,-.40,-.22));q=np.array([sx+.08*s,ly-.38*s,top-.62*s]);C(q,q+np.array([-.05,0,.72])*s,.03,.028,.02);C(q,q+np.array([.34,0,.46])*s,.045,.035,.02);C(q+np.array([-.05,0,.72])*s,q+np.array([.16,0,.60])*s,.032,.03,.02);C(q+np.array([.16,0,.60])*s,q+np.array([.34,0,.46])*s,.03,.03,.02)
        for k in range(5):p=q+np.array([.06+.055*k,0,.08+.075*k])*s;C(p,p+np.array([-.02,0,.52-.075*k])*s,.007,.007,.004)
    elif pose=='violin':arm(0,(-.40,-.16,-.16),(-.34,-.44,.04));arm(1,(.40,-.14,-.26),(.12,-.42,-.06));E((sx-.12*s,ly-.30*s,top+.0*s),(.10,.045,.17),rot('y',.9),.015);C((sx-.22*s,ly-.36*s,top+.02*s),(sx-.44*s,ly-.46*s,top+.06*s),.018,.015,.01);C((sx+.18*s,ly-.42*s,top-.12*s),(sx-.24*s,ly-.42*s,top+.16*s),.011,.011,.006)
    elif pose=='hold': # cradling an infant
        arm(0,(-.36,-.12,-.40),(.04,-.34,-.34));arm(1,(.36,-.12,-.40),(-.02,-.36,-.30));C((sx-.17*s,ly-.31*s,top-.27*s),(sx+.12*s,ly-.33*s,top-.20*s),.085,.07,.04);E((sx+.21*s,ly-.33*s,top-.13*s),(.068,.075,.078),k=.02)
    elif pose=='staff':arm(0,(-.38,-.10,-.34),(-.40,-.36,-.18));arm(1,(.35,-.08,-.40),(.18,-.28,-.44));C((sx-.42*s,ly-.38*s,-.0),(sx-.39*s,ly-.37*s,top+.42*s),.024,.022,.01);E((sx-.39*s,ly-.37*s,top+.46*s),(.05,.05,.06),k=.02)
    elif pose=='down':arm(0,(-.36,-.04,-.42),(-.33,-.16,-.74));arm(1,(.36,-.04,-.42),(.33,-.16,-.74))
    # mantle across the body
    for q in range(4):a=q/3;C((sx-.27*s+.05*a,ly-.06*s,top-.10*s-.05*a),(sx+.24*s-.04*a,ly-.23*s,top-.62*s-.15*a),.05,.055,.05)
    if wings: # folded, feathered wings
        op=.10+.22*(wings-1)
        for q in(-1,1):
            up=np.array([q*math.sin(op+.10),.10,math.cos(op+.10)]);up/=np.linalg.norm(up);ac=np.cross(up,[0,1.,0]);ac/=np.linalg.norm(ac);bk=np.cross(ac,up);Rw=np.stack([ac,bk,up],1);b0=np.array([sx+q*.27*s,ly+.19*s,top+.02*s])
            E(b0+up*.10*s,(.17,.055,.44),Rw,.04);dn=np.array([q*math.sin(.16+op),.16,-math.cos(.16+op)]);dn/=np.linalg.norm(dn);ac2=np.cross(dn,[0,1.,0]);ac2/=np.linalg.norm(ac2);Rd=np.stack([ac2,np.cross(ac2,dn),dn],1);b1=b0+np.array([q*.09,.03,-.10])*s
            E(b1+dn*.46*s,(.155,.04,.66),Rd,.05)
            for k in range(6): # long primaries
                w_=(k-2.5)/2.5;p0=b1+ac2*w_*.11*s+dn*.05*s;p1=b1+ac2*w_*.13*s+dn*(1.06-.16*abs(w_-.3*q))*s;C(p0,p1,.026,.020,.012);C(p0+ac2*.024*s-np.array([0,.045,0])*s,p1+ac2*.022*s-np.array([0,.04,0])*s,.013,.009,.012,True)
            for k in range(5): # coverts on the raised bend
                w_=(k-2)/2;p0=b0+ac*w_*.11*s-up*.12*s;p1=b0+ac*w_*.09*s+up*(.50-.10*w_*w_)*s;C(p0-np.array([0,.03,0])*s,p1,.030,.018,.012)
    if kneel:
        for q in(-1,1):C((q*.14*s,-.12*s,.30*s),(q*.16*s,-.42*s,.13*s),.15,.12,.08)
    rough(F,_n,np.array(o),v,.014*s,9.,3,.10,seed*3.7);F[0]=F[-1]=1;F[:,0]=F[:,-1]=1;F[:,:,0]=F[:,:,-1]=1
    return mesh(F,o,v)
def fold_plinth(V,T,h=.22,w=.55):
    return V,T
CAST=[dict(seed=1,pose='pray'),dict(seed=2,pose='book',veil=False),dict(seed=3,pose='hold',veil=True,halo=True),dict(seed=4,pose='staff',veil=False),dict(seed=5,pose='raise',veil=False),dict(seed=6,pose='down',veil=True),dict(seed=7,pose='pray',kneel=1,veil=True),dict(seed=8,pose='both',kneel=1,veil=False),
 dict(seed=9,pose='trumpet',wings=1,veil=False),dict(seed=10,pose='harp',wings=1,veil=False),dict(seed=11,pose='violin',wings=1,veil=False),dict(seed=12,pose='pray',wings=1.5,veil=False),dict(seed=13,pose='both',wings=2,veil=False),dict(seed=14,pose='book',wings=1,veil=True,lean=.12)]
def _vol(lo,hi,v):
    n=[int((h-l)/v)+1 for l,h in zip(lo,hi)];return np.full(n,9.,'f4'),np.array(lo,float)
def dove(seed,v=.022):
    F,o=_vol((-.75,-.6,-.35),(.75,.6,.6),v);C=lambda a,b,ra,rb,k=.03,sub=False:cone(F,o,v,f3(*a),f3(*b),ra,rb,k,sub);up=(.35,.05,.6)[seed%3]
    C((0,-.12,0),(0,.16,-.02),.125,.085,.05);C((0,-.16,.03),(0,-.30,.13),.085,.075,.05);C((0,-.36,.12),(0,-.44,.10),.03,.008,.02)
    for q in(-2,-1,0,1,2):C((q*.02,.15,-.02),(q*.065,.48,-.03),.035,.028,.02)
    for s in(-1,1):
        for k in range(8):a=.95-k*.21;l=.62-.045*k;C((s*.07,-.04+.02*k,.06),(s*(.10+l*math.cos(a)*.95),-.12+.055*k+.05*k*(1-a),.07+l*math.sin(a)*up+.10),.05,.026,.022)
    F[0]=F[-1]=1;F[:,0]=F[:,-1]=1;F[:,:,0]=F[:,:,-1]=1;return mesh(F,o,v)
def evang(kind,v=.075):
    """winged symbol of an evangelist: 0 angel, 1 lion, 2 ox, 3 eagle; about 8 m tall"""
    F,o=_vol((-4.6,-2.4,-.3),(4.6,2.6,9.2),v);C=lambda a,b,ra,rb,k=.15,sub=False:cone(F,o,v,f3(*a),f3(*b),ra,rb,k,sub);E=lambda c,r,R=I3,k=.15,sub=False:ell(F,o,v,f3(*c),f3(*r),np.asarray(R).T.copy(),k,sub)
    C((0,0,0),(0,0,.6),1.35,1.1,.1);C((0,0,.5),(0,-.05,3.3),1.0,1.05,.4);C((0,-.05,3.3),(0,-.15,4.3),1.05,.62,.4)
    for k in range(11):a=k/11*2*math.pi;C((1.1*math.cos(a),1.0*math.sin(a),.4),(.85*math.cos(a+.3),.8*math.sin(a+.3),3.2),.16,.10,.08)
    for s in(-1,1): # raised wings: two tiers of broad feathers
        for k in range(10):
            a=1.42-k*.13;l=4.9-.27*k;b=np.array([s*.55,.45,3.2]);e=b+np.array([s*math.cos(a)*l*.86,.25+.05*k,math.sin(a)*l]);m=b+(e-b)*.6+np.array([s*.12,0,.10]);C(b,m,.24,.30,.10);C(m,e,.30,.10,.06)
        for k in range(8):a=1.36-k*.17;l=2.7-.15*k;b=np.array([s*.6,.25,3.1]);e=b+np.array([s*math.cos(a)*l*.9,.05,math.sin(a)*l]);C(b,e,.26,.16,.07)
        C((s*.85,-.1,3.5),(s*1.15,-.75,2.5),.34,.28,.15);C((s*1.15,-.75,2.5),(s*.45,-1.25,2.35),.28,.17,.12)
    for s in(-1,1):E((s*.42,-1.42,2.55),(.52,.07,.62),rot('y',s*.10)@rot('x',-.25),.05)
    if kind==0:
        E((0,-.25,5.2),(.50,.56,.68),k=.1);E((0,-.02,5.35),(.60,.58,.66),k=.1);E((0,-.80,5.15),(.09,.12,.14),k=.06)
        for s in(-1,1):E((s*.19,-.78,5.28),(.10,.08,.06),k=.04,sub=True);C((s*.50,.05,5.2),(s*.62,.1,4.3),.2,.12,.1)
    elif kind==1:
        E((0,-.35,5.1),(.56,.62,.62),k=.1);E((0,-.98,4.92),(.30,.34,.28),k=.12);E((0,-1.28,5.05),(.12,.08,.09),k=.04)
        for k in range(22):a=k/22*2*math.pi;C((.5*math.cos(a),-.15,5.1+.55*math.sin(a)),(1.02*math.cos(a+.18),.12+.12*(k%2),5.05+1.0*math.sin(a+.18)),.24,.09,.08)
        for s in(-1,1):E((s*.24,-.88,5.28),(.11,.10,.07),k=.04,sub=True)
    elif kind==2:
        E((0,-.35,5.1),(.50,.60,.62),k=.1);C((0,-.6,5.0),(0,-1.35,4.6),.42,.33,.12);E((0,-1.62,4.55),(.33,.16,.24),k=.08)
        for s in(-1,1):C((s*.40,-.3,5.55),(s*1.0,-.35,5.75),.18,.13,.08);C((s*1.0,-.35,5.75),(s*1.12,-.5,6.35),.13,.03,.05);C((s*.5,-.2,5.2),(s*1.05,-.1,5.0),.16,.08,.08);E((s*.36,-.86,5.12),(.10,.10,.09),k=.04,sub=True)
    else:
        E((0,-.25,5.2),(.44,.58,.50),k=.1);C((0,-.7,5.22),(0,-1.22,5.0),.24,.05,.08);C((0,-1.2,5.02),(0,-1.24,4.80),.07,.02,.03)
        for k in range(12):a=k/12*2*math.pi;C((.42*math.cos(a),-.05+.36*math.sin(a),4.95),(.75*math.cos(a),-.05+.7*math.sin(a),4.1),.13,.05,.05)
        for s in(-1,1):E((s*.30,-.62,5.34),(.09,.10,.07),k=.04,sub=True)
    rough(F,_n,o,v,.05,2.2,3,.3,kind*5.1);F[0]=F[-1]=1;F[:,0]=F[:,-1]=1;F[:,:,0]=F[:,:,-1]=1;return mesh(F,o,v)
