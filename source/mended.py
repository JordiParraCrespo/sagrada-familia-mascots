"""two small repairs on the photographs of the mascots:
creases(picture, faces, distances, camera, first crew face): thin cloth lets light through, so the narrow folds of a vest are never black
paper(picture, faces, first crew face): one vest sticks out through the drawing its wearer holds up; the drawing is made whole again"""
import numpy as np,cv2
from scipy.ndimage import find_objects,label
D_='./';W=np.array([.25,.65,.10],'f4')
def _crew():
    if not hasattr(_crew,'a'):
        import json;z=np.load(D_+'web/b_crew.npz');t=z['T'][:,0];M=z['M'][t];w=np.where(z['B'][t]>3,(z['B'][t]-4)//8,-1);s=np.array([m['s'] for m in json.load(open(D_+'web/out/scene.json'))['crew']],'f4');_crew.a=(np.isin(M,['hivis','hiviso']),M=='blueprint',w,s)
    return _crew.a
def creases(C,pr,Dw,c,n0,much=.55):
    V,_,who,s=_crew();j=pr-n0;ok=(j>=0)&(j<len(V))&np.isfinite(Dw);j=np.where(ok,j,0);I=np.where(ok&V[j],who[j]+1,0).astype(np.int32)
    for i,b in enumerate(find_objects(I)):
        if b is None or i>=len(s):continue
        m=I[b]==i+1
        if m.sum()<200:continue
        unit=c.f*float(s[i])/float(np.median(Dw[b][m]))
        if unit<16:continue
        r=max(1,int(round(.085*unit)));k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));q=C[b];l=(q@W).astype('f4');a=cv2.dilate(np.where(m,l,0).astype('f4'),k);a=cv2.erode(np.where(cv2.dilate(m.astype('u1'),k)>0,a,2.).astype('f4'),k);a=cv2.GaussianBlur(np.where(m,np.maximum(a,l),l),(0,0),max(.6,.25*r))
        g=1+much*(np.clip((np.maximum(a,l)+.02)/(l+.02),1,3.2)-1);C[b]=np.where(m[...,None],q*g[...,None],q).clip(0,1)
    return C
def paper(C,pr,n0):
    _,B,who,_=_crew();j=pr-n0;ok=(j>=0)&(j<len(B));jj=np.where(ok,j,0);M_=ok&B[jj];w=np.where(ok,who[jj],-1);tot=0
    for a in np.unique(w[M_]):
        y,x=np.where(M_&(w==a))
        if len(y)<900:continue
        u=(len(y)**.5)/145.;v=(slice(max(0,y.min()-12),y.max()+12),slice(max(0,x.min()-12),x.max()+12));m=M_[v]&(w[v]==a);own=ok[v]&(w[v]==a);q=C[v];r,g,b=q[...,0],q[...,1],q[...,2];k_=lambda t:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*max(1,int(round(t*u)))+1,)*2);D=lambda t,z:cv2.dilate(t.astype('u1'),k_(z))>0
        ink=m&(b>1.12*g)&(b>1.3*r);yy=(g>.12)&(g-b>.22*g)&(g>.86*r);ye=(cv2.erode(cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,k_(9)),k_(3))>0)&m&yy
        if ye.sum()<4 or ink.sum()<.4*m.sum():continue
        cand=ye|m&D(ye,7)&(b<1.22*g);L,n=label(cand,np.ones((3,3)));e=np.zeros_like(m)
        for i,o in enumerate(find_objects(L)):
            o=tuple(slice(max(0,t.start-int(6*u)-2),t.stop+int(6*u)+2) for t in o);c=L[o]==i+1
            if c.sum()<4 or not(c&ye[o]).any():continue
            ring=D(c,4)&~c&own[o];f=(ring&ink[o]).sum()/max(1,ring.sum())
            if f>.34:e[o]|=D(c,2.2)&m[o] # a fleck in the middle of the paper, not the edge of the vest above it
        if not e.any():continue
        for _ in range(2):e|=D(e,2.5)&yy&D(m,3) # and what is left of it along the rail
        known=m&~e&(b>1.02*g);f=cv2.inpaint((q.clip(0,1)*255).astype('u1'),(~known).astype('u1'),3,cv2.INPAINT_TELEA).astype('f4')/255;f=np.where(e[...,None],cv2.GaussianBlur(f,(0,0),1.2*u),f);t=cv2.GaussianBlur(e.astype('f4'),(0,0),.7*u)[...,None]*(m|e)[...,None];C[v]=q*(1-t)+f*t;tot+=int(e.sum())
    return C,tot
