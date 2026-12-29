# in which photographs the supports (or the old braces) show, and in which part of the picture
import sys;sys.path.insert(0,'.')
from heal import *
import supports,multiprocessing as mp
k,V,T,U,C=supports.new();c=V[T].mean(1);P=[c];O=[]
for y,zb in supports.TOW:
    for sx in(-1,1):
        for sy in(-1,1):a=np.array([-73+sx*5.885,y+sy*5.885,zb-.1]);b=np.array([-73+sx*4.3,y+sy*4.3,zb-3.6]);O.append(a+(b-a)*np.linspace(0,1,12)[:,None])
P=np.vstack(P+O);BX=supports.boxes()
def one(n):
    if not os.path.exists('p_%s.exr'%n):return n,None
    c=Cam(**PL[n]);u,v,d=c.proj(P);i=(d>max(c.near,.1))&(u>=0)&(u<c.w-1)&(v>=0)&(v<c.h-1)
    if not i.any():return n,None
    L,D=read('p_%s.exr'%n);see=np.zeros(len(P),bool);see[i]=D[v[i].astype(int),u[i].astype(int)]>d[i]-1.6
    if see.sum()<3:return n,None
    R=[]
    for lo,hi in BX:
        q=np.array([[a,b,e] for a in(lo[0],hi[0]) for b in(lo[1],hi[1]) for e in(lo[2],hi[2])]);uu,vv,dd=c.proj(q)
        if (dd<1).any():continue
        inn=((P>=lo-.1)&(P<=hi+.1)).all(1)&see
        if inn.sum()<2:continue
        import cv2;R.append(cv2.convexHull(np.stack([uu,vv],1).astype('f4')).reshape(-1,2).round(1).tolist())
    if not R:return n,None
    a=np.vstack([np.array(r) for r in R]);x0,y0=np.maximum(a.min(0)-6,0);x1,y1=np.minimum(a.max(0)+6,[c.w,c.h]);return n,dict(box=[float(x0),float(y0),float(x1),float(y1)],hull=R,seen=int(see.sum()),px=round(float(c.f/np.median(d[see])),1))
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as p:A=dict(p.map(one,[n for n in PL if n not in('lawn',)],chunksize=1))
    A={k:v for k,v in A.items() if v};json.dump(A,open('sups.json','w'))
    for k,v in A.items():print(k,PL[k]['w'],PL[k]['h'],'window',[round(x) for x in v['box']],'towers',len(v['hull']),'points seen',v['seen'],v['px'],'px/m')
    print(len(A),'photographs')
