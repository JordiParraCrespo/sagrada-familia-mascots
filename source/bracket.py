"""carved foliage brackets under the figures of the front, and little crocketed canopies over some"""
import numpy as np,math
from sdf import rough,_n,rot
from fig3 import Vol,A,nrm
from scipy.ndimage import gaussian_filter
def bracket(seed,s=1.,wall=(.4,.4,.4,.4,.4),v=.026,big=.50):
    """top at z=0, axis at the origin, the wall towards +y at these distances (.05,.25,.5,.8,1.1 m further down)"""
    r=np.random.default_rng(seed);U=r.uniform;W=lambda d:float(np.interp(d,[.05,.25,.5,.8,1.1],np.clip(wall,-.35,1.5)));R=big*s;ymax=max(W(d) for d in(.05,.25,.5,.8,1.1))+.45;q=Vol((-R-.30,-R-.30,-1.45),(R+.30,max(ymax,R)+.12,.10),v)
    # the slab, as deep as the wall is far
    for d,k in((.055,1.),(.13,.93)):
        y=0.
        while y<W(d)+.25:q.e((0,y,-d),(R*k,R*k,.075),k=.03);y+=R*.55
    # the core runs back into the wall
    n=7
    for i in range(n):
        t=i/(n-1);d=.14+.98*t*1.02;b=(W(d)+.10)*t**.8;rr=R*(.80-.62*t**.75);q.e((U(-.03,.03),b*.0+max(0,b-.05) if t>.2 else 0,-d),(rr,rr*1.05,.16),k=.08)
        y=b
        while y<W(d)+.2:y+=rr*.7;q.e((U(-.02,.02),y,-d),(rr*.95,rr,.16),k=.08)
    # leaves in three rows, their tips curling outwards
    for t in range(4):
        m=(8,7,5,3)[t];d0=(.10,.33,.56,.80)[t];rr=R*(.98,.80,.60,.40)[t];b=(W(d0+.1)+.10)*max(0,(t-.3)/3.6)**.8
        for i in range(m):
            a=math.radians((i-(m-1)/2)*(208/m)+U(-5,5));o=A(math.sin(a),-math.cos(a),0);L=(.25,.25,.24,.22)[t]*U(.9,1.1)*(.6+.4*s);c=A(0,b,-d0)+o*rr*.93;td=A(math.cos(a),math.sin(a),0);z=nrm(A(0,0,-1)+o*.10);M=np.stack([td,np.cross(z,td),z],1);w_=rr*(3.2/m)*.62+.02
            q.e(c+z*L*.45,(w_,.040,L*.62),M,.012);q.c(c+o*.02,c+z*L*.95+o*.045,.022,.018,.012) # blade and rib
            tip=c+z*L*1.02+o*.045;q.e(tip,(w_*.50,.045,.050),M,.015);q.e(tip+o*.045+A(0,0,.030),(w_*.36,.040,.034),M,.012)
            for h in(-1,1):q.e(c+z*L*.55+td*h*w_*.80+o*.012,(.036,.030,.062),M,.010) # lobes
    q.F=gaussian_filter(q.F,.5);rough(q.F,_n,q.o,v,.012,8.,3,.12,seed*2.3);q.F=np.maximum(q.F,(q.o[2]+np.arange(q.F.shape[2])*v)[None,None].astype('f4'));return q.mesh()
def canopy(seed,v=.024,R=.46,H=1.25,n=8):
    """underside at z=0; leans on the wall behind (+y)"""
    r=np.random.default_rng(seed);q=Vol((-.66,-.66,-.16),(.66,.80,H+.36),v);X,Y,Z=np.meshgrid(*[q.o[k]+np.arange(q.F.shape[k])*v for k in range(3)],indexing='ij');a=(np.arange(n)+.5)*2*math.pi/n;P=np.max([X*math.sin(b)-Y*math.cos(b) for b in a],0)
    drum=np.maximum(np.maximum(P-R*.92,Z-.30),-Z);spire=np.maximum((P-R*.80*np.clip(1-(Z-.26)/(H-.26),0,1)-.02)*.92,np.maximum(.2-Z,Z-H));F=np.minimum(drum,spire);F=np.maximum(F,-(np.sqrt((X/.36)**2+(Y/.36)**2+((Z+.02)/.24)**2)-1)*.24);q.F=F.astype('f4')
    for b in a: # a gablet with a pointed opening on every side, a ball on top
        o=A(math.sin(b),-math.cos(b),0);t=A(math.cos(b),math.sin(b),0);h=R*.92*math.tan(math.pi/n);m=o*R*.93
        q.c(m-t*h*.92+A(0,0,.24),m+A(0,0,.52),.034,.028,.01);q.c(m+t*h*.92+A(0,0,.24),m+A(0,0,.52),.034,.028,.01);q.e(m+A(0,0,.57),(.045,.045,.055),k=.012);q.e(m+A(0,0,.15),(h*.62,h*.62,.15),k=.01,sub=True);q.c(m-t*h+A(0,0,.02),m+t*h+A(0,0,.02),.030,.030,.01)
        c=b+math.pi/n;e=A(math.sin(c),-math.cos(c),0);k=e*R*.92/math.cos(math.pi/n);q.c(k+A(0,0,-.10),k+A(0,0,.30),.036,.036,.012);q.c(k+A(0,0,.30),k+A(0,0,.52),.040,.008,.01);q.e(k+A(0,0,-.10),(.045,.045,.05),k=.012)
        for j in range(5):f=(j+.6)/5.4;z=.30+f*(H-.32);rr=R*.80*(1-(z-.26)/(H-.26))/math.cos(math.pi/n);p=e*(rr+.022)+A(0,0,z);q.e(p,(.040,.040,.034),k=.012);q.e(p+e*.028+A(0,0,.022),(.026,.026,.026),k=.01)
    q.c((0,0,H-.10),(0,0,H+.20),.030,.022,.02);q.e((0,0,H+.06),(.062,.062,.036),k=.015);q.e((0,0,H+.21),(.050,.050,.062),k=.015)
    y=0.
    while y<.75:q.e((0,y,.16),(.30,.2,.16),k=.05);y+=.15
    F=q.F;q.F=np.maximum(F,-(np.sqrt((X/.33)**2+((Y+.02)/.33)**2+((Z+.03)/.22)**2)-1)*.22).astype('f4');q.F=gaussian_filter(q.F,.45);rough(q.F,_n,q.o,v,.007,11.,3,.1,seed*3.1);return q.mesh()
def capital(seed,r0,r1,H,palm=False,v=.034,sx=1.,rows=2,m0=9):
    """carved capital: foot at z=0 (radius r0), flat top at z=H (radius r1); palm=True: arching palm leaves and dates"""
    r=np.random.default_rng(seed);U=r.uniform;ex=(.55 if palm else .16)*max(r1,.5);q=Vol((-(r1+ex)*sx-.1,-(r1+ex)-.1,-.12),((r1+ex)*sx+.1,(r1+ex)+.1,H+.12),v);X,Y,Z=np.meshgrid(*[q.o[k]+np.arange(q.F.shape[k])*v for k in range(3)],indexing='ij');X=X/sx;D=np.hypot(X,Y);t=np.clip(Z/H,0,1)
    bell=r0+(r1*.86-r0)*np.clip((t-.12)/.76,0,1)**1.55;F=np.maximum((D-bell)*.80,np.maximum(-Z,Z-H));ang=np.arctan2(Y,X)
    slab=np.maximum(np.abs(Z-(H-.06*H/2-.05))-(.06*H/2+.05),D-r1*(1+.018*np.cos(ang*8)));ring=np.sqrt((D-r0*1.06)**2+(Z-.05*H-.03)**2)-(.035*H+.02);F=np.minimum(np.minimum(F,slab),ring);q.F=F.astype('f4')
    L=[]
    if not palm:
        for k in range(rows):
            n=m0+k*0;zb=H*(.06+.30*k);h=H*(.52 if k<rows-1 else .56)
            for i in range(n):L.append((2*math.pi*(i+.5*(k%2))/n,zb,h,2*math.pi*(r0+(r1-r0)*(.25+.3*k))/n*.60))
        for a,zb,h,w in L:
            o=A(math.cos(a),math.sin(a),0);td=A(-math.sin(a),math.cos(a),0);P=[];n=9
            for j in range(n):
                f=j/(n-1);z=zb+h*min(f*1.12,1.);b=r0+(r1*.86-r0)*np.clip((z/H-.12)/.76,0,1)**1.55;out=.03*r1+.24*r1*max(0,f-.45)**1.6*1.6;zz=z-(.30*h*max(0,f-.80)/.20*.5);P.append(o*(b+out)*A(1,1,1)+A(0,0,zz))
            for j in range(n):
                f=j/(n-1);ww=w*(.55+.75*math.sin(math.pi*min(1,f*.9+.08)))*(1 if f<.85 else .8);d=nrm(P[min(j+1,n-1)]-P[max(j-1,0)]);nn=np.cross(td,d);M=np.stack([td,nn,d],1);q.e(P[j]*A(sx,1,1),(ww,.045*r1+.012,h/n*1.0),M,.02)
                if j%2 and f<.9:
                    for g in(-1,1):q.e((P[j]+td*g*ww*.88+d*.03*h)*A(sx,1,1),(ww*.34,.04*r1+.012,h/n*1.15),M,.012)
            q.chain([p*A(sx,1,1)+o*(.040*r1) for p in P],.022*r1+.012,.01);q.e(P[-1]*A(sx,1,1)+o*.05*r1-A(0,0,.05*h),(w*.62,w*.40,.085*h),np.stack([td,o,A(0,0,1)],1),.02)
    else:
        for i in range(16): # palm leaves, half of them long and arching beyond the slab
            lg=i%2==0;a=2*math.pi*i/16+U(-.05,.05);o=A(math.cos(a),math.sin(a),0);td=A(-math.sin(a),math.cos(a),0);n=15;P=[]
            for j in range(n):
                f=j/(n-1)
                if lg:rr=r0*.95+(r1+ex*.86-r0*.95)*f**1.25;z=H*(.10+.86*math.sin(min(f*1.22,1.)*math.pi/2)**1.0)-H*.42*max(0,f-.66)**1.5*3.2
                else:rr=r0*.98+(r1*.97-r0*.98)*f**1.5;z=H*(.16+.72*math.sin(min(f*1.15,1)*math.pi/2))-H*.25*max(0,f-.78)*1.6
                P.append(o*rr+A(0,0,z))
            for j in range(n):
                f=j/(n-1);ww=(.27 if lg else .22)*r1*(.25+.95*math.sin(math.pi*min(1,.10+f*.86))**.8);d=nrm(P[min(j+1,n-1)]-P[max(j-1,0)]);nn=np.cross(td,d);M=np.stack([td,nn,d],1)
                for g in(-1,1): # leaflets lean forward on both sides of the rib
                    dd=nrm(d*.75+td*g*.80-A(0,0,.16));q.c(P[j]+td*g*.02,P[j]+dd*ww*1.08,.046,.031,.010)
            q.chain(P,np.linspace(.060,.030,n),.012)
        for i in range(8): # clusters of dates
            a=2*math.pi*(i+.5)/8;c=A(math.cos(a),math.sin(a),0)*(r1*.80)+A(0,0,H*.60)
            for j in range(16):w=r.normal(size=3)*A(.085,.085,.15);q.e(c+w-A(0,0,.16),(.045,.045,.062),k=.008)
    X=None;q.F=gaussian_filter(q.F,.45);rough(q.F,_n,q.o,v,.008,8.,3,.12,seed*2.9);q.F=np.maximum(q.F,(q.o[2]+np.arange(q.F.shape[2])*v-H)[None,None].astype('f4'));return q.mesh()
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('900')
    import time;from fig3 import clay
    import sys
    t=time.time();a=capital(5,.60,1.5,2.35,True);print(len(a[0]),time.time()-t);b=capital(6,.36,1.55,1.58,sx=1.25,rows=2,m0=13);print(len(b[0]),time.time()-t);c=capital(7,.36,.75,1.15,v=.022,m0=8);print(len(c[0]),time.time()-t)
    clay([(q[0]*k,q[1]) for q,k in((a,.55),(b,.55),(c,1.1))],W=560,H=560,tgt=(0,0,.6),fov=.36,cam=(0,-7.5,-.6)).save('z1.png')
