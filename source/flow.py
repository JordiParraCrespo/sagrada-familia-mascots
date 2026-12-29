"""moving traffic: which streets have it, and what may not stand on them.  flow.clear() in the scene hides the cars, scooters and walkers that stand in the driving lanes; flow.zones() is where they stood, for the photographs taken before that.  With the marker file flow.on"""
import os,re,math,pickle,numpy as np
D_='./';P=133.;X0=-20.;HALF=2.95 # half the width of the two driving lanes; parked cars stand further out
CLOSED={('y',-1)} # y=-66.5: the building site has fenced it off
def on():return os.path.exists(D_+'flow.on')
def walks():return os.path.exists(D_+'walk.on')
def walker(k,x,y):
    """somebody who walks round the pond or on the pavement of one of the 18 house blocks next to the church: the page lets people walk there (walkers.py), so nobody may stand there in mid-stride"""
    if k not in('walk','walk2','child'):return False
    i,j=round((x-X0)/P),round(y/P)
    if (i,j)==(0,0) or i*i+j*j>5:return False
    return (i,j)!=(0,1) or max(abs(x-X0-i*P),abs(y-j*P))>57 # in the square behind the church only those on its pavement
def lanes(x,y):
    """is the place in the driving lanes of a street that has traffic?"""
    x,y=np.asarray(x,float),np.asarray(y,float);i=np.floor((x-X0)/P);dx=x-X0-(i+.5)*P;j=np.floor(y/P);dy=y-(j+.5)*P;a=np.abs(dx)<HALF;b=np.abs(dy)<HALF
    for k,n in CLOSED:
        if k=='y':b=b&(j!=n)
        else:a=a&(i!=n)
    return a|b
def blockcar(c):
    """a car of a house block (kind, colour, x, y, angle in the block's own frame) that does not stand at the kerb"""
    return max(abs(c[2]),abs(c[3]))>63.9
def split():
    """people, scooters and cars of folk.py that are in the way: three lists of True and False"""
    import folk
    H,S,A,Bk,C=folk.crowd();return A,Bk,C,lanes([a[2] for a in A],[a[3] for a in A])|(walks()&np.array([walker(a[0],a[2],a[3]) for a in A])),lanes([b[2] for b in Bk],[b[3] for b in Bk]),lanes([c[1] for c in C],[c[2] for c in C])
def clear(back=False):
    import bpy
    n={}
    for o in bpy.data.collections['folk'].objects:
        p=o.matrix_world.translation;q=re.search('folk_?([a-z]*)',o.data.name if o.data else o.instance_collection.name if o.instance_collection else o.name);who=q.group(1) if q else '' # one of walk child stand photo hips phone, or a kind of vehicle
        if lanes(p.x,p.y) or walks() and walker(who,p.x,p.y):
            k=who or 'other';n[k]=n.get(k,0)+1
            if o.hide_render!=(not back):o.hide_render=not back
    m=0
    for i in range(7):
        for o in bpy.data.collections['_src_blkN%d'%i].objects:
            p=o.matrix_world.translation if o.matrix_world.translation.length>1 else o.matrix_basis.translation
            if o.name.startswith('car4') and max(abs(p.x),abs(p.y))>63.9:o.hide_render=not back;m+=1
    print('out of the driving lanes' if not back else 'back again',n,'and in the house blocks',m)
BEFORE='crownX crown crown2 crown3 crown4 crown5 crown6 crown7 crown8 crownU1 crownU2 crownU3 crownU4 crownB1 crownB2 crownB3 crownB4 crownD1 crownD2 crownD3 crownD4 crownP aerialX aerial ring0 ring1 ring2 ring3 ring4 ring5 ring6 ring7 cityU1 cityU2'.split() # the photographs that still show what has been taken away
WALKS='cityU3 cityU4 cityU5 cityP'.split() # and these, taken after the lanes had been cleared, still show the people who walked
BEFORE=[n for n in BEFORE if not (os.path.exists(D_+'keepK/%s.big'%n) and os.path.exists(D_+'keepG2/plates/.p_%s.exr.done'%n))] # but not those taken again since
def shows(n):return on() and (n in BEFORE or walks() and n in WALKS)
def gone(only=False):
    """everything taken away: x, y, angle of its length, half length, half width, height.  only=True: just the people who walked, without those in the lanes"""
    import cars3,cars4
    A,Bk,C,a,b,c=split();Q=[];S=lambda k:cars4.S_['sedan' if k=='taxi' else k];size=lambda k:(S(k)['L']/2+.05,S(k)['W']/2+.14,max(z for _,z in S(k)['roof'])+(.14 if k=='taxi' else .04))
    Q+=[(p[2],p[3],p[5],.40,.40,1.35 if p[0]=='child' else 1.9) for p,w in zip(A,a) if w]+[(p[2],p[3],p[5],.95,.95,1.8 if p[0] else 1.3) for p,w in zip(Bk,b) if w]
    Q+=[(p[1],p[2],p[4])+((6.15,1.42,3.3) if p[0]<45 else size(cars3.NEW[p[0]%len(cars3.NEW)])) for p,w in zip(C,c) if w]
    if only:return [(p[2],p[3],p[5],.40,.40,1.35 if p[0]=='child' else 1.9) for p in A if walks() and walker(p[0],p[2],p[3]) and not lanes(p[2],p[3])]
    L=pickle.load(open(D_+'cars4at.pkl','rb'))
    for k,v,x,y,t in pickle.load(open(D_+'g_city_layout.pkl','rb')):
        if k!='N':continue
        q=t*math.pi/2;co,si=math.cos(q),math.sin(q)
        for r in L[v]:
            if blockcar(r):Q.append((x+co*r[2]-si*r[3],y+si*r[2]+co*r[3],r[4]+q)+size(cars4.choose(r[0],r[1],r[2],r[3])[0]))
    return Q
MAPS={};BOX=(-20.,0.,560.,.25)
def maps(only=False):
    """from above, 25 cm to a pixel: how high what stood there was (in 5 cm), and the road darkened by it"""
    if only in MAPS:return MAPS[only]
    import cv2
    LR=np.load(D_+'litroad.npy').astype('f4') if os.path.exists(D_+'litroad.npy') else None # brightness of the roads (litmap.py): only where the sun gets down to them is there a shadow to take away
    def lit(x,y):
        if LR is None:return True
        i,j=int((y+512)*2),int((x+512)*2);w=LR[max(i-10,0):max(i+10,0),max(j-10,0):max(j+10,0)];w=w[w>0];return len(w)>20 and (w>.09).mean()>.12
    cx,cy,h,st=BOX;n=int(2*h/st);T=np.zeros((n,n),'u1');G=np.zeros((n,n),'u1');sun=np.array([.70,-.63,.33]);sun/=np.linalg.norm(sun);f=lambda V:np.round(((np.asarray(V)-[cx-h,cy-h])/st)*16).astype('i4')
    for x,y,a,l,w,z in sorted(gone(only),key=lambda q:q[5]):
        c,s=math.cos(a),math.sin(a);R=lambda g:np.array([[x+c*u-s*v,y+s*u+c*v] for u,v in((l+g,w+g),(-l-g,w+g),(-l-g,-w-g),(l+g,-w-g))]);cv2.fillConvexPoly(T,f(R(.12)),int(round(z/.05)),shift=4)
        q=R(.75);sh=np.vstack([q,q-sun[:2]/sun[2]*z]);lit(x,y) and cv2.fillConvexPoly(G,cv2.convexHull(f(sh)),1,shift=4);cv2.fillConvexPoly(G,f(R(.95)),2,shift=4)
    y,x=np.mgrid[0:n,0:n].astype('f4')*st;x+=cx-h;y+=cy-h;road=lambda q,o:np.abs(q-o-(np.floor((q-o)/P)+.5)*P)<5.;r=road(x,X0)|road(y,0.);G=((G==2)|((G==1)&r)).astype('u1');MAPS[only]=[T,G];return MAPS[only]
def seen(c,D,n='aerial'):
    """the pixels of a photograph (camera, distance of the page's own model there) in which something shows that has been taken away: the ray is followed back up to 3.3 m above the street"""
    T,G=maps(n not in BEFORE);cx,cy,h,st=BOX;n=len(T);d=c.rays().astype('f4');ok=np.isfinite(D)&(d[...,2]<-.02);d=np.where(ok[...,None],d,np.float32([0,0,-1]));Q=c.p.astype('f4')+d*np.where(ok,D,0)[...,None];ok&=(Q[...,2]<3.3)&(np.abs(Q[...,0]-cx)<h+40)&(np.abs(Q[...,1]-cy)<h+40);hit=np.zeros(D.shape,bool);y,x=np.where(ok);q=Q[y,x];e=d[y,x];e=e[:,:2]/-e[:,2:]
    def at(M,p):i=np.floor((p-[cx-h,cy-h])/st).astype(int);k=((i>=0)&(i<n)).all(1);i=i.clip(0,n-1);return np.where(k,M[i[:,1],i[:,0]],0)
    m=(at(G,q[:,:2])>0)&(q[:,2]<.4)
    for z in np.arange(.05,3.3,.25):up=np.maximum(z-q[:,2],0);m|=at(T,q[:,:2]-e*up[:,None])*.05>=np.maximum(z,q[:,2])-.03
    hit[y,x]=m;return hit
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    A,Bk,C,a,b,c=split();print('people',len(A),'in the way',int(a.sum()),'scooters',len(Bk),int(b.sum()),'cars',len(C),int(c.sum()),'of them buses',sum(1 for q,w in zip(C,c) if w and q[0]<45))
    L=pickle.load(open(D_+'cars4at.pkl','rb'));print('cars of the blocks',{i:(len(v),sum(blockcar(q) for q in v)) for i,v in L.items()})
    left=[q for q,w in zip(C,c) if not w];print('cars that stay',len(left),[(round(q[1]),round(q[2])) for q in left][:12])
