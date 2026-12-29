"""where cars and walkers stood in the way when a photograph was taken, the street comes from the picture that was taken from straight above without any traffic (web/out/ground.webp),
with its markings and shadows, set to the light of its surroundings.  relay() works on display values"""
import json,numpy as np,cv2
from PIL import Image
D_='./'
def above():
    if not hasattr(above,'a'):
        a=(np.asarray(Image.open(D_+'web/out/ground.webp').convert('RGB')).astype('f4')/255)**2.2*.32;L=[a]
        for _ in range(4):L.append(cv2.resize(L[-1],(L[-1].shape[1]//2,L[-1].shape[0]//2),interpolation=cv2.INTER_AREA))
        above.a=json.load(open(D_+'web/ground.json')),L
    return above.a
def relay(K,zo,ok,Dw,c,tone,EXP):
    """K: the photograph, already filled; zo: where something stood; ok: which pixels are right. Changes K in place, returns the pixels that were laid again"""
    z=zo&np.isfinite(Dw);out=np.zeros(zo.shape,bool)
    if not z.any():return out
    (X0,Y0,SX,SY),L=above();R=c.rays();n,I,S,_=cv2.connectedComponentsWithStats(cv2.dilate(z.astype('u1'),np.ones((9,9),'u1')));Y=np.array([.25,.65,.10],'f4')
    for i in range(1,n):
        x,y,w,h,_a=S[i];m=int(30*c.w/2400)+8;v=(slice(max(0,y-m),min(c.h,y+h+m)),slice(max(0,x-m),min(c.w,x+w+m)));d=np.where(np.isfinite(Dw[v]),Dw[v],9e3).astype('f4');P=(c.p+R[v]*d[...,None]).astype('f4')
        flat=(np.abs(P[...,2])<.4)&(P[...,0]>X0+1)&(P[...,0]<X0+SX-1)&(P[...,1]>Y0+1)&(P[...,1]<Y0+SY-1);g=z[v]&flat&(I[v]==i)
        if g.sum()<6:continue
        px=np.hypot(np.gradient(P[...,0],axis=1),np.gradient(P[...,1],axis=1));l=int(np.clip(np.round(np.log2(max(float(np.median(px[g])),1e-3)/(SX/L[0].shape[1]))-.3),0,len(L)-1));A=L[l];H,W=A.shape[:2]
        G=tone(cv2.remap(A,((P[...,0]-X0)/SX*W-.5).astype('f4'),((1-(P[...,1]-Y0)/SY)*H-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),EXP).astype('f4')
        r=(flat&(ok[v]>0)&~z[v]).astype('f4');D=(K[v]-G).clip(-.3,.3).astype('f4');s=c.w/2400;num=0;den=1e-4
        for q,k in((4*s,1.),(12*s,.08),(36*s,.006)):b=cv2.GaussianBlur(r,(0,0),q);num=num+k*cv2.GaussianBlur(D*r[...,None],(0,0),q);den=den+k*b
        a=cv2.GaussianBlur(g.astype('f4'),(0,0),.8);a=np.where(g,np.maximum(a,.6),0)[...,None];K[v]=K[v]*(1-a)+(G+num/np.asarray(den)[...,None]).clip(0,1)*a;out[v]|=g
    return out
