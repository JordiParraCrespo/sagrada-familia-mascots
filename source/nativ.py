# Nativity facade: carved volume (portals, archivolts, ledges, icicles) + figure placements
import numpy as np,math,os,time
from numba import njit,prange
from sdf import cone,ell,rough,_n,I3,mesh
from geo2 import fbm,ss,vn
pi=math.pi
YF=-33.0
PORT=[ # xc, half width, arch height, gable height, projection, arch half width
 dict(xc=-12.7,W=6.5,ha=15.5,hg=37.,pr=5.0,wa=3.7,led=(17.6,22.6,27.6,32.0),dz=5.4,dw=1.55),
 dict(xc=12.7,W=6.5,ha=15.5,hg=39.,pr=5.0,wa=3.7,led=(17.6,22.8,28.2,33.2),dz=5.4,dw=1.55),
 dict(xc=0.,W=8.7,ha=25.,hg=53.,pr=7.6,wa=5.6,led=(27.2,33.4,39.6,45.4),dz=6.4,dw=2.1)]
NST=6;DT=.088
def relief(X,Z):
    """2D depth map D(x,z) (metres in front of YF) and arch parameter"""
    D=np.full(X.shape,-3.0);A=np.zeros(X.shape,int)-1
    for q,p in enumerate(PORT):
        x=X-p['xc'];ax=np.abs(x);hg,ha=p['hg'],p['ha']
        gw=p['W']*np.clip(1-np.clip(Z/hg,0,1)**1.75,0,1)*(1+.035*np.sin(Z*1.1+q))+.25*np.abs(np.sin(Z*.8+q))*ss(ha*.6,ha,Z)*ss(hg,hg-5,Z)
        e=gw-ax;ins=e>0;base=p['pr']*(1-.62*np.clip(Z/hg,0,1))
        d=base*np.sqrt(np.clip(1-np.clip(1-e/1.7,0,1)**2,0,1))
        Lk=list(p['led'])+[hg+3]
        for k in range(len(Lk)-1): # overhanging snow-like ledges following the gable
            zl=Lk[k]-.62*ax**1.12+.35*np.sin(x*1.9+k*2.1);zn=Lk[k+1]-.62*ax**1.12;s=(Z-zl)/np.maximum(zn-zl,.5);m=(s>=0)&(s<1)
            d=d+np.where(m,(1.25-.12*k)*np.clip(1-s,0,1)**1.8,0)*ss(0,.8,e)
        t=ax/(p['wa']*np.sqrt(np.clip(1-Z/ha,1e-6,1)));arch=(Z<ha)&(t<1);u=np.clip((1-t)/DT,0,NST);lay=np.floor(u).astype(int);fr=u-lay
        st=.92 if q==2 else .74
        rec=base-.55-np.minimum(lay,NST)*st+np.where(lay<NST,.34*np.sin(np.clip(fr,0,1)*pi)**.7,0)
        d=np.where(arch,rec,d)
        lip=(t>=1)&(t<1.16)&(Z<ha*1.03);d=np.where(lip,d+.55*np.sin(np.clip((t-1)/.16,0,1)*pi)**.6,d)
        # buttress-like shafts between the portals at low level
        for j,k_ in enumerate((1.22,1.36,1.50,1.64)):
            t2=ax/(p['wa']*k_*np.sqrt(np.clip(1-Z/(ha*(1+.55*(k_-1))),1e-6,1)));m=(np.abs(t2-1)<.062)&(Z<ha*(1+.55*(k_-1)))&(t>1.12);pr_=np.sqrt(np.clip(1-((t2-1)/.062)**2,0,1));band=.13*(np.abs(((Z+.9*j)%4.6)-2.3)<.16);d=np.where(m,d+(.34-.03*j)*pr_+band*pr_,d)
        crs=np.abs(((Z+.25*ax)%1.18)-.59)<.028;d=np.where(ins&~arch,d-.05*crs,d) # masonry courses
        better=ins&(d>D);A=np.where(ins&arch,q*10+np.minimum(lay,NST),np.where(better,-1,A));D=np.where(ins&(arch|(d>D)),d,D)
    return D,A
def dmap(x,z):
    D,_=relief(np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float)));return D
CORB=[]
FIG=[] # (variant,x,y,z,scale,yaw)
def build(v=.07,cache=True):
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'nat_%d.npz'%round(v*1000))
    if cache and os.path.exists(f):z=np.load(f,allow_pickle=True);FIG[:]=[tuple(r) for r in z['F']];CORB[:]=[tuple(r) for r in z['C']];return z['V'],z['T']
    t0=time.time();r=np.random.default_rng(4);U=r.uniform
    x0,x1,z0,z1,y0,y1=-21.,21.,-.3,56.,YF-9.6,YF+2.4;xs=np.arange(x0,x1,v);zs=np.arange(z0,z1,v);ys=np.arange(y0,y1,v)
    X,Z=np.meshgrid(xs,zs,indexing='ij');D,A=relief(X,Z);gx,gz=np.gradient(D,v);c=1/np.sqrt(1+np.minimum(gx**2+gz**2,9.))
    F=(((YF-D)[:,None,:]-ys[None,:,None])*c[:,None,:]).astype('f4');o=np.array([x0,y0,z0]);print('field',F.shape,time.time()-t0,flush=True)
    a3=lambda *q:np.array(q,float);dep=lambda x,z:float(dmap(x,z)[0])
    def sub(a,b,ra,rb,k=.1):cone(F,o,v,a3(*a),a3(*b),ra,rb,k,True)
    def ad(a,b,ra,rb,k=.12):cone(F,o,v,a3(*a),a3(*b),ra,rb,k,False)
    for q,p in enumerate(PORT):
        xc,ha,hg,wa,W=p['xc'],p['ha'],p['hg'],p['wa'],p['W'];big=q==2
        # stone icicles under every ledge
        for k,L0 in enumerate(p['led']):
            hw=W*max(.12,1-(L0/hg)**1.75)*1.02
            for x in np.arange(-hw,hw,.21):
                x=x+U(-.08,.08);zl=L0-.62*abs(x)**1.12+.35*math.sin(x*1.9+k*2.1);d=dep(xc+x,zl+.14);d2=dep(xc+x,zl-.6)
                if d<-1:continue
                l=U(.35,1.1)*(1.9 if r.random()<.22 else 1);rr=U(.09,.2);y=YF-(d-.18);y2=YF-max(d-.35,d2+.05);ad((xc+x,y,zl+.12),(xc+x+U(-.05,.05),y2,zl-l),rr,.025,.16)
        # drips from the lip of the arch
        for s in(-1,1):
            for zz in np.arange(ha*.30,ha*.995,.17 if big else .2):
                x=s*wa*1.05*math.sqrt(max(1-zz/ha,0));d=dep(xc+x*1.03,zz);l=U(.3,1.3)*(1.7 if r.random()<.2 else 1)*(.5+.7*zz/ha);ad((xc+x,YF-d+.12,zz+.1),(xc+x+U(-.04,.04)-s*.06,YF-d+.18,zz-l),U(.09,.19),.022,.15)
        # carved ornament riding on the arch mouldings: buds, crockets, shells
        for lay in range(NST):
            tt=1-(lay+.5)*DT;zz=.8
            while zz<ha*(1-.02*lay)-.4:
                x=tt*wa*math.sqrt(max(1-zz/ha,0));sl=wa*tt/(2*ha*max(math.sqrt(max(1-zz/ha,1e-4)),.08));stp=(.62 if lay%2 else .86)/math.sqrt(1+sl*sl)
                for s in(-1,1):
                    d=dep(xc+s*x,zz);j=U(-.05,.05);R=U(.8,1.2)
                    if lay%2:ad((xc+s*x,YF-d,zz),(xc+s*x+j,YF-d-.20*R,zz+.14*R),.15*R,.08,.08)
                    else:
                        for g in(-1,0,1):ad((xc+s*x,YF-d+.03,zz-.12),(xc+s*x+g*.17*R,YF-d-.16*R,zz+.20*R-.07*abs(g)),.07,.055,.05)
                zz+=stp
        for k_ in(1.08,1.29,1.43,1.57):
            hh=ha*(1+.55*(k_-1)) if k_>1.1 else ha*1.02;zz=1.2
            while zz<hh-.5:
                x=p['wa']*k_*math.sqrt(1-zz/hh);sl=p['wa']*k_/(2*hh*math.sqrt(max(1-zz/hh,.01)));zz+=.55/math.sqrt(1+sl*sl)*U(.85,1.2)
                for s in(-1,1):
                    if dep(xc+s*x,zz)<-1:continue
                    y=YF-dep(xc+s*x,zz)+.05;R=U(.7,1.15)
                    for g in(-1,0,1):ad((xc+s*x,y,zz-.10),(xc+s*x+g*.16*R,y-.20*R,zz+.17*R-.06*abs(g)),.075*R,.05*R,.05)
        # foliage and rocks spread over the gable
        for _ in range(2100 if big else 1250):
            zz=ha*.22+(hg*.97-ha*.22)*r.random()**.95;gw=W*max(0,1-(zz/hg)**1.75);x=U(-1,1)*gw*.95
            if zz<ha and abs(x)/(wa*math.sqrt(max(1-zz/ha,1e-6)))<1.2:continue
            d=dep(xc+x,zz)
            if d<-1:continue
            y=YF-d
            if r.random()<.55:
                n_=int(r.integers(3,6));a0=U(0,6)
                for g in range(n_):a=a0+g*2*pi/n_;l=U(.16,.36);ad((xc+x,y+.05,zz),(xc+x+math.cos(a)*l,y-U(.06,.16),zz+math.sin(a)*l),.07,.04,.04)
            else:ell(F,o,v,a3(xc+x,y+.06,zz),a3(U(.12,.34),U(.12,.26),U(.10,.30)),I3,.10)
        # crocket pinnacles climbing the gable edges
        for s in(-1,1):
            for zz in np.arange(ha*.85,hg*.93,1.7 if big else 1.5):
                gw=W*max(0,1-(zz/hg)**1.75);x=s*gw*.97;y=YF-max(dep(xc+x*.86,zz),.2)+.4;h=U(1.3,2.3);ad((xc+x,y,zz-.9),(xc+x*1.02,y,zz+h),.34,.05,.22)
                for g in range(3):zq=zz+.1+g*.45*h*.6;ad((xc+x,y,zq),(xc+x+s*.26,y-.05,zq+.16),.11,.07,.07);ad((xc+x,y,zq),(xc+x,y-.27,zq+.16),.11,.07,.07)
    rough(F,_n,o,v,.26,.45,3,1.2,3.1);rough(F,_n,o,v,.12,1.7,3,.5,9.4);rough(F,_n,o,v,.045,5.5,2,.3,2.2);print('sculpt',time.time()-t0,flush=True)
    # crisp architecture cut after the roughening: doors, windows, niches
    def cutbox(x0_,x1_,z0_,z1_,yb,arch=0.):
        i=(xs>x0_)&(xs<x1_);xm=(x0_+x1_)/2;hw=(x1_-x0_)/2;ii=np.where(i)[0]
        for a in ii:
            zt=z1_-arch*((abs(xs[a]-xm)/hw)**1.7);l=(zs>z0_)&(zs<zt);j=ys<yb;F[a][np.ix_(j,l)]=np.maximum(F[a][np.ix_(j,l)],.05)
    for q,p in enumerate(PORT):
        xc,ha=p['xc'],p['ha'];big=q==2;db=float(dep(xc+.3,3.));gap=.42 if big else .22
        for s in(-1,1):
            a,b=sorted((xc+s*gap,xc+s*(gap+p['dw'])));cutbox(a,b,-1,p['dz'],YF-db+1.0,1.1)
        if big:
            for s in(-1,0,1):cutbox(s*1.45-.55,s*1.45+.55,14.6,19.4-.7*abs(s),YF-dep(.3,16)+.9,1.)
            ell(F,o,v,a3(0,YF-dep(0,22.4),22.0),a3(1.35,1.5,1.35),I3,.06,True)
            ell(F,o,v,a3(0,YF-dep(0,31.),31.0),a3(2.5,1.7,2.3),I3,.2,True);ell(F,o,v,a3(0,YF-dep(0,37.),37.2),a3(1.7,1.2,1.9),I3,.2,True)
        else:
            for s in(-1,1):cutbox(xc+s*.7-.5,xc+s*.7+.5,8.6,12.2,YF-dep(xc+.3,10)+.8,.9)
            for zz,rr in((21.2,1.5),(26.4,1.15)):ell(F,o,v,a3(xc,YF-dep(xc,zz),zz),a3(rr,1.2,rr*1.25),I3,.18,True)
    F[0]=np.maximum(F[0],.5);F[-1]=np.maximum(F[-1],.5);F[:,:,0]=np.maximum(F[:,:,0],.01);F[:,:,-1]=.5
    V,T=mesh(F,o,v);del F;c=V[T].mean(1);k=c[:,1]<YF+2.2;T=T[k];u,inv=np.unique(T,return_inverse=True);V=V[u];T=inv.reshape(-1,3);print('mesh',len(V),len(T),time.time()-t0,flush=True)
    # ---- figures
    FIG.clear();CORB.clear();P=lambda va,x,z,s=1.,yaw=0.,out=.35,zd=.9:FIG.append((va,x,YF-dep(x,z+zd*s)-out*s,z,s,yaw+U(-.12,.12)))
    B=lambda va,x,d,z,s=1.,yaw=0.:FIG.append((va,x,YF-d,z,s,yaw))
    db=dep(.3,9.)
    for a in((6,-.75,db+1.5,8.0,1.12,.5),(3,.85,db+1.5,8.0,1.12,-.4)):B(*a)
    for s in(-1,1): # musicians and singers around the arch, larger than life
        for k,(zz,la) in enumerate(((9.8,4.6),(12.9,4.3),(15.8,3.9))):x=s*(1-(la)*DT)*5.6*math.sqrt(1-zz/25.);B((8,9,10)[k] if s<0 else (10,8,9)[k],x,dep(x,zz+1)+.42,zz,1.12,-s*.55)
        for k in range(3):zz=12.6+.55*k;B((0,1,5)[k],s*(.55+.75*k),db+.55+.25*k,zz-1.0,.72,-s*.2)
        for k in range(4):zz=5.6+k*.02;la=.6+k*1.15;x=s*(1-la*DT)*5.6*math.sqrt(1-zz/25.);B((3,4,1,0)[k] if s<0 else(1,3,6,4)[k],x,dep(x,zz+1)+.35,zz,1.02,-s*.5)
    B(13,-.95,dep(-.9,20.6)+.3,19.7,1.0,.5);B(6,.95,dep(.9,20.6)+.3,19.7,1.0,-.5)
    for a in((3,-.8,29.4,1.2,.25),(2,.75,29.4,1.2,-.25),(12,-1.9,29.2,1.1,.4),(12,1.9,29.2,1.1,-.4)):FIG.append((a[0],a[1],YF-dep(0,31.)+.55,a[2],a[3],a[4]))
    for a in((12,-1.0,35.9,1.1,.3),(12,1.0,35.9,1.1,-.3),(13,0,36.3,1.15,0)):FIG.append((a[0],a[1],YF-dep(0,37.)+.35,a[2],a[3],a[4]))
    for q,p in enumerate(PORT[:2]):
        xc=p['xc']
        for zz,sc in((20.1,1.1),(25.4,.95)):
            for k,s in enumerate((-.62,.62)):FIG.append(((2,3,5,7)[(k+q*2+int(zz))%4],xc+s,YF-dep(xc,zz+1)+.35,zz,sc,-s*.4))
        for s in(-1,1):
            for k in range(3):zz=5.0;la=.7+k*1.4;x=s*(1-la*DT)*p['wa']*math.sqrt(1-zz/p['ha']);B((4,3,1,0,5,2)[(k+3*(s>0)+q)%6],xc+x,dep(xc+x,zz+1)+.3,zz,.98,-s*.5)
            for k,(zz,la) in enumerate(((8.6,3.4),(11.2,2.6))):x=s*(1-la*DT)*p['wa']*math.sqrt(1-zz/p['ha']);B((11,8,9,12)[(k+2*(s>0)+q)%4],xc+x,dep(xc+x,zz+1)+.35,zz,.86,-s*.5)
        for k in(-1,0,1):B((0,6,4)[k+1],xc+k*.75,dep(xc,7)+.55,6.5,.85,-k*.3)
    for q,p in enumerate(PORT):
        for s in(-1,1):
            for k in range(5 if q==2 else 4):
                zz=4.2+k*(4.1 if q==2 else 3.4)+U(-.3,.3);hh=p['ha']*1.24
                if zz>hh*.9:continue
                x=s*p['wa']*1.47*math.sqrt(1-zz/hh);y=YF-dep(p['xc']+x,zz+.8)
                if dep(p['xc']+x,zz+.8)<0:continue
                FIG.append((int(r.integers(14)),p['xc']+x,y-.30,zz,U(.82,.98),-s*.15+U(-.2,.2)));CORB.append((p['xc']+x,y-.12,zz))
    # groups standing on every ledge
    for q,p in enumerate(PORT):
        for k,L0 in enumerate(p['led']):
            hw=p['W']*max(.1,1-(L0/p['hg'])**1.75)*.86;n=int(hw*2/1.15)
            for i in range(n):
                x=-hw+(i+.5)*2*hw/n+U(-.18,.18);zl=L0-.62*abs(x)**1.12+.35*math.sin(x*1.9+k*2.1)
                if abs(x)<(1.6 if q<2 else 2.5) and k in(0,1):continue
                if r.random()<.82:P(int(r.integers(14)),p['xc']+x,zl+.18,U(.78,1.1),-.12*x,.18,.5)
    if cache:np.savez(f,V=V.astype('f4'),T=T.astype('i4'),F=np.array(FIG),C=np.array(CORB))
    print('nativity',len(FIG),'figures',time.time()-t0,flush=True);return V,T
if __name__=='__main__':build(.09)
