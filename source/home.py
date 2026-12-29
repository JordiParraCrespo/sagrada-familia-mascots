# home views on a wide screen against the path-traced photographs: home.py TAG_A TAG_B views…
import sys,cv2,json,numpy as np,os
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'web','');m=json.load(open(D+'out/scene.json'));V={v['id']:v for v in m['views']};g=lambda i,s=1.3:cv2.GaussianBlur(i,(0,0),s)
for n in sys.argv[3:]:
    v=dict(V[n]);A=1.6;hh=v['top']-v['b'];h2=hh;m0=(v['top']+v['b'])/2
    if A*hh/2<v['hx']:h2=2*v['hx']/A
    elif n!='plaza' and A*hh/2>v['tx']:h2=2*v['tx']/A
    if h2>hh:m0+=(h2-hh)*.25
    v['top']=m0+h2/2;v['b']=m0-h2/2
    p='heroC' if n=='plaza' else v['plate'];f0='heroW' if n=='plaza' else v['plate'];b=np.asarray(Image.open(D+'out/photo-%s.jpg'%f0).convert('RGB')).astype('f4');H,W=b.shape[:2];c=m['plates'][p];f=c['f']*W;cy=c['cy']*H;R=[]
    for t in sys.argv[1:3]:
        a=np.asarray(Image.open(D+'f_%s_%s.png'%(t,n)).convert('RGB')).astype('f4');h,w=a.shape[:2];sc=h/(v['top']-v['b'])
        X,Y=np.meshgrid(((np.arange(w)+.5-w/2)/sc*f+W/2-.5).astype('f4'),(cy-(v['top']-(np.arange(h)+.5)/sc)*f-.5).astype('f4'));ok=(X>2)&(X<W-3)&(Y>2)&(Y<H-3);r=cv2.remap(b,X,Y,cv2.INTER_CUBIC)
        d=np.abs(g(a)-g(r)).mean(2);hi=lambda i:np.abs(i.mean(2)-g(i.mean(2),3));R.append((d[ok].mean(),(d[ok]>25).mean()*100,hi(a)[ok].mean()/hi(r)[ok].mean()));last=(a,d)
    print('%-7s'%n,'  |  '.join('difference %.2f, strongly off %.2f %%, sharpness %.2f'%q for q in R))
