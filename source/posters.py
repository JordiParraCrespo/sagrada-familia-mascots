"""what hangs on the hoarding goes on last: where people stood in front of it when a photograph was taken, the plain white boards are mended first, and the posters are laid over the mended place"""
import numpy as np,cv2,patina
from types import SimpleNamespace as NS
def before(L,Dt,Dw,wm,c):
    """the photograph of the boards before anything is pasted on them (radiance), but as dirty as they are"""
    h=(wm==7)&np.isfinite(Dw)
    if h.sum()<200:return None
    y,x=np.nonzero(h);v=(slice(max(0,y.min()-2),y.max()+3),slice(max(0,x.min()-2),x.max()+3));return NS(v=v,h=h[v],raw=L[v].copy())
def boards(b,Dt,Dw,c,amount,tone,EXP):
    v=b.v;had=patina.board();patina._B=np.ones((2,2,3),'f4')
    try:M=patina.wear(b.raw,Dt[v],Dw[v],np.where(b.h,7,0).astype('u1'),NS(p=c.p,R=c.R,f=c.f,cx=c.cx-v[1].start,cy=c.cy-v[0].start),amount)
    finally:patina._B=had
    b.on=(M==7)&b.h;b.white=tone(b.raw,EXP).astype('f4').clip(0,1);P=c.p+c.rays()[v]*np.where(b.h,Dw[v],1.)[...,None];n=int(np.clip(np.median(Dw[v][b.h])/c.f*40.,1,6));B=cv2.blur(had.astype('f4'),(n,n),borderType=cv2.BORDER_REPLICATE)
    X=((P[...,0]+88.)*40.).astype('f4');Y=((2.2-P[...,2])*40.).astype('f4');q=(X>=0)&(X<B.shape[1]-1)&(Y>=0)&(Y<B.shape[0]-1);b.print=np.where((q&b.h)[...,None],cv2.remap(B,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),1.).astype('f4');return b
def mend(b,C,ok,fill):
    """fill: the repair, given a picture and its trusted pixels; gives back what it does, with the posters on top"""
    v=b.v;o=b.on&(ok[v]>0);off=b.h&~o;off=(cv2.dilate(off.astype('u1'),np.ones((3,3),'u1'))>0)&b.h;w=ok[v];w[off]=0;ok[v]=w;o=b.on&~off;D=C.copy();e=D[v];e[o]=b.white[o];D[v]=e;K,cf=fill(D,ok);l=lambda a:a@np.array([.25,.65,.10],'f4')
    p=l(b.print);g=o&(p<.75)&(l(b.white)>.05);k=float(np.clip(np.median(np.log(np.maximum(l(C[v])[g],.004)/l(b.white)[g])/np.log(p[g])),.3,1.)) if g.sum()>150 else .60
    b.o,b.off,b.k,b.C=o,off,k,C[v].copy();return K,cf,int(off.sum()),k
def paste(b,K):
    e=K[b.v];e[b.o]=b.C[b.o];e[b.off]=e[b.off]*np.maximum(b.print[b.off],.02)**b.k;K[b.v]=e
