"""portraits of the trees round the pond from either side: python3 treeside.py L|R.  t_treeLH.exr -> trees-left.webp, trees-left-which.png and an entry in web/asides.json"""
open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,os,numpy as np,cv2
import treecut as tc
from treecut import *
from joined import join
FAR=95.;Y0,Y1=-.285,1.29;BELOW=2175
def go(k):
    n='tree'+k;f={'L':'trees-left','R':'trees-right'}[k];p=np.array(PL[n]['p'],'f8');C,Z,_=join('tl',n);C=C.copy();H,W=Z.shape;c=Cam(**{**PL[n],'w':W,'h':H});y0=Y0
    if os.path.exists('bands/tl_%sD.json'%n): # the rows below: the plants at the viewer's feet
        N,NZ,_=join('tl',n+'D');o=BELOW;e=H-o;assert W==4608==N.shape[1] and H==2215 and e>8,(H,W,N.shape);w=((np.arange(e)+.5)/e).astype('f4')[:,None];say('where the two overlap they differ by %.3f'%float(np.abs(C[o:]-N[:e])[...,:3].mean()/max(1e-6,C[o:][...,:3].mean())));mid=C[o:]*(1-w[...,None])+N[:e]*w[...,None];mz=np.where(w<.5,Z[o:],NZ[:e]);C=np.vstack([C[:o],mid,N[e:]]);Z=np.vstack([Z[:o],mz,NZ[e:]]);y0=-.79
    C[...,:3]=np.minimum(C[...,:3],cv2.medianBlur(C[...,:3].copy(),3)*3+.02*C[...,3:]);H,W=Z.shape;c.h=H;a=max(0,int(round(c.cy-Y1*c.f)));b=min(H,int(round(c.cy-y0*c.f)));C,Z=C[a:b],Z[a:b];d=c.rays()[a:b].astype('f8');al=C[...,3].clip(0,1).astype('f4');say(n,Z.shape,'cover %.3f'%al.mean())
    D=np.hypot(tc.R[:,0]-p[0],tc.R[:,1]-p[1]);cand=[int(i) for i in np.argsort(D) if D[i]<FAR];tc.seen=cand;I,ok=place(Z,al,d,p);say('placed %.3f'%((I>0).sum()/max(1,ok.sum())))
    # a plant that the edge of the picture cuts through keeps its general picture as a whole
    ax=np.array(c.R[2][:2])/np.hypot(*c.R[2][:2]);rt=np.array([ax[1],-ax[0]])
    def whole(i):
        x,y,z,rr,h=tc.R[i];v=np.array([x,y])-p[:2];g=v@ax;s_=v@rt;e=.62*rr
        if g<rr*1.05:return False
        near=g-e;return abs(s_)+e<(W/2-6)/c.f*near and (z+h-p[2])/(near if z+h>p[2] else g)<(c.cy-a)/c.f-.004 and (z+.05-p[2])/near>(c.cy-b)/c.f+.002
    ids=[i for i in np.unique(I) if i and (I==i).sum()>40];n_=len(ids);ids=[i for i in ids if whole(cand[i-1])];say('plants in the picture',n_,'whole',len(ids),'cut by its edge, nearest at',[round(float(D[cand[i-1]]),1) for i in np.unique(I) if i and (I==i).sum()>40 and i not in set(ids)][:12]);new=np.zeros(len(cand)+1,int);new[ids]=np.arange(1,len(ids)+1);I=new[I];seen=[cand[i-1] for i in ids] # nearest first
    al=np.clip((al-.03)/.82,0,1);r,j=distance_transform_edt(I==0,return_indices=True);own=(al>.01)&(r<6)&(I[j[0],j[1]]>0);say('left to the general pictures %.4f'%((al>.3)&~own).mean());al=np.where(own,al,0);J=np.where(own,I[j[0],j[1]],0)
    q=tone(lift(np.nan_to_num(C[...,:3]/np.maximum(C[...,3],1e-3)[...,None]).astype('f4')),.55)
    dk=(q.max(-1)<.045)&(al>.3);lb,m=label(dk);sz=np.bincount(lb.ravel());big=dk&(sz[lb]>=25)&(sz[lb]<4000);lb=np.where(big,lb,0);ring=np.where((lb==0)&(al>.5),grey_dilation(lb,size=(9,9)),0);u=np.unique(lb)[1:]
    if len(u):
        cnt=np.maximum(sum_labels(np.ones_like(al),ring,u),1);mr,mg=[sum_labels(q[...,v],ring,u)/cnt for v in(0,1)];leafy=u[(mg>mr*1.08)&(mg>.10)&(cnt>12)];big=np.isin(lb,leafy);big=binary_dilation(big,iterations=2)&(al>.02);src=~big&(al>.6)&(q.max(-1)>.09);ii=distance_transform_edt(~src,return_distances=False,return_indices=True);g=np.random.default_rng(3).integers(-6,7,(2,)+big.shape);yy=(ii[0]+g[0]).clip(0,big.shape[0]-1);xx=(ii[1]+g[1]).clip(0,big.shape[1]-1);use=src[yy,xx];yy=np.where(use,yy,ii[0]);xx=np.where(use,xx,ii[1]);q=np.where(big[...,None],q[yy,xx],q);say('black patches',len(u),'of leaves',len(leafy))
    o=bleed(np.dstack([q,al]));__import__('webpenc').save('web/out/%s.webp'%f,o.clip(0,1)*255+.5,91,88);Image.fromarray(np.dstack([J&255,J>>8,0*J]).astype('u1'),'RGB').save('web/out/%s-which.png'%f,optimize=True)
    A=json.load(open('web/asides.json')) if os.path.exists('web/asides.json') else {};A[k]=dict(p=[float(v) for v in p],seen=seen,file=f,wide=dict(x=[round(-W/2/c.f,6),round(W/2/c.f,6)],y=[round((c.cy-b)/c.f,6),round((c.cy-a)/c.f,6)],f=[round(float(v),6) for v in c.R[2][:2]]));json.dump(A,open('web/asides.json','w'))
    m=json.load(open('web/out/scene.json'));m['asides']=[A[v] for v in 'LR' if v in A];open('web/out/scene.json','w').write('{\n'+',\n'.join('"%s":%s'%(k_,json.dumps(v_,separators=(',',':'),ensure_ascii=False)) for k_,v_ in m.items())+'\n}\n');say(len(seen),'trees',[round(os.path.getsize('web/out/'+f+e)/1e6,2) for e in('.webp','-which.png')],'MB')
if __name__=='__main__':
    for k in sys.argv[1]:go(k)
