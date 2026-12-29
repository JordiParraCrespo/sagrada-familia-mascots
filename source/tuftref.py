"""how much light and dark lies between the tufts at a given size: the carver's own coat, shrunk to that size, against the toys in a photograph.   python3 tuftref.py DIR photo:id …"""
import sys,json,numpy as np,cv2
from PIL import Image
from pdefs import PL
from rays import Cam
Y=np.array([.25,.65,.10],'f4');C=json.load(open('web/out/scene.json'))['crew']
def look(im,n,q,W=None):
    c=Cam(**PL[n]);k=im.shape[1]/c.w;t=C[q];s=t.get('s',1);p=np.array(t['p'],float)+[0,0,4*s];v=c.R@(p-c.p);x=(c.cx+c.f*v[0]/v[2])*k;y=(c.cy-c.f*v[1]/v[2])*k;w=8*s*c.f/v[2]*k;h=w*.62
    r=im[max(0,int(y-h)):int(y+h),max(0,int(x-h)):int(x+h)]
    if W and W<w:f=W/w;r=cv2.resize(r,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);w=W
    return r,w,w/(8*s)
def stat(r,w,ppm):
    a,g,b=r[...,0],r[...,1],r[...,2];m=((a>.2)&(a-g>.22*a)&(g-b>.02)&(g<.80*a)&(b<.75*a)&((g-b)/(a-b+1e-6)<.62)).astype('u1')
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),'u1'));m=cv2.erode(m,np.ones((3,3),'u1')).astype('f4')
    l=np.log(np.maximum((r/(1-np.minimum(r,.97)))@Y,.004)).astype('f4');B=lambda x,s:cv2.GaussianBlur(x,(0,0),s);N=lambda x,s:B(x*m,s)/np.maximum(B(m,s),1e-3)
    d=l-N(l,.05*ppm+1.5);f=l-N(l,.9);lit=(N(r@Y,2.)>.42)&(m>0)
    if lit.sum()<60:return None
    return round(float(d[lit].std()),3),round(float(f[lit].std()),3),(np.median(r[lit],0)*255).round().astype(int).tolist(),int(lit.sum())
D=sys.argv[1];K={}
def pic(D,n):
    if (D,n) not in K:K[D,n]=np.asarray(Image.open('%s/p-%s.webp'%(D,n)).convert('RGB'),'f4')/255
    return K[D,n]
for W in(40,60,80,106,150,220,300):r,w,p=look(pic('web/out','masonX'),'masonX',150,W);print('carver at',W,stat(r,w,p/1.))
for a in sys.argv[2:]:
    n,q=a.split(':');r,w,p=look(pic(D,n),n,int(q));print(n,q,'at',round(w),stat(r,w,p))
