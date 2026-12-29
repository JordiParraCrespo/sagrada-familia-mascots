# compares the sky of the page with the full cloud photographs, patch by patch
import finesky as f,numpy as np,cv2
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
B=Image.open(f.D+'web/next/sky.jpg');J=6176
def patch(az0,el_hi,w=1024,h=512):
    """the same piece of both, at the size of sky.jpg"""
    x0=int(az0/360*8192);y0=int((90-el_hi)/92*2093);b=B.crop((x0,y0,x0+w,y0+h)).convert('RGB');b=np.asarray(b).astype('f4')/255;b=np.log(np.maximum(f.lin(b)@f.Y,1e-3))
    c=(8192-1-((np.arange(x0,x0+w)+J)%8192))%8192;cc=np.stack([c*2+1,c*2],1).reshape(-1);q=np.asarray(f.S[2*y0-1092:2*(y0+h)-1092])[:,cc];l=(q[...,:3].astype('f4')@f.Y)*np.exp2(q[...,3].astype('f4')-136);return b,np.log(np.maximum(f.half(l),1e-5))
hp=lambda a:a-cv2.GaussianBlur(a,(0,0),12)
W=np.outer(np.hanning(512),np.hanning(1024)).astype('f4')
for az,el in((275,30),(300,34),(330,30),(345,26),(285,24)):
    b,s=patch(az,el);b,s=hp(b)*W,hp(s)*W;F=np.conj(np.fft.fft2(b))*np.fft.fft2(s);cc=np.fft.ifft2(F/(np.abs(F)**.5+1e-6)).real;y,x=np.unravel_index(cc.argmax(),cc.shape);dx=(x+512)%1024-512;dy=(y+256)%512-256
    p=lambda a,b_,c:.5*(a-c)/(a-2*b_+c);sx=p(cc[y,(x-1)%1024],cc[y,x],cc[y,(x+1)%1024]);sy=p(cc[(y-1)%512,x],cc[y,x],cc[(y+1)%512,x]);s2=np.roll(s,(-dy,-dx),(0,1));print((az,el),'shift',round(dx+sx,2),round(dy+sy,2),'likeness %.3f'%(float((s2*b).sum())/np.sqrt((s2**2).sum()*(b**2).sum())))
