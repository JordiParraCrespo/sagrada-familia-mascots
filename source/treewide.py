# the plaza's trees once more, in the frame of the wide photograph and as sharp as the best screens: colour with opacity, and which tree every pixel shows
import numpy as np,sys,os,json,pickle,time,cv2
from PIL import Image
from scipy.ndimage import distance_transform_edt,label,binary_dilation,grey_dilation,sum_labels
from tone import tone
from treeplate import load
from pdefs import PL
from rays import Cam
Y0,Y1=-.075,1.185
def go(f='t_heroWW.exr'):
    t0=time.time();C,Z=load(f);H,W=Z.shape;c=Cam(**{**PL['heroW'],'w':W,'h':H});a,b=int(round(c.cy-Y1*c.f)),int(round(c.cy-Y0*c.f));a=max(0,a);b=min(H,b);C=C[a:b];Z=Z[a:b];d=c.rays()[a:b].astype('f8');y1,y0=(c.cy-a)/c.f,(c.cy-b)/c.f;print('frame',W,b-a,'slopes %.3f to %.3f, side %.4f'%(y0,y1,W/2/c.f),'pixels per unit',round(c.f))
    al=C[...,3].clip(0,1).astype('f4');q=tone(np.nan_to_num(C[...,:3]/np.maximum(al,1e-3)[...,None]),.55)
    inf=json.load(open('web/imp/info.json'));TR=pickle.load(open('web/s_static.pkl','rb'))[1];kd={'tree':0,'jaca':3,'shrub':4,'fern':5,'sedge':6,'iris':7};seen=json.load(open('web/seen.json'))['seen']
    R=np.array([[e[2],e[3],e[4],inf[i]['r']*e[6],inf[i]['h']*e[6]] for e in TR for i in [kd[e[0]]+(e[1] if e[0]=='tree' else 0)]])
    dep=Z*1. # Blender's depth is measured along the axis for an ordinary lens, and so are these rays
    ok=(Z<400)&(al>.02);y,x=np.where(ok);P=(c.p+d[y,x]*dep[y,x][:,None]).astype('f4');I=np.zeros(Z.shape,np.int32);best=np.full(len(P),9.,'f4');o=np.argsort(P[:,0]);P=P[o];y=y[o];x=x[o]
    for k,i in enumerate(seen):
        ax,ay,z,rr,h=R[i];s,e=np.searchsorted(P[:,0],[ax-rr*1.12,ax+rr*1.12]);u=P[s:e];g=np.hypot(u[:,0]-ax,u[:,1]-ay)/(rr*1.12);m=(g<1.)&(u[:,2]>z-.3)&(u[:,2]<z+h*1.08)&(g<best[s:e]);w=np.where(m)[0]+s;best[w]=g[m];I[y[w],x[w]]=k+1
    print('pixels placed %.3f'%((I>0).sum()/max(1,ok.sum())),'trees',len(np.unique(I))-1,'of',len(seen),round(time.time()-t0,1),'s')
    j=distance_transform_edt(I==0,return_distances=False,return_indices=True);J=np.where(al>.01,I[j[0],j[1]],0)
    # sprigs that came out black because light ran out of bounces take the colour of the leaves beside them
    dk=(q.max(-1)<.045)&(al>.3);lb,m=label(dk);sz=np.bincount(lb.ravel());big=dk&(sz[lb]>=30)&(sz[lb]<5000);lb=np.where(big,lb,0);ring=np.where((lb==0)&(al>.5),grey_dilation(lb,size=(11,11)),0);ids=np.unique(lb)[1:]
    if len(ids):
        cnt=np.maximum(sum_labels(np.ones_like(al),ring,ids),1);mr,mg=[sum_labels(q[...,k],ring,ids)/cnt for k in(0,1)];leafy=ids[(mg>mr*1.08)&(mg>.10)&(cnt>16)];big=np.isin(lb,leafy);print('of',len(ids),'black patches',len(leafy),'are leaves')
        big=binary_dilation(big,iterations=3)&(al>.02);src=~big&(al>.6)&(q.max(-1)>.09);ii=distance_transform_edt(~src,return_distances=False,return_indices=True);g=np.random.default_rng(3).integers(-7,8,(2,)+big.shape);yy=(ii[0]+g[0]).clip(0,big.shape[0]-1);xx=(ii[1]+g[1]).clip(0,big.shape[1]-1);use=src[yy,xx];yy=np.where(use,yy,ii[0]);xx=np.where(use,xx,ii[1]);q=np.where(big[...,None],q[yy,xx],q)
    # colour runs on beyond the edges, so that no dark fringe shows
    from impsheet import bleed
    o=bleed(np.dstack([q,al]));Image.fromarray((o.clip(0,1)*255+.5).astype('u1'),'RGBA').save('web/out/trees-wide.webp',quality=82,method=5,exact=True,alpha_quality=80)
    Image.fromarray(np.dstack([J&255,J>>8,0*J]).astype('u1'),'RGB').save('web/out/trees-wide-which.png',optimize=True)
    json.dump(dict(x=[-W/2/c.f,W/2/c.f],y=[y0,y1],f=[float(v) for v in c.R[2][:2]]),open('web/wide.json','w'));print([(f,round(os.path.getsize('web/out/'+f)/1e6,2)) for f in('trees-wide.webp','trees-wide-which.png')],round(time.time()-t0,1),'s')
if __name__=='__main__':go(*sys.argv[1:])
