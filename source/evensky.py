"""where the two cloud photographs of the page's sky meet, their clear blue is made alike first; otherwise the join shows as a pale shaft.
python3 evensky.py preview|write turn flip gain wb"""
open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,cv2,sys,os
import newsky as ns
from newsky import sm,D,look
from PIL import Image
W_=np.array([.3,.59,.11],'f4');lin=lambda c:c.clip(.004,.985)/(1-c.clip(.004,.985));dis=lambda x:x/(1+x)
def feat(az,el):
    a=np.abs((az-ns.SUN+180)%360-180);cs=np.cos(np.radians(el))*np.cos(np.radians(a))*np.cos(np.radians(19))+np.sin(np.radians(el))*np.sin(np.radians(19));s=np.degrees(np.arccos(cs.clip(-1,1)))/90;e=np.minimum(el,75.)/45;return np.stack([np.ones_like(s),e,e*e,s,s*s,s*e],-1).astype('f4')
def clear(T,A,E):
    """the blue behind the clouds: a smooth function of height and distance from the sun, fitted to the clear parts"""
    a=np.abs((A-ns.SUN+180)%360-180);l=np.log(lin(T));r=(T[...,2]-T[...,0])/np.maximum(T[...,2],.01);v=cv2.GaussianBlur(np.abs(T@W_-cv2.GaussianBlur(T@W_,(0,0),3)),(0,0),3);m=(a>50)&(a<140)&(E>5)&(E<62)&(r>.30)&(v<.012);X=feat(A[m],E[m]);Y=l[m];w=np.ones(len(X),'f4');C=None
    for _ in range(12):
        q=X*w[:,None];C=np.linalg.solve(X.T@q+1e-3*np.eye(6),q.T@Y);e=(Y-X@C)[:,0];s=np.median(np.abs(e))+1e-4;w=np.where(e>0,1/(1+(e/s)**2),1.).astype('f4') # clouds and veils are brighter in the red
    print('clear parts',round(float(m.mean()),3),'red differs by',round(float(np.exp(s)-1),3));return C.astype('f4')
def match(N,O,A,E,CN,CO):
    f=feat(A,E);d=(f@CO-f@CN).clip(-.9,.9);dl=(d@W_)[...,None];dc=d-dl;a=np.abs((A-ns.SUN+180)%360-180);up=sm(E,3.,12.)[...,None]
    r=(1-sm(a,72.,142.))[...,None]*up;blue=lambda T:sm((T[...,2:]-T[...,:1])/np.maximum(T[...,2:],.01),.06,.34)
    N=dis(lin(N)*np.exp(r*dl*.75));O=dis(lin(O)*np.exp(-.45*dc.clip(-.35,.35)*blue(O)*up-(.25*dl)*up));return N,O
def mixw(az,el):
    a=np.abs((az-ns.SUN+180)%360-180);w=1-sm(a+(14*np.sin(np.radians(el*7+az*3))),58.,104.);return np.maximum(w,1-sm(el,2.2,7.))
def both():
    turn,flip=float(sys.argv[2]),int(sys.argv[3]);k=ns.small();h,w=k.shape[:2];y,x=np.unravel_index(cv2.GaussianBlur(k.mean(2),(0,0),4).argmax(),(h,w));W,H=2048,523;az=(np.arange(W)+.5)/W*360;el=90-(np.arange(H)+.5)/H*92;c=ns.turned(x,turn,flip,W,w);N=cv2.remap(k,np.tile(c.astype('f4'),(H,1)),np.tile(((90-el)/180*(w/2)-.5).astype('f4')[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);A,E=np.meshgrid(az.astype('f4'),el.astype('f4'));return x*1.,w,turn,flip,ns.grade(N,E).astype('f4'),ns.lift(ns.old(W,H),E),A,E
if __name__=='__main__':
    ns.GAIN=float(sys.argv[4]);ns.WB=tuple(float(v) for v in sys.argv[5].split(','));x,w,turn,flip,N,O,A,E=both();CN,CO=clear(N,A,E),clear(O,A,E)
    if sys.argv[1]=='preview':
        old=Image.open(D+'keepK/sky.before_even.jpg').convert('RGB').resize((2048,523),Image.LANCZOS);old=np.asarray(old).astype('f4')/255;N1,O1=match(N,O,A,E,CN,CO);m=mixw(A,E)[...,None].astype('f4');S=(N1*(1-m)+O1*m).astype('f4');q=lambda T,a,e:look(T,a,e,430.,640,400);V=[(40,24),(-120,24),(126,24)]
        im=np.vstack([np.hstack([q(old,*v) for v in V]),np.hstack([q(S,*v) for v in V])]);Image.fromarray((im.clip(0,1)*255).astype('u1')).save(D+'web/r9.jpg',quality=92);Image.fromarray((np.vstack([old,S]).clip(0,1)*255).astype('u1')).save(D+'web/r9b.jpg',quality=90)
    else:
        W,H=8192,2093;O=ns.old(W,H);out=np.zeros((H,W,3),'u1');az=(np.arange(W)+.5)/W*360;c=np.round(ns.turned(x*W/w,turn,flip,W,W)).astype(int)%W;n=61
        for y0 in range(0,H,n):
            y1=min(H,y0+n);el=90-(np.arange(y0,y1)+.5)/H*92;A,E=np.meshgrid(az.astype('f4'),el.astype('f4'));N=ns.rows(y0,y1,W)[:,c];m=mixw(A,E)[...,None].astype('f4');N,Q=match(ns.grade(N,E).astype('f4'),ns.lift(O[y0:y1],E),A,E,CN,CO);out[y0:y1]=((N*(1-m)+Q*m).clip(0,1)*255+.5).astype('u1')
        Image.fromarray(out).save(D+'web/next/sky.jpg',quality=88,subsampling=1,optimize=True);print('sky',out.shape,round(os.path.getsize(D+'web/next/sky.jpg')/1e6,2),'MB')
