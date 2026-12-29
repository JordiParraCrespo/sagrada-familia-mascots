"""the fans of the air conditioners: in the photographs each is a black disc on a white box, like a doll's eye. Behind its grille a real one is grey, with a darker hub and rings of wire
grilles(C, Dw, f, where): C page colours, Dw depth in m, f focal length in pixels, where: houses near enough"""
import numpy as np,cv2
from scipy.ndimage import label,find_objects
W=np.array([.25,.65,.10],'f4')
def grilles(C,Dw,f,where):
    if not where.any():return C,0
    ys,xs=np.where(where);b=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));q=C[b].astype('f4');w=where[b];d=np.where(w&np.isfinite(Dw[b]),Dw[b],1e4).astype('f4');l=q@W;n=0;O=None
    lo=float(np.percentile(d[w],2));hi=float(np.percentile(d[w],98));s=[];z=max(lo,1.)
    while z<hi*1.001 and f*.40/z>=3.2:s.append(z);z*=1.35 # one size of disc after another, from the nearest houses to those where it is three pixels wide
    done=np.zeros(l.shape,bool)
    for z in s:
        u=f/(z*1.16);k=int(max(3,round(.56*u)))|1;cl=cv2.morphologyEx(l,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)));m=w&(d>z*.98)&(d<=z*1.38)&(cl-l>.16)&(l<.55*cl)&(cl>.26)&~done
        L,c=label(m,np.ones((3,3)))
        for i,o in enumerate(find_objects(L)):
            c=L[o]==i+1;h_,w_=c.shape;A=int(c.sum());r=(A/np.pi)**.5/u
            if not(.10<r<.29) or not(.62<h_/w_<1.6) or A<.55*h_*w_ or A<7:continue
            g=max(1,int(round(.07*u)));e=tuple(slice(max(0,t.start-3*g-1),t.stop+3*g+1) for t in o);c=L[e]==i+1;K=np.ones((3,3),np.uint8);ring=(cv2.dilate(c.astype('u1'),K,iterations=2*g)>0)&~(cv2.dilate(c.astype('u1'),K,iterations=g)>0);p=q[e]
            if ring.sum()<8:continue
            rc=np.median(p[ring],0);inn=float(np.median(l[e][c]));rl=float(rc@W)
            if rl<1.8*inn or rc.max()-rc.min()>.34*rc.max() or np.percentile(l[e][ring],22)<.40*rl:continue # white sheet metal all round, or it is a window
            y,x=np.where(c);cy,cx=y.mean(),x.mean();Y,X=np.mgrid[0:c.shape[0],0:c.shape[1]];R=np.hypot(Y-cy,X-cx)/max((A/np.pi)**.5,1.);le=l[e];co=R<.62;hub=float(np.percentile(le[co],92))/rl if co.any() else 9.;sp=float((rc.max()-rc.min())/rc.max());sd=[le[ring&(np.abs(Y-cy)<.75*(A/np.pi)**.5)&t] for t in(X<cx,X>cx)]
            if hub>.40 or(sp>.20 and hub>.30) or min(float(np.median(t))/rl if len(t) else 0. for t in sd)<.55:continue # black all through, and sheet metal on both sides: a tyre has a bright hub, a gap in a railing has bars
            R=R;face=.47+.07*np.cos(R*2*np.pi*2.2)*min(1.,u*.04/1.)-.17*np.exp(-(R/.30)**2);a=cv2.GaussianBlur(cv2.dilate(c.astype('u1'),K).astype('f4'),(0,0),.7);a=(a*.86)[...,None]
            x_=np.minimum(rc,.985);x_=x_/(1-x_);t=x_*face[...,None];t=t/(1+t);p[:]=p*(1-a)+np.maximum(t,p*.9)*a;done[e]|=c;n+=1
    if n:C=C.copy();C[b]=q
    return C,n
if __name__=='__main__':
    import sys,time
    from PIL import Image
    n,x0,y0,x1,y1,D,f=sys.argv[1],*map(float,sys.argv[2:8]);im=np.asarray(Image.open('web/out/p-%s.webp'%n).convert('RGB')).astype('f4')/255;w=np.zeros(im.shape[:2],bool);w[int(y0):int(y1),int(x0):int(x1)]=1;t=time.time()
    o,k=grilles(im,np.full(w.shape,D,'f4'),f,w);print(k,'fans',round(time.time()-t,1),'s')
    A=np.concatenate([im[int(y0):int(y1),int(x0):int(x1)],o[int(y0):int(y1),int(x0):int(x1)]],1);Image.fromarray((A*255).clip(0,255).astype('u1')).save('web/q1.jpg',quality=94)
