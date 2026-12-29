# cut-out panorama of the plaza's trees -> colour with opacity, and which tree every pixel shows (nearest tree = 1)
import numpy as np,OpenEXR,sys,os,json,pickle,math
from PIL import Image
from scipy.ndimage import distance_transform_edt
from tone import tone
from impsheet import bleed
from pdefs import PL
SH=PL['heroW']['sy']*97. # the picture kept the wide camera's rise
PANO=dict(lon=(-100.,100.),lat=(-35.+SH,62.+SH))
def rays(h,w):
    u=(np.arange(w)+.5)/w;v=(np.arange(h)+.5)/h;lo=np.radians(PANO['lon'][0]+(PANO['lon'][1]-PANO['lon'][0])*u);la=np.radians(PANO['lat'][1]+(PANO['lat'][0]-PANO['lat'][1])*v);lo,la=np.meshgrid(lo,la);return np.dstack([np.sin(lo)*np.cos(la),np.cos(lo)*np.cos(la),np.sin(la)])
def load(f):
    F=OpenEXR.File(f,separate_channels=False);r={}
    for p in F.parts:
        for k,c in p.channels.items():r[k.replace('ViewLayer.','')]=c.pixels
    C=r['Combined'];return C,np.asarray(r.get('Depth.Z',r.get('Depth')),'f8').reshape(C.shape[:2])
def lift(L,s=2.):
    """what the camera's film would hold in the shade of a crown: deep shade is lifted, sunlit leaves stay as they are"""
    import cv2
    l=cv2.GaussianBlur((L@np.array([.25,.65,.10],'f4')).clip(0,1),(0,0),s);return L*(1+1.35*np.exp(-l/.055))[...,None]
def go(n='heroW'):
    C,Z=load('t_%sP.exr'%n);al=C[...,3].clip(0,1);c=tone(np.nan_to_num(C[...,:3]/np.maximum(al,1e-3)[...,None]),.55);p=np.array(PL[n]['p'],'f8');d=rays(*Z.shape)
    # check the panorama's geometry against the ordinary photograph of the same trees
    if os.path.exists('t_%s.exr'%n):
        from rays import Cam
        q=PL[n];cm=Cam(**q);C1,Z1=load('t_%s.exr'%n);r1=cm.rays()[::7,::7];r1=r1/np.linalg.norm(r1,axis=-1)[...,None];h,w=Z.shape;lo=np.degrees(np.arctan2(r1[...,0],r1[...,1]));la=np.degrees(np.arcsin(r1[...,2]))
        x=((lo-PANO['lon'][0])/(PANO['lon'][1]-PANO['lon'][0])*w).astype(int).clip(0,w-1);y=((PANO['lat'][1]-la)/(PANO['lat'][1]-PANO['lat'][0])*h).astype(int).clip(0,h-1)
        a=C1[::7,::7,3][:r1.shape[0],:r1.shape[1]];b=al[y,x];print('panorama against photograph: opacity correlation %.3f'%np.corrcoef(a.ravel(),b.ravel())[0,1]);assert np.corrcoef(a.ravel(),b.ravel())[0,1]>.85
    inf=json.load(open('web/imp/info.json'));TR=pickle.load(open('web/s_static.pkl','rb'))[1];kd={'tree':0,'jaca':3,'shrub':4,'fern':5};R=[]
    for a in TR:i=kd[a[0]]+(a[1] if a[0]=='tree' else 0);R.append([a[2],a[3],a[4],inf[i]['r']*a[6],inf[i]['h']*a[6]])
    R=np.array(R);ok=(Z<400)&(al>.02);y,x=np.where(ok);P=p+d[y,x]*Z[y,x][:,None];I=np.zeros(Z.shape,int);best=np.full(len(P),9.)
    for i,(a,b,z,rr,h) in enumerate(R):
        q=np.hypot(P[:,0]-a,P[:,1]-b)/(rr*1.12);m=(q<1.)&(P[:,2]>z-.3)&(P[:,2]<z+h*1.08)&(q<best);best[m]=q[m];I[y[m],x[m]]=i+1
    print('pixels placed %.3f'%((I>0).sum()/max(1,ok.sum())));j=distance_transform_edt(I==0,return_distances=False,return_indices=True);J=np.where(al>.01,I[j[0],j[1]],0)
    u=[int(v)-1 for v in np.unique(J) if v];u.sort(key=lambda i:math.hypot(R[i,0]-p[0],R[i,1]-p[1]));rk=np.zeros(len(R)+1,int)
    for k,i in enumerate(u):rk[i+1]=k+1
    J=rk[J];print('trees seen',len(u),'coverage %.3f'%al.mean())
    # sprigs that came out black because light ran out of bounces take the colour of the leaves beside them
    from scipy.ndimage import label,binary_dilation
    dk=(c.max(-1)<.045)&(al>.3);lb,m=label(dk);sz=np.bincount(lb.ravel());big=dk&(sz[lb]>=20)&(sz[lb]<2500);lb=np.where(big,lb,0);ring=np.zeros_like(lb)
    from scipy.ndimage import grey_dilation,sum_labels
    ring=np.where((lb==0)&(al>.5),grey_dilation(lb,size=(9,9)),0);ids=np.unique(lb)[1:];cnt=np.maximum(sum_labels(np.ones_like(al),ring,ids),1);mr,mg=[sum_labels(c[...,q],ring,ids)/cnt for q in(0,1)];leafy=set(ids[(mg>mr*1.08)&(mg>.10)&(cnt>12)]);big=np.isin(lb,list(leafy));print('of',len(ids),'black patches',len(leafy),'are leaves')
    big=binary_dilation(big,iterations=2)&(al>.02);src=~big&(al>.6)&(c.max(-1)>.09)
    ii=distance_transform_edt(~src,return_distances=False,return_indices=True);g=np.random.default_rng(3).integers(-5,6,(2,)+big.shape);yy=(ii[0]+g[0]).clip(0,big.shape[0]-1);xx=(ii[1]+g[1]).clip(0,big.shape[1]-1);use=src[yy,xx];yy=np.where(use,yy,ii[0]);xx=np.where(use,xx,ii[1]);print('black sprigs mended',int(big.sum()),'px');c=np.where(big[...,None],c[yy,xx],c)
    o=bleed(np.dstack([c,al]));__import__('webpenc').save('web/out/trees-plaza.webp',o.clip(0,1)*255+.5,89,85)
    Image.fromarray(np.dstack([J&255,J>>8,0*J]).astype('u1'),'RGB').save('web/out/trees-plaza-which.png',optimize=True)
    json.dump(dict(p=[float(v) for v in p],lon=[math.radians(v) for v in PANO['lon']],lat=[math.radians(v) for v in PANO['lat']],seen=u),open('web/seen.json','w'));print([round(os.path.getsize('web/out/'+f)/1e6,2) for f in('trees-plaza.webp','trees-plaza-which.png')],'MB')
if __name__=='__main__':go()
