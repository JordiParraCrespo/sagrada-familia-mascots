"""the ground behind the church, bare until now: pavements along the streets, the hoarding round the site, Gaudí's little school with its wavy roof, the foot of the second crane, the masons' store,
the site office, the paved square before the portal with the visitors' barriers, coaches and cars at the kerb.
build(K): the same for the renderer (K.f, fine) and for the page (coarse); put() in the running scene, web() for the page.  All of it lies in the shade of the church; nothing stands in front of y = 22."""
import numpy as np,math,pickle,os
from yard import *
from yard import At,hx,dusty,prism,lathe,W1,G0
D_='./'
TOP=.205 # what lies on the ground stands clear of its unevenness
CREAM=hx('CFC8B8');GREY=hx('9C9E9E');BLUE=hx('3E6F9E')
def slabs(K,x0,x1,y0,y1,z,lx,ly,m,col,g,var=.075,every=5):
    """paving stones: no two quite the same grey; the page gets fields of them"""
    if not K.f:lx*=every;ly*=every;var*=.3
    nx,ny=max(1,round((x1-x0)/lx)),max(1,round((y1-y0)/ly));X=np.linspace(x0,x1,nx+1);Y=np.linspace(y0,y1,ny+1);i,j=np.meshgrid(np.arange(nx),np.arange(ny),indexing='ij');i,j=i.ravel(),j.ravel();e=.006 if K.f else 0.
    V=np.stack([np.stack([X[i+a]+(e if a==0 else -e),Y[j+b]+(e if b==0 else -e),np.full(len(i),z)+(g.normal(size=len(i))*.002 if K.f else 0)],-1) for a,b in((0,0),(1,0),(1,1),(0,1))],1).reshape(-1,3)
    o=np.arange(len(i))[:,None]*4;T=np.concatenate([o+[0,1,2],o+[0,2,3]]);c=1+var*(g.random(len(i))-.5)*2;c*=1-.22*(g.random(len(i))<.05);C=(np.asarray(col)*np.ones(3))[None]*c[:,None]
    K_add(K,m,V,T,np.repeat(C,4,0))
    if K.f:K.box(m,((x0+x1)/2,(y0+y1)/2,z-.030),(x1-x0,y1-y0,.05),0.,np.asarray(col)*np.ones(3)*.45) # the joints
def K_add(K,m,V,T,C):
    d=K.q.setdefault(m,[[],[],[],0]);d[0].append(np.asarray(V,float));d[1].append(np.asarray(T,int)+d[3]);d[2].append(np.asarray(C,float));d[3]+=len(V)
def kerb(K,a,b,z,g,w=.28):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);yaw=math.atan2(d[1],d[0]);n=int(L/1.0) if K.f else max(1,int(L/12))
    for i in range(n):c=a+d*(i+.5)/n;K.box('concrete',(c[0],c[1],(z+.012-.05)/2),(L/n-(.012 if K.f else 0),w,z+.012+.05),yaw,np.ones(3)*1.12*g.uniform(.88,1.1))
def panel(K,x,y,yaw,g,L=2.35,H=2.15,col=GREY,face=None):
    """one sheet of the hoarding: ribbed steel between two posts, held from behind by a block of concrete. The street is on the left-hand side (b > 0)"""
    F=At(K,x,y,yaw);c=dusty(col,.10)*g.uniform(.90,1.08)
    if K.f:
        n=int(L/.052);t=np.arange(n+1)/n;o=np.array([0,0,1,1])[np.arange(n+1)%4]*.030;G=np.stack([np.stack([-L/2+t*L,o,np.full(n+1,h)],-1) for h in np.linspace(.07,H,7)]);j=np.linspace(0,1,7)[:,None];C=np.clip(1-.30*np.exp(-(j/.13)**2)*(.6+.4*g.random((1,n+1)))-.06*g.random((7,n+1)),.4,1)[...,None]*c;F.sheet('plastic',G,C)
        F.box('galv',(0,-.03,H-.02),(L,.05,.05),W1);F.box('galv',(0,-.03,.62),(L,.04,.05),W1);F.tube('galv',[(L/2,-.05,1.55),(L/2,-1.05,.24)],.022,6,W1)
    else:F.box('plastic',(0,.015,H/2+.03),(L,.03,H),c*.92)
    F.box('galv',(L/2,-.04,H/2+.05),(.07,.07,H+.10),W1);F.box('concrete',(L/2,-1.0,.13),(.62,.42,.27),W1*.95)
    if face is not None:F.box('plastic',(0,.036,1.16),(L-.10,.010,1.55),face);F.box('plastic',(-.1,.043,1.62),(L*.62,.006,.20),np.asarray(face)*.25);K.f and [F.box('plastic',(-.30+.05*i,.043,1.30-.13*i),(L*(.50-.06*i),.006,.045),np.asarray(face)*.35) for i in range(4)]
def run(K,a,b,g,gap=(),faces={},col=GREY):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;n=int(round(L/2.35));w=L/n;yaw=math.atan2(d[1],d[0])
    for i in range(n):
        e=np.random.default_rng(int(g.integers(1<<31)))
        if i in gap:continue
        c=a+d*w*(i+.5);panel(K,c[0],c[1],yaw,e,w,col=col if e.random()>.10 else hx('6F8494') if e.random()<.5 else hx('B7B2A4'),face=faces.get(i))
def school(K,x,y,yaw,g):
    """the school Gaudí built for the masons' children: thin walls of brick that stand because they wave, and a roof that swings like a sheet of paper"""
    F=At(K,x,y,yaw,z=G0);L,W=20.,9.6;lam=4.;f=K.f;br=hx('B9885C')*1.25;tile=hx('A9805C')*1.15;H=4.75
    roof=lambda a,b:H+.66*np.sin(2*pi*a/lam)*(b/(W/2))
    out=lambda a:.30*np.sin(2*pi*a/lam)
    n=121 if f else 41;A=np.linspace(-L/2,L/2,n);rows=(18 if f else 3)
    for s in(-1,1): # the long walls
        t=np.linspace(0,1,rows);b=s*(W/2+out(A)*s*-1);top=roof(A,b)-.06;G=np.stack([np.stack([A,b,.0+top*q],-1) for q in t]);k=1-.20*np.exp(-t/.10)[:,None]+.05*np.sin(A*7.3+t[:,None]*31);C=(k*(1+(.10*(g.random((rows,n))-.5) if f else 0)))[...,None]*br
        F.sheet('concrete',G if s<0 else G[::-1],C)
        for i in range(5): # tall windows in the hollows, each in its frame of brick
            a=-L/2+lam*(i+.5)+(lam*.25 if s>0 else -lam*.25)*(1 if 1 else 0)
            if abs(a)>L/2-.8:continue
            yy=s*(W/2-out(a)*s)+s*.03;F.box('carg',(a,yy,2.05),(1.05,.10,1.75),W1);F.box('concrete',(a,yy+s*.05,1.10),(1.45,.22,.14),br*.9);F.box('concrete',(a,yy+s*.05,3.02),(1.45,.20,.16),br*.92)
            for u in(-.62,.62):F.box('concrete',(a+u,yy+s*.03,2.05),(.15,.16,1.85),br*.95)
            if f:F.box('plastic',(a,yy+s*.055,2.05),(.05,.02,1.75),CREAM);F.box('plastic',(a,yy+s*.055,2.25),(1.05,.02,.05),CREAM)
    m=61 if f else 17;B=np.linspace(-W/2,W/2,m)
    for s in(-1,1): # the ends
        t=np.linspace(0,1,rows);a=s*(L/2+.26*np.sin(2*pi*B/3.2));top=roof(np.full(m,s*L/2),B)-.06;G=np.stack([np.stack([a,B,top*q],-1) for q in t]);k=1-.20*np.exp(-t/.10)[:,None];C=np.broadcast_to(k[...,None]*br,(rows,m,3)).reshape(-1,3).reshape(rows,m,3);F.sheet('concrete',G if s>0 else G[::-1],C.copy())
        F.box('carg' if s>0 else 'timber',(s*(L/2+.02),0,1.20),(.12,1.5,2.35),W1);F.box('concrete',(s*(L/2+.06),0,2.46),(.20,1.95,.18),br*.92)
    # the roof: tiles laid flat, thin at the eaves, a little moss and soot
    na,nb=(161,27) if f else (41,7);A=np.linspace(-L/2-.45,L/2+.45,na);B=np.linspace(-W/2-.55,W/2+.55,nb);X,Y=np.meshgrid(A,B,indexing='ij');Z=roof(X,Y)
    c=(1+(.22*(g.random((na,nb))-.5) if f else 0))*(1-.18*(np.sin(X*1.1+2*np.sin(Y*.9))>.72))
    F.sheet('concrete',np.stack([X,Y,Z+.05],-1),c[...,None]*tile);F.sheet('concrete',np.stack([X,Y,Z-.05],-1)[::-1],np.broadcast_to(br*.7,(na,nb,3)).copy())
    E=np.concatenate([np.stack([X[:,0],Y[:,0],Z[:,0]],-1),np.stack([X[-1],Y[-1],Z[-1]],-1)[1:],np.stack([X[::-1,-1],Y[::-1,-1],Z[::-1,-1]],-1)[1:],np.stack([X[0,::-1],Y[0,::-1],Z[0,::-1]],-1)[1:]]);F.sheet('concrete',np.stack([E-[0,0,.055],E+[0,0,.055]]),br*.8)
    F.box('concrete',(L/2+1.0,0,.08),(1.6,2.6,.16),W1)
def cabin(K,x,y,z,yaw,g,stripe=BLUE,door=False):
    """one box of the site office"""
    F=At(K,x,y,yaw,z=z);L,W,H=6.0,2.44,2.62;c=dusty(hx('DCDAD2'),.10)*g.uniform(.93,1.04);F.box('plastic',(0,0,H/2+.03),(L-.04,W-.04,H-.10),c)
    for h in(.09,H-.05):F.box('plastic',(0,0,h),(L,W,.17),dusty(stripe,.12))
    for a in(-1,1):
        for b in(-1,1):F.box('plastic',(a*(L/2-.06),b*(W/2-.06),H/2),(.13,.13,H),dusty(stripe,.12))
    for s in(-1,1):
        for a in((-1.55,1.55) if not(door and s<0) else(1.55,)):
            F.box('plastic',(a,s*(W/2+.004),1.62),(1.62,.03,1.12),c*1.05);F.box('carg',(a,s*(W/2+.016),1.62),(1.46,.02,.96),W1);K.f and F.box('plastic',(a+.35,s*(W/2+.024),1.90),(.74,.012,.40),(.75,.74,.70))
        if door and s<0:F.box('plastic',(-1.55,s*(W/2+.012),1.14),(.95,.03,2.05),hx('7D8890'))
    F.box('plastic',(-L/2-.16,.4,1.9),(.30,.78,.56),(.70,.70,.67))
def coach(K,x,y,yaw,col,stripe,g):
    """a visitors' coach at the kerb"""
    F=At(K,x,y,yaw,z=0.);L,W,H=12.2,2.5,3.52;c=np.asarray(col);prism(F,'plastic',[(L/2-.02,.32),(L/2,1.15),(L/2-.13,2.45),(L/2-.62,H),(-L/2+.12,H),(-L/2,H-.35),(-L/2,.34)],-W/2,W/2,c,.07 if K.f else 0.);k=W1
    F.add('carg',[(L/2-.035,-1.12,1.35),(L/2-.035,1.12,1.35),(L/2-.30,1.08,2.85),(L/2-.30,-1.08,2.85)],[(0,1,2),(0,2,3)],k)
    for s in(-1,1):
        F.box('carg',(-.25,s*(W/2+.004),2.28),(L-1.5,.016,1.02),k);F.box('plastic',(-.3,s*(W/2+.004),1.32),(L-1.2,.012,.30),stripe);F.box('plastic',(-2.6,s*(W/2+.004),.95),(4.2,.012,.42),stripe)
        for a in(3.75,-2.75,-4.05):wheel(F,a,s*1.10,.50,.29,s)
        F.box('plastic',(L/2-.10,s*.86,.86),(.14,.42,.20),(.85,.85,.82));F.box('plastic',(-L/2+.03,s*1.02,1.05),(.08,.22,.55),hx('8E1712'))
        if K.f:[F.box('plastic',(-5.2+1.45*i,s*(W/2+.014),2.28),(.06,.012,1.04),hx('17181A')) for i in range(8)]
    F.box('carg',(-L/2-.004,0,2.35),(.02,2.0,.95),k);F.box('plastic',(-1.6,0,H+.11),(2.9,1.7,.24),c*.92);F.box('plastic',(3.1,0,H+.05),(.8,.8,.12),c*.85)
def car(K,x,y,yaw,kind,col):
    """a parked car of the same make as those in the streets"""
    F=At(K,x,y,yaw,z=0.)
    if K.f:
        J=_cars();q=J[(kind,col)] if (kind,col) in J else next(v for k,v in J.items() if k[0]==kind)
        for m,V,T,C,_ in q:F.add(m,np.asarray(V),np.asarray(T),np.asarray(C) if np.ndim(C)>1 and len(C)==len(V) else(C if np.ndim(C)==1 else W1))
        return
    q=_cars();v=q[(kind,col)] if (kind,col) in q else next(v for k,v in q.items() if k[0]==kind);P=np.vstack([np.asarray(V) for m,V,T,C,_ in v if m=='carp']);lo,hi=P.min(0),P.max(0);c0=next(C for m,V,T,C,_ in v if m=='carp');c0=np.asarray(c0,float).reshape(-1,3).mean(0);a0,a1,h=lo[0],hi[0],hi[2];w=(hi[1]-lo[1])/2-.04
    prism(F,'plastic',[(a1,.30),(a1-.03,.68),(a1-.95,.95),(a1-1.75,h-.02),(a0+.85,h-.03),(a0+.12,.98),(a0,.34)],-w,w,c0);k=(.035,.04,.045)
    for s in(-1,1):F.add('plastic',[(a1-1.25,s*(w+.006),.98),(a1-1.82,s*(w+.006),h-.10),(a0+.95,s*(w+.006),h-.11),(a0+.40,s*(w+.006),1.0)],[(0,1,2),(0,2,3)],k);[wheel(F,a,s*(w-.10),.32,.20,s) for a in(a1-.82,a0+.82)]
    F.add('plastic',[(a1-1.0,-w*.86,.975),(a1-1.0,w*.86,.975),(a1-1.72,w*.80,h-.05),(a1-1.72,-w*.80,h-.05)],[(0,1,2),(0,2,3)],k)
_C=None
def _cars():
    global _C
    if _C is None:_C=pickle.load(open(D_+'cars4.pkl','rb'))
    return _C
def lamp(K,x,y,yaw,h=8.6):
    F=At(K,x,y,yaw,z=G0);dark=hx('4A5052');F.tube('plastic',[(0,0,0),(0,0,1.1)],.095,10 if K.f else 4,dark);F.tube('plastic',[(0,0,1.1),(0,0,h)],.060,8 if K.f else 4,dark);F.tube('plastic',[(0,0,h-.5),(.25,0,h-.05),(1.5,0,h+.12)],.040,6 if K.f else 3,dark);F.box('plastic',(1.75,0,h+.13),(.72,.30,.10),dark);F.box('plastic',(1.75,0,h+.075),(.56,.22,.02),(.85,.84,.80));F.box('concrete',(0,0,.04),(.55,.55,.10),W1)
def kiosk(K,x,y,yaw,g):
    F=At(K,x,y,yaw,z=G0);c=dusty(hx('2F4A3E'),.10);F.box('plastic',(0,0,1.32),(3.2,2.2,2.6),c);F.box('plastic',(0,0,2.70),(3.7,2.7,.12),c*1.2);F.box('carg',(0,-1.106,1.75),(2.3,.02,.95),W1);F.box('plastic',(0,-1.28,1.18),(2.6,.36,.05),(.72,.71,.68));F.box('plastic',(0,-1.13,2.42),(2.9,.02,.26),hx('E4E0D4'))
    G=np.stack([np.stack([np.linspace(-1.5,1.5,7),np.full(7,-1.12-d),np.full(7,2.55-.30*d-.10*(d>1.0))],-1) for d in(0.,.5,1.0,1.08)]);F.sheet('awning',G,hx('B9AF98'))
def drum(K,x,y,z,g):
    F=At(K,x,y,g.uniform(0,3),z=z);h=g.uniform(.85,1.05);r=.52;n=24 if K.f else 9;lathe(F,'stonenew',(0,0,0),(0,0,h),[(r*.97,0),(r,.03),(r,.97),(r*.97,1)],n,W1 if K.f else(.62,.53,.37))
def ballast(K,x,y,z,g):
    """what keeps the crane upright: blocks of concrete round its foot, a cabinet with its cable, a fence"""
    r=1.95
    for l in range(3):
        for s in(-1,1):
            for a in(-1.18,1.18):K.box('concrete',(x+a,y+s*r,z+.02+.52+1.06*l),(2.28,1.02,1.03),g.normal()*.006,W1*g.uniform(.86,1.10));K.f and [K.tube('galv',[(x+a+u,y+s*r-.09,z+1.05+1.06*l),(x+a+u,y+s*r-.07,z+1.14+1.06*l),(x+a+u,y+s*r+.07,z+1.14+1.06*l),(x+a+u,y+s*r+.09,z+1.05+1.06*l)],.014,6,W1) for u in(-.7,.7)]
    F=At(K,x+3.0,y-2.5,0.,z=z);F.box('plastic',(0,0,.95),(.62,1.15,1.9),dusty(hx('8D9296'),.12));F.box('plastic',(0,0,1.93),(.72,1.25,.06),hx('70757A'));F.box('plastic',(.316,.2,1.35),(.008,.30,.26),hx('D8B21C'))
    for i in range(4): # the fence, with its gate on the side of the church
        for s in(-1,1):
            fence(K,x-5.3+3.5*i,y+s*5.6,0.,g)
            if not(s<0 and 0):fence(K,x+s*7.05,y-5.0+3.4*i if i<3 else y+5.0-.0,pi/2,g) if i<3 else None
def build(K,seed=20):
    g=np.random.default_rng(seed);R=lambda:np.random.default_rng(int(g.integers(1<<31)))
    # pavements: grey tiles behind a granite kerb
    pav=np.array([1.02,1.0,.97]);slabs(K,-90.,44.,55.75,59.72,TOP,1.2,1.2,'concrete',pav,R());slabs(K,-89.72,-85.95,-20.,55.75,TOP,1.2,1.2,'concrete',pav,R());slabs(K,39.9,43.72,22.5,55.75,TOP,1.2,1.2,'concrete',pav,R())
    kerb(K,(-90,59.86),(44,59.86),TOP,R());kerb(K,(-89.86,-20),(-89.86,59.7),TOP,R());kerb(K,(43.86,22.5),(43.86,59.7),TOP,R())
    # hoarding; what hangs on it
    F1=hx('E6E0D0');F2=hx('C96F3A');F3=hx('7F9AA8');F4=hx('D9CFB4')
    run(K,(-27.6,55.3),(-85.4,55.3),R(),gap=(9,10),faces={2:F1,3:F1,4:F2,7:F3,13:F1,14:F1,15:F4,16:F4,20:F2,21:F1});run(K,(-85.4,55.3),(-85.4,-19.),R(),faces={5:F1,6:F1,7:F1,12:F3,13:F2,21:F1,22:F4});run(K,(39.4,55.3),(27.4,55.3),R(),faces={1:F1,2:F2});run(K,(39.4,24.),(39.4,55.3),R(),faces={4:F1,5:F1});run(K,(-27.6,37.2),(-27.6,55.3),R(),faces={3:F1,4:F1})
    run(K,(27.4,55.3),(27.4,33.2),R(),faces={2:F4,3:F1})
    for s in(-1,1):fence(K,-50.6+s*1.75,55.3+.5*s,.12*s,R()) # the gate stands ajar
    school(K,-71.6,43.6,.0,R())
    # the school's yard: gravel is what lies there; a bench, a low wall of brick
    for i in range(3):K.box('stonemid',(-78.+6.2*i,36.6,G0+.24),(1.9,.5,.46),0.,W1)
    # the crane
    K.box('concrete',(-44.,40.,.80),(7.0,7.0,1.602),0.,W1*.96) if not K.f else None
    ballast(K,-44.,40.,1.6,R())
    e=R();reel(K,-38.4,35.2,.6,.62,.62,e,'B5531E');hose(K,[(-41.,37.4,),(-39.2,36.2),(-36,33.6),(-31,31.6),(-27,27.4),(-25.6,24.6)],.03,hx('26272A'),R())
    # the masons' store along the nave
    for i in range(9):
        x=-79.4+3.45*i;blocks(K,x,26.9,pi/2+g.normal()*.02,int(g.integers(3,5)),R())
        if i not in(3,4):blocks(K,x+.3,30.3,pi/2+g.normal()*.02,int(g.integers(2,5)),R())
    e=R()
    for i in range(3):
        for j in range(2):pallet(At(K,-36.6+1.5*i,47.2+1.4*j,0.));drum(K,-36.6+1.5*i,47.2+1.4*j,G0+.145,e)
    lorry(At(K,-55.6,48.9,.05),R(),dusty(hx('B9462C'),.08));telehandler(At(K,-48.6,29.6,.55),R());forms(K,-60.2,34.6,.05,7,R());forms(K,-60.4,36.4,.03,5,R(),'B23A25')
    tubes(K,-34.4,52.9,.02,6.,R(),11,9);planks(K,-34.2,51.2,.0,4.4,1.1,10,R());cage(K,-66.4,51.4,.03,6.2,.44,R());cage(K,-66.6,52.1,.02,6.0,.42,R());skip(K,-58.4,53.0,.04,hx('3E5A45')*.95,R());skip(K,-73.6,52.6,-.03,hx('C99A1E'),R(),'wood')
    for i,(x,y) in enumerate(((-79.2,52.8),(-78.0,52.9),(-76.9,52.7),(-79.0,51.6),(-34.6,44.2),(-33.4,44.3))):bulkbag(K,x,y,R(),.9+.12*(i%2))
    for i,(x,y) in enumerate(((-30.2,41.2),(-30.1,39.8),(-30.3,38.4),(-31.6,41.1),(-31.5,39.7))):brickpallet(K,x,y,R().normal()*.05,R())
    # beside the nave's end, along the street
    container(At(K,-82.6,14.2,pi/2),hx('2C5684'),R());container(At(K,-82.5,7.6,pi/2+.01),hx('8C8F8C'),R());skip(K,-82.4,1.0,pi/2,hx('9C4A2E'),R(),'wood');planks(K,-82.6,-5.2,pi/2,4.6,1.1,9,R());tubes(K,-81.6,-5.4,pi/2,6.,R(),8,8);emptypallets(K,-82.8,-10.4,.05,11,R());emptypallets(K,-81.3,-10.6,-.04,7,R());generator(K,-82.2,-14.4,pi/2,R(),'E0DDD3')
    # the office of the site: three by two boxes, two storeys, a gallery and a stair
    for l in range(2):
        for i in range(3):
            for j in range(2):cabin(K,30.2+2.46*i,42.2+6.05*j,G0+.12+2.66*l,pi/2,R(),door=(j==0 and i==0))
    F=At(K,28.55,45.2,pi/2);F.box('galv',(0,0,2.72),(12.4,1.0,.06),W1)
    for a in np.linspace(-6.1,6.1,8 if K.f else 4):F.box('galv',(a,.45,1.95),(.06,.06,3.7),W1)
    for h in(3.25,3.78):F.box('galv',(0,.45,h),(12.4,.05,.05),W1)
    F=At(K,28.55,37.0,pi/2);n=13;[F.box('galv',(-2.3+4.3*i/n,0,.10+2.62*i/n),(.30,.90,.045),W1) for i in range(n+1)];[F.tube('galv',[(-2.4,s*.47,.95),(2.1,s*.47,3.7)],.022,6 if K.f else 3,W1) for s in(-1,1)];[F.tube('galv',[(-2.4,s*.47,.02),(2.1,s*.47,2.72)],.050,6 if K.f else 3,W1) for s in(-1,1)]
    container(At(K,36.4,34.3,.0),hx('4E6E58'),R());van(K,31.6,29.6,.12,'van',0);car(K,37.0,28.2,1.62,'estate',4);[toilet(K,29.2+1.4*i,34.0,0.,hx(c)) for i,c in enumerate(('2C6A9A','2C6A9A'))]
    # the square before the portal: large pale slabs, barriers for those who wait, two kiosks, benches, lamps along the street
    slabs(K,-27.2,27.,33.4,55.75,TOP,2.0,1.0,'stonemid',np.array([.92,.95,1.02]),R(),.06,4)
    for r,(y,x0,n) in enumerate(((53.2,-21.0,8),(51.6,-23.4,8),(50.0,-21.0,8))):
        for i in range(n):barrier(K,x0+2.42*i,y,.02*math.sin(i*1.7+r),R(),np.array([.50,.51,.52]))
    kiosk(K,-24.6,47.2,pi/2+.02,R());kiosk(K,23.4,49.2,-pi/2,R())
    for x,y in((8.,53.4),(12.5,53.4),(17.,53.4),(-8.,37.6),(8.,37.6)):K.box('stonemid',(x,y,G0+.27),(2.3,.62,.50),0.,W1*1.05)
    for i in range(9):lamp(K,-82.+14.6*i,58.9,pi/2+.0)
    for i in range(4):lamp(K,-88.8,-8.+17.*i,pi)
    # at the kerb
    coach(K,-3.4,61.45,pi,(.80,.80,.78),hx('B23A25'),R());coach(K,10.6,61.5,pi,hx('3B5F7E')*1.2,hx('D9D5C8'),R())
    e=R()
    for i,(x,k,c) in enumerate(((-83.,'hatch',3),(-77.4,'sedan',1),(-71.8,'small',5),(-66.4,'estate',0),(-36.2,'hatch',8),(-30.6,'suv',2),(-24.6,'small',7),(-19.0,'sedan',6),(33.6,'hatch',1),(39.2,'estate',7))):car(K,x,61.15+e.normal()*.05,pi+e.normal()*.012,k,c)
def web():
    """as clutter.web()"""
    from clutter import Kit,FLAT
    from web7 import vn
    K=Kit(False);build(K);V,T,C,N,M=[],[],[],[],[];o=0
    for m,(v,t,c,_) in K.q.items():v,t,c=np.vstack(v),np.vstack(t),np.vstack(c);q=v[t].reshape(-1,3);f=np.arange(len(q)).reshape(-1,3);k=(c*np.array(FLAT.get(m,(1,1,1))))[t].reshape(-1,3).clip(.01,.9);n=vn(v,t)[t].reshape(-1,3) if m=='awning' else vn(q,f);V.append(q);T.append(f+o);C.append(k);N.append(n);road=np.repeat(q.reshape(-1,3,3)[...,1].min(1)>60.05,3);M+=['cl_court' if m=='concrete' or(m=='plastic' and w) else 'cl_'+m for w in road];o+=len(q) # patina.py: brick and pavement are no sand bays, and a coach is not caked in mud
    V,T,C,N=(np.vstack(x) for x in(V,T,C,N));return V,T,C,N,np.zeros(len(V)),np.array(M)
def gone():
    import bpy
    for o in [o for o in bpy.data.objects if o.name.startswith('site|court|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
def put():
    import bpy
    from mats import mk,link
    from clutter import Kit,uvs
    now=str(os.path.getmtime(__file__.replace('.pyc','.py')));have=[o for o in bpy.data.objects if o.name.startswith('site|court|')]
    if have and all(o.get('made')==now for o in have):return
    gone();K=Kit(True);build(K);n={}
    for m,(v,t,c,_) in K.q.items():v,t,c=np.vstack(v),np.vstack(t),np.vstack(c);link(mk('site|court|'+m,v.astype('f4'),t.astype('i4'),uvs(v,t),c.clip(0,1.7).astype('f4'),m,1 if m in('plastic','awning','galv','cable','carp') else 0,None,35),col=bpy.data.collections['site']);n[m]=len(t)
    for o in bpy.data.objects:
        if o.name.startswith('site|court|'):o['made']=now
    print('the ground behind the church, faces:',n)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    from clutter import Kit
    for f in(True,False):
        K=Kit(f);build(K);print('fine' if f else 'page',{m:sum(len(t) for t in v[1]) for m,v in K.q.items()},'all',sum(sum(len(t) for t in v[1]) for v in K.q.values()),'bad',sum(int((~np.isfinite(np.vstack(v[0]))).sum()) for v in K.q.values()))
