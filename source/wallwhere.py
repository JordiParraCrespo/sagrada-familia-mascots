# in which photographs the wall bays show, and which parts of the pictures to take again
import sys;sys.path.insert(0,'.')
from heal import *
import walls,math,multiprocessing as mp
from church2 import plane_map
B=walls.bays();R=[]
for b in B:
    o,yaw,w,h,g,lz,mat,_,grp=b;pm=plane_map(o,yaw);ht=h+(6.5 if g else 0);pad=.75 if grp in('apse','apse2') else .4;s=np.linspace(-w/2+.1,w/2-.1,17);z=np.linspace(.3,ht-.3,41);X,Z=np.meshgrid(s,z,indexing='ij')
    if g:k=(Z<h)|(np.abs(X)<w/2*(1-(Z-h)/6.5));X,Z=X[k],Z[k]
    X,Z=X.ravel(),Z.ravel();P=pm(X,Z,np.full(X.shape,.35));c=np.array([pm(np.array(a),np.array(zz),np.array(d)) for a in(-w/2-pad,w/2+pad) for zz in(0.,h+.3) for d in(-1.4,1.95)]+([pm(np.array(a),np.array(ht+.3),np.array(d)) for a in(-.4,.4) for d in(-1.4,1.95)] if g else []));n=np.array([math.sin(yaw),-math.cos(yaw),0.]);R.append((P,c,n,grp))
for y,yaw in((-27.7,0.),(27.7,math.pi)): # the gables of the transept
    pm=plane_map((0,y,0),yaw);X,Z=np.meshgrid(np.linspace(-18.5,18.5,75),np.linspace(40,53,27),indexing='ij');k=Z<53.4-.75*np.abs(X);X,Z=X[k],Z[k];c=np.array([pm(np.array(a),np.array(z),np.array(d)) for a,z in((-20.4,39.2),(20.4,39.2),(0,54.4)) for d in(-.8,1.4)]);R.append((pm(X,Z,np.full(X.shape,.3)),c,np.array([math.sin(yaw),-math.cos(yaw),0.]),'end'))
def one(n):
    if not os.path.exists('p_%s.exr'%n):return n,None
    c=Cam(**PL[n]);D=None;H=[];X=[];px=[];seen=0
    for P,k,nn,grp in R:
        front=((c.p-P)*nn).sum(1)>0
        if not front.any():continue
        u,v,d=c.proj(P);i=front&(d>max(c.near,.1))&(u>=0)&(u<c.w-1)&(v>=0)&(v<c.h-1)
        if i.sum()<2:continue
        if D is None:D=read('p_%s.exr'%n)[1]
        q=np.where(i)[0];q=q[D[v[q].astype(int),u[q].astype(int)]>d[q]-(3.2 if grp!='end' else 1.6)]
        if len(q)<4:continue
        uu,vv,dd=c.proj(k)
        if (dd<.5).any():continue
        x0,y0,x1,y1=u[q].min(),v[q].min(),u[q].max(),v[q].max();s=float(c.f/np.median(d[q]));m=max(5,1.1*s);X.append([max(0,x0-m),max(0,y0-m),min(c.w,x1+m),min(c.h,y1+m)]);H.append(cv2.convexHull(np.stack([uu,vv],1).astype('f4')).reshape(-1,2).round(1).tolist());px.append(s);seen+=len(q)
    if not X:return n,None
    X=[list(map(float,x)) for x in X];A=lambda x:(x[2]-x[0])*(x[3]-x[1]);over=9e4 # one more part costs as much as so many points of the picture
    J=lambda a,b:[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
    while len(X)>1:
        g=[(A(J(a,b))-A(a)-A(b)-over,i,j) for i,a in enumerate(X) for j,b in enumerate(X) if i<j];e=min(g)
        if e[0]>0:break
        a,b=X[e[1]],X[e[2]];X=[x for k,x in enumerate(X) if k not in e[1:]]+[J(a,b)]
    return n,dict(boxes=X,hull=H,px=round(float(np.median(px)),1),seen=seen,area=sum(map(A,X)))
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as p:Q=dict(p.map(one,[n for n in PL if n!='lawn'],chunksize=1))
    Q={k:v for k,v in Q.items() if v}
    if os.path.exists('wallw.first.json'): # these were taken before the gables were closed: only those are missing
        F=json.load(open('wallw.first.json'));keep=list(R)
        for n in('facade','hero'):
            R[:]=[r for r in keep if r[3]=='end'];e=one(n)[1];R[:]=keep;Q[n]['boxes']=F[n]['boxes']+(e['boxes'] if e else [])
    json.dump(Q,open('wallw.json','w'));tot=0
    for k,v in sorted(Q.items(),key=lambda q:-q[1]['area']*(PL[q[0]].get('spp',42))):s=PL[k].get('spp',42);tot+=v['area']*s;print(k.ljust(9),PL[k]['w'],'x',PL[k]['h'],'spp',s,'final' if PL[k].get('final') else '','parts',[[round(x) for x in b] for b in v['boxes']],'share %.2f'%(v['area']/PL[k]['w']/PL[k]['h']),v['px'],'px/m bays',len(v['hull']))
    print(len(Q),'photographs,',round(tot/1e6),'million samples at most')
