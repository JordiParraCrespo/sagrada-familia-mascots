"""the third edition of the mascot's shape: stuffed instead of carved. Every point of a part, and whatever lies on it, moves by the same smooth amount (units: 1 = 1/8 of its width)"""
import numpy as np
from math import radians
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def g(t,p=2.4):return 1-np.abs(np.clip(t,-1,1))**p
_r=np.random.default_rng(11);K=_r.normal(size=(9,3));K/=np.linalg.norm(K,axis=1,keepdims=True);K*=_r.uniform(.45,.95,(9,1));PH=_r.uniform(0,6.28,(9,3));A=_r.normal(size=(9,3))*.030
def wander(P): # no two edges of a sewn thing are the same: slow waves, a few centimetres
    return (np.sin(P@K.T[:,:]+0.)[...,None]*0 if 0 else sum(np.sin((P@K[i])[...,None]+PH[i])*A[i] for i in range(9)))
def pull(a,b,ha,hb,q,s):
    """rounds the edge between two faces: how far a point near it moves in along each of the two axes"""
    x=np.clip((np.abs(a)-(ha-s))/s,0,1.15);y=np.clip((np.abs(b)-(hb-s))/s,0,1.15);k=q*x*y*.707;return -np.sign(a)*k,-np.sign(b)*k
def body(P):
    """P in the mascot's own units, standing on z=0"""
    P=np.asarray(P,'f8');x,y,z=P[...,0],P[...,1],P[...,2]-4.;U,V,W=[np.clip(a/h,-1,1) for a,h in((x,4.),(y,2.3),(z,2.6))];o=np.zeros(P.shape)
    o[...,1]=.30*np.sign(y)*np.abs(V)**1.5*g(U,2.6)*g(W,2.4)*(1-.28*W);o[...,0]=.24*np.sign(x)*np.abs(U)**3*g(V,2.2)*g(W,2.4)*(1-.34*W)
    o[...,2]=np.where(W<0,-.12*np.abs(W)**3*g(U,2.6)*g(V,2.2),0.)
    # the lower corners spread under the weight, the upper ones are rounder
    lo=ss((-W-.35)/.6);o[...,0]+=.09*np.sign(x)*np.abs(U)**4*lo;o[...,1]+=.07*np.sign(y)*np.abs(V)**4*lo
    a,b=pull(x,y,4.,2.3,.23,1.05);o[...,0]+=a;o[...,1]+=b
    up=np.where(z>0,1.,.8);a,b=pull(x,z,4.,2.6,.24,1.05);o[...,0]+=a*up;o[...,2]+=b*up;a,b=pull(y,z,2.3,2.6,.20,.95);o[...,1]+=a*up;o[...,2]+=b*up
    d=wander(P);d[...,2]*=1-ss((W-.45)/.5)*(1-ss((np.abs(U)-.82)/.18));return P+o+d # the helmet's seat stays where it is
def leg(P):
    P=np.asarray(P,'f8');x,y,z=P[...,0],P[...,1],P[...,2]+.72;U,V,W=[np.clip(a/h,-1,1) for a,h in((x,.5),(y,.58),(z,.95))];o=np.zeros(P.shape)
    a,b=pull(x,y,.5,.58,.135,.50);o[...,0]+=a;o[...,1]+=b;b_=(z<0)*1.;a,b=pull(x,z,.5,.95,.10,.42);o[...,0]+=a*b_;o[...,2]+=b*b_;a,b=pull(y,z,.58,.95,.10,.42);o[...,1]+=a*b_;o[...,2]+=b*b_
    f=np.exp(-((W+.72)/.30)**2);o[...,0]+=.085*U*f+.035*np.sign(x)*np.abs(U)**2*g(V)*g(W);o[...,1]+=.085*V*f+.035*np.sign(y)*np.abs(V)**2*g(U)*g(W);return P+o # the foot is pressed flat a little
def arm(P):
    P=np.asarray(P,'f8');x,y,z=P[...,0]-.95,P[...,1],P[...,2];U,V,W=[np.clip(a/h,-1,1) for a,h in((x,1.2),(y,.70),(z,.66))];o=np.zeros(P.shape)
    a,b=pull(y,z,.70,.66,.17,.58);o[...,1]+=a;o[...,2]+=b;e=(x>0)*1.;a,b=pull(x,y,1.2,.70,.17,.58);o[...,0]+=a*e;o[...,1]+=b*e;a,b=pull(x,z,1.2,.66,.17,.58);o[...,0]+=a*e;o[...,2]+=b*e
    o[...,1]+=.055*np.sign(y)*np.abs(V)**2*g(U)*g(W);o[...,2]+=.055*np.sign(z)*np.abs(W)**2*g(U)*g(V);o[...,0]+=.10*np.where(U>0,U**4,0)*g(V)*g(W);return P+o
def boot(P):
    """a gum boot instead of a cube: a sole that stands out all round and has a heel, a round toe that runs forward, creases at the ankle, a shaft wide enough for the plush leg, and a rolled rim"""
    P=np.asarray(P,'f8');H=1.24;x,y,z=P[...,0],P[...,1]+.08,np.clip(P[...,2]+1.74,0,H);t=z/H;G_=lambda c,w:np.exp(-((t-c)/w)**2)
    # the cube's cross-section at this height is a rectangle with round corners: how far out a point lies in it, and in which direction ...
    d=np.minimum(np.minimum(z,H-z),.2);rc=np.sqrt(np.maximum(.04-(.2-d)**2,0));hx_,hy_=.42+rc,.52+rc;l=np.maximum(np.hypot(x,y),1e-9);dx,dy=np.abs(x)/l,np.abs(y)/l;t1=hx_/np.maximum(dx,1e-9);t2=hy_/np.maximum(dy,1e-9);b=dx*.42+dy*.52
    R=np.where(dy*t1<=.52,t1,np.where(dx*t2<=.42,t2,b+np.sqrt(np.maximum(b*b-.42**2-.52**2+rc**2,0))));rho=np.clip(l/R,0,1)
    # ... and the same place in one that is round
    X,Y=x/.62,y/.72;k_=rho/np.maximum((np.abs(X)**3.+np.abs(Y)**3.)**(1/3.),1e-9);X=X*k_;Y=Y*k_
    e=lambda d,h,k:(h-k*.2+k*np.sqrt(np.maximum(.04-np.maximum(.2-d,0)**2,0)))/h;X=X*e(z,.62,.22)*e(H-z,.62,.62);Y=Y*e(z,.72,.22)*e(H-z,.72,.62) # the lower edge is sharper than the upper one
    foot=1-ss((t-.27)/.36);fr=np.clip(-Y*1.12-.10,0,1);sole=1-ss((t-.120)/.022);bulge=.035*G_(.34,.16)-.030*G_(.60,.10)+.040*G_(.925,.032)-.030*G_(.150,.018)
    hx=(.655+.050*sole+bulge)*(1-.20*foot*fr**3);front=.690+.400*foot+.050*sole+bulge-.02*ss((t-.6)/.3);back=.725+.045*sole+bulge+.030*G_(.30,.12)
    crease=.030*np.sin((t-.40)*62.)*G_(.52,.085)*np.clip(-Y*1.6-.4,0,1) # folds over the instep
    q=P.copy();q[...,0]=X*hx;q[...,1]=np.where(Y<0,Y*(front+crease),Y*back)
    zz=z-.10*foot*fr**2*np.clip((t-.12)/.2,0,1)+.03*fr**3*(1-ss(t/.35)) # the toe slopes down and turns up a little
    low=1-ss(t/.10);zz=zz+low*.050*np.exp(-((Y-.18)/.17)**4);q[...,2]=zz-1.74;return q # the arch in front of the heel
def belt(P):
    """the page's belt is a plain band: brought to the width and place of beltnew.py's strap, outside the plush, then softened with the body"""
    P=np.asarray(P,'f8');Q=P.copy();st=np.abs(P[...,1])<2.43;Q[...,0]=np.where(st,P[...,0]*(4.165/4.096),P[...,0]);Q[...,1]=np.where(st,P[...,1]*(2.465/2.387),P[...,1]+np.sign(P[...,1])*.060);Q[...,2]=np.where(st,1.56+(P[...,2]-1.62)*(.25/.17),P[...,2]-.03);return body(Q)
def buckle(P):
    """its frame: larger, and slanting, because one side lies over the strap and the other under it"""
    P=np.asarray(P,'f8');Q=P.copy();Q[...,0]=P[...,0]*1.30;Q[...,2]=1.56+(P[...,2]-1.62)*1.30;Q[...,1]=P[...,1]-.045-.111*np.clip((Q[...,0]+.30)/.52,0,1)**1.3;return body(Q)
def eye(sx):
    """how an eye moves with the face behind it: a shift, and the turn about z and x (radians)"""
    e=.35;p=np.array([[sx*2.1,-2.3,4.75],[sx*2.1+e,-2.3,4.75],[sx*2.1-e,-2.3,4.75],[sx*2.1,-2.3,4.75+e],[sx*2.1,-2.3,4.75-e]]);q=body(p)
    return q[0]-p[0],np.arctan2(q[1,1]-q[2,1],q[1,0]-q[2,0]),-np.arctan2(q[3,1]-q[4,1],q[3,2]-q[4,2])
def pebble(P,a=.41,c=.205,b=.70,e=5.,q=2.5,w=2.2):
    """points around an eye's centre, moved along their direction onto a domed plastic toy eye: a rounded rectangle from the front, a pebble from the side"""
    P=np.asarray(P,'f8');d=P/np.maximum(np.linalg.norm(P,axis=-1,keepdims=True),1e-9);m=((np.abs(d[...,0])/a)**e+(np.abs(d[...,2])/b)**e)**(1/e);y=np.abs(d[...,1])/c;lo=np.zeros(m.shape);hi=np.full(m.shape,4.)
    for _ in range(44):
        s=(lo+hi)/2;o=(s*m)**q+(s*y)**w>1;hi=np.where(o,s,hi);lo=np.where(o,lo,s)
    return d*lo[...,None]
FO,FA,FU=np.array([-.4568,-176.0151,3.2]),np.array([.995004,.0998334,0]),np.array([-.0998334,.995004,0]) # the flag on the raft: its lower corner at the pole, along the cloth, out of it
def flagplace(P):
    """where on the cloth of the old, stiff flag these points lie (along, up), and whether they belong to it at all"""
    d=np.asarray(P,'f8')-FO;s=(d@FA)/1.45;z=(d[...,2]+.12*s*s+.03*np.sin(6*s))/.92;w=d@FU;on=(np.abs(w-(.10*np.sin(9*s+2.2*z)*s+.05*np.sin(19*s-5*z)*s))<.02)&(s>-.02)&(s<1.02)&(z>-.03)&(z<1.03);return s,z,on
def flag(P):
    """the same cloth hanging in deeper folds, shorter for it, and sagging towards its free end. The page moves it by the same formula (fold() in shaders.js)"""
    P=np.asarray(P,'f8');s,z,on=flagplace(P);s=s.clip(0,1);X=7.6*s+2.6*z+.5;Y=17*s-6*z;w=s*(.17*np.sin(X)+.055*np.sin(Y));v=.045*s*np.sin(X+1.1);Q=FO+FA*(1.45*s*(1-.13*s))[...,None]+FU*w[...,None];Q[...,2]+=z*.92-.22*s*s-.03*np.sin(6*s)+v;return np.where(on[...,None],Q,P),on
MASON,ARM0,ARM1=150,(.36,.18),(.31,-.20) # the carver at the lion: his left arm once held the chisel a hand's breadth in front of the stone; turned like this it meets it (reach1.py)
def armat(c,l,f):
    """place of a mascot's left arm in the world, for the angles l (up) and f (forward); the same steps as pose() in clawd.py and parts() in the page"""
    import math
    def T(x,y,z):A=np.eye(4);A[:3,3]=x,y,z;return A
    def R(a,k):
        A=np.eye(4);i,j={'X':(1,2),'Y':(2,0),'Z':(0,1)}[k];A[i,i]=A[j,j]=math.cos(a);A[j,i]=math.sin(a);A[i,j]=-math.sin(a);return A
    u=min(1,max(0,l/1.2));b=u*u*(3-2*u);return T(*c['p'])@R(c['yaw'],'Z')@np.diag([c['s']]*3+[1])@R(c['lean'],'X')@R(c['tilt'],'Y')@T(-3.75-.55*b,-.3-.35*f,3.6+b)@R(l,'Y')@R(math.pi,'Z')@R(f,'Z')
def reach(c):
    """what carries the arm, its fur and the chisel from the old place to the new one"""
    A,B=armat(c,*ARM0),armat(c,*ARM1);return B@np.linalg.inv(A),A
if __name__=='__main__':
    N=np.load('crew2.npz');V=N['body'];Q=body(V);print('body',V.min(0).round(2),V.max(0).round(2),'->',Q.min(0).round(2),Q.max(0).round(2),'moved at most',np.linalg.norm(Q-V,axis=1).max().round(3));print('eyes',[tuple(np.round(v,3) for v in eye(s)) for s in(-1,1)])
    # silhouettes: from the front and from the side
    from PIL import Image,ImageDraw
    from scipy.spatial import ConvexHull
    im=Image.new('RGB',(1300,520),'white');d=ImageDraw.Draw(im)
    for k,(a,b) in enumerate(((0,2),(1,2),(0,1))):
        for S,c in((V,(170,170,170)),(Q,(200,60,20))):
            P=S[:,[a,b]];n=np.arctan2(P[:,1]-P[:,1].mean(),P[:,0]-P[:,0].mean());r=np.hypot(P[:,1]-P[:,1].mean(),P[:,0]-P[:,0].mean());i=((n+np.pi)/(2*np.pi)*360).astype(int)%360;o=[P[np.where(i==j)[0][r[i==j].argmax()]] for j in range(360) if (i==j).any()];off=(230+430*k,300)
            d.line([(off[0]+45*(p[0]-0),off[1]-45*(p[1]-(4 if b==2 else 0))) for p in o+o[:1]],fill=c,width=2)
    im.save('web/v_soft.png')
