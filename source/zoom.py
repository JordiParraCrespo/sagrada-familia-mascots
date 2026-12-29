"""python3 zoom.py PLATE x0 y0 x1 y1 dirs… : raw photograph | healed versions (folders under web/), pixel by pixel → web/cb.jpg; the last panel shows the trust (alpha) of the last folder"""
import sys;sys.path.insert(0,'.')
import numpy as np,cv2
from heal import source
from tone import tone
from pdefs import PL
from rays import Cam
from PIL import Image
D='./web/'
n=sys.argv[1];x0,y0,x1,y1=map(int,sys.argv[2:6]);dirs=sys.argv[6:]
c=Cam(**PL[n]);L,_=source(n,'p',c);R=[tone(np.nan_to_num(L[y0:y1,x0:x1,:3]).astype('f4'),.55)]
for t in dirs:a=np.asarray(Image.open(D+t+f'/p-{n}.webp').convert('RGBA')).astype('f4')[y0:y1,x0:x1]/255;R.append(a[...,:3])
R.append(np.repeat(a[...,3:],3,2));k=max(2,int(min(900/(x1-x0),620/(y1-y0))));R=[cv2.resize(np.pad(r.astype('f4'),((0,1),(0,1),(0,0))),None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST) for r in R]
while len(R)%2:R.append(R[-1]*0)
cv2.imwrite(D+'cb.jpg',(np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)])[...,::-1].clip(0,1)*255).astype('u1'),[1,93])
