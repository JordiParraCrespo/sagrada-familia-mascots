"""the clouds at the full resolution of the two cloud photographs (16384 px round, 45.5 px to a degree; sky.jpg has half of that).
What the finer pictures have beyond sky.jpg is multiplied onto its light, so colours, joins and brightness stay exactly those of sky.jpg.
python3 finesky.py find            where the sun side's photograph sits (columns), and how much sharper both really are
python3 finesky.py tiles           eight tiles of 45 x 45 degrees (3..48 above the horizon), one pixel of the neighbours round each -> web/next/sky-0..7.jpg
python3 finesky.py see out.jpg az el"""
open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,cv2,sys,os,json
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
cv2.setNumThreads(1);D='./';W=16384;P=W/360.;EL0,EL1=3.,48.
K=np.load(D+'kloof16.npy',mmap_mode='r') # rows from 90 degrees down
S=np.load(D+'sky16.npy',mmap_mode='r') # rows from 66 degrees down
Y=np.array([.3,.59,.11],'f4');SUN=-42.
SHARP=1.05
lin=lambda c:c.clip(.004,.985)/(1-c.clip(.004,.985));dis=lambda x:x/(1+x)
def raw(A,top,el_hi,n,cols):
    """luminance of n rows from el_hi down, the given columns"""
    y0=int(round((top-el_hi)*P));q=np.asarray(A[y0:y0+n]);q=q[:,cols%W];return (q[...,:3].astype('f4')@Y)*np.exp2(q[...,3].astype('f4')-136)
def kcols(j,x0,turn,flip):
    """columns of the page's sky (16384 round, azimuth against the clock from +x) -> columns of the cloud photograph; newsky.py rounded them to whole pixels of 8192"""
    b=j//2;az=(b+.5)/(W//2)*360;c=np.round((x0+flip*(az-SUN+turn)/360*(W//2))%(W//2)).astype(int);return c*2+(j&1 if flip>0 else 1-(j&1))
def cfg():return json.load(open(D+'finesky.json'))
BW,BH=8192,2093;YA=955;NY=1024 # rows of sky.jpg that the tiles cover: 48.0 .. 3.0 degrees
def base():return np.asarray(Image.open(D+'web/next/sky.jpg').convert('RGB'))
_E={}
def light(i,y0,y1):
    """tile i of the page's sky at its own size, worked out again from the photographs (evensky.py write 0 1 1.0 1.02,1,.97) instead of from the finished jpg with its little squares"""
    import newsky as ns,evensky as es
    if not _E:
        ns.GAIN=1.;ns.WB=(1.02,1.,.97);argv=sys.argv;sys.argv=['','','0','1'];x,w,t,fl,N,O,A,E=es.both();sys.argv=argv;_E.update(CN=es.clear(N,A,E),CO=es.clear(O,A,E),x=x,w=w,O=ns.old(BW,BH));del N,O
    j=np.arange(i*1024-1,i*1024+1025)%BW;az=(np.arange(BW)+.5)/BW*360;c=(np.round(ns.turned(_E['x']*BW/_E['w'],0.,1,BW,BW)).astype(int)%BW)[j];q=np.asarray(K[2*y0:2*y1])[:,np.stack([c*2,c*2+1],1).ravel()];N=(q[...,:3].astype('f4')*np.exp2(q[...,3:].astype('f4')-136)).reshape(y1-y0,2,len(j),2,3).mean((1,3));del q
    el=90-(np.arange(y0,y1)+.5)/BH*92;A,E=np.meshgrid(az[j].astype('f4'),el.astype('f4'));m=es.mixw(A,E)[...,None].astype('f4');o=cv2.GaussianBlur(_E['O'][y0:y1][:,j],(0,0),.6);N,Q=es.match(ns.grade(N,E).astype('f4'),ns.lift(o,E),A,E,_E['CN'],_E['CO']);return (N*(1-m)+Q*m).clip(0,1).astype('f4')
def kl(rows,cols):
    q=np.asarray(K[rows[0]:rows[1]])[:,cols];return (q[...,:3].astype('f4')@Y)*np.exp2(q[...,3].astype('f4')-136)
SX,SY=2*6178.22,2*.29 # the sun side's photograph hangs the other way round in the page; how far it is turned, and how much lower it sits, in its own pixels (suncol2.py)
def sl(rows,j):
    """luminance at the columns j of the page's fine sky"""
    x0=int(np.floor(SX));fx=SX-x0;q=np.asarray(S[rows[0]-1092-2:rows[1]-1092+3])[:,(W-1-(np.arange(j[0]-2,j[0]+len(j)+3)+x0))%W];l=np.log(np.maximum((q[...,:3].astype('f4')@Y)*np.exp2(q[...,3].astype('f4')-136),1e-5))
    h,w=l.shape;x,y=np.meshgrid(np.arange(w,dtype='f4')+fx,np.arange(h,dtype='f4')+SY);return np.exp(cv2.remap(l,x,y,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)[2:-3,2:-3])
def half(a):return a.reshape(a.shape[0]//2,2,a.shape[1]//2,2).mean((1,3))
def up(a,w,h):return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
def extra(L):
    """what the fine picture has beyond its own half-size version, as a factor in logarithms"""
    h=np.log(np.maximum(half(L),1e-5));return np.log(np.maximum(L,1e-5))-up(h,L.shape[1],L.shape[0])
def find():
    import newsky as ns
    k=ns.small();y,x=np.unravel_index(cv2.GaussianBlur(k.mean(2),(0,0),4).argmax(),k.shape[:2]);x0=float(x*BW/k.shape[1]);pass
    json.dump(dict(x0=x0,turn=0.,flip=1),open(D+'finesky.json','w'));print('cloud side: column',x0)
def sources(i,y0,y1):
    """logarithm of what is finer, rows y0..y1 of sky.jpg, tile i with one more pixel of sky.jpg on every side"""
    c=cfg();j=np.arange(i*2048-2,i*2048+2050)%W;a=extra(kl((2*y0,2*y1),kcols(j,c['x0'],c['turn'],c['flip'])%W));b=extra(sl((2*y0,2*y1),np.arange(i*2048-2,i*2048+2050)));return a,b
def tile(i,B,k=1.):
    import evensky as es
    y0,y1=YA-1,YA+NY+1;j=np.arange(i*1024-1,i*1024+1025)%BW;b=light(i,y0,y1);a,s=sources(i,y0,y1);az=(j+.5)/BW*360;el=90-(np.arange(y0,y1)+.5)/BH*92;A,E=np.meshgrid(az.astype('f4'),el.astype('f4'));m=up(es.mixw(A,E).astype('f4'),a.shape[1],a.shape[0]);d=k*(a*(1-m)+s*m)
    F=lin(up(b,a.shape[1],a.shape[0]))*np.exp(d.clip(-.6,.6))[...,None];l=np.log(np.maximum(F@Y,1e-4));g=lambda q:cv2.GaussianBlur(l,(0,0),q) # what every camera does to its pictures: a little sharper at the edges, a little more modelling
    h=l-g(1.6);act=np.sqrt(cv2.GaussianBlur(h*h,(0,0),5.));calm=(lambda t:t*t*(3-2*t))(np.clip((act-.0035)/.0065,0,1));_E['act']=np.percentile(act,(10,50,90));e=SHARP*calm*h+.45*SHARP*(g(1.6)-g(5.))+.12*(g(5.)-g(40.));e=e*1.1/(1+np.abs(e)*2.5);w=np.clip(np.minimum(np.arange(a.shape[0]),np.arange(a.shape[0])[::-1])/90.,0,1)[:,None];F=F*np.exp(e*w)[...,None];return dis(F).clip(0,1),up(B[y0:y1][:,j].astype('f4')/255,a.shape[1],a.shape[0]).clip(0,1)
if __name__=='__main__':
    if sys.argv[1]=='find':
        B=base()
        for i in range(8):
            f,o=tile(i,B);g=lambda t:float(np.abs(np.diff(t@Y,axis=1)).mean()*255);h=lambda t:float((t@Y-cv2.GaussianBlur(t@Y,(0,0),1.5)).std()*255);c=cfg();j=np.arange(i*2048-2,i*2048+2050)%W;o1=np.log(lin(o)@Y);hp=lambda a:a-cv2.GaussianBlur(a,(0,0),6);al=lambda u,v:float((u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()));ro=(2*(YA-1),2*(YA+NY+1));A_=np.log(np.maximum(kl(ro,kcols(j,c['x0'],c['turn'],c['flip'])%W),1e-5));B_=np.log(np.maximum(sl(ro,np.arange(i*2048-2,i*2048+2050)),1e-5));print('tile',i,'agrees with the cloud side %.2f, with the sun side %.2f;'%(al(hp(o1),hp(A_)),al(hp(o1),hp(B_))),'steps between pixels: now %.3f, fine %.3f;  finest structure: now %.3f, fine %.3f'%(g(o),g(f),h(o),h(f)),flush=True)
    elif sys.argv[1]=='see':
        i,x,y,n=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]) if len(sys.argv)>6 else 640;f,o=tile(i,base());q=lambda t:t[y:y+n,x:x+n].clip(0,1);Image.fromarray((np.hstack([q(o),q(f)])*255).astype('u1')).save(sys.argv[2],quality=93)
    elif sys.argv[1]=='tiles':
        B=base()
        for i in ([int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else range(8)):
            f,_=tile(i,B);p=D+'web/next/sky-%d.jpg'%i;t=f[1:-1,1:-1]*255+np.random.default_rng(i).random(f[1:-1,1:-1,:1].shape,'f4');Image.fromarray(t.clip(0,255).astype('u1')).save(p,quality=int(sys.argv[2]) if len(sys.argv)>2 else 90,subsampling=1,optimize=True);print(p.split('/')[-1],t.shape,round(os.path.getsize(p)/1e3),'kB, fine structure',_E['act'].round(4),flush=True)
