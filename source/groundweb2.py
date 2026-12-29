"""the ground photographed from straight above (groundshot.py, strips bands/g2_ground.*) → web/out/ground.webp: colour = (light without haze/.32)^(1/2.2), alpha = how far it can be trusted"""
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import sys,json,time,shutil,numpy as np,cv2,OpenEXR
from PIL import Image
from tone import tone
t0=time.time();X0,Y0,SX,SY=json.load(open('web/ground.json'));J=json.load(open('bands/g2_ground.json'));W,H=J['w'],J['h'];STEP=SX/W;assert abs(SY/H-STEP)<1e-6 and (W,H)==Image.open('web/out/ground.webp').size,(W,H)
if not os.path.exists('keepG2/ground.webp'):shutil.copy2('web/out/ground.webp','keepG2/ground.webp')
C=np.zeros((H,W,3),'f4');Z=np.zeros((H,W),'f4');Q=np.zeros((H,W),'f4');o=2*J['over']
for i,(f,a,b) in enumerate(J['bands']):
    r={};F=OpenEXR.File(f,separate_channels=False)
    for p in F.parts:
        for q,c in p.channels.items():r['z' if 'Depth' in q else 'c' if 'Combined' in q else q]=c.pixels
    c=r['c'][...,:3];z=r['z'].reshape(c.shape[:2]);n=len(c);y1=H-__import__('rows').cut(b,H);m=np.ones(n,'f4')
    if i<len(J['bands'])-1:m[:o]*=np.linspace(.02,1,o)
    if i>0:m[-o:]*=np.linspace(1,.02,o)
    C[y1:y1+n]+=c*m[:,None,None];Z[y1:y1+n]=np.where(Q[y1:y1+n]<m[:,None],z,Z[y1:y1+n]);Q[y1:y1+n]+=m[:,None];del F,r,c,z
C/=Q[...,None]
if os.path.exists('bands/zz_ground.json'): # the building site, taken again with its tracks and puddles
    J2=json.load(open('bands/zz_ground.json'));f,a,b=J2['bands'][0];r={};F=OpenEXR.File(f,separate_channels=False)
    for p in F.parts:
        for q,c in p.channels.items():r['z' if 'Depth' in q else 'c' if 'Combined' in q else q]=c.pixels
    c=r['c'][...,:3];z=r['z'].reshape(c.shape[:2]);n,k=z.shape;y1=H-__import__('rows').cut(b,H);x1=__import__('rows').cut(J2['box'][0],W);m=np.zeros((n+2,k+2),'u1');m[1:-1,1:-1]=1;m=np.clip(cv2.distanceTransform(m,cv2.DIST_L2,5)[1:-1,1:-1]/8,0,1).astype('f4')[...,None];s=(slice(y1,y1+n),slice(x1,x1+k));C[s]=C[s]*(1-m)+c*m;Z[s]=np.where(m[...,0]>.5,z,Z[s]);print('site',c.shape);del F,r,c,z
x=X0+(np.arange(W)+.5)*STEP;y=Y0+SY-(np.arange(H)+.5)*STEP;D=np.sqrt((x[None]-X0-SX/2)**2+(y[:,None]-Y0-SY/2)**2+Z**2);f=1-np.exp(-D*np.exp(-np.maximum(260-Z,0)/420)/5200)
E=C/f[...,None];l=E.sum(2);dark=l<np.percentile(l[::4,::4],25);A=np.percentile(E[dark][::9],8,axis=0);C=((C-A*f[...,None])/(1-f)[...,None]).clip(0,20).astype('f4');print('air',A.round(4),'left in the dark',np.percentile(C[dark][::9],[50,99],axis=0).round(4).tolist())
E=(C/.32).clip(0,1)**(1/2.2);E=(E+(E-cv2.GaussianBlur(E,(0,0),1.))*.35).clip(0,1);al=np.ones((H,W),'f4');im=Image.fromarray((np.dstack([E,al])*255+.5).astype('u1'),'RGBA');__import__('webpenc').save('web/out/ground.webp',np.asarray(im),93,80);print(im.size,round(os.path.getsize('web/out/ground.webp')/1e6,2),'MB',round(time.time()-t0,1))
Image.fromarray((tone(C[::2,::2]*2**1.2)*255).clip(0,255).astype('u1')).save('web/c_ground.jpg',quality=90)
