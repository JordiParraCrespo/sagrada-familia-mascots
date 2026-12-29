"""clouds with the sun behind the viewer are the brightest thing in the sky: lifts what is cloud, away from the sun, and keeps the blue, the horizon and the shaded bases. Writes the page's sky and the same change for the stills"""
import numpy as np,sys,cv2
from PIL import Image
D='./';G=float(sys.argv[1]) if len(sys.argv)>1 else 1.;out=sys.argv[2] if len(sys.argv)>2 else 'web/out/sky.jpg'
im=np.asarray(Image.open(D+'keepI/sky.jpg').convert('RGB')).astype('f4')/255;h,w=im.shape[:2];c=im.clip(.004,.985);x=c/(1-c) # light as it was
el=(1-(np.arange(h)+.5)/h)*92-2;az=(np.arange(w)+.5)/w*360
wrap=lambda a,f:f(np.concatenate([a[:,-600:],a,a[:,:600]],1))[:,600:-600]
s=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
soft=wrap(x,lambda a:cv2.GaussianBlur(a,(0,0),3.));k=s(soft[...,0]/soft[...,2],.40,.80) # how much cloud
sun=np.array([318.,12.9]);ca=np.cos(np.radians(az-sun[0]))[None]*np.cos(np.radians(el))[:,None]*np.cos(np.radians(sun[1]))+np.sin(np.radians(el))[:,None]*np.sin(np.radians(sun[1]));away=s(np.degrees(np.arccos(ca.clip(-1,1))),35.,95.)
l=x@np.array([.25,.65,.10],'f4');big=wrap(l,lambda a:cv2.GaussianBlur(a,(0,0),90.));form=np.clip(l/np.maximum(big,1e-3),.4,2.)**.75 # the modelling of the cloud itself
low=s(el,1.5,9.)[:,None];g=1+G*1.25*k*away*low*form;g=wrap(g.astype('f4'),lambda a:cv2.GaussianBlur(a,(0,0),1.2));m=(k*away*low)[...,None]*min(G,1.);tint=1+m*np.array([.055,.005,-.075],'f4');gain=g[...,None]*tint;y=x*gain
Image.fromarray((((y/(1+y)).clip(0,1))*255+.5).astype('u1')).save(D+out,quality=90,subsampling=0,optimize=True)
np.savez(D+'skygain.npz',g=cv2.resize(gain.astype('f4'),(1536,392),interpolation=cv2.INTER_AREA).astype('f2'));import os;print('cloud share %.2f'%k.mean(),'gain on cloud %.2f'%(gain[...,1]*k).sum().__truediv__(k.sum()),os.path.getsize(D+out))
a=int(.13*w);b=int(.52*w);o=np.vstack([im[:,a:b],(y/(1+y)).clip(0,1)[:,a:b]]);Image.fromarray((o*255).astype('u1')).resize((1300,int(o.shape[0]*1300/o.shape[1]))).save(D+'web/v_sky.jpg',quality=92)
