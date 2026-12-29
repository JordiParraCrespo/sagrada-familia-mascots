# the plaza's trees, cut out by the houses, the basilica and the ground: colour with opacity, and which tree every pixel shows
#   treecut.py wide | pano
# The second picture holds the number of the tree (nearest = 1) in red and green; blue marks trees that a building hides, so that the page can draw them when the viewer moves aside.
import cv2
import numpy as np,sys,os,json,pickle,time,math
from PIL import Image
from scipy.ndimage import distance_transform_edt,label,binary_dilation,grey_dilation,sum_labels
from tone import tone
from treeplate import load,PANO,rays,SH,lift
from impsheet import bleed
from pdefs import PL
from rays import Cam
T0=time.time();say=lambda *a:print(*a,round(time.time()-T0,1),'s')
inf=json.load(open('web/imp/info.json'));TR=pickle.load(open('web/s_static.pkl','rb'))[1];kd={'tree':0,'jaca':3,'shrub':4,'fern':5,'sedge':6,'iris':7};seen=json.load(open('web/seen.json'))['seen']
R=np.array([[e[2],e[3],e[4],inf[i]['r']*e[6],inf[i]['h']*e[6]] for e in TR for i in [kd[e[0]]+(e[1] if e[0]=='tree' else 0)]])
def place(Z,al,d,p): # which tree each pixel lies in, 0 if none
    ok=(Z<400)&(al>.02);y,x=np.where(ok);P=(p+d[y,x]*Z[y,x][:,None]).astype('f4');I=np.zeros(Z.shape,np.int32);best=np.full(len(P),9.,'f4');o=np.argsort(P[:,0]);P=P[o];y=y[o];x=x[o]
    for k,i in enumerate(seen):
        ax,ay,z,rr,h=R[i];s,e=np.searchsorted(P[:,0],[ax-rr*1.12,ax+rr*1.12]);u=P[s:e];g=np.hypot(u[:,0]-ax,u[:,1]-ay)/(rr*1.12);m=(g<1.)&(u[:,2]>z-.3)&(u[:,2]<z+h*1.08)&(g<best[s:e]);w=np.where(m)[0]+s;best[w]=g[m];I[y[w],x[w]]=k+1
    return I,ok
def go(kind):
    p=np.array(PL['heroW']['p'],'f8');wide=kind=='wide';C,Z=load('t_heroWH.exr' if wide else 't_heroWPH.exr');C1,Z1=load('t_heroWW.exr' if wide else 't_heroWP.exr');assert C.shape==C1.shape;H,W=Z.shape
    if wide:
        c=Cam(**{**PL['heroW'],'w':W,'h':H});a=max(0,int(round(c.cy-1.185*c.f)));b=min(H,int(round(c.cy+.207*c.f)));C,Z,C1,Z1=[v[a:b] for v in(C,Z,C1,Z1)];d=c.rays()[a:b].astype('f8')
        json.dump(dict(x=[-W/2/c.f,W/2/c.f],y=[(c.cy-b)/c.f,(c.cy-a)/c.f],f=[float(v) for v in c.R[2][:2]]),open('web/wide.json','w'))
    else:
        # the first panorama (without buildings) was taken with the wide camera's rise, the new one with a level camera
        n=int(round(SH/97.*H));C1=np.concatenate([C1[n:],np.zeros_like(C1[:n])]);Z1=np.concatenate([Z1[n:],np.full_like(Z1[:n],1e10)]);PANO['lat']=(-35.,62.);d=rays(H,W);print('first panorama moved by',n,'rows')
        S=json.load(open('web/seen.json'));S['lat']=[math.radians(v) for v in PANO['lat']];json.dump(S,open('web/seen.json','w'))
    f='trees-wide' if wide else 'trees-plaza';finish(kind,C,Z,C1,Z1,d,p,wide,f)
def finish(kind,C,Z,C1,Z1,d,p,wide,f):
    al=C[...,3].clip(0,1).astype('f4');a1=C1[...,3].clip(0,1);say(kind,Z.shape,'cover %.3f, without buildings in front %.3f'%(al.mean(),a1.mean()))
    I,ok=place(Z,al,d,p);I1,_=place(Z1,a1,d,p);a,b=[(v>.3) for v in(al,a1)];print('new cover also in the old picture %.3f'%((a&b).sum()/a.sum()));say('placed %.3f'%((I>0).sum()/max(1,ok.sum())),'trees',len(np.unique(I))-1)
    # leaves that belong to no tree of the list are drawn by the page from its general pictures; a pixel beside one of the list's trees is its edge
    al=np.clip((al-.03)/.82,0,1) # a dense crown has no pinholes
    r,j=distance_transform_edt(I==0,return_indices=True);own=(al>.01)&(r<(6 if wide else 3));say('left to the general pictures %.4f'%((al>.3)&~own).mean());al=np.where(own,al,0);J=np.where(own,I[j[0],j[1]],0)
    hid=(J==0)&(I1>0)&(a1>.3);J=np.where(hid,I1,J);say('hidden by buildings %.3f'%hid.mean())
    # what the camera's film would hold in the shade of a crown: deep shade is lifted, sunlit leaves stay as they are
    L=lift(np.nan_to_num(C[...,:3]/np.maximum(C[...,3],1e-3)[...,None]).astype('f4'))
    q=tone(L,.55)
    # sprigs that came out black because light ran out of bounces take the colour of the leaves beside them
    k=1. if not wide else 1.5;dk=(q.max(-1)<.045)&(al>.3);lb,m=label(dk);sz=np.bincount(lb.ravel());big=dk&(sz[lb]>=20*k)&(sz[lb]<2500*k*k);lb=np.where(big,lb,0);ring=np.where((lb==0)&(al>.5),grey_dilation(lb,size=(9,9)),0);ids=np.unique(lb)[1:]
    if len(ids):
        cnt=np.maximum(sum_labels(np.ones_like(al),ring,ids),1);mr,mg=[sum_labels(q[...,v],ring,ids)/cnt for v in(0,1)];leafy=ids[(mg>mr*1.08)&(mg>.10)&(cnt>12)];big=np.isin(lb,leafy)
        big=binary_dilation(big,iterations=3 if wide else 2)&(al>.02);src=~big&(al>.6)&(q.max(-1)>.09);ii=distance_transform_edt(~src,return_distances=False,return_indices=True);g=np.random.default_rng(3).integers(-6,7,(2,)+big.shape);yy=(ii[0]+g[0]).clip(0,big.shape[0]-1);xx=(ii[1]+g[1]).clip(0,big.shape[1]-1);use=src[yy,xx];yy=np.where(use,yy,ii[0]);xx=np.where(use,xx,ii[1]);q=np.where(big[...,None],q[yy,xx],q);say('black patches',len(ids),'of leaves',len(leafy))
    al,J=loose(al,J,hid,f)
    o=bleed(np.dstack([q,al]));__import__('webpenc').save('web/out/%s.webp'%f,o.clip(0,1)*255+.5,93 if wide else 92,80 if wide else 85)
    Image.fromarray(np.dstack([J&255,J>>8,hid*255]).astype('u1'),'RGB').save('web/out/%s-which.png'%f,optimize=True);say([round(os.path.getsize('web/out/'+f+e)/1e6,2) for e in('.webp','-which.png')],'MB')
def loose(al,J,hid,f):
    """sprays of leaves that hang in the air: their twig is too thin for the picture, and nothing within a hand's breadth joins them to the crown.  The larger ones stay"""
    H,W=al.shape;s=max(1.,W/3600.);k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));m=((al>.22)|hid).astype('u1');r=int(round(5*s));g=cv2.dilate(m,k(r));n,lb,st,_=cv2.connectedComponentsWithStats(g,connectivity=8);a=np.bincount(lb.ravel(),weights=m.ravel().astype('f8'),minlength=n);a[0]=0
    tree=np.zeros(n,int);y,x=np.nonzero(m&(J>0));o=np.unique(np.stack([lb[y,x],J[y,x]],1),axis=0,return_counts=True)
    for (c,j),q in sorted(zip(map(tuple,o[0]),o[1]),key=lambda v:v[1]):tree[c]=j
    big={};out=np.zeros(n,bool)
    for c in range(1,n):big[tree[c]]=max(big.get(tree[c],0),a[c])
    edge=(st[:,0]<=1)|(st[:,1]<=1)|(st[:,0]+st[:,2]>=W-1)|(st[:,1]+st[:,3]>=H-1);h=np.bincount(lb.ravel(),weights=hid.ravel().astype('f8'),minlength=n)
    for c in range(1,n):out[c]=not edge[c] and h[c]==0 and tree[c]>0 and a[c]<.035*big[tree[c]] and big[tree[c]]>2500*s*s
    w=out[lb];say(f,'loose sprays',int(out.sum()),'of',n-1,'pieces,','%.2f percent of the leaves'%(100*float((al*w).sum()/max(1,al.sum()))))
    if os.path.exists('web/dbg'):v=np.dstack([np.where(w,al,0)]*3);im=np.full((H,W,3),.75,'f4')*(1-al[...,None])+al[...,None]*np.array([.2,.45,.15]);im[w&(al>.2)]=(1,0,0);z=1800/W;cv2.imwrite('web/dbg/loose_%s.jpg'%f,(cv2.resize(im,(1800,int(H*z)),interpolation=cv2.INTER_AREA)[...,::-1]*255).clip(0,255).astype('u1'))
    return np.where(w,0,al).astype('f4'),np.where(w,0,J)
if __name__=='__main__':go(sys.argv[1])
