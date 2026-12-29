"""how far every bit of ground round the church is from the nearest thing that stands on it -> web/wallfoot.npz (patina.py darkens the ground there).  Run after finelight.py"""
open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,cv2,json
from pagegeo import unpack
x0,y0,w,h,s=-96.,-70.,146.,134.,.1;m=np.zeros((int(h/s),int(w/s)),'u1');n=0
for f in(1,2):
    for l in open('./web/out/stone%d.json'%f):
        l=l.strip()
        if not l.startswith('{'):continue
        q=json.loads(l.rstrip(','))
        if q['lo'][0]>x0+w or q['lo'][1]>y0+h or q['lo'][2]>1.5 or q['lo'][0]+q['s'][0]<x0 or q['lo'][1]+q['s'][1]<y0:continue
        V,_,T=unpack(q)[:3];E=V[T];k=(E[...,2].min(1)<.55)&(E[...,2].max(1)>.75);k&=(E[...,0].max(1)-E[...,0].min(1)<30)&(E[...,1].max(1)-E[...,1].min(1)<30);E=E[k];n+=len(E)
        for a in np.round((E[...,:2]-[x0,y0])/s*16).astype('i4'):cv2.fillConvexPoly(m,a,1,cv2.LINE_8,4);cv2.polylines(m,[a],True,1,1,cv2.LINE_8,4)
d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)*s;np.savez_compressed('./web/wallfoot.npz',d=(d*20).clip(0,255).astype('u1'),x0=x0,y0=y0,s=s);print('faces that touch the ground',n,'covered',round(float(m.mean()),3));cv2.imwrite('./web/cb2.jpg',(np.exp(-d/1.5)*255).astype('u1')[::-1])
