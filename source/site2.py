# building site, cranes, park and the crew, all at human scale (mascots are 1.8 m wide)
import geo2,math,pickle,json,sys,time
from geo2 import *
import church2
from church2 import belltower,crossarm,bay,INST,star12
MAS=[];S0=.22
def mas(p,yaw=0,pose='stand',prop='',hat='y',s=S0,g=None,**k):MAS.append(dict(p=[float(x) for x in p],yaw=float(yaw),s=s,pose=pose,prop=prop,hat=hat,g=g or GROUP[0],**k))
PIV={}
def inst(k,v,x,y,z=0.,yaw=0.,s=1.):INST.append((k,v,float(x),float(y),float(z),float(yaw),float(s)))
def lattice(mat,a,b,w,seg,r=.07,tri=False,br=.035):
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]);x=np.cross(d,up);x/=np.linalg.norm(x);y=np.cross(x,d);n=max(1,int(round(L/seg)));cs=[(-.5,0),(.5,0),(0,.9)] if tri else [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)];C=[x*w*p+y*w*q for p,q in cs]
    struts(mat,[a+c for c in C],[b+c for c in C],r*2);A=[];B=[]
    for i in range(n+1):
        p=a+d*L*i/n
        for k in range(len(C)):
            c,e=C[k],C[(k+1)%len(C)];A.append(p+c);B.append(p+e)
            if i<n:q=a+d*L*(i+1)/n;f,g=(c,e) if (i+k)%2 else (e,c);A.append(p+f);B.append(q+g)
    tubes(mat,A,B,br,6)
def crane(name,x,y,h,jib,yaw,mat,loadr,cable):
    box('concrete',(x,y,.8),(7,7,1.6));lattice(mat,(x,y,1),(x,y,h),2.3,2.4,.10,br=.05);z=np.arange(3,h,.33);tubes(mat,np.stack([0*z+x-.25,0*z+y+.7,z],1),np.stack([0*z+x+.25,0*z+y+.7,z],1),.014,4);struts(mat,[(x-.25,y+.7,2),(x+.25,y+.7,2)],[(x-.25,y+.7,h),(x+.25,y+.7,h)],.05)
    for zz in np.arange(12,h,12):box('galv',(x,y+.2,zz),(2.1,1.6,.05))
    GROUP[0]=name;PIV[name]=[x,y,h];R=rz(yaw);P=lambda a,b,c:(np.array([x,y,h])+R@np.array([a,b,c]))
    cboxes(mat,[P(0,0,.6)],(2.9,2.9,1.2),.1,yaw=[yaw]);lattice(mat,P(0,0,1.2),P(0,0,10),1.7,1.8,.09,br=.05);lattice(mat,P(1,0,2),P(jib,0,2),1.6,1.6,.065,True,.032);lattice(mat,P(-1,0,2),P(-jib*.33,0,2),1.6,1.6,.075,True,.04)
    for k in range(4):cboxes('concrete',[P(-jib*.33+1.2+k*1.05,0,.5)],(.95,1.7,3.2),.08,yaw=[yaw],var=.15)
    box('galv',P(-jib*.15,0,2.05),(jib*.26,1.2,.05),yaw);tubes('galv',[P(0,0,10)]*3,[P(jib*.48,0,3.4),P(jib*.9,0,3.4),P(-jib*.32,0,3.4)],.045,6)
    cboxes('steelW',[P(1.7,-1.95,.1)],(2.3,1.7,2.4),.12,yaw=[yaw]);box('carg',P(2.75,-1.95,.25),(.35,1.5,1.7),yaw);box('carg',P(1.9,-2.8,.4),(1.5,.06,1.2),yaw);box('plastic',P(jib*.2,-.05,3.9),(6.5,.06,1.2),yaw,col=(.85,.84,.8))
    cboxes(mat,[P(loadr,0,1.55)],(1.5,1.5,.5),.06,yaw=[yaw]);tubes('cable',[P(1,0,1.4)],[P(jib-1,0,1.4)],.012,5);hk=P(loadr,0,1.2)-[0,0,cable]
    for o in(-.28,.28):
        for q in(-.12,.12):tubes('cable',[P(loadr+o,q,1.4)],[hk+R@[o*.7,q,.4]],.016,6)
    cboxes('steelY',[hk+[0,0,.35]],(.95,.42,.8),.1,yaw=[yaw]);tubes('steelK',[hk+R@[0,-.24,.4]],[hk+R@[0,.24,.4]],.26,16);t=np.linspace(0,1.5*pi,12);c=np.stack([.17*np.sin(t),0*t,-.42-.17+.17*np.cos(t)],1)@R.T+hk;tubes('steelK',c[:-1],c[1:],.045,8);tubes('steelK',[hk],[hk-[0,0,.42]],.05,8);return hk-[0,0,.76],R
LIFT=2.2
def scaff(p,u,L,z0,n,wd=1.35,bay_=2.3,net=None,rails=True,brace=True,ladder=None,deck='plank',top=1.2,inner=.0):
    """system scaffold: p = inner lower corner, u = run direction, outward = right-hand side of u; n lifts"""
    p=np.array([p[0],p[1]],float);u=np.array(u,float);u/=np.linalg.norm(u);o=np.array([u[1],-u[0]]);nb=max(1,int(round(L/bay_)));b=L/nb;yaw=math.atan2(u[1],u[0]);r_=geo2.rng;P=lambda s,d,z:np.array([*(p+u*s+o*(d+inner)),z0+z]);A=[];B=[]
    for k in range(nb+1):
        for d in(0,wd):A.append(P(k*b,d,-.0));B.append(P(k*b,d,n*LIFT+(top if d else .3)))
        for j in range(1,n+1):A.append(P(k*b,-.12,j*LIFT-.05));B.append(P(k*b,wd+.12,j*LIFT-.05))
    for j in range(1,n+1):
        for d in(0,wd):A.append(P(-.12,d,j*LIFT-.10));B.append(P(L+.12,d,j*LIFT-.10))
        if rails:
            for h in(.55,1.05):A.append(P(-.1,wd+.05,j*LIFT+h));B.append(P(L+.1,wd+.05,j*LIFT+h))
            for k in(0,nb):
                for h in(.55,1.05):A.append(P(k*b,0,j*LIFT+h));B.append(P(k*b,wd,j*LIFT+h))
    if brace:
        for k in range(0,nb,3):
            for j in range(n):
                q=k+(j%2);q1=k+1-(j%2)
                if max(q,q1)<=nb:A.append(P(q*b,wd+.04,j*LIFT+.1));B.append(P(q1*b,wd+.04,(j+1)*LIFT))
    A=np.array(A);tubes('galv',A,np.array(B),.0245,7)
    nd=[P(k*b,d,j*LIFT-.08) for k in range(nb+1) for d in(0,wd) for j in range(1,n+1)];boxes('galv',nd,(.10,.10,.10),yaw);boxes('galv',[P(k*b,d,.03) for k in range(nb+1) for d in(0,wd)],(.18,.18,.05),yaw)
    nbd=4;w=wd/nbd;C=[];Sz=[]
    for j in range(1,n+1):
        for q in range(nbd):
            s=-.15
            while s<L+.1:
                l=min(r_.choice([2.3,3.4,4.5]),L+.2-s)
                if l>.4:C.append(P(s+l/2,(q+.5)*w,j*LIFT+r_.uniform(-.004,.012)));Sz.append((l-.015,w-.02,.045))
                s+=l
    hexas(deck,np.array([[np.array(c)+np.r_[u*(x*z_[0])+o*(y*z_[1]),h*z_[2]] for x in(-.5,.5) for y in(-.5,.5) for h in(-.5,.5)] for c,z_ in zip(C,Sz)]),var=.24)
    if rails:
        for j in range(1,n+1):C=P(L/2,wd+.02,j*LIFT+.11);boxes(deck,[C],(L,.03,.17),yaw,var=.2)
    if ladder is not None:
        for j in range(n):
            s=ladder*b+(.5 if j%2 else 1.4);a=P(s-.55,wd*.45,j*LIFT+.05);c=P(s+.45,wd*.45,(j+1)*LIFT+.7)
            for q in(-.2,.2):struts('galv',[a+np.r_[o*q,0]],[c+np.r_[o*q,0]],.05,.025)
            t=np.linspace(.04,.96,10)[:,None];m_=a+(c-a)*t;tubes('galv',m_+np.r_[o*-.2,0],m_+np.r_[o*.2,0],.012,5)
    if net: # debris netting on some bays
        for(k0,k1,j0,j1) in net:
            s=np.linspace(k0*b,k1*b,int((k1-k0)*9)+1);z=np.linspace(j0*LIFT,j1*LIFT+.9,int((j1-j0)*9)+4);Sg,Zg=np.meshgrid(s,z,indexing='ij');d=wd+.10+.10*fbm(Sg*.9+k0,Zg*.7,3)*(1+.5*np.sin(Sg*2.7));grid('net',np.stack([p[0]+u[0]*Sg+o[0]*d,p[1]+u[1]*Sg+o[1]*d,z0+Zg],-1))
    return P
def pallet(x,y,z=0,yaw=0.):
    c,s=math.cos(yaw),math.sin(yaw);f=lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h);boxes('timber',[f(0,q,.125) for q in np.linspace(-.45,.45,6)],(1.2,.12,.024),yaw,var=.25);boxes('timber',[f(a,0,.05) for a in(-.52,0,.52)],(.1,1.0,.09),yaw,var=.2)
def stones(x,y,nx,ny,nz,s=(1.25,.75,.62),z=0,yaw=0.,mat='stonenew',miss=.35,pal=True):
    r=geo2.rng;c_,s_=math.cos(yaw),math.sin(yaw);C=[];Y=[]
    for i in range(nx):
        for j in range(ny):
            a,b=(i-(nx-1)/2)*(s[0]+.16),(j-(ny-1)/2)*(s[1]+.10);px,py=x+a*c_-b*s_,y+a*s_+b*c_
            if pal:pallet(px,py,z,yaw)
            for k in range(nz):
                if k==nz-1 and r.random()<miss:continue
                C.append((px+r.uniform(-.03,.03),py+r.uniform(-.03,.03),z+(.15 if pal else 0)+(k+.5)*s[2]+k*.03));Y.append(yaw+r.uniform(-.05,.05))
    cboxes(mat,C,s,.025,yaw=Y,var=.14,rough=.004)
def cabin(x,y,z,yaw,col=(1,1,1)):
    """site office container"""
    c,s=math.cos(yaw),math.sin(yaw);f=lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h);cboxes('sheet',[f(0,0,1.32)],(6,2.4,2.44),.04,yaw=[yaw],col=tuple(np.array(col)*1.25));boxes('steelBl',[f(0,b,h) for b in(-1.2,1.2) for h in(.1,2.58)],(6.06,.12,.18),yaw);boxes('steelBl',[f(a,b,1.32) for a in(-2.95,2.95) for b in(-1.17,1.17)],(.14,.14,2.6),yaw);boxes('win',[f(a,-1.215,1.55) for a in(-1.6,1.7)],(1.4,.04,1.0),yaw,col=(.2,.6,0));boxes('plastic',[f(.1,-1.215,1.15)],(.85,.05,2.0),yaw,col=(.55,.56,.56))
def tree_(x,y,h,k=None):
    r=geo2.rng;k=int(r.integers(3)) if k is None else k;yw=r.uniform(0,6.28);inst('tree',k,x,y,0,yw,h);
    if k==0:inst('tree',0,x+.05,y-.05,0,yw+2.3,h*.93)
def props(y,zb,x=-73.):
    """what the scaffold around an unfinished tower stands on: two rings of beams under its legs, on brackets that reach the wall"""
    keep=geo2.rng;geo2.rng=np.random.default_rng(int(abs(y)*10)+3);rf=lambda z:1.75+2.95*(1-(z/85)**2.35);c=np.array([x,y,0.]);A=[];B=[];w=[];h=[]
    def beam(a,b,wi,he):A.append(c+a);B.append(c+b);w.append(wi);h.append(he)
    for q,l in((5.35,5.75),(6.70,6.95)):
        for s in(-1,1):beam((-l,s*q,zb-.1),(l,s*q,zb-.1),.16,.2);beam((s*q,-l,zb-.1),(s*q,l,zb-.1),.16,.2)
    wall=lambda z,s,k:math.sqrt((rf(z)*k)**2-s*s)
    for t in(0,1,2,3):
        a,b=math.cos(t*pi/2),math.sin(t*pi/2);R=lambda d,s,z:(d*a-s*b,d*b+s*a,z)
        for s in(-2.25,2.25):
            beam(R(wall(zb,s,.86),s,zb-.31),R(6.95,s,zb-.31),.14,.22);beam(R(6.35,s,zb-.44),R(wall(zb-4.1,s,.9),s,zb-4.1),.13,.13)
        d=lambda r:r/math.sqrt(2);beam(R(d(rf(zb)*.88),d(rf(zb)*.88),zb-.31),R(6.8,6.8,zb-.31),.16,.22);beam(R(6.2,6.2,zb-.44),R(d(rf(zb-5.2)*.9),d(rf(zb-5.2)*.9),zb-5.2),.15,.15)
    struts('steelY',A,B,w,h,var=.08);geo2.rng=keep
def site():
    r=geo2.rng
    # ---- Glory front: masonry walls rising behind scaffolds, four towers going up
    for i in range(5):bay((-78,(i-2)*9.,0),-pi/2,9,24,False,lz=5,dq=.17)
    box('stonemid',(-70,0,11.8),(15.2,45,23.6));box('concrete',(-70,0,24.1),(16.4,46,.9))
    for i,(y,cut) in enumerate(((-18.6,52),(-6.6,68),(6.6,60),(18.6,44))):
        belltower(-73,y,110,4.7,'stonemid',cut=cut,rot=.13);k=max(3,int(round((cut-34)/LIFT))) if abs(y)>7 else int(round((cut-46)/LIFT));zb=cut+1.6-k*LIFT;h=5.35
        for(px,py,ux,uy) in((-73-h,y-h,1,0),(-73+h,y-h,0,1),(-73+h,y+h,-1,0),(-73-h,y+h,0,-1)):scaff((px,py),(ux,uy),2*h,zb,k,ladder=1 if ux>0 else None,net=[(0,2,0,k-2)] if (i+int(ux))%3==0 else None)
        r.random((4,3,2));props(y,zb)
        lathe('concrete',[(3.9,cut-.6),(4.05,cut-.5),(4.05,cut+.5),(3.3,cut+.5),(3.3,cut-.6)],36,(-73,y,0))
    scaff((-79.4,24),(0,-1),48,0,10,ladder=4,net=[(2,7,2,8),(13,17,0,5)]);scaff((-80.5,-23.4),(1,0),18,0,10,ladder=2,net=[(0,3,3,9)])
    # ---- nave and apse-side scaffolds
    scaff((-64.6,-24.6),(1,0),34.5,0,11,ladder=3,net=[(0,3,5,10),(10,13,1,6)]);scaff((25.0,-30.6),(1,0),11.5,0,13,ladder=1,net=[(3,5,6,12)]);scaff((36.5,-30.6),(0,1),9.2,0,13)
    # carving scaffold against the left (Hope) portal
    scaff((-19.2,-39.4),(1,0),9.2,0,9,ladder=2);scaff((-19.2,-34.8),(0,-1),4.6,0,9)
    # ---- working platform round the great cross
    h=4.35
    for(px,py,ux,uy) in((-h,-h,1,0),(h,-h,0,1),(h,h,-1,0),(-h,h,0,-1)):scaff((px,py),(ux,uy),2*h,146.4,5,wd=1.5,ladder=1 if ux>0 else None,deck='plank')
    for sx in(-1,1):
        for sy in(-1,1):struts('steelY',[(sx*5.6,sy*5.6,146.3)],[(sx*2.8,sy*2.8,140.5)],.22);struts('steelY',[(sx*5.8,sy*5.8,146.35)],[(sx*5.8,-sy*5.8,146.35)],.2 if sy>0 else .1);struts('steelY',[(sx*5.8,sy*5.8,146.35)],[(-sx*5.8,sy*5.8,146.35)],.2 if sx>0 else .1)
    # lifelines on the arms
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        u=np.array([dx,dy]);v=np.array([-dy,dx]);
        for sg in(-1,1):
            pts=[np.array([*(u*t+v*sg*.82),162.05+(0 if t<5 else .35)]) for t in(2.0,4.0,6.1)]
            for q in pts:tubes('steelY',[q-[0,0,.1]],[q+[0,0,1.05]],.022,8);box('steelY',q-[0,0,.02],(.2,.2,.03))
            for a,b in zip(pts[:-1],pts[1:]):
                for hh in(.55,1.0):t=np.linspace(0,1,7)[:,None];c=a+(b-a)*t+[0,0,hh]-np.array([0,0,1.])*(.05*np.sin(t*pi));tubes('cable',c[:-1],c[1:],.008,5)
    # ---- cranes
    hk,R=crane('craneA',30,-38,190,56,math.atan2(38,-30),'steelY',math.hypot(30,38),12.8);CT=hk.copy()
    base=np.array([0,0,165.2]);crossarm(base,np.array([0,0,1.]),5.6,1.62);struts('steelB',[base+[a,b,-.05] for a in(-.75,.75) for b in(-.75,.75)],[base+[a,b,-.75] for a in(-.62,.62) for b in(-.62,.62)],.16);box('steelB',base-[0,0,.02],(1.7,1.7,.1))
    top=base+[0,0,5.6];tubes('cable',[hk]*4,[top+[a,b,-.12] for a in(-1.1,1.1) for b in(-1.1,1.1)],.018,6);tubes('steelK',[top+[a,b,-.35] for a in(-1.1,1.1) for b in(-1.1,1.1)],[top+[a,b,-.08] for a in(-1.1,1.1) for b in(-1.1,1.1)],.05,8)
    GROUP[0]='static'
    hk,R=crane('craneB',-94,-34,104,46,.36,'steelR',34,21.5)
    bc=hk-[0,0,4.2];BL=17.4
    # rolled H-beam with rust-red primer
    g=np.array([[-.17,.20],[.17,.20],[.17,.176],[.012,.17],[.012,-.17],[.17,-.176],[.17,-.20],[-.17,-.20],[-.17,-.176],[-.012,-.17],[-.012,.17],[-.17,.176]]);n=len(g);V=np.vstack([np.c_[np.full(n,s*BL/2),g] for s in(-1,1)])+bc;T=[]
    for k in range(n):l=(k+1)%n;T+=[(k,l,l+n),(k,l+n,k+n)]
    for o,f in((0,1),(n,-1)):
        for q in((0,1,2),(0,2,11),(11,2,3),(11,3,10),(10,3,4),(10,4,9),(9,4,5),(9,5,8),(8,5,6),(8,6,7)):T.append(tuple(x+o for x in q[::f]))
    add('steelB',V,T);bolt=[bc+[s*(BL/2-.25-.12*k),0,z] for s in(-1,1) for k in range(3) for z in(-.09,.09)];tubes('steelK',[b-[0,.03,0] for b in bolt],[b+[0,.03,0] for b in bolt],.014,6)
    for s in(-1,1):tubes('cable',[hk],[bc+[s*(BL/2-.6),0,.24]],.017,7);tubes('steelK',[bc+[s*(BL/2-.6),-.07,.2]],[bc+[s*(BL/2-.6),-.07,.36]],.022,7);tubes('steelK',[bc+[s*(BL/2-.6),.07,.2]],[bc+[s*(BL/2-.6),.07,.36]],.022,7);tubes('steelK',[bc+[s*(BL/2-.6),-.09,.36]],[bc+[s*(BL/2-.6),.09,.36]],.028,7)
    x0=-5*2.52/2
    for k,(ps,pr,ht,vs) in enumerate((('sit','apple','y','hivis'),('sit','mug','w',None),('sit','bread','o','hivis'),('wave_sit','','y',None),('sit','mug','y','hiviso'),('sit','bread','b',None))):mas(bc+np.array([x0+k*2.52+(.03,-.05,.04,0,-.04,.02)[k],-.02,.20]),(.10,-.16,.12,-.05,.14,-.10)[k],ps,pr,ht,vest=vs,tilt=(.02,-.03,.015,.0,-.02,.03)[k])
    GROUP[0]='static'
    hk,R=crane('craneC',-44,40,92,40,2.6,'steelY',24,26);pc=hk-[0,0,4.6];box('timber',pc,(4.2,2.6,.16));tubes('cable',[hk]*4,[pc+[p,q,.1] for p in(-1.9,1.9) for q in(-1.1,1.1)],.018,6);stones(pc[0],pc[1],2,2,2,z=pc[2]+.1,pal=False);GROUP[0]='static'
    # ---- the crew
    d=lambda k:k*LIFT+.03
    H=[ # on the arms of the great cross, guiding the last piece home (most of them turned towards the camera side)
     ((2.75,-.10,162.68),-.95,'reach','','y',dict(vest='hivis',boot=1,ar=.35,al=.45,fwd=.7)),((-2.75,-.10,162.68),.05,'wave','radio','w',dict(vest='hiviso',boot=1)),((-.10,-3.55,162.7),-.55,'stand','wrench','o',dict(vest='hivis',boot=1,ar=.2)),((5.05,.05,163.0),-.75,'cheer','','y',dict(belt=1,boot=1)),((.05,3.3,162.7),-.5,'reach','','b',dict(boot=1)),
     ((-3.4,-5.12,157.43),-.35,'stand','plan','w',dict(vest='hivis')),((.6,-5.1,157.43),-.75,'hammer','hammer','y',dict(belt=1)),((-5.1,.4,157.43),-1.15,'stand','level','y',dict(vest='hiviso')),((5.1,-1.4,155.23),1.5,'hammer','hammer','o',dict(vest='hivis')),((3.6,-5.1,157.43),-.3,'carry','block','y',{}),((-1.9,-5.1,155.23),-.5,'carry','bagc','y',{}),((-5.1,-2.9,155.23),-1.0,'wave','','o',dict(vest='hivis')),((2.6,-5.1,153.03),.2,'wave','','y',dict(vest='hiviso'))]
    for p,yw,po,pr,h_,k in H:mas(p,yw,po,pr,h_,**k)
    HT='yyoywygy';VS=['hivis',None,'hiviso',None,'hivis',None,None];q_=0
    def crew(P,n,L,js,yaw,wd=1.35,seed=0):
        nonlocal q_
        rr=np.random.default_rng(seed+77);b=2.3
        for j in js:
            s=rr.uniform(1.0,min(9.,L*.6))
            while s<L-1.0:
                q_+=1;po,pr=[('hammer','hammer'),('stand','trowel'),('carry','block'),('stand','roller'),('wave',''),('hammer','sledge'),('stand','plan'),('carry','bagc'),('chisel','chisel'),('stand','')][int(rr.integers(10))];p=P(s,wd*.50,j*LIFT+.03);inw=rr.random()<.45;mas(p,yaw+(pi if inw else 0)+rr.uniform(-.35,.35),po,pr,HT[int(rr.integers(8))],vest=VS[int(rr.integers(7))],belt=int(rr.random()<.4),boot=int(rr.random()<.5));s+=2.3+rr.exponential(4.6)
    N=lambda x,y,ux,uy,z:(lambda s,d_,z_:np.array([x+ux*s+uy*d_,y+uy*s-ux*d_,z+z_]))
    crew(N(-64.6,-24.6,1,0,0),11,34.5,(2,4,5,7,8,10,11),0,seed=1);crew(N(25,-30.6,1,0,0),13,11.5,(4,7,10,13),0,seed=2);crew(N(-80.5,-23.4,1,0,0),10,18,(4,7,10),0,seed=3);crew(N(-19.2,-39.4,1,0,0),9,9.2,(2,4,6,8,9),0,seed=4)
    for i,(y,cut) in enumerate(((-18.6,52),(-6.6,68),(6.6,60),(18.6,44))):
        k=max(3,int(round((cut-34)/LIFT))) if abs(y)>7 else int(round((cut-46)/LIFT));zb=cut+1.6-k*LIFT;hh=5.35
        crew(N(-73-hh,y-hh,1,0,zb),k,2*hh,range(max(1,k-4),k+1,1 if i<2 else 2),0,seed=10+i);crew(N(-73-hh,y+hh,0,-1,zb),k,2*hh,range(max(1,k-3),k+1,2),-pi/2,seed=20+i)
    crew(N(-79.4,24,0,-1,0),10,48,(4,7,10),-pi/2,seed=5)
    for x,yw,po,pr in((-50,.3,'stand','plan'),(-38.4,-.4,'wave',''),(-29,.2,'hammer','hammer')):mas((x,0,57.42),yw,po,pr,'y',vest='hivis')
    # ---- stone yard in front of the facade
    grid('dirt',np.stack([*np.meshgrid(np.linspace(-90,44,90),np.linspace(-66.4,60,80),indexing='ij'),.14+.05*np.random.default_rng(3).random((90,80))],-1),uv=np.stack(np.meshgrid(np.linspace(-90,44,90),np.linspace(-66.4,60,80),indexing='ij'),-1))
    stones(-58,-44,3,2,3);stones(-49,-52,3,2,2);stones(26,-52,3,2,3,yaw=.1);stones(35,-46,2,3,2,yaw=-.2);stones(-27,-53,3,1,2,yaw=.05);stones(16,-55,2,2,2,yaw=.3,mat='stonemid')
    for k,(x,y,z,yw,c) in enumerate(((-80,-46,.15,pi/2,(1,1,1)),(-80,-46,2.8,pi/2,(.95,.97,1)),(-77.2,-46,.15,pi/2,(1,1,.97)),(40.4,-52,.15,pi/2,(1,1,1)),(40.4,-52,2.8,pi/2,(1,.98,.95)),(40.4,-44.5,.15,pi/2,(1,1,1)))):cabin(x,y,z,yw,c)
    for k in range(5): # timber and rebar
        x=-66+k*.55;boxes('woodnew' if k%2 else 'timber',[(x+.0,-56,.3+.055*j) for j in range(9)],(.5,4.2,.05),var=.22)
    rb=geo2.rng.normal(size=(60,2))*[.22,.06];tubes('steelB',np.c_[rb[:,0]+8,np.full(60,-60.),np.abs(rb[:,1])+.22],np.c_[rb[:,0]+8+geo2.rng.normal(size=60)*.05,np.full(60,-51.),np.abs(rb[:,1])+.22],.011,5)
    for x,y in((-20,-57),(-19.2,-57.2),(-20.3,-56.2),(30,-57),(30.8,-57.3)):inst('barrel',0,x,y,.15,x)
    for k in range(14):inst('bag',0,-13+(k%4)*.5,-56.6+(k//4%2)*.72,.32+.17*(k//8),pi/2*0+.05*math.sin(k*9),1)
    pallet(-12.3,-56.3,.15)
    for p,yw,po,pr,h_,k in(((-53,-49,.17),.4,'carry','block','y',dict(vest='hivis')),((-44,-50,.17),1.0,'carry','block','o',dict(boot=1)),((-33,-56,.17),.2,'stand','plan','w',dict(vest='hivis')),((-30.6,-56.6,.17),-.5,'wave','','y',dict(belt=1)),((6,-56,.17),.3,'carry','bagc','y',{}),((13,-50,.17),.6,'hammer','sledge','y',dict(vest='hiviso')),((21,-57,.17),-.4,'chisel','chisel','o',dict(belt=1)),((-9.6,-55.6,.17),1.3,'stand','trowel','y',dict(vest='hivis')),((31,-41,.17),-.2,'carry','block','g',{})):mas(p,yw,po,pr,h_,**k)
    # hoarding with banners, gates and barriers
    for x in np.arange(-88,46,2.5):
        if -6<x<6:continue
        hoard=(.98,.98,.98) if int(x)%4 else (.93,.95,.99);boxes('hoard',[(x+1.25,-66.6,1.15)],(2.47,.05,2.1),col=hoard,var=.04);tubes('galv',[(x,-66.5,.05),(x,-65.6,.05)],[(x,-66.5,2.25),(x,-66.5,1.9)],.03,6);boxes('concrete',[(x,-65.6,.2)],(.5,.9,.25),var=.2)
    for k,x in enumerate((-5.3,5.3)):inst('barrier',0,x,-67.6,.14,.1)
def chips(n,cx,cy,sx,sy,z,r,lo=.006,hi=.05,mat='stonenew'):
    """splinters of cut stone: random convex shards"""
    from scipy.spatial import ConvexHull
    B=[]
    for k in range(14):
        p=r.normal(size=(16,3));p/=np.linalg.norm(p,axis=1,keepdims=True)**.6;p*=[1,.8,.5];p/=np.abs(p).max(0);h=ConvexHull(p);T=h.simplices.copy();c=p.mean(0);nr=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);f=(nr*(p[T[:,0]]-c)).sum(1)<0;T[f]=T[f][:,::-1];B.append((p,T))
    for i in range(n):
        p,T=B[int(r.integers(14))];s=lo*(hi/lo)**(r.random()**2.2);x,y=cx+r.normal()*sx,cy+r.normal()*sy;zz=z(x,y) if callable(z) else z
        if zz is None:continue
        q=(p*s*[1,.8,.5])@rx(r.normal()*.3).T@rz(r.uniform(0,6.28)).T+[x,y,zz+s*.42];v=q[T].reshape(-1,3);add(mat,v,np.arange(len(v)).reshape(-1,3),None,np.full(3,.92+.2*r.random()))
def lilies(r,C):
    """floating leaves with a slit and a slightly turned-up rim, and a few flowers"""
    for cx,cy,sx,sy,k in C:
        P=[]
        for i in range(k*4):
            x,y=cx+r.normal()*sx,cy+r.normal()*sy;s=r.uniform(.10,.21)
            if any(math.hypot(x-a,y-b)<(s+c)*.86 for a,b,c in P):continue
            P.append((x,y,s))
            if len(P)>=k:break
        for x,y,s in P:
            a=np.linspace(.12,2*pi-.12,26)+r.uniform(0,6.28);q=np.linspace(0,1,6);A,Q=np.meshgrid(a,q,indexing='ij');e=s*(1+.035*np.sin(A*5+x*9));Z=.066+.010*Q**6*(1+np.sin(A*3+y*7))+.002*np.sin(A*9)*Q;g=r.uniform(.75,1.2);c=np.array([g,g*r.uniform(.92,1.08),g*.9])*(1 if r.random()<.86 else np.array([1.9,1.25,.7]));grid('lily',np.stack([x+np.cos(A)*Q*e,y+np.sin(A)*Q*e,Z],-1),col=c,sm=2)
            if r.random()<.10: # flower: three whorls of petals
                for w,(m_,tl,l_) in enumerate(((9,.35,.075),(8,.75,.065),(6,1.15,.05))):
                    for j in range(m_):
                        an=j*2*pi/m_+w*.3;t=np.linspace(0,1,7);u=np.linspace(-1,1,5);Tm,U=np.meshgrid(t,u,indexing='ij');wd=.016*np.sin(np.clip(Tm*.93+.05,0,1)*pi)**.8;lx=l_*Tm*math.cos(tl);lz=l_*Tm**1.3*math.sin(tl)+.012*U**2*Tm;px=lx*math.cos(an)-U*wd*math.sin(an);py=lx*math.sin(an)+U*wd*math.cos(an);grid('petal',np.stack([x+.05+px,y+py,.085+lz],-1),sm=2)
def pond_edge(k=1.,n=220):
    a=np.linspace(0,2*pi,n+1)[:-1];c=(-8,-140);w=1+.05*np.sin(a*3+.6)+.035*np.sin(a*7+2.)+.02*np.sin(a*13);e=.62;return np.stack([c[0]+np.sign(np.cos(a))*np.abs(np.cos(a))**e*35*k*w,c[1]+np.sign(np.sin(a))*np.abs(np.sin(a))**e*46*k*w],-1),a
def park():
    r=geo2.rng;hb=61.5;x0,x1,y0,y1=-20-hb,-20+hb,-133-hb,-133+hb;E,a=pond_edge();n=len(a)
    # lawn and path rings around the pond
    ring=lambda ks,mat:[grid(mat,np.stack([np.c_[pond_edge(k)[0],np.full(n,z)] for k,z in ks],1),True,uv=np.concatenate([np.stack([pond_edge(k)[0] for k,z in ks],1)]*1+[np.stack([pond_edge(k)[0] for k,z in ks],1)[:1]]))]
    ring([(.93,-.35),(.985,-.02),(1.0,.12),(1.03,.20),(1.10,.17)],'soil');ring([(1.10,.17),(1.19,.165)],'dirt')
    P=[];sq=np.array([(np.clip(x*1.9,x0,x1) if 0 else x,y) for x,y in pond_edge(1.19)[0]]);A_=np.arctan2(sq[:,1]+133,sq[:,0]+20);t=np.minimum(hb/np.maximum(np.abs(np.cos(A_)),1e-6),hb/np.maximum(np.abs(np.sin(A_)),1e-6));out=np.stack([-20+np.cos(A_)*t,-133+np.sin(A_)*t],1);m=sq+(out-sq)*np.linspace(0,1,8)[:,None,None];G=np.concatenate([m,np.full((8,n,1),.165)],-1).transpose(1,0,2);G[...,2]+=.10*fbm(G[...,0]*.2,G[...,1]*.2)*np.array([0,1,1,1,1,1,.3,0]);u=np.concatenate([G[...,:2],G[:1,:,:2]]);grid('soil',G[:,:6],True,uv=u[:,:6]);grid('paving',G[:,5:],True,uv=u[:,5:])
    for s_ in(-1,1):boxes('concrete',[(-20+s_*(hb+.05),-133,-.1),(-20,-133+s_*(hb+.05),-.1)],[(.3,2*hb+.4,.62),(2*hb+.4,.3,.62)])
    V=np.r_[[[*pond_edge()[0].mean(0),.06]],np.c_[pond_edge(1.004)[0],np.full(n,.06)]];add('water',V,[(0,1+i,1+(i+1)%n) for i in range(n)],np.zeros((n*3,2)))
    grid('soilw',np.stack([np.c_[pond_edge(k_)[0],np.full(n,z)] for k_,z in((.985,-.02),(.93,-.4),(.0,-.9))],1),True)
    # rocks, ferns, shrubs and grasses on the bank; open on the camera side
    for i in range(520):
        j=int(r.integers(n));k_=r.uniform(1.0,1.10);x,y=pond_edge(k_)[0][j];south=y<-176;q=r.random()
        if south and (-14<x<12):
            if q<.5:inst('grass',int(r.integers(5)),x,y,.12,r.uniform(0,6),r.uniform(.8,1.5))
            continue
        if q<.10:inst('rock',int(r.integers(6)),x,y,-.12,r.uniform(0,6),r.uniform(.18,.42))
        elif q<.42:inst('shrub',int(r.integers(4)),x,y,.1,r.uniform(0,6),r.uniform(.7,1.5 if not south else .9))
        elif q<.62:inst('fern',int(r.integers(3)),x,y,.12,r.uniform(0,6),r.uniform(.9,1.6))
        else:inst('grass',int(r.integers(5)),x,y,.12,r.uniform(0,6),r.uniform(1.,2.2))
    for i in range(1500):
        j=int(r.integers(n));k_=1.035+.07*r.random();x,y=pond_edge(k_)[0][j];inst('grass',int(r.integers(5)),x,y,.15,r.uniform(0,6),r.uniform(.8,1.6))
    q=np.random.default_rng(12)
    for i in range(9000): # thick lawn right in front of the camera
        x,y=q.uniform(-9,15),q.uniform(-192.4,-184.6);d=math.hypot(x-3.,y+194.3)
        if d<1.5 or q.random()>min(1.,(5.5/d)**1.2):continue
        k_=pond_edge()[0];j=np.argmin(np.hypot(*(k_-[x,y]).T))
        if k_[j,1]>y-.05:inst('grass',int(q.integers(5)),x,y,.165,q.uniform(0,6),q.uniform(.38,.85))
    for i in range(2600): # lawn on the south bank
        x,y=q.uniform(-30,30),q.uniform(-194.5,-184);k_=pond_edge()[0];j=np.argmin(np.hypot(*(k_-[x,y]).T));ins=(k_[j,1]>y-.1)
        if not ins or math.hypot(x-3.,y+193.2)<1.6:continue
        inst('grass',int(q.integers(5)),x,y,.17,q.uniform(0,6),q.uniform(.7,1.35))
    for i in range(210): # reeds, ferns and shrubs at the edge, thinning out in front of the camera
        x=q.uniform(-30,30);k_=pond_edge(1.012)[0];S_=k_[k_[:,1]<-150];j=np.argmin(np.abs(S_[:,0]-x)+np.where(S_[:,1]>-170,99,0));x,y=S_[j]+q.normal(size=2)*.35
        if -1.6<x-3.<2.2 and q.random()<.93:continue
        u=q.random();w=min(abs(x-3)/7.,1.)
        if u<.42:inst('grass',int(q.integers(5)),x,y,.08,q.uniform(0,6),q.uniform(1.6,2.8)*(.6+.4*w))
        elif u<.72:inst('fern',int(q.integers(4)),x,y,.10,q.uniform(0,6),q.uniform(.9,1.7)*(.6+.4*w))
        elif u<.90:inst('shrub',int(q.integers(4)),x,y,.08,q.uniform(0,6),q.uniform(.5,1.1)*(.5+.5*w))
        else:inst('rock',int(q.integers(6)),x,y,-.10,q.uniform(0,6),q.uniform(.10,.24))
    lilies(q,[(-7.5,-184.6,1.5,.7,34),(.6,-184.9,.8,.30,12),(8.4,-182.9,1.4,.7,34),(-14,-179,2.2,1.2,50),(13,-177,2.2,1.6,50),(-1,-172,2.5,1.,36)])
    for x,y,h in((-21,-191.5,15),(25.,-178.,15),(33,-163,17),(-48,-160,17),(-47,-130,16),(31,-136,16),(33,-112,15),(-49,-104,15)):inst('jaca',0,x,y,.1,q.uniform(0,6),h/19.5)
    # trees: dense on both flanks, open in the middle so the facade stays visible
    for x,y,h,k in((-52,-176,13,1),(-60,-166,12,0),(-51,-156,14,2),(-62,-148,13,0),(-53,-138,12.5,1),(-61,-128,14,0),(-52,-117,13,2),(-62,-108,12.5,0),(-53,-97,12,1),(-61,-88,12,0),(-50,-83,10.5,0),(-40,-80.5,9.5,2),(-30,-79.5,8.2,0),(-70,-172,13,0),(-72,-138,14,1),(-71,-116,13,0),(-72,-95,12,2),
                   (36,-172,13,0),(29,-180,11,1),(36,-160,14,2),(30,-150,12.5,0),(37,-140,13.5,1),(30,-130,12,0),(37,-118,13,2),(29,-108,12,0),(36,-98,12.5,1),(28,-89,11.5,0),(18,-82,9.8,2),(37,-84,11,0),(9,-79.5,7.5,0)):tree_(x+r.uniform(-1,1),y+r.uniform(-1,1),h/{0:4.56,1:5.03,2:3.41}[k],k)
    for x,y in((-46,-178),(-46,-100),(26,-170),(26,-104),(-34,-78),(12,-77)):inst('lamp',0,x,y,.16,r.uniform(0,6),1.12)
    # far plaza behind the basilica
    box('soil',(-20,133,-.0),(2*hb,2*hb,.32));
    for i in range(62):x,y=r.uniform(-76,36),r.uniform(76,190);tree_(x,y,r.uniform(10,14)/4.56,0)
    # street trees round the church block and the squares, plus the detailed blocks next to them
    import city2
    for k_,cx,cy,v,q_ in[(b[0],b[2],b[3],b[1],b[4]) for b in city2.layout()]:
        if k_!='N':continue
        for s in range(4):
            yy=s*pi/2;ca,sa=math.cos(yy),math.sin(yy)
            for t in np.arange(-38,39,7.7):
                if r.random()<.93:h=r.uniform(8.5,12.5);inst('tree',0,cx+ca*t+sa*60.,cy+sa*t-ca*60.,.1,r.uniform(0,6),h/4.56)
    for t in np.arange(-78,40,8.):
        if not -14<t<14:inst('tree',0,t,-69.8,.1,r.uniform(0,6),r.uniform(7,9)/4.56)
        inst('tree',0,t,64,.1,r.uniform(0,6),r.uniform(9,12)/4.56)
    for t in np.arange(-60,60,8.):inst('tree',0,39.8,t,.1,r.uniform(0,6),r.uniform(9,12)/4.56);inst('tree',0,-89.,t,.1,r.uniform(0,6),r.uniform(8,11)/4.56)
def foreground(c0=(-2.75,-177.2)):
    """raft crossing the pond with cut stone, waders, a barrow of tools: the people-sized front of the hero picture"""
    r=geo2.rng;GROUP[0]='static';c=np.array(c0);yw=.10;R=rz(yw);f=lambda a,b,z:np.array([*(c+(R@np.array([a,b,0]))[:2]),z])
    for k in range(9): # tree trunks
        y=(k-4)*.40;n=16;m=26;t=np.linspace(0,1,m);an=np.arange(n)*2*pi/n;rr=.20*(1+.06*np.sin(t*9+k)+.10*(.5-t)*(1 if k%2 else -1))+.012*np.sin(t*41+k*3);L=5.4+.35*math.sin(k*5);X_=-L/2+L*t+.08*math.sin(k*3);G=np.stack([np.stack([np.full(m,0)+X_,y+np.cos(q)*rr*(1+.05*math.sin(q*3+k)),.13+np.sin(q)*rr*(1+.05*math.sin(q*3+k))],-1) for q in an]);W=np.stack([c[0]+G[...,0]*math.cos(yw)-G[...,1]*math.sin(yw),c[1]+G[...,0]*math.sin(yw)+G[...,1]*math.cos(yw),G[...,2]],-1);uv=np.stack([np.repeat((np.arange(n+1)/n*1.25)[:,None],m,1),np.tile(t*L+k*2.3,(n+1,1))],-1);grid('logs',W,True,uv=uv)
        for e in(0,m-1):add('timber',np.vstack([[W[:,e].mean(0)],W[:,e]]),[(0,1+i,1+(i+1)%n) if e else (0,1+(i+1)%n,1+i) for i in range(n)])
    for a in(-2.0,0,2.0):
        q=np.linspace(-1.75,1.75,2);tubes('logs',[f(a,-1.8,.42)],[f(a,1.8,.42)],.085,12)
        for b in np.arange(-1.6,1.7,.4): # rope lashings
            for w in(-.05,0,.05):t=np.linspace(0,2*pi,13);C=np.array([f(a+w+.02*math.sin(x),b+.12*math.sin(x),.40+.12*math.cos(x)) for x in t]);tubes('rope',C[:-1],C[1:],.014,6)
    boxes('plank',[f(-1.5+.0,b,.52) for b in np.arange(-1.45,1.5,.29)],(5.0,.27,.045),yw,var=.22)
    cboxes('stonenew',[f(-.62,.55,.87),f(.72,.52,.87),f(.10,.56,1.50)],[(1.25,.78,.62),(1.25,.78,.62),(1.2,.76,.60)],.022,yaw=[yw,yw+.03,yw-.06],var=.1,rough=.004)
    for a,b in((-.95,.0),(1.05,.0)):pass
    tubes('timber',[f(2.35,.95,.5)],[f(2.35,.95,4.2)],.045,10)
    s=np.linspace(0,1,34);z=np.linspace(0,1,20);Sg,Zg=np.meshgrid(s,z,indexing='ij');w=.10*np.sin(Sg*9+Zg*2.2)*Sg+.05*np.sin(Sg*19-Zg*5)*Sg;Fp=np.stack([f(0,0,0)[0]+(2.4+Sg*1.45)*math.cos(yw)-(.95+w)*math.sin(yw),f(0,0,0)[1]+(2.4+Sg*1.45)*math.sin(yw)+(.95+w)*math.cos(yw),3.2+Zg*.92-.12*Sg**2-.03*np.sin(Sg*6)],-1);grid('flag',Fp,uv=np.stack([Sg*1.45,Zg*.92],-1),sm=2)
    mas(f(-1.95,-.75,.55),.22,'wave','','y',s=.225,vest='hivis',boot=1,tilt=.03);mas(f(1.75,-.72,.55),-.10,'hammer','hammer','o',s=.225,belt=1,hr=-.06);mas(f(.08,.56,1.81),.04,'cheer','','w',s=.21,vest='hivis')
    mas((3.7,-181.3,-.04),-.38,'stand','sledge','y',s=.225,boot=0,hr=.07,tilt=-.02,vest='hivis');mas((7.3,-176.6,-.05),-.50,'carry','block','w',s=.225);ra,rb=f(2.6,.2,.72),np.array([14.2,-165.6,.80]);du=(rb-ra)[:2];du/=np.linalg.norm(du);nn=np.array([-du[1],du[0]]);yr=math.atan2(-du[0],du[1])
    for s_,sd,ht,vs in((.60,1,'w','hiviso'),(.86,-1,'y',None)):q=ra+(rb-ra)*s_;mas((q[0]+nn[0]*1.02*sd,q[1]+nn[1]*1.02*sd,-.04),yr,'pull','',ht,s=.225,vest=vs,lean=.10,ar=.02,al=.02)
    mas((-13.5,-171,-.03),.6,'carry','block','y',s=.225,vest='hivis');mas((-17.5,-165.5,-.03),.7,'carry','block','b',s=.225)
    # tow rope with sag
    a,b=ra,rb;t=np.linspace(0,1,24)[:,None];C=a+(b-a)*t-np.array([0,0,1.])*.10*np.sin(t*pi);tubes('rope',C[:-1],C[1:],.022,7)
def mason():
    """carver at work on a monumental lion, used for the close-up"""
    x,y=-4.9,-57.5;q=np.random.default_rng(8);pallet(x-.35,y,.15);pallet(x+.35,y,.15);zp=.15+.145;cboxes('stonenew',[(x,y,zp+.21)],(1.5,1.12,.42),.018,yaw=[.03],rough=.003);inst('lion',0,x,y-.04,zp+.42,.16,4.1)
    # bench with tools behind, out of focus
    bx,by=x-2.3,y+2.3;boxes('timber',[(bx,by+k,.98) for k in(-.36,-.12,.12,.36)],(2.0,.225,.07),.25,var=.2);boxes('timber',[(bx+a*math.cos(.25)-b*math.sin(.25),by+a*math.sin(.25)+b*math.cos(.25),.55) for a in(-.85,.85) for b in(-.38,.38)],(.11,.11,.80),.25,var=.2);inst('toolbox',0,bx-.35,by-.05,1.02,.5,1.5);inst('hammerp',0,bx+.45,by-.1,1.02,1.2,1.7);cboxes('stonenew',[(bx+.1,by+.12,1.18)],(.5,.4,.32),.012,yaw=[.4],rough=.003)
    inst('toolbox',0,x+1.05,y-1.25,.17,-.5,1.45);inst('hammerp',0,x+.35,y-1.35,.17,.6,1.7);inst('trowelp',0,x-.75,y-1.25,.17,2.1,1.25)
    g=lambda a,b:.165 if not(abs(a-x)<.98 and abs(b-y)<.60) else (zp+.42 if abs(a-x)<.72 and abs(b-y)<.52 else None)
    chips(1500,x+.45,y-.75,.55,.36,g,q,.003,.030);chips(520,x+.35,y-.3,.35,.30,g,q,.003,.024);chips(900,x+.2,y-.9,1.4,.7,g,q,.003,.034);chips(26,x+.5,y-1.0,1.1,.45,g,q,.030,.07)
    mas((x+1.72,y-.34,.165),-.04,'chisel','hammer','y',s=.225,vest='hivis',belt=1,hr=-.05,lean=.02,tilt=-.05,g='mason',fwl=.18,al=.02,ar=.12,fwd=.05);mas((x+4.6,y+6.2,.165),.35,'carry','block','o',s=.225,vest='hiviso');stones(x+6.2,y+3.6,2,1,2,yaw=.2);stones(x-6.6,y+7.5,2,2,2,yaw=-.1)
if __name__=='__main__':
    t=time.time();reset(77);INST.clear();site();foreground();mason();print('site',ntris(),len(INST),len(MAS),time.time()-t);church2.save('g_site.pkl');json.dump(dict(mas=MAS,piv=PIV),open('g_mas.json','w'))
    reset(78);INST.clear();park();print('park',ntris(),len(INST));church2.save('g_park.pkl',occ=False);print(time.time()-t)
