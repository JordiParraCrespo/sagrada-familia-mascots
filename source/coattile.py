"""weaves a piece of coat, 1024 pixels wide and without an end, out of the carver's own fur (photograph masonX, between and below its eyes): patches are chosen so that they go on from each other and are joined along the least visible line.
Kept is only the light and dark (and how the colour goes with it) against the surroundings: web/coat_tile.npy.  python3 coattile.py"""
import numpy as np,cv2
from PIL import Image
i=np.asarray(Image.open('web/out/p-masonX.webp').convert('RGBA').convert('RGB')).astype('f4')/255;i=i/(1-np.minimum(i,.985))
x0,y0,x1,y1=2150,850,2606,1400;E=i[y0-80:y1+80,x0-80:x1+80];m=np.zeros(E.shape[:2],'f4');yy,xx=np.mgrid[0:E.shape[0],0:E.shape[1]];X,Y=xx+x0-80,yy+y0-80
ok=(X>=2150)&(X<2606)&(Y>=850)&(Y<1246)|(X>=2316)&(X<2556)&(Y>=1246)&(Y<1394);g=ok.astype('f4')
s=34.;w=np.maximum(cv2.GaussianBlur(g,(0,0),s),1e-3)[...,None];R=E/np.maximum(cv2.GaussianBlur(E*g[...,None],(0,0),s)/w,1e-3);R=np.log(np.clip(R,.03,6.));sd=float(R[ok]@np.array([.25,.65,.1]).astype('f4') @ np.ones(1) if False else (R[ok]@np.array([.25,.65,.1],'f4')).std());print('light and dark of the fur, standard deviation of the logarithm',round(sd,3))
N,P,O=1024,128,40;S=P-O;K=N//S+1;S=N/ (K-1) if False else N/round(N/S);C=round(N/S);rng=np.random.default_rng(5);T=np.zeros((N,N,3),'f4');F=np.zeros((N,N),bool)
ii=cv2.erode(np.pad(ok,1).astype('u1'),np.ones((3,3),'u1'))[1:-1,1:-1];I=np.zeros((ok.shape[0]+1,ok.shape[1]+1));I[1:,1:]=np.cumsum(np.cumsum(ok.astype(float),0),1);H,W=ok.shape;full=(I[P:,P:]-I[:-P,P:]-I[P:,:-P]+I[:-P,:-P])==P*P;cy,cx=np.where(full);print(len(cy),'places for a patch',C,'x',C)
use=np.zeros(len(cy))
def cut(d):
    """the cheapest way through the overlap, from top to bottom: where the old one stays (1) and where the new one begins (0)"""
    c=d.copy()
    for y in range(1,len(c)):q=np.pad(c[y-1],1,constant_values=1e9);c[y]+=np.minimum(np.minimum(q[:-2],q[1:-1]),q[2:])
    o=np.zeros_like(d,bool);x=int(c[-1].argmin())
    for y in range(len(c)-1,-1,-1):
        o[y,:x]=True
        if y:a=max(0,x-1);x=a+int(c[y-1][a:x+2].argmin())
    return o
for r in range(C):
    for k in range(C):
        ys=(np.arange(P)+int(round(r*S)))%N;xs=(np.arange(P)+int(round(k*S)))%N;old=T[np.ix_(ys,xs)];has=F[np.ix_(ys,xs)]
        c=rng.choice(len(cy),min(900,len(cy)),replace=False)
        if has.any():
            hy,hx=np.where(has);t=rng.choice(len(hy),min(700,len(hy)),replace=False);hy,hx=hy[t],hx[t];v=R[cy[c][:,None]+hy,cx[c][:,None]+hx];e=((v-old[hy,hx])**2).mean((1,2))*(1+.35*use[c]);b=c[int(rng.choice(np.argsort(e)[:3]))]
        else:b=c[0]
        d2=(cy-cy[b])**2+(cx-cx[b])**2;use+=np.exp(-d2/(2*45.**2));new=R[cy[b]:cy[b]+P,cx[b]:cx[b]+P];keep=np.zeros((P,P),bool);D=((new-old)**2).sum(-1);D=np.where(has,D,0)
        if has.any():
            if has[P//2,:O//2].all():keep[:,:O]|=cut(D[:,:O])&has[:,:O]
            if has[P//2,-O//2:].all():keep[:,-O:]|=cut(D[:,-O:][:,::-1])[:,::-1]&has[:,-O:]
            if has[:O//2,P//2].all():keep[:O]|=cut(D[:O].T).T&has[:O]
            if has[-O//2:,P//2].all():keep[-O:]|=cut(D[-O:][::-1].T).T[::-1]&has[-O:]
            keep|=has&False
        a=cv2.GaussianBlur(keep.astype('f4'),(0,0),1.2)[...,None]*has[...,None];T[np.ix_(ys,xs)]=old*a+new*(1-a);F[np.ix_(ys,xs)]=True
q=np.exp(T);pad=np.pad(q,((140,140),(140,140),(0,0)),mode='wrap');q=q/cv2.GaussianBlur(pad,(0,0),45.)[140:-140,140:-140];q/=q.mean((0,1));y=np.log(np.clip(q@np.array([.25,.65,.10],'f4'),.03,5.))[...,None];q=np.exp(np.where(y<0,y*np.float32([.80,1.06,1.55]),y*np.float32([.92,1.03,1.05]))) # deep down between the threads the light has passed through orange again and again: a gap is redder, never olive
q/=q.mean((0,1));np.save('web/coat_tile.npy',q.astype('f2'));print(q.shape,'from %.2f to %.2f'%(np.percentile(q,1),np.percentile(q,99)))
base=np.array([217,119,87],'f4')/255;base=base/(1-base);v=q*base;v=v/(1+v);A=Image.fromarray((v.clip(0,1)*255).astype('u1'));o=Image.new('RGB',(1640,815));o.paste(A.resize((815,815),Image.LANCZOS),(0,0));s=cv2.resize(q,(190,190),interpolation=cv2.INTER_AREA)*base;s=s/(1+s);o.paste(Image.fromarray((np.tile(s,(2,2,1))[:204,:204].clip(0,1)*255).astype('u1')).resize((815,815),Image.LANCZOS),(825,0));o.save('web/q1.jpg',quality=93)
