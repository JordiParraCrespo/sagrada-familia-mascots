"""the crane's hook block: two cheek plates with warning stripes, two sheaves in line with the ropes, a swivel, a forged hook with its safety latch.
Local axes: x along the jib, y across, z up; the origin is the old block's reference point (rope ends at x=±.196, y=±.12, z=.4; the load hangs from z=-.76)"""
import geo2,math,numpy as np
from geo2 import *
HK={k:(np.array([x+lr*math.cos(yaw),y+lr*math.sin(yaw),h+1.2-cable]),yaw) for k,x,y,h,yaw,lr,cable in(('craneA',30,-38,190,math.atan2(38,-30),math.hypot(30,38),12.8),('craneB',-94,-34,104,.36,34,21.5),('craneC',-44,40,92,2.6,24,26))}
def rounded(P,r,n):
    P=np.asarray(P,float);o=[]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)];u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);h=math.acos(np.clip(u@v,-1,1))/2;d=r/math.tan(h);m=b+(u+v)/np.linalg.norm(u+v)*r/math.sin(h);p,q=b+u*d-m,b+v*d-m;w=math.acos(np.clip(p@q/r/r,-1,1))
        for t in np.linspace(0,1,n+1):o.append(m+(p*math.sin((1-t)*w)+q*math.sin(t*w))/math.sin(w))
    return np.array(o)
def inset(P,d):
    a=P-np.roll(P,1,0);b=np.roll(P,-1,0)-P;f=lambda e:np.stack([-e[:,1],e[:,0]],1)/(np.linalg.norm(e,axis=1,keepdims=True)+1e-12);n=f(a)+f(b);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;return P+n*d # inwards for an outline that runs anticlockwise
def plate(mat,P,y0,y1,bev=.006):
    """a flat plate with slightly broken edges; P: outline in x, z, convex, anticlockwise"""
    n=len(P);Q=inset(P,bev);s=np.sign(y1-y0);L=[(Q,y0),(P,y0+s*bev),(P,y1-s*bev),(Q,y1)];V=np.vstack([np.stack([q[:,0],np.full(n,y),q[:,1]],1) for q,y in L]);i=np.arange(n);j=(i+1)%n;T=[np.concatenate([np.stack([i+k*n,j+k*n,j+(k+1)*n],1),np.stack([i+k*n,j+(k+1)*n,i+(k+1)*n],1)]) for k in range(3)];k=np.arange(1,n-1);T+=[np.stack([0*k,k,k+1],1),np.stack([0*k+3*n,k+1+3*n,k+3*n],1)];add(mat,V,np.concatenate(T))
def clip(P,n,c):
    """the part of a convex outline where n·p <= c"""
    o=[]
    for a,b in zip(P,np.roll(P,-1,0)):
        x,y=a@n-c,b@n-c
        if x<=0:o.append(a)
        if x*y<0:o.append(a+(b-a)*x/(x-y))
    return np.array(o).reshape(-1,2)
def sweep(mat,C,ra,rb,n):
    """a forged bar along a line in the x-z plane; ra: half its thickness in that plane, rb: across"""
    C=np.asarray(C,float);t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12;m=np.stack([t[:,2],0*t[:,0],-t[:,0]],1);a=np.arange(n)*2*pi/n;grid(mat,C[None]+np.cos(a)[:,None,None]*m[None]*np.asarray(ra)[None,:,None]+np.sin(a)[:,None,None]*np.array([0,1.,0])*np.asarray(rb)[None,:,None],close=True)
def spline(P,n):
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);u=np.linspace(0,len(P)-1-1e-9,n);i=u.astype(int);t=(u-i)[:,None];a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3];return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def wheel(mat,y,prof,z,n):
    """a wheel about the y axis; prof: (radius, offset along y)"""
    p=np.asarray(prof,float);a=np.arange(n)*2*pi/n;grid(mat,np.stack([np.outer(np.cos(a),p[:,0]),np.tile(p[:,1],(n,1))+y,np.outer(np.sin(a),p[:,0])+z],-1),close=True)
def parts(light=False,legs=False,yaw=0.):
    n=(lambda a,b:a if light else b);O=rounded([(-.20,-.07),(.20,-.07),(.41,.26),(.41,.66),(.30,.80),(-.30,.80),(-.41,.66),(-.41,.26)],.05,n(1,6));AX=.40
    for s in(-1,1):
        y0,y1=s*.165,s*.195;plate('steelY',O,y0,y1)
        for k in range(-9,10): # black stripes along the lower edge
            m=np.array([1.,1.])/math.sqrt(2);q=clip(clip(clip(inset(O,.012),m,k*.105+.052),-m,-k*.105),np.array([0,1.]),.155)
            if len(q)>2 and abs((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum())>2e-4:t=np.arange(1,len(q)-1);add('steelK',np.stack([q[:,0],np.full(len(q),y1+s*.0012),q[:,1]],1),np.stack([0*t,t,t+1],1))
        tubes('steelY',[(0,y1-s*.002,AX)],[(0,y1+s*.018,AX)],.118,n(12,40));tubes('galv',[(0,y1,AX)],[(0,y1+s*.052,AX)],.066,6);tubes('steelK',[(0,y1,AX)],[(0,y1+s*.066,AX)],.036,n(8,20))
        a=np.arange(4)*pi/2+pi/4
        if not light:tubes('galv',np.stack([.094*np.cos(a),0*a+y1,AX+.094*np.sin(a)],1),np.stack([.094*np.cos(a),0*a+y1+s*.030,AX+.094*np.sin(a)],1),.012,6)
        B=np.array([(-.325,.665),(.325,.665),(-.335,.275),(.335,.275)]);tubes('galv',np.stack([B[:,0],0*B[:,0]+y1,B[:,1]],1),np.stack([B[:,0],0*B[:,0]+y1+s*.020,B[:,1]],1),.030,6)
        tubes('galv',[(0,y1,.03)],[(0,y1+s*.014,.03)],.092,n(10,32));tubes('steelK',[(0,y1,.03)],[(0,y1+s*.040,.03)],.060,n(8,28)) # trunnion ends
        box('steelW',(0,y1+s*.003,.655),(.235,.006,.115))
        if not light:boxes('steelK',[(-.055,y1+s*.0068,.655),(.045,y1+s*.0068,.682),(.045,y1+s*.0068,.655),(.045,y1+s*.0068,.628)],[(.062,.002,.080),(.105,.002,.012),(.105,.002,.012),(.105,.002,.012)])
        wheel('steelK',s*.12,[(.040,-.036),(.150,-.030),(.222,-.038),(.230,-.030),(.182,-.008),(.180,0.),(.182,.008),(.230,.030),(.222,.038),(.150,.030),(.040,.036)],AX,n(14,48));t=np.linspace(pi,2*pi,n(7,22));p=np.stack([.196*np.cos(t),0*t+s*.12,AX+.196*np.sin(t)],1);tubes('cable',p[:-1],p[1:],.016,n(5,8))
    B=np.array([(-.325,.665),(.325,.665),(-.335,.275),(.335,.275)]);tubes('steelK',np.stack([B[:,0],0*B[:,0]-.166,B[:,1]],1),np.stack([B[:,0],0*B[:,0]+.166,B[:,1]],1),.021,n(6,12));boxes('steelY',[(-.255,0,.782),(.255,0,.782)],(.055,.335,.012))
    cboxes('steelK',[(0,0,.03)],(.19,.325,.17),.02);lathe('steelK',[(.0,-.045),(.080,-.045),(.092,-.056),(.092,-.105),(.080,-.118),(.050,-.120),(.047,-.24)],n(10,32))
    C=spline([(0,-.23),(0,-.33),(.030,-.405),(.100,-.468),(.158,-.540),(.176,-.622),(.143,-.708),(.066,-.758),(-.028,-.764),(-.113,-.726),(-.163,-.652),(-.177,-.572),(-.194,-.505),(-.207,-.470)],n(22,72));u=np.linspace(0,1,14);f=np.linspace(0,1,len(C));ra=np.interp(f,u,[.047,.049,.055,.061,.066,.071,.075,.076,.073,.063,.051,.039,.028,.020]);rb=np.interp(f,u,[.047,.046,.046,.047,.048,.050,.052,.052,.050,.045,.038,.032,.026,.020])
    d=C[-1]-C[-2];d/=np.linalg.norm(d);C=np.vstack([C,C[-1]+d*.010,C[-1]+d*.018,C[-1]+d*.021]);ra=np.r_[ra,.017,.010,.001];rb=np.r_[rb,.017,.010,.001];sweep('steelK',np.stack([C[:,0],0*C[:,0],C[:,1]],1),ra,rb,n(8,24))
    struts('galv',[(.004,0,-.428)],[(-.166,0,-.545)],.040,.007);tubes('steelK',[(.004,-.056,-.428)],[(.004,.056,-.428)],.013,n(6,14))
    if legs: # the two sling legs: pressed sleeves, and eyes that lie round the hook
        for s in(-1,1):
            d=np.array([s*8.1,0,-3.96])@rz(yaw);d/=np.linalg.norm(d);h=np.array([0,0,-.76]);tubes('galv',[h+d*.44],[h+d*.58],.031,n(6,16))
            t=np.linspace(-.35,pi+.35,n(5,13));p=np.stack([0*t+s*.034,.071*np.cos(t),-.764+.094*np.sin(t)],1);tubes('cable',p[:-1],p[1:],.0165,n(5,8))
            for e in(p[0],p[-1]):tubes('cable',[e],[h+d*.46+[0,.013*np.sign(e[1]),0]],.0165,n(5,8))
def build(light=False):
    """all three, in place: {(crane, material, smooth): [V,T,U,C]}"""
    R={}
    for k,(p,yaw) in HK.items():
        geo2.reset(3);parts(light,k=='craneB',yaw);M=rz(yaw)
        for (g,m,s),b in geo2.BUF.items():a=[np.concatenate(b[q]) for q in 'VTUC'];a[0]=(a[0]@M.T+p).astype('f4');R[(k,m,s)]=a
    geo2.reset();return R
def inside(V,k):
    """corners of the old block and hook of crane k"""
    p,yaw=HK[k];L=(np.asarray(V,'f8')-p)@rz(yaw);return (np.abs(L[:,0])<.62)&(np.abs(L[:,1])<.33)&(L[:,2]>-.86)&(L[:,2]<.80)
