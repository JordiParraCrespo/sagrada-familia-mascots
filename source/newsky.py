"""the page's sky: crisp fair-weather clouds away from the sun, the present sky round the sun and along the horizon.
python3 newsky.py preview turn flip | python3 newsky.py write turn flip"""
open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,cv2,sys,math
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0,'.');from tone import tone
D='./';K=np.load(D+'kloof16.npy',mmap_mode='r');SUN=-42.
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def small(n=8):
    """radiance, a coarse version"""
    H,W=K.shape[:2];o=np.zeros((H//n,W//n,3),'f4')
    for y in range(H//n):q=np.asarray(K[y*n:y*n+n]);o[y]=(q[...,:3].astype('f4')*np.exp2(q[...,3:].astype('f4')-136)).reshape(n,W//n,n,3).mean((0,2))
    return o
def rows(y0,y1,W):
    """radiance of the finished picture's rows, 2 x 2 samples each"""
    q=np.asarray(K[y0*2:y1*2]);return (q[...,:3].astype('f4')*np.exp2(q[...,3:].astype('f4')-136)).reshape(y1-y0,2,W,2,3).mean((1,3))
def grade(L,el):
    """the same exposure and blue as the sky it replaces"""
    c=tone((L*GAIN*np.array(WB,'f4')).clip(0,60)*2**.5).astype('f4');d=np.maximum(c[...,2]-c[...,0],0);c[...,1]+=.10*d;c[...,0]-=.05*d;return c
GAIN,WB=.30/.55,(1.,1.,1.)
def old(W,H):
    s=np.asarray(Image.open(D+'keepJ/sky.before.jpg').convert('RGB'));return cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC if W>s.shape[1] else cv2.INTER_AREA)
def lift(s,el):
    """its blue is a little darker than that of the new one; the horizon stays, or the far city would stand against another colour"""
    c=(s.astype('f4')/255).clip(0,.985);x=c/(1-c);l=(c@np.array([.3,.59,.11],'f4'))[...,None];x*=1+.45*(1-sm(l,.45,.75))*sm(el,3.,12.)[...,None];return (x/(1+x)).astype('f4')
def mixw(az,el):
    """how much of the present sky stays: round the sun, and just above the horizon; its high grey veil goes with the sun"""
    a=np.abs((az-SUN+180)%360-180);w=1-sm(a+(18*np.sin(np.radians(el*7+az*3))),62.,98.);return np.maximum(w,1-sm(el,2.2,7.))
def turned(sx,turn,flip,W,w):
    """column of the cloud photograph for every column of the page's sky: its azimuth counts against the clock from +x"""
    az=(np.arange(W)+.5)/W*360;return (sx+flip*(az-SUN+turn)/360*w)%w
def look(S,az0,el0,F,Wd,Hd):
    H,W=S.shape[:2];x,y=np.meshgrid((np.arange(Wd)-Wd/2)/F,(Hd/2-np.arange(Hd))/F);ce,se=np.cos(np.radians(el0)),np.sin(np.radians(el0));v=np.stack([x,ce-y*se,se+y*ce],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);E=np.degrees(np.arcsin(v[...,2]));A=az0+np.degrees(np.arctan2(-v[...,0],v[...,1]))
    return cv2.remap(S,((A/360*W-.5)%W).astype('f4'),((90-E)/92*H-.5).clip(0,H-1).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
if __name__=='__main__':
    turn,flip=float(sys.argv[2]),int(sys.argv[3])
    if len(sys.argv)>4:GAIN=float(sys.argv[4])
    if len(sys.argv)>5:WB=tuple(float(v) for v in sys.argv[5].split(','))
    k=small();h,w=k.shape[:2];y,x=np.unravel_index(cv2.GaussianBlur(k.mean(2),(0,0),4).argmax(),(h,w))
    if sys.argv[1]=='preview':
        W,H=2048,523;az=(np.arange(W)+.5)/W*360;el=90-(np.arange(H)+.5)/H*92;c=turned(x,turn,flip,W,w)
        N=cv2.remap(k,np.tile(c.astype('f4'),(H,1)),np.tile(((90-el)/180*(w/2)-.5).astype('f4')[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);A,E=np.meshgrid(az,el);m=mixw(A,E)[...,None].astype('f4');O=lift(old(W,H),E);G=grade(N,E);S=(G*(1-m)+O*m).astype('f4')
        q=lambda T,a,e:look(T,a,e,430.,640,400);V=[(58,14),(126,14),(28,4),(-28,4),(-104,6),(-151,4)]
        im=np.vstack([np.hstack([q(O,*v) for v in V[:3]]),np.hstack([q(S,*v) for v in V[:3]]),np.hstack([q(S,*v) for v in V[3:]])]);Image.fromarray((im.clip(0,1)*255).astype('u1')).save(D+'web/r8.jpg',quality=92);b=(E>25)&(E<35)&(np.abs(A-92)<40)
        for n_,T in(('present',O),('new',S)):
            z=T[b];l=z@np.array([.3,.59,.11]);print(n_,'dark blue',(z[l<np.percentile(l,20)].mean(0)*255).round(),'middle',(np.median(z,0)*255).round(),'cloud',(z[l>np.percentile(l,95)].mean(0)*255).round())
    else:
        W,H=8192,2093;O=old(W,H);out=np.zeros((H,W,3),'u1');az=(np.arange(W)+.5)/W*360;c=np.round(turned(x*w*8/2/w,turn,flip,W,W)).astype(int)%W;n=61
        for y0 in range(0,H,n):
            y1=min(H,y0+n);el=90-(np.arange(y0,y1)+.5)/H*92;A,E=np.meshgrid(az.astype('f4'),el.astype('f4'));N=rows(y0,y1,W)[:,c];m=mixw(A,E)[...,None].astype('f4');out[y0:y1]=((grade(N,E)*(1-m)+lift(O[y0:y1],E)*m).clip(0,1)*255+.5).astype('u1')
        Image.fromarray(out).save(D+'web/next/sky.jpg',quality=88,subsampling=1,optimize=True);import os;print('sky',out.shape,round(os.path.getsize(D+'web/next/sky.jpg')/1e6,2),'MB')
