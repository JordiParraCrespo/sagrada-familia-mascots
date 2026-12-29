"""puts the sharp picture of the ground at the mason's feet (floornear.py) into the sheet of the building site, between the square picture and the two samples of gravel; run it as often as you like"""
open('/proc/self/oom_score_adj','w').write('1000')
import os,json,shutil,numpy as np,cv2
from PIL import Image
from heal import tone,EXP
from joined import join
from floorbox import BOX
if not os.path.exists('keepJ/floor.one.webp'):shutil.copy2('web/out/floor.webp','keepJ/floor.one.webp')
A=np.asarray(Image.open('keepJ/floor.one.webp').convert('RGBA'));n=A.shape[1];assert A.shape[0]==n+576,A.shape
C,Z,W=join('fl','near');c=np.nan_to_num(C[...,:3]).clip(0,60);c=tone(c,EXP).astype('f4');c=(c+(c-cv2.GaussianBlur(c,(0,0),.9))*.25).clip(0,1);h=int(round(c.shape[0]*n/c.shape[1]));c=cv2.resize(c,(n,h),interpolation=cv2.INTER_AREA) if c.shape[1]!=n else c
# what stands on the ground left black shapes: they are filled from around, darker, like the ground under a foot
m=cv2.morphologyEx((c.max(2)<.035).astype('u1'),cv2.MORPH_OPEN,np.ones((9,9),'u1'));m=cv2.dilate(m,np.ones((9,9),'u1'));z=(n//4,h//4);q=cv2.inpaint((cv2.resize(c,z,interpolation=cv2.INTER_AREA)*255).round().astype('u1'),cv2.resize(m,z,interpolation=cv2.INTER_NEAREST),6,cv2.INPAINT_TELEA);q=cv2.resize(q,(n,h),interpolation=cv2.INTER_CUBIC).astype('f4')/255;deep=np.clip(cv2.distanceTransform(m,cv2.DIST_L2,5)/40,0,1)[...,None];a=cv2.GaussianBlur(m.astype('f4'),(0,0),2.)[...,None];c=c*(1-a)+q*(.80-.35*deep)*a;print('under what stands there: %.1f %% of the picture'%(100*m.mean()))
# the same light as the square picture there
x0,x1,y0,y1=BOX;J=json.load(open('web/out/scene.json'));F=J['floor'];u=((np.linspace(x0,x1,n)-F[0])/F[2]*n-.5).astype('f4');v=((1-(np.linspace(y1,y0,h)-F[1])/F[3])*n-.5).astype('f4');o=cv2.remap(A[:n,:,:3].astype('f4')/255,np.tile(u,(h,1)),np.tile(v[:,None],(1,n)),cv2.INTER_LINEAR)
a,b=[cv2.GaussianBlur(q,(0,0),40) for q in(o,c)];k=np.median(a/np.maximum(b,.02),axis=(0,1));print('against the square picture',k.round(3),'differs by',float(np.abs(a-b).mean().round(4)))
R=np.dstack([(c*255+.5).astype('u1'),np.full((h,n),128,'u1')]);I=np.vstack([A[:n],R,A[n:]]);__import__('webpenc').save('web/out/floor.webp',I,85,100)
J['near']=[x0,y0,round(x1-x0,4),round(y1-y0,4)];open('web/out/scene.json','w').write('{\n'+',\n'.join('"%s":%s'%(k_,json.dumps(v_,separators=(',',':'),ensure_ascii=False)) for k_,v_ in J.items())+'\n}\n');print('sheet',I.shape,round(os.path.getsize('web/out/floor.webp')/1e6,2),'MB')
