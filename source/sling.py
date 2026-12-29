"""crane B's load as a rigger would hang it: the hook ten metres higher, so that the slings rise at 60 degrees and pass outside the crew;
each leg has a pressed eye round the pin of its lug. OLD and NEW: reference point of the hook block; BC: middle of the beam"""
import hook,geo2,math,numpy as np
from geo2 import *
YAW=.36;M=rz(YAW);OLD=hook.HK['craneB'][0].copy();BC=OLD-[0,0,.76+4.2];LUG,PIN=8.1,.36;RISE=LUG*math.tan(math.radians(60));NEW=np.array([OLD[0],OLD[1],BC[2]+PIN+RISE+.76]);TOP=104+1.4
loc=lambda p,o=NEW:(np.asarray(p,'f8')-o)@M
def lines(new=True):
    """axes of the slings and of the four falls: [(from, to)] in the world"""
    if not new:p=OLD;return [(p-[0,0,.76],BC+[s*LUG,0,.24]) for s in(-1,1)]+[(p+M@[a,b,TOP-p[2]],p+M@[a*.7,b,.4]) for a in(-.28,.28) for b in(-.12,.12)]
    p=NEW;return [(p-[0,0,.76],BC+[s*LUG,0,PIN]) for s in(-1,1)]+[(p+M@[a,b,TOP-p[2]],p+M@[a*.7,b,.4]) for a in(-.28,.28) for b in(-.12,.12)]
def build(light=False):
    """{(material, smooth): [V,T,U,C]} in place"""
    geo2.reset(3);n=(lambda a,b:a if light else b);hook.parts(light,False);L=lines();h=np.array([0,0,-.76])
    for (a,b),s in zip(L[:2],(-1,1)):
        pin=loc(b);d=(pin-h)/np.linalg.norm(pin-h);D=-d;y=np.array([0,1.,0])@M;e=np.cross(y,D);e/=np.linalg.norm(e)
        tubes('galv',[h+d*.44,pin+D*.24],[h+d*.58,pin+D*.38],.031,n(6,16));tubes('cable',[h+d*.57],[pin+D*.37],.017,n(6,10))
        t=np.linspace(-.35,pi+.35,n(5,13));p=np.stack([0*t+s*.034,.071*np.cos(t),-.764+.094*np.sin(t)],1);tubes('cable',p[:-1],p[1:],.0165,n(5,8))
        for q in(p[0],p[-1]):tubes('cable',[q],[h+d*.46+[0,.013*np.sign(q[1]),0]],.0165,n(5,8))
        p=pin+.046*(np.outer(np.cos(t),e)-np.outer(np.sin(t),D));tubes('cable',p[:-1],p[1:],.0165,n(5,8)) # the eye goes round the pin from below
        for q,k in((p[0],1),(p[-1],-1)):tubes('cable',[q],[pin+D*.26+e*k*.013],.0165,n(5,8))
    for a,b in L[2:]:tubes('cable',[loc(a)],[loc(b)],.016,n(5,8))
    R={}
    for (g,m,s),b in geo2.BUF.items():a=[np.concatenate(b[q]) for q in 'VTUC'];a[0]=(a[0]@M.T+NEW).astype('f4');R[(m,s)]=a
    geo2.reset();return R
def off(P,ab):
    a,b=(np.asarray(q,'f8') for q in ab);u=b-a;l=np.linalg.norm(u);u/=l;t=np.clip((P-a)@u,0,l);return np.linalg.norm(P-a-t[:,None]*u,axis=1)
def ropes(V):
    """corners of the old slings and falls (cable only)"""
    k=np.zeros(len(V),bool)
    for ab in lines(False):k|=off(np.asarray(V,'f8'),ab)<.045
    return k
def block(V):
    """corners of the old hook block with its eyes and sleeves"""
    q=loc(V,OLD);return (np.abs(q[:,0])<.72)&(np.abs(q[:,1])<.42)&(q[:,2]>-1.30)&(q[:,2]<.86)
