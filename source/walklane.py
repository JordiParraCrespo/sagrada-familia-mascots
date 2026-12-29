"""where people walk: closed rounds along the pavements of the house blocks next to the church, along the path round the pond (there and back: the bank where the viewer stands stays free) and along the pavement of the pond's park.
Each round has four lanes, two each way; a lane bends round whoever or whatever stands in it.  rounds() -> list of dicts (lanes as points, light, heights)"""
open('/proc/self/oom_score_adj','w').write('1000')
import os,math,numpy as np,cv2,folk,flow
P,X0=flow.P,flow.X0;D_=flow.D_
def smooth(p,s,closed=True):
    """a running mean along the line; s: how many points wide"""
    r=int(3*s)+1;w=np.exp(-.5*(np.arange(-r,r+1)/s)**2);w/=w.sum();q=np.concatenate([p[-r:],p,p[:r]]);return np.stack([np.convolve(q[:,k],w,'valid') for k in range(p.shape[1])],1)
def even(p,ds):
    """a closed line in equal steps of about ds"""
    q=np.vstack([p,p[:1]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(8,int(round(l[-1]/ds)));t=np.arange(n)*l[-1]/n;return np.stack([np.interp(t,l,q[:,k]) for k in range(p.shape[1])],1)
def octagon(q,ds=1.):
    """a round 58 or 60 m from the middle of the block, across the cut corners"""
    d=67.3+(q-56.5)*.9;a=d*math.sqrt(2)-q;v=np.array([(-a,-q),(a,-q),(q,-a),(q,a),(a,q),(-a,q),(-q,a),(-q,-a)]);return even(smooth(even(v,.25),11),ds)
def normal(p):t=np.roll(p,-1,0)-np.roll(p,1,0);t/=np.linalg.norm(t,axis=1,keepdims=True);return np.stack([t[:,1],-t[:,0]],1) # to the right of the way: away from the middle when going round against the clock
def pondpath(k):
    E=folk.pond_edge(k);return E
def turnround(a,b):
    """there along a, back along b (which runs the same way): the two joined by half circles at the ends"""
    b=b[::-1];O=[]
    for p,q,d in((a[-1],b[0],a[-1]-a[-3]),(b[-1],a[0],b[-1]-b[-3])):
        d=d/np.linalg.norm(d);m=(p+q)/2;r=(p-q)/2;l=np.linalg.norm(r);g=np.linspace(0,math.pi,15)[1:-1,None];O.append(m+r*np.cos(g)+d*l*np.sin(g))
    return np.vstack([a,O[0],b,O[1]])
STILL=None
def still():
    """whoever and whatever stands: people who do not walk, scooters"""
    global STILL
    if STILL is None:A,Bk,C,a,b,c=flow.split();STILL=[(p[2],p[3],.24) for p,w in zip(A,a) if not w]+[(p[2]+t*math.sin(p[4]),p[3]-t*math.cos(p[4]),.34) for p,w in zip(Bk,b) if not w for t in(-.6,0,.6)]
    return STILL
HM=None
def heights():
    global HM
    if HM is None:
        if os.path.exists(D_+'bands/fs_foot.json'):import footlight;L,Z,_,J=footlight.read();HM=(L,Z,J['box'],J['step'])
        else:HM=()
    return HM
def blocked(cx,cy,h=72.,st=.2):
    """distance from every place round (cx, cy) to the nearest thing in the way, metres; also says where the ground is known"""
    n=int(2*h/st);M=np.zeros((n,n),'u1');f=lambda x,y:(int(round((x-cx+h)/st)),int(round((y-cy+h)/st)))
    for x,y,r in still():
        if abs(x-cx)<h and abs(y-cy)<h:cv2.circle(M,f(x,y),max(1,int(round(r/st))),1,-1)
    for k in range(4):
        co,si=math.cos(k*math.pi/2),math.sin(k*math.pi/2)
        for t in(-34,-12,12,34):cv2.circle(M,f(cx+co*t+si*60.6,cy+si*t-co*60.6),1,1,-1)
    H=heights()
    if H:
        L,Z,(x0,x1,y0,y1),s=H;assert abs(s-st)<1e-6;j=int(round((cx-h-x0)/s));i=int(round((cy-h-y0)/s));a,b=max(0,i),min(Z.shape[0],i+n);c,d=max(0,j),min(Z.shape[1],j+n)
        if b>a and d>c:z=Z[a:b,c:d];M[a-i:b-i,c-j:d-j]|=((z>.42)|(z<.02)).astype('u1')
    return cv2.distanceTransform(1-M,cv2.DIST_L2,5)*st
def way(base,lo,hi,want,D,box,left,right,closed,gap,room=.50,st=.1,ds=1.):
    """the way along the line base, sideways between lo and hi, that stays near `want`, clear of everything and between its two neighbours: the cheapest of all ways"""
    N=normal(base) if closed else side(base);u=np.arange(lo,hi+1e-6,st);n=len(base);X=base[:,None,:]+N[:,None,:]*u[None,:,None];cx,cy,h,s=box;i=((X[...,1]-cy+h)/s).astype(int);j=((X[...,0]-cx+h)/s).astype(int);ok=(i>=0)&(i<D.shape[0])&(j>=0)&(j<D.shape[1]);d=np.where(ok,D[i.clip(0,D.shape[0]-1),j.clip(0,D.shape[1]-1)],9.)
    C=.10*(u-want)**2+.5*np.maximum(0,np.abs(u)-1.65)**2+160*np.maximum(0,room-d)**2+(d<.16)*60
    if left is not None:C=C+gap[0]*np.maximum(0,.56-(u[None]-left[:,None]))**2
    if right is not None:C=C+gap[1]*np.maximum(0,.56-(right[:,None]-u[None]))**2
    T=6.*((u[:,None]-u[None])/ds)**2*ds+(np.abs(u[:,None]-u[None])>.42*ds)*1e3;R=np.vstack([C,C,C]) if closed else C;B=np.zeros(R.shape,int);c=R[0].copy()
    for k in range(1,len(R)):q=c[None]+T;B[k]=q.argmin(1);c=q.min(1)+R[k]
    p=np.zeros(len(R),int);p[-1]=c.argmin()
    for k in range(len(R)-1,0,-1):p[k-1]=B[k][p[k]]
    return u[p[n:2*n]] if closed else u[p]
def side(p):t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);return np.stack([t[:,1],-t[:,0]],1)
def bend(base,lo,hi,wants,D,box,closed=True,ds=1.):
    """all four lanes, solved together: people who walk the same way may come closer to each other than those who meet"""
    O=[None]*4
    for turn in range(4):
        for k in range(4):O[k]=way(base,lo,hi,wants[k],D,box,O[k-1] if k else None,O[k+1] if k<3 else None,closed,(40 if k in(1,3) else 160,40 if k in(0,2) else 160),ds=ds)
    return O
def smoothopen(p,s):
    r=int(3*s)+1;w=np.exp(-.5*(np.arange(-r,r+1)/s)**2);w/=w.sum();q=np.vstack([2*p[0]-p[r:0:-1],p,2*p[-1]-p[-2:-r-2:-1]]);return np.stack([np.convolve(q[:,k],w,'valid') for k in(0,1)],1)
BLOCKS=[(i,j) for i in range(-2,3) for j in range(-2,3) if 0<i*i+j*j<=5 and (i,j) not in((0,-1),(0,1))]
WANT=(-1.1,-.5,.45,1.05)
def rounds(only=None):
    """name, middle, lanes (closed lines of equal length in points; the first two walk against the line's direction, the others along it.  there_and_back: just two, both along it)"""
    out=[]
    for i,j in BLOCKS:
        if only and (i,j) not in only:continue
        cx,cy=X0+P*i,P*j;base=octagon(59.)+[cx,cy];D=blocked(cx,cy);box=(cx,cy,72.,.2);O=bend(base,-1.75,2.1,WANT,D,box);N=normal(base);out.append(dict(name='b%d,%d'%(i,j),c=(cx,cy),lanes=[smooth(base+N*o[:,None],.7) for o in O],D=D,box=box,dir=(-1,-1,1,1)))
    if not only or 'pond' in only:
        E=folk.pond_edge(1.145);E=np.roll(E,-int(np.argmin(E[:,1])),0);r=E[E[:,1]>-168] # against the clock, from the right bank round the far side to the left one
        q=59.35;v=np.array([(q,-34.),(q,q-6),(q-6,q),(-q+6,q),(-q,q-6),(-q,-34.)])+[X0,-P];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];t=np.arange(0,l[-1],.25);w=smoothopen(np.stack([np.interp(t,l,v[:,m]) for m in(0,1)],1),7)[::2]
        for name,line,lo,hi in(('pond',r,-1.7,3.2),('park',w,-1.75,2.1)):
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))];t=np.arange(0,l[-1],.5);line=smoothopen(np.stack([np.interp(t,l,line[:,m]) for m in(0,1)],1),3);cx,cy,h=-15.,-125.,72.;D=blocked(cx,cy,h);box=(cx,cy,h,.2);O=bend(line,lo,hi,WANT,D,box,False,.5);N=side(line);L=[smoothopen(line+N*o[:,None],1.5) for o in O];A,B=turnround(L[2],L[1]),turnround(L[3],L[0]);A=even(smooth(even(A,.1),2),.5);n=len(A)
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([B,B[:1]]),axis=0),axis=1))];l=l/l[-1]*n;B=np.stack([np.interp(np.arange(n),l,np.r_[B[:,m],B[0,m]]) for m in(0,1)],1);out.append(dict(name=name,c=(cx,cy),lanes=[A,B],D=D,box=box,dir=(1,1),open=L))
    if (not only or 'court' in only) and os.path.exists(D_+'court.on'):
        for name,v,lo,hi in(('court',[(-87.74,-17.),(-87.74,57.66),(41.98,57.66),(41.98,26.)],-.95,.9),('portal',[(.4,57.4),(-.1,47.),(-.1,42.6),(-6.,40.6),(-23.4,41.2)],-1.5,1.5)):
            v=np.array(v);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];t=np.arange(0,l[-1],.25);w=smoothopen(np.stack([np.interp(t,l,v[:,m]) for m in(0,1)],1),5)[::2];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))];t=np.arange(0,l[-1],.5);line=smoothopen(np.stack([np.interp(t,l,w[:,m]) for m in(0,1)],1),2)
            cx,cy,h=-22.,20.,72.;D=courtyard(cx,cy,h);box=(cx,cy,h,.2);O=bend(line,lo,hi,WANT,D,box,False,.5);N=side(line);L=[smoothopen(line+N*o[:,None],1.5) for o in O];A,B=turnround(L[2],L[1]),turnround(L[3],L[0]);A=even(smooth(even(A,.1),2),.5);n=len(A)
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([B,B[:1]]),axis=0),axis=1))];l=l/l[-1]*n;B=np.stack([np.interp(np.arange(n),l,np.r_[B[:,m],B[0,m]]) for m in(0,1)],1);out.append(dict(name=name,c=(cx,cy),lanes=[A,B],D=D,box=box,dir=(1,1),open=L))
        a,b=50.8,52.4;t=np.linspace(-pi/2,pi/2,9)[1:-1];r=(b-a)/2;m=(a+b)/2;x0,x1=-24.9,-4.7;v=np.vstack([[(x0,a),(x1,a)],np.c_[x1+r*np.cos(t),m+r*np.sin(t)],[(x1,b),(x0,b)],np.c_[x0-r*np.cos(t),m-r*np.sin(t)]]);A=even(v,.5);out.append(dict(name='queue',c=(-22.,20.),lanes=[A,A.copy()],D=D,box=box,dir=(1,1)))
    return out
pi=math.pi
def courtyard(cx,cy,h=72.,st=.2):
    """as blocked(), for the ground behind the church: what court.py puts there and the church itself stand in the way"""
    import court;from clutter import Kit
    K=Kit(False);court.build(K);n=int(2*h/st);M=np.zeros((n,n),'u1');f=lambda p:np.round((p-[cx-h,cy-h])/st).astype('i4')
    for m,(v,t,c,_) in K.q.items():
        v,t=np.vstack(v),np.vstack(t);q=v[t];k=(q[...,2].max(1)>.42)&(q[...,2].min(1)<2.)
        for p in q[k]:cv2.fillConvexPoly(M,f(p[:,:2]),1)
    cv2.rectangle(M,tuple(int(a) for a in f(np.array([-80.,-22.]))),tuple(int(a) for a in f(np.array([-22.,23.5]))),1,-1);cv2.rectangle(M,tuple(int(a) for a in f(np.array([-22.,-30.]))),tuple(int(a) for a in f(np.array([22.,34.]))),1,-1);cv2.circle(M,tuple(int(a) for a in f(np.array([20.,0.]))),int(23/st),1,-1)
    for i in range(6):cv2.circle(M,tuple(int(a) for a in f(np.array([-19.5+7.8*i,46.]))),int(1.7/st),1,-1)
    for _,x,y,_z,_s in __import__('grove').trees():cv2.circle(M,tuple(int(a) for a in f(np.array([x,y]))),1,1,-1)
    return cv2.distanceTransform(1-M,cv2.DIST_L2,5)*st
def clear(r):
    cx,cy,h,s=r['box'];return [r['D'][((l[:,1]-cy+h)/s).astype(int).clip(0,719),((l[:,0]-cx+h)/s).astype(int).clip(0,719)] for l in r['lanes']]
def picture(R,cx,cy,h=70.,st=.1):
    n=int(2*h/st);M=np.full((n,n,3),235,'u1');D=blocked(cx,cy,h);M[cv2.resize(D,(n,n),interpolation=cv2.INTER_NEAREST)<.01]=(60,60,200);f=lambda p:np.round((p-[cx-h,cy-h])/st).astype('i4')
    for r in R:
        for l,c in zip(r['lanes'],((200,120,0),(220,170,60),(0,130,0),(70,190,70))):cv2.polylines(M,[f(l)],True,c,2)
    return M[::-1]
if __name__=='__main__':
    import time,resource;t=time.time();R=rounds([(-1,0),(1,0),(-1,-1),'pond'])
    for r in R:
        g=clear(r);L=r['lanes'];print(r['name'],len(L[0]),'points, closest to anything',[round(float(x.min()),2) for x in g],'closer than .3 m: %d points'%sum((x<.3).sum() for x in g),'lengths',[round(float(np.linalg.norm(np.diff(np.vstack([l,l[:1]]),axis=0),axis=1).sum()),1) for l in L],'side by side',round(float(np.linalg.norm(L[0]-L[1],axis=1).min()),2),'opposite',round(float(np.linalg.norm(L[1]-L[2],axis=1).min()),2) if len(L)>2 else '')
    cv2.imwrite('web/cb2.jpg',np.hstack([picture(R[-2:],-15.,-125.),picture(R[1:2],113.,0.)]));print(round(time.time()-t,1),'s',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
