# puts the plants of impbank.py together into one sheet for the page
import numpy as np,OpenEXR,sys,os
from tone import tone
from scipy.ndimage import zoom
from PIL import Image
def rd(f):
    F=OpenEXR.File(f);c=F.parts[0].channels;k=[x for x in c if c[x].pixels.ndim==3][0];return c[k].pixels.astype('f4')
def sheet(tag,ev=.55):
    R=[]
    for a in range(8):
        new='web/imp2/%s%d.exr'%(tag,a);x=rd(new if os.path.exists(new) and all(os.path.exists('web/imp2/%s%d.exr'%(tag,k)) for k in range(8)) else 'web/imp/%s%d.exr'%(tag,a));g='web/imp/b_%s%d.exr'%(tag,a);y=rd(g) if os.path.exists(g) else np.zeros((x.shape[0],x.shape[0]*2,4),'f4');y=y if y.shape[0]==x.shape[0] else np.stack([zoom(y[...,k],x.shape[0]/y.shape[0],order=1) for k in range(4)],-1);x=np.hstack([x,y]);al=x[...,3:4].clip(0,1);c=x[...,:3]/np.maximum(al,1e-3);R.append(np.dstack([tone(c,ev),al]))
    return np.vstack(R)
def bleed(x):
    """colour carried outwards under the transparent parts, so edges stay clean when the picture is made smaller"""
    from scipy.ndimage import distance_transform_edt
    i=distance_transform_edt(x[...,3]<.35,return_distances=False,return_indices=True);y=x.copy();y[...,:3]=x[i[0],i[1],:3];return y
if __name__=='__main__':
    for tag,f in(('s','trees-side'),('t','trees-top')):
        x=bleed(sheet(tag));__import__('webpenc').save('web/out/%s.webp'%f,x.clip(0,1)*255+.5,88,80);print(f,x.shape,round(os.path.getsize('web/out/%s.webp'%f)/1e6,2),'MB')
