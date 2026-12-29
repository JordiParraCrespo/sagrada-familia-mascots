# the basilica's shadow on the city: for every place, up to which height it lies in shade. Written to web/out/cast.png (one byte = .75 m)
import numpy as np,numba as nb,json,math,sys,time,os
from PIL import Image
STEP=.75;RES=.7
def load():
    q=json.load(open('web/cast.json'));return np.load('web/cast.npy'),q
def lit(P,n=None):
    """1 in the sun, 0 in the shadow of the basilica; the same formula as in shaders.js"""
    H,q=load();x=(P[:,0]-q['x'])/q['r']-.5;y=(P[:,1]-q['y'])/q['r']-.5;h,w=H.shape;i=np.floor(x).astype(int);j=np.floor(y).astype(int);ok=(i>=0)&(j>=0)&(i<w-1)&(j<h-1);o=np.ones(len(P));i,j,fx,fy=i[ok],j[ok],(x-np.floor(x))[ok],(y-np.floor(y))[ok]
    v=(H[j,i]*(1-fx)+H[j,i+1]*fx)*(1-fy)+(H[j+1,i]*(1-fx)+H[j+1,i+1]*fx)*fy;t=np.clip((P[ok,2]-v+1.5)/2.5,0,1);o[ok]=np.where(v<1,1,t*t*(3-2*t));return o
@nb.njit(parallel=True,cache=True)
def sweep(D,r,dx,dy,dz,x0,y0,gx,gy,W,Ht,step):
    # D: height of the model from above; along every ray towards the sun the highest thing in the way decides
    O=np.zeros((Ht,W),np.float32);h,w=D.shape
    for j in nb.prange(Ht):
        for i in range(W):
            X=x0+(i+.5)*r;Y=y0+(j+.5)*r;b=0.
            for k in range(1,2000):
                t=k*step;u=int((X+dx*t-gx)/r);v=int((Y+dy*t-gy)/r);z=175.-t*dz
                if z<b or z<0:break
                if u<0 or v<0 or u>=w or v>=h:continue
                q=D[v,u]-t*dz
                if q>b:b=q
            O[j,i]=b
    return O
if __name__=='__main__':
    from rays import scene
    t0=time.time();man=json.load(open('web/out/scene.json'));s=np.array(man['sun']);z=np.load('web/b_stone.npz');V,T,M=z['V'],z['T'],z['M'];print('sun',s.round(3),'elevation %.1f'%math.degrees(math.asin(s[2])))
    k=(V[T][:,:,2].max(1)>6)&(np.abs(V[T][:,:,0]).max(1)<150)&(np.abs(V[T][:,:,1]).max(1)<130);T=T[k&~np.char.startswith(M[T[:,0]].astype(str),'steel')&(M[T[:,0]]!='galv')];v=V[np.unique(T)];lo=v.min(0)-2;hi=v.max(0)+2;print('model',lo.round(),hi.round(),len(T))
    S=scene([(V,T)])[0];gw,gh=int((hi[0]-lo[0])/RES),int((hi[1]-lo[1])/RES);D=np.zeros((gh,gw),'f4')
    for a in(.2,.5,.8): # three rays across each cell: slender parts count when they fill it
        X,Y=np.meshgrid(lo[0]+(np.arange(gw)+a)*RES,lo[1]+(np.arange(gh)+a)*RES);P=np.stack([X.ravel(),Y.ravel(),np.full(X.size,300.)],1).astype('f4');h=S.run(P,np.broadcast_to(np.array([0,0,-1],'f4'),P.shape).copy(),output=1);D+=np.where(h['primID']<0,0,300-h['tfar']).reshape(gh,gw)/3
    far=hi[2]/s[2];ex=[-s[0]*far,-s[1]*far];x0=min(lo[0],lo[0]+ex[0]);x1=max(hi[0],hi[0]+ex[0]);y0=min(lo[1],lo[1]+ex[1]);y1=max(hi[1],hi[1]+ex[1]);W,H=int((x1-x0)/RES),int((y1-y0)/RES)
    O=sweep(D,RES,s[0],s[1],s[2],x0,y0,lo[0],lo[1],W,H,.5);print('shadow map',W,H,'reaches',(round(x0),round(x1)),(round(y0),round(y1)),'shaded %.2f'%(O>1).mean(),round(time.time()-t0,1),'s')
    B=np.round(O/STEP).clip(0,255).astype('u1');np.save('web/cast.npy',B.astype('f4')*STEP);json.dump(dict(x=round(float(x0),3),y=round(float(y0),3),r=RES,w=W,h=H,step=STEP),open('web/cast.json','w'))
    Image.fromarray(B[::-1]).save('web/out/cast.png',optimize=True);print(os.path.getsize('web/out/cast.png')/1e3,'kB');Image.fromarray((B[::-1]*1.4).clip(0,255).astype('u1')).save('q.png')
