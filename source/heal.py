# turns a render into a projectable photograph: masks what the light geometry does not contain and repairs small gaps from the same surface
import cv2,numpy as np,numba as nb,sys,json,math,pickle,time,os,felt,patina,posters,cladding
from rays import *
import re
from pdefs import PL
import asis,flow
from tone import tone
import OpenEXR
from PIL import Image
EXP=.55
OUT=os.environ.get('HEAL_OUT','web/out')
WORN=1. # how much weather the stone and the paint have seen
def read(f):
    F=OpenEXR.File(f,separate_channels=False);r={}
    for p in F.parts:
        for k,c in p.channels.items():r[k.replace('ViewLayer.','')]=c.pixels
    z=r.get('Depth.Z',r.get('Depth'));L=r['Combined'][...,:3].astype('f4');z=np.array(z,'f4').reshape(L.shape[:2])
    for k in(-1,-2): # the renderer leaves out a last row that is cut by the edge
        if not np.nanmax(L[k])>0 and np.nanmax(L[k-1])>0:L[k:]=L[k-1];z[k:]=z[k-1]
    return L,z
HAT=[None];LOOK=[None];THIN=['steelY','steelR','steelB','steelW','steelBl','steelK','galv','plank','timber','cable','rope','barrier','lamp','flag'];KIND={};MAT={};FLAT=[None];GLAZE=[None];GLOSS=[None];YARD=[None];MOVES=[] # MOVES: which faces belong to something that moves in the page
RUNNER=[None];SLING=[None];LION=[None];LOGS=[None]
def webscene(R_=6000,trees=False):
    import web7;MOVES.clear()
    ms=[];gl=[]
    for n in('stone','crew'):
        z=dict(np.load('web/b_%s.npz'%n))
        if n=='stone' and os.environ.get('FOLK'): # people and traffic, which only the pictures from high above show
            f=np.load('web/b_folk.npz');z=dict(T=np.vstack([z['T'],f['T']+len(z['V'])]),V=np.vstack([z['V'],f['V']]),M=np.concatenate([z['M'],np.full(len(f['V']),'folk',z['M'].dtype)]))
        if n=='stone' and os.environ.get('BARE'):z['T']=z['T'][~np.char.startswith(z['M'][z['T'][:,0]].astype('U20'),'cl_')] # these pictures were taken before the scaffolds filled up
        if n=='crew' and os.path.exists('cross.on'): # ropes and posts of the rail on the great cross, which the page draws as thin bars
            import crossnew;(e_,t_,_,b_,_,_),_=crossnew.railparts();z=dict(T=np.vstack([z['T'],t_+len(z['V'])]),V=np.vstack([z['V'],e_]).astype(z['V'].dtype),M=np.concatenate([z['M'],np.full(len(e_),'galv',z['M'].dtype)]),B=np.r_[z['B'],b_.astype(z['B'].dtype)])
        ms.append((z['V'],z['T']));m=z['M'][z['T'][:,0]]
        if n=='crew':
            HAT[0]=np.char.startswith(m.astype('U'),'hat');e_=z['V'][z['T']];n_=np.cross(e_[:,1]-e_[:,0],e_[:,2]-e_[:,0]);HAT[1:]=[n_[:,2]<-.3*np.linalg.norm(n_,axis=1)] # its underside, too
            u_=np.unique(m);k_={q:i+2 for i,q in enumerate(u_.tolist())};k_.update(felt=1,hivis=1,hiviso=1,eye=1,leather=1);LOOK[0]=np.array([k_[q] for q in m.tolist()],np.uint8)
        if n=='crew':SLING[0]=m=='cable'
        if n=='stone':YARD[0]=yardfaces(z)
        if n=='stone':RUNNER[0]=m=='cr_runner'
        if n=='stone':LOGS[0]=m=='logs'
        if n=='stone':e_=z['V'][z['T']].mean(1);LION[0]=(m=='lion')|((m=='stonenew')&(np.abs(e_-np.array([-4.89,-57.53,1.2]))<[.76,.60,.52]).all(1))
        if n=='stone':GLAZE[0]=np.isin(m,('cr_glaze','cr_inox','cr_back','cr_galv')).astype('u1')+2*np.isin(m,('cr_pane','cr_hole')).astype('u1')
        gl.append(np.isin(m,('steelB','steelR','steelY')));GLOSS[0]=np.concatenate(gl)
        MOVES.append(z['B'][z['T'][:,0]]>0 if n=='crew' else np.zeros(len(m),bool));MAT[n]=patina.names(m)*(patina.names(m)==12) if n=='crew' else patina.names(m);KIND[n]=np.ones(len(m),'u1') if n=='crew' else (np.isin(m,THIN)|np.char.startswith(m.astype('U20'),'cl_'))+2*(m=='bronze').astype('u1')
    R,_=pickle.load(open('web/r_city.pkl','rb'));lay=pickle.load(open('g_city_layout.pkl','rb'))
    for b in R['static']:
        if b[0]!='asphalt':ms.append((b[1],b[2]))
    F={k:np.concatenate([np.full(len(b[2]),b[0][:4]=='car4') for b in v]) for k,v in R.items() if k!='static'};CARF[:]=[np.zeros(sum(len(m[1]) for m in ms),bool)]
    B={k:(np.vstack([b[1] for b in v]),np.vstack([b[2]+o for b,o in zip(v,np.r_[0,np.cumsum([len(b[1]) for b in v])[:-1]])])) for k,v in R.items() if k!='static'}
    for(k,v,x,y,t) in lay:
        if math.hypot(x+20,y)<R_:c,s=math.cos(t*math.pi/2),math.sin(t*math.pi/2);M=np.array([[c,-s,0],[s,c,0],[0,0,1]]);b=B['blk%s%d'%(k,v)];ms.append((b[0]@M.T+[x,y,0],b[1]));CARF.append(F['blk%s%d'%(k,v)])
    S,V,T=scene(ms);e=V[T];x,y=e[:,1]-e[:,0],e[:,2]-e[:,0];l=np.maximum(np.maximum((x*x).sum(1),(y*y).sum(1)),((x-y)**2).sum(1))**.5
    FLAT[0]=(np.linalg.norm(np.cross(x,y),axis=1)>.45*l).astype('u1') # large even faces: ground, walls, roofs, hoarding. On the others, all of them carved or round, the direction of a single face says little
    return S
def yardfaces(z):
    """the ground behind the church and all that stands on it since court.py (1), as far as it is not scaffolding"""
    m=np.char.startswith(z['M'][z['T'][:,0]].astype('U20'),'cl_');i=np.nonzero(m)[0];p=z['V'][z['T'][i]].mean(1);x,y,h=p.T
    m[i]=(h<13.5)&(((y>34.3)&(x>-92))|((x<-22)&(y>23.8))|((x<-80.3)&(y>-21))|((x>22)&(y>21.5)))&(y<74);return m
def yard(pr):
    q=np.r_[YARD[0],False];return q[np.where((pr>=0)&(pr<len(q)-1),pr,len(q)-1)]
def facing(S,c,Dw,pr):
    # where every pixel lies, which way its face points, and whether that face is one of the large even ones (plus 2 on plush, 4 on what the mascots wear and hold)
    d=c.rays().reshape(-1,3);N=np.empty_like(d)
    for i in range(0,len(d),400000):N[i:i+400000]=S.run(np.repeat(c.p[None].astype('f4'),len(d[i:i+400000]),0)+d[i:i+400000]*np.float32(c.near),d[i:i+400000],output=1)['Ng']
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-20;h=Dw.shape;return (c.p.astype('f4')+d*np.where(np.isfinite(Dw),Dw,1e5).reshape(-1,1).astype('f4')).reshape(h+(3,)),N.reshape(h+(3,)),FLAT[0][pr.clip(0)]*(pr>=0).astype('u1')+np.where((pr>=len(KIND['stone']))&(pr<len(KIND['stone'])+len(KIND['crew'])),np.where(mats(pr)==12,2,4),0).astype('u1')
@nb.njit(parallel=True,cache=True)
def masks(Dt,Dw,k,up,dz,al):
    h,w=Dw.shape;ok=np.zeros((h,w),np.uint8);eg=np.zeros((h,w),np.uint8)
    for y in nb.prange(h):
        for x in range(w):
            d=Dw[y,x]
            if not np.isfinite(d):continue
            lo=d;hi=d
            for j in range(max(0,y-1),min(h,y+2)):
                for i in range(max(0,x-1),min(w,x+2)):
                    q=Dw[j,i];q=q if np.isfinite(q) else 1e6;lo=min(lo,q);hi=max(hi,q)
            sl=min(hi-d,d-lo);t=(.12+.006*d+2.*min(hi-lo,.02*d))*k
            if hi-lo>.06*d+.4:eg[y,x]=1
            if abs(Dt[y,x]-d)<t or(al[y,x]>0 and 0<d-Dt[y,x]<al[y,x]) or(up[y,x] and abs(d-Dt[y,x])*dz[y,x]<.32):ok[y,x]=1 # on the ground it is height that counts: blades of grass belong to the lawn
            elif Dt[y,x]<d-max(.5+.02*d,al[y,x]+.2):eg[y,x]=2 # something stands in front that the model does not have: a tree, a branch
    fr=eg==2
    for y in nb.prange(h):
        for x in range(w):
            if fr[y,x]:continue
            for j in range(max(0,y-2),min(h,y+3)):
                for i in range(max(0,x-2),min(w,x+3)):
                    if fr[j,i]:ok[y,x]=0
    return ok,eg
@nb.njit(cache=True,inline='always')
def same(P,N,F,y,x,j,i,d):
    # a wall is not repaired with the colour of the street at its foot, nor a roof with that of the wall below, however little their distance differs from far away
    # nor plush with the colour of the vest, the hat or the eye it touches
    if F[y,x]>>1!=F[j,i]>>1:return False
    a=F[y,x]&1;b=F[j,i]&1
    if not(a or b):return True
    if abs(N[y,x,0]*N[j,i,0]+N[y,x,1]*N[j,i,1]+N[y,x,2]*N[j,i,2])<.6:return False
    return not(a and b) or abs(N[y,x,0]*(P[j,i,0]-P[y,x,0])+N[y,x,1]*(P[j,i,1]-P[y,x,1])+N[y,x,2]*(P[j,i,2]-P[y,x,2]))<.12+.0008*d
@nb.njit(parallel=True,cache=True)
def fill(C,ok,D,it,P,N,F):
    h,w=D.shape;C=C.copy();cf=ok.astype(np.float32);st=ok.copy()
    for n in range(it):
        s2=st.copy();C2=C.copy();ch=0
        for y in nb.prange(h):
            for x in range(w):
                if st[y,x] or not np.isfinite(D[y,x]):continue
                a=0.;r=0.;g=0.;b=0.;d=D[y,x]
                for j in range(max(0,y-1),min(h,y+2)):
                    for i in range(max(0,x-1),min(w,x+2)):
                        if st[j,i] and abs(D[j,i]-d)<.012*d+.08 and same(P,N,F,y,x,j,i,d):q=1. if (i==x or j==y) else .7;a+=q;r+=q*C[j,i,0];g+=q*C[j,i,1];b+=q*C[j,i,2]
                if a>0:C2[y,x,0]=r/a;C2[y,x,1]=g/a;C2[y,x,2]=b/a;s2[y,x]=1;cf[y,x]=.95*(1.-(n+1)/(it+2.))**1.5
        C=C2;st=s2
    return C,cf
@nb.njit(parallel=True,cache=True)
def even(C,todo,D,P,N,F,it):
    # what fill() draws outward from the edge of a gap looks like cut paper: on large even faces it is levelled out, each pixel from its neighbours on the same face
    h,w=D.shape;a=C.copy();b=C.copy();m=((todo>0)&((F&1)>0))
    for n in range(it):
        for y in nb.prange(h):
            for x in range(w):
                if not m[y,x]:continue
                d=D[y,x];q=0.;r=0.;g=0.;v=0.
                for j in range(max(0,y-2),min(h,y+3),2 if n%2 else 1):
                    for i in range(max(0,x-2),min(w,x+3),2 if n%2 else 1):
                        if np.isfinite(D[j,i]) and abs(D[j,i]-d)<.02*d+.08 and same(P,N,F,y,x,j,i,d):q+=1.;r+=a[j,i,0];g+=a[j,i,1];v+=a[j,i,2]
                if q>0:b[y,x,0]=r/q;b[y,x,1]=g/q;b[y,x,2]=v/q
        a,b=b,a
        for y in nb.prange(h):
            for x in range(w):
                if m[y,x]:b[y,x]=a[y,x]
    return a
def rim(Dw,near=0):
    # surfaces right next to the outline of something much nearer: their colour is mixed with it, and leaves a ghost when the viewer moves
    D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4');return np.isfinite(Dw)&(cv2.erode(D,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5+4*near,)*2))<(.9 if near else .7)*D)
def corners(S,c):
    # four more rays through every pixel, near its corners: distance and what they meet
    x,y=c.cx,c.cy;R=[]
    for a,b in((-.35,-.35),(.35,-.35),(-.35,.35),(.35,.35)):c.cx=x+a;c.cy=y+b;R.append(depth(S,c,prim=True))
    c.cx,c.cy=x,y;return R
def slit(S,c,Dw,R=None):
    # far things seen through narrow gaps, as between the planks of a scaffold, down to cracks thinner than a pixel: what is behind them
    # has the colour of what frames them
    D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4')
    for q,_ in(R or corners(S,c)):D=np.maximum(D,np.where(np.isfinite(q),q,1e6).astype('f4'))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(4.5*Dw.shape[1]/1500)*2+1,)*2);return cv2.dilate((cv2.dilate(cv2.erode(D,k),k)<.8*D).astype('u1'),np.ones((3,3),'u1'))>0
CARF=[]
def cars(pr):
    f=np.concatenate(CARF+[np.zeros(1,bool)]);return cv2.dilate(f[np.where((pr>=0)&(pr<len(f)-1),pr,len(f)-1)].astype('u1'),np.ones((9,9),'u1'))>0
TURNF=[]
COURT=set(open('court.txt').read().split()) if os.path.exists('court.txt') else set() # taken since the ground behind the church was paved and stocked
FRESH=set(open('fresh.txt').read().split()) if os.path.exists('fresh.txt') else set() # taken since the crew turned, the cars changed and the yard was stocked
def gaps(C,pr,Dw,c):
    """joints and corners between the glazed pieces of the great cross, where the eye looks into the hollow inside: pitch black there reads as a hole in a model. A real joint has a back, which is grey"""
    if GLAZE[0] is None:return C
    g=np.zeros(pr.shape,'u1');i=(pr>=0)&(pr<len(GLAZE[0]));g[i]=GLAZE[0][pr[i]];y,x=np.nonzero(g==1)
    if len(y)<200:return C
    k=c.w/3071;m=int(30*k)+4;a,b,d,e=max(0,y.min()-m),min(c.h,y.max()+m),max(0,x.min()-m),min(c.w,x.max()+m);P=C[a:b,d:e];g=g[a:b,d:e];D=np.where(np.isfinite(Dw[a:b,d:e]),Dw[a:b,d:e],0).astype('f4');l=P@np.array([.3,.59,.11],'f4')
    o=lambda n:np.ones((2*max(1,int(round(n*k)))+1,)*2,'u1');q=((g==1)&(l>.12)).astype('f4');s_=max(1.5,13*k);w=np.maximum(cv2.GaussianBlur(q,(0,0),s_),1e-5);R=cv2.GaussianBlur(P*q[...,None],(0,0),s_)/w[...,None];z=cv2.GaussianBlur(D*q,(0,0),s_)/w
    near=(cv2.morphologyEx((g==1).astype('u1'),cv2.MORPH_CLOSE,o(5))>0)&(w>.04)&(abs(D-z)<2.5)&(cv2.dilate((g==2).astype('u1'),o(1.5))==0);f=cv2.GaussianBlur(near.astype('f4'),(0,0),.7)[...,None];N=np.maximum(P,.40*R);C=C.copy();C[a:b,d:e]=P+(N-P)*f;return C
def turnedaway(pr):
    import turned
    if not TURNF:z=np.load('web/b_crew.npz');b=z['B'][z['T'][:,0]].astype(int);TURNF.append(np.isin(np.where(b>3,(b-4)//8,-1),list(turned.table()) or [-9]))
    j=pr-len(KIND['stone']);ok=(j>=0)&(j<len(TURNF[0]));return cv2.dilate((ok&TURNF[0][np.where(ok,j,0)]).astype('u1'),np.ones((5,5),'u1'))>0
def kinds(pr):
    kd=np.r_[KIND['stone'],KIND['crew'],np.uint8(0)];return kd[np.where((pr>=0)&(pr<len(kd)-1),pr,len(kd)-1)]
def mats(pr): # what the weathering needs to know about every pixel
    kd=np.r_[MAT['stone'],MAT['crew'],np.uint8(0)];return kd[np.where((pr>=0)&(pr<len(kd)-1),pr,len(kd)-1)]
def things(Dw,kind,R):
    # how far away the nearest tube, plank or mascot is in every pixel, even one that covers only a part of it
    t=np.where(kind==1,Dw,1e6).astype('f4')
    for q,p in R:t=np.minimum(t,np.where(kinds(p)==1,q,1e6).astype('f4'))
    return t
def far(Dt,Dw):
    # so far away that a wrong distance does not show: walking 40 m sideways moves such a spot by less than 3 pixels, or 6 where the light model has no houses any more
    a=np.where(np.isfinite(Dw),Dw,1e9);b=np.where(np.isfinite(Dt),Dt,1e9);return (a>700)&(b>700)&(a<3e4)&(b<3e4)&(np.abs(1/a-1/b)<np.where(np.minimum(a,b)>3000,9e-5,4.5e-5))
def beyond(Dw):
    # the far side of an outline, two pixels wide: sharpening and noise removal carry the colour of the nearer thing that far
    # nearby even small steps count, as from a sleeve to the coat behind it; a slope rises on one side as much as it falls on the other
    D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4');k=np.ones((5,5),np.uint8);step=D-cv2.erode(D,k);back=np.minimum(cv2.dilate(D,k),1e5)-D;t=np.clip((D-40)/40,0,1);return np.isfinite(Dw)&(step>(1-t)*(.012*D+.06)+t*(.06*D+.4))&(step>3*np.maximum(back,0))
def aside(Dw,kind,near):
    # whatever lies behind a tube, a plank or a mascot and right beside it: rough walls have such steps of their own, so here it is the material that tells
    D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4');near=cv2.erode(near,np.ones((3,3),np.uint8));return np.isfinite(Dw)&(kind!=1)&(near<1e5)&(D-near>.012*D+.06)
def mesh(Dw,kind,near,c):
    # walls right beside scaffold tubes so far away that a tube is thinner than a pixel and a half: such pixels have some of its colour
    D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4');q=cv2.erode(near,np.ones((3,3),np.uint8));return np.isfinite(Dw)&(kind!=1)&(q<1e5)&(D-q>.3)&(q>.03*c.f)
@nb.njit(parallel=True,cache=True)
def middling(C,src,D,to,r):
    # the middling one, by brightness, of the clean pixels round about on the same surface: a stray tube among them does no harm
    h,w=D.shape;O=C.copy();got=np.zeros((h,w),np.uint8)
    for y in nb.prange(h):
        L=np.empty((2*r+1)**2,np.float32);I=np.empty((2*r+1)**2,np.int64)
        for x in range(w):
            if not to[y,x]:continue
            n=0;d=D[y,x]
            for j in range(max(0,y-r),min(h,y+r+1)):
                for i in range(max(0,x-r),min(w,x+r+1)):
                    if src[j,i] and abs(D[j,i]-d)<.012*d+.15:L[n]=C[j,i,0]+C[j,i,1]+C[j,i,2];I[n]=j*w+i;n+=1
            if n<5:continue
            k=I[np.argsort(L[:n])[n//2]];O[y,x]=C[k//w,k%w];got[y,x]=1
    return O,got
def calm(C,door):
    # the leaves on the bronze doors stand out like camouflage in the deep shade of the porches: softer, and closer to one bronze
    if door.sum()<50:return C
    w=door.astype('f4');b=lambda q,s:cv2.GaussianBlur(q,(0,0),s);m=b(C*w[...,None],14)/np.maximum(b(w,14),1e-3)[...,None];l=C.mean(2,keepdims=True);k=m.mean(2,keepdims=True);hue=.55*m/np.maximum(k,1e-3)+.45*np.array([1.18,1.,.78],'f4');new=(k+(l-k)*.5)*(hue+.25*(C/np.maximum(l,1e-3)-m/np.maximum(k,1e-3)).clip(-1,1));return np.where(door[...,None],new,C).clip(0,1).astype('f4')
def flat(Dw,c):
    # where the model shows level ground, and how steeply each ray falls
    d=c.rays().astype('f4');P=c.p+d*np.where(np.isfinite(Dw),Dw,1e5)[...,None];a=np.zeros_like(P);b=np.zeros_like(P);a[:,1:-1]=P[:,2:]-P[:,:-2];b[1:-1]=P[2:]-P[:-2];n=np.cross(a,b);n/=np.linalg.norm(n,axis=-1)[...,None]+1e-9
    return (np.isfinite(Dw)&(np.abs(n[...,2])>.93)&(P[...,2]<c.p[2]-.2)).astype(np.uint8),np.abs(d[...,2]).astype('f4')
def porch(Dw,pr,c,deep=1.5):
    # how far in front of a house wall, along the ray, its balconies, awnings and shutters may stand: they belong to the wall
    d=c.rays().astype('f4');P=c.p+d*np.where(np.isfinite(Dw),Dw,1e5)[...,None];a=np.zeros_like(P);b=np.zeros_like(P);a[:,1:-1]=P[:,2:]-P[:,:-2];b[1:-1]=P[2:]-P[:-2];n=np.cross(a,b);n/=np.linalg.norm(n,axis=-1)[...,None]+1e-9
    house=np.isfinite(Dw)&(pr>=len(KIND['stone'])+len(KIND['crew']))&(np.abs(n[...,2])<.3);f=np.abs((n*d).sum(-1))/np.linalg.norm(d,axis=-1);al=np.where(house,np.minimum(deep/np.maximum(f,.12),9.),0).astype('f4')
    return cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((3,3),'u1'))*(np.isfinite(Dw)&(pr>=len(KIND['stone'])+len(KIND['crew'])))
def lawn(Dw,c):
    # 1 where the model shows lawn: the grass of this photograph is only a sketch there, and the page draws better blades itself
    W=json.load(open('web/out/scene.json'))['lawn'];g=np.asarray(Image.open('web/out/lawn-map.png').convert('RGB'))[::-1,:,1].astype('f4')/255;P=c.p+c.rays().astype('f4')*np.where(np.isfinite(Dw),Dw,1e5)[...,None]
    u=(P[...,0]-W['x'][0])/(W['x'][1]-W['x'][0])*g.shape[1]-.5;v=(P[...,1]-W['y'][0])/(W['y'][1]-W['y'][0])*g.shape[0]-.5;l=cv2.remap(g,u.astype('f4'),v.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return np.clip((np.where(P[...,2]<.7,l,0)-.1)/.3,0,1)
def halo(Dw,pr,c):
    # beside a mascot, a tool or a rope the background carries its loose fibres and its soft edge. It moves in the page; there another photograph shows the background better
    from scipy.ndimage import distance_transform_edt as edt
    mv=np.concatenate(MOVES+[np.zeros(1,bool)]);m=mv[np.where((pr>=0)&(pr<len(mv)-1),pr,len(mv)-1)]&np.isfinite(Dw);D=np.where(np.isfinite(Dw),Dw,1e6).astype('f4');r=.031*c.f/np.maximum(D,.1);q=m&(r>=2.2)
    if not q.any():return np.zeros(Dw.shape,bool)
    d,i=edt(~q,return_indices=True);d=d.astype('f4');return (d<=np.minimum(r[i[0],i[1]]+.7,48))&~m&(D-D[i[0],i[1]]>.012*D+.06)&np.isfinite(Dw) # the longest fibres of the pile stand 3 cm out of what the light model takes for solid
def frayed(Dt,Dw,pr):
    # the photographed outline of a mascot, a hat or a tool where the light model reaches a little further out: such pixels already have some of the background's colour,
    # and must not be what the gap beyond them is filled with
    a,b=len(KIND['stone']),len(KIND['stone'])+len(KIND['crew']);own=(pr>=a)&(pr<b)&np.isfinite(Dw);T=np.where(np.isfinite(Dt),Dt,1e5).astype('f4');W=np.where(np.isfinite(Dw),Dw,1e5).astype('f4')
    edge=cv2.dilate(T,np.ones((5,5),'u1'))-T>.02*T+.06;model=cv2.dilate(W,np.ones((5,5),'u1'))-W>.02*W+.06
    return own&edge&~model
def source(n,src,c):
    # the very sharp picture taken from the same place, if there is one, made smaller; and into it the toys that were taken again close up from there
    x='p_%sX.exr'%n
    if src=='p' and os.path.exists(x):L,D=read(x);L,D=cv2.resize(L,(c.w,c.h),interpolation=cv2.INTER_AREA),cv2.resize(D,(c.w,c.h),interpolation=cv2.INTER_NEAREST_EXACT)
    else:L,D=read('%s_%s.exr'%('clean' if src=='p' and os.path.exists('clean_%s.exr'%n) else src,n))
    if src=='p':import closelay;L,D,felt.CLOSE=closelay.lay(L,D,n,c)
    return L,D
def soft_edges(K,C,Dw,R4=None,crew=None):
    """the repairs cut every outline hard, pixel by pixel. The photograph itself has soft ones: every edge pixel gets back its share of what lies on the other side, half of it at most, so that no ghost stays behind when the viewer moves. Close by only the nearer of the two gets it: on the further one it would be a line of dots as soon as the viewer steps aside"""
    D=np.where(np.isfinite(Dw),Dw,1e5).astype('f4');s=np.zeros(K.shape,'f4');w=np.zeros(D.shape,'f4')
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            if dy or dx:
                d=np.roll(D,(dy,dx),(0,1));o=(np.abs(d-D)>.008*np.minimum(d,D)+.03)&(d<9e4)&(D<9e4)&~((d<D)&(D<40));s+=np.roll(K,(dy,dx),(0,1))*o[...,None];w+=o
    e=w>0;F=s[e]/w[e,None];v=K[e]-F;l=(v*v).sum(1);a=((C[e]-F)*v).sum(1)/np.maximum(l,1e-5);a=np.where(l<.0009,1.,a).clip(.5,1.)
    if R4 is not None and crew.any(): # the edge of a brim, a paw, a cup or a handrail runs where the light model has it, not where the photograph does: there each pixel's share is what the model covers of it, or the edge would climb in steps
        m=crew[e];d=D[e];g=np.zeros(len(d),'f4')
        for z,_ in R4:g+=np.abs(np.where(np.isfinite(z),z,1e5)[e]-d)<=.008*d+.03
        a=np.where(m,np.minimum((1+g)/5,1.).clip(.45,1.),a)
    K[e]=F+v*a[:,None];return int((a<.98).sum())
def seams(K,pr,Dw,R4):
    """where a helmet, a mug, a tool or a boot touches plush the repairs follow the light model pixel by pixel, and the border climbs in steps. It gets as much of either side as the model shows of it in the pixel's four corners.
    (Vest, belt and eyes lie flat on the plush: there the photograph's own soft fringe is right. Where one side lies well behind the other, soft_edges has done it already)"""
    n=len(KIND['stone']);m=len(LOOK[0]);lab=lambda p:np.where((p>=n)&(p<n+m),LOOK[0][np.clip(p-n,0,m-1)],0).astype(np.uint8);L=lab(pr);D=np.where(np.isfinite(Dw),Dw,1e5).astype('f4');Q=[]
    for z,p in R4:l=lab(p);Q.append(np.where((l>0)&(L>0)&(l!=L)&(np.abs(np.where(np.isfinite(z),z,1e5)-D)<=.008*D+.03),l,0))
    e=np.zeros(L.shape,bool)
    for q in Q:e|=q>0
    y,x=np.nonzero(e)
    if not len(y):return 0
    h,w=L.shape;own=K[y,x].copy();out=own.copy();k=np.ones(len(y),'f4');nb=[(np.clip(y+a,0,h-1),np.clip(x+b,0,w-1)) for a in(-1,0,1) for b in(-1,0,1) if a or b]
    for q in Q:
        l=q[y,x];s=np.zeros_like(own);c=np.zeros(len(y),'f4')
        for u in nb:t=((L[u]==l)&(l>0)).astype('f4');s+=K[u]*t[:,None];c+=t
        out+=np.where((c>0)[:,None],s/np.maximum(c,1)[:,None],own)
    K[y,x]=out/5;return len(y)
def stray(C,pr,c):
    """a pixel or two beside a brim, a vest or an eye the photograph still shows those where the light model has plush already: they would end up as a line of dots on it"""
    ft=mats(pr)==12;k=max(2,int(round(3.5*c.w/2400)));e=lambda m,n:cv2.dilate(m.astype('u1'),np.ones((2*n+1,)*2,'u1'))>0;m=ft&e(~ft,k);r,g,b=C[...,0],C[...,1],C[...,2];odd=(r>.07)&~((g<.73*r)&(r-b>.24*r))
    # how far a pixel is on the way from the colour of the clean plush round about to that of the thing beside it
    hard=(kinds(pr)==1)&~ft;hard&=~e(~hard,1);C=C.astype('f4')
    def mean(q,s):
        q=q.astype('f4');w=cv2.GaussianBlur(q,(0,0),s);return cv2.GaussianBlur(C*q[...,None],(0,0),s)/np.maximum(w,1e-6)[...,None],w
    P,p=mean(ft&~m,2.5*k);B,h=mean(hard,1.5*k);v=B-P;l=(v*v).sum(2);t=((C-P)*v).sum(2)/np.maximum(l,1e-4)
    Y=np.array([.3,.59,.11],'f4');rim=(B@Y<.55*(P@Y))&~odd&(C@Y>.42*(P@Y)) # beside dark steel, a boot or a shadow the plush only gets darker towards its edge: that is its own rim, not the other thing. Painted over it looked like a sticker
    return m&(odd|((p>1e-4)&(h>1e-3)&(l>.01)&(t>.16)&~rim))
HOME=[a+b for a in('mason','facade','beam','crown') for b in('','X','P')]+['hero','heroC','aerial','aerialX','cityP'] # where a place of the page opens, on a small, a large and a tall screen
CREWF={}
def crewfaces(pr,Dw):
    """for every pixel: whose plush or things it shows, which part of it (0 body, 1-4 legs, 5 eyes, 6-7 arms), whether that is plush, and whether it lies flat on the plush and moves with it: vest, belt, eye"""
    if not CREWF:
        z=np.load('web/b_crew.npz');t=z['T'][:,0];b=z['B'][t].astype(np.int32);m=z['M'][t];CREWF.update(who=np.r_[np.where(b>3,(b-4)//8,-1),-1].astype(np.int16),part=np.r_[np.where(b>3,(b-4)%8,9),9].astype(np.int8),on=np.r_[np.isin(m,('hivis','hiviso','eye','leather')),False],felt=np.r_[m=='felt',False])
    j=pr-len(KIND['stone']);n=len(CREWF['who'])-1;j=np.where((j>=0)&(j<n)&np.isfinite(Dw),j,n);return {k:v[j] for k,v in CREWF.items()}
def worn(F,Dw,c):
    """plush right beside a vest, a belt or an eye of the same mascot: both move together, and the photograph is right there as it is, with its soft fringe and its shadow. The light model is much
    coarser: painted by its outlines a hem looked torn, and an eye like a sticker"""
    on=F['on']
    if not on.any():return on
    from scipy.ndimage import distance_transform_edt as edt
    y,x=np.nonzero(on);k=int(round(3.5*c.w/2400))+3;v=(slice(max(0,y.min()-k),y.max()+k+1),slice(max(0,x.min()-k),x.max()+k+1));o=on[v];w=F['who'][v];D=np.where(np.isfinite(Dw[v]),Dw[v],1e6);e,i=edt(~o,return_indices=True)
    M=np.zeros(Dw.shape,bool);M[v]=F['felt'][v]&(F['part'][v]==0)&(e<=k)&(w==w[i[0],i[1]])&(np.abs(D-D[i[0],i[1]])<.10);return M
def brims(C,pr,F,Dw,c):
    """the lowest row of pixels of a brim, where the photograph shows the shadow beneath it already: a dashed dark line on the white. Such pixels take their colour from the brim further in"""
    j=pr-len(KIND['stone']);h=(j>=0)&(j<len(HAT[0]));h&=(HAT[0]&~HAT[1])[np.where(h,j,0)] # its underside is dark in truth
    if not h.any():return h
    y,x=np.nonzero(h);k=max(1,int(round(2.2*c.w/2400)));q=8*k;v=(slice(max(0,y.min()-q),y.max()+q+1),slice(max(0,x.min()-q),x.max()+q+1));h_=h[v];P_=C[v].astype('f4');ft=F['felt'][v];e=lambda m,n:cv2.dilate(m.astype('u1'),np.ones((2*n+1,)*2,'u1'))>0;m=h_&e(ft,k)
    def mean(q,s):q=q.astype('f4');w=cv2.GaussianBlur(q,(0,0),s);return cv2.GaussianBlur(P_*q[...,None],(0,0),s)/np.maximum(w,1e-6)[...,None],w
    A,a=mean(h_&~m,1.6*k);B,b=mean(ft&e(h_,2*k),1.5*k);u=B-A;l=(u*u).sum(2);t=((P_-A)*u).sum(2)/np.maximum(l,1e-4);o=np.zeros(h.shape,bool);o[v]=m&(a>1e-4)&(b>1e-3)&(l>.02)&(t>.30);return o
def stripend(Dt,Dw,c):
    """the end of the protective strip on the great cross hung stiffly over the rim when these pictures were taken, like a torn flap. It ends on top of the arm since (runner.py)"""
    o=np.zeros(Dt.shape,bool);B=np.array([(x,y,z) for x in(6.28,6.47) for y in(-.56,.56) for z in(162.83,163.0)]);v=(B-c.p)@np.asarray(c.R).T
    if (v[:,2]<=.3).any() or v[:,2].min()>60:return o
    x=c.cx+c.f*v[:,0]/v[:,2];y=c.cy-c.f*v[:,1]/v[:,2];s=(slice(int(max(0,y.min()-3)),int(max(0,min(c.h,y.max()+4)))),slice(int(max(0,x.min()-3)),int(max(0,min(c.w,x.max()+4)))))
    if s[0].stop<=s[0].start or s[1].stop<=s[1].start:return o
    d=np.where(np.isfinite(Dt[s]),Dt[s],0.);P=c.p+c.rays()[s]*d[...,None];m=(P[...,0]>6.313)&(np.abs(P[...,1])<.53)&(P[...,2]>162.85)&(P[...,2]<163.0)&~(Dw[s]<Dt[s]-.02)
    o[s]=cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))>0;return o
def vestgap(K,F,Dw,c):
    """between a hanging vest and the plush there is a dark gap. The repairs, which follow the light model, left it in teeth: it stays dark, but with an even border"""
    on=F['on']&(Dw<9);ft=F['felt']&(Dw<9)
    if on.sum()<400:return 0
    s=c.w/2400;q=int(round(11*s));e=lambda m,n:cv2.dilate(m.astype('u1'),np.ones((2*n+1,)*2,'u1'))>0;y,x=np.nonzero(on);v=(slice(max(0,y.min()-3*q),y.max()+3*q),slice(max(0,x.min()-3*q),x.max()+3*q));on,ft=on[v],ft[v];C=K[v].astype('f4').copy();Y=C@np.array([.3,.59,.11],'f4');B=(on|ft)
    g=lambda a,t:cv2.GaussianBlur(a.astype('f4'),(0,0),t);mean=g(Y*B,14*s)/np.maximum(g(B,14*s),1e-3);near=e(on,q)&e(ft,q)&B;dark=near&(Y<.45*mean)
    if not dark.any():return 0
    A=np.clip((g(dark,1.8*s)-.34)/.26,0,1);A=(A*A*(3-2*A)*near)[...,None];D_=dark[...,None].astype('f4');tone=g(C*D_,2.2*s)/np.maximum(g(dark,2.2*s),1e-3)[...,None];bg=np.zeros_like(C)
    for m in(on,ft):w=(m&~e(dark,1)).astype('f4');b=g(C*w[...,None],2.6*s)/np.maximum(g(w,2.6*s),1e-4)[...,None];bg=np.where((m&(g(w,2.6*s)>1e-3))[...,None],b,bg)
    bg=np.where(bg.sum(-1,keepdims=True)>0,bg,C);edge=dark|((A[...,0]>.01)&near)
    N=np.where(D_>0,bg*(1-A)+tone*A,C*(1-A)+tone*A);K[v]=np.where(edge[...,None],N,C);return int(edge.sum())
def mirrored(K,C,ok,cf,F,Dw):
    """plush that has to be made up beside an outline gets its pile from the other side of the border, as in a mirror. An even orange there looked like a painted rim"""
    from scipy.ndimage import distance_transform_edt as edt
    need=F['felt']&(ok==0)&(cf>0);y,x=np.nonzero(need)
    if not len(y):return 0
    k=40;v=(slice(max(0,y.min()-k),y.max()+k+1),slice(max(0,x.min()-k),x.max()+k+1));g=(F['felt']&(ok>0))[v];w=F['who'][v].astype(np.int32)*16+F['part'][v];D=np.where(np.isfinite(Dw[v]),Dw[v],1e6);e,i=edt(~g,return_indices=True);q=need[v]&(e<=16);y,x=np.nonzero(q);a,b=i[0][y,x],i[1][y,x]
    m=w[a,b]==w[y,x];y,x,a,b=y[m],x[m],a[m],b[m];ry,rx=(2*a-y).clip(0,q.shape[0]-1),(2*b-x).clip(0,q.shape[1]-1);t=g[ry,rx]&(w[ry,rx]==w[y,x])&(np.abs(D[ry,rx]-D[y,x])<.25);S=C[v];K_=K[v];sy,sx=np.where(t,ry,a),np.where(t,rx,b);new=S[sy,sx]
    lit=lambda P:(P@np.array([.3,.59,.11],'f4'))[:,None];f=np.clip(lit(K_[y,x])/np.maximum(lit(cv2.blur(S,(5,5))[sy,sx]),.02),.15,1.1);K_[y,x]=(new*f).clip(0,1);return len(y) # as light or as dark as what lies next to it: only the tufts come from the mirror
def shaded(C,Dt,Dw,pr,wm,c,near):
    """under the brim of a helmet and in the folds beside it the photograph has a deep gap, a finger wide, where the light model has fur already. Painted over with sunlit fur it was a pale splinter: so the dark stays"""
    n=len(KIND['stone']);j=pr-n;h=(j>=0)&(j<len(HAT[0]));j=np.where(h,j,0);h&=HAT[0][j]
    if not h.any():return h
    from scipy.ndimage import distance_transform_edt
    e,i=distance_transform_edt(~h,return_indices=True);e=e*Dw[i[0],i[1]]/c.f;d=Dt-Dw;l=C@np.array([.3,.59,.11],'f4');f=(wm==12).astype('f4');s_=max(3,int(c.w/120))|1;m=cv2.blur(l*f,(s_*3,s_*3))/np.maximum(cv2.blur(f,(s_*3,s_*3)),1e-3)
    return (wm==12)&np.isfinite(Dt)&(d>0)&(d<.9)&(e<.16)&(l<.62*m)
def overhang(C,Dt,pr,c):
    """the strip of felt on the arm of the cross hangs over its end; the light model has the bare tiles there"""
    if not(c.p[2]>120):return np.zeros(Dt.shape,bool)
    o=np.zeros(Dt.shape,bool);q=np.nonzero(np.isfinite(Dt)&(Dt<60))
    if not len(q[0]):return o
    r=c.rays();P=c.p+r[q]*Dt[q][:,None];x=C[q];l=x@np.array([.3,.59,.11],'f4');g=pr[q];t=np.zeros(len(g),bool);i=(g>=0)&(g<len(GLAZE[0]));t[i]=GLAZE[0][g[i]]==1
    o[q]=t&(P[:,0]>6.24)&(P[:,0]<7.6)&(np.abs(P[:,1])<1.25)&(P[:,2]>162.55)&(P[:,2]<163.10)&(l>.30)&(l<.69)&(np.ptp(x,axis=1)<.23);o=cv2.morphologyEx(o.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))
    k,m,st,_=cv2.connectedComponentsWithStats(o,connectivity=8);big=st[:,4]>150*(c.w/2400)**2;big[0]=False;b=big[m].astype('u1')
    if not b.any():return b>0
    u=int(round(c.w/2400*9));w=np.zeros(Dt.shape,'u1');w[q]=t&(l<.80)&(P[:,0]>6.0)&(P[:,2]>162.5)&(P[:,2]<163.2);w&=cv2.dilate(b,np.ones((2*u+1,2*u+1),'u1'));return cv2.dilate(w|b,np.ones((7,7),'u1'))>0 # the shade in the joints between the tiles is grey as well, but thin
def glassy(C,pr,Dw,c):
    """the curved panes of the cross mirror the sunlit city as thin gold worms. A real pane, a little dusty and seen from here, keeps the broad shapes of what it mirrors and loses the threads"""
    if GLAZE[0] is None:return C
    g=np.zeros(pr.shape,bool);i=(pr>=0)&(pr<len(GLAZE[0]));g[i]=GLAZE[0][pr[i]]==2;g&=np.isfinite(Dw)&(Dw<120)
    if g.sum()<60:return C
    y,x=np.nonzero(g);e=8;v=(slice(max(0,y.min()-e),y.max()+e+1),slice(max(0,x.min()-e),x.max()+e+1));P=C[v].astype('f4');G=g[v].astype('f4');k=int(np.clip(round(.075*c.f/max(float(np.median(Dw[g])),1.)),3,15))|1;K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
    W=cv2.GaussianBlur(G,(0,0),k*.35);F=np.where(G[...,None]>0,P,cv2.GaussianBlur(P*G[...,None],(0,0),k*.35)/np.maximum(W,1e-3)[...,None]);O=cv2.morphologyEx(F,cv2.MORPH_OPEN,K);l=lambda X:(X@np.array([.3,.59,.11],'f4'))[...,None]
    O=np.minimum(P,cv2.GaussianBlur(O,(0,0),k*.18)+.015);O=.18*P+.82*O;m=l(O);O=m+(O-m)*.72;a=(cv2.GaussianBlur(G,(0,0),.7)*G)[...,None];C=C.copy();C[v]=P*(1-a)+O*a;return C
def gleam(K,pr):
    """where the sun is mirrored flat along painted steel, as seen from below the beam: nearly white, and only from that very spot"""
    i=(pr>=0)&(pr<len(GLOSS[0]));g=np.zeros(pr.shape,bool);g[i]=GLOSS[0][pr[i]];l=K@np.array([.3,.59,.11],'f4');q=g&(l>.42)&(K[...,2]>.56*K[...,0]);q=cv2.morphologyEx(q.astype('u1'),cv2.MORPH_OPEN,np.ones((2,2),'u1'));return (cv2.dilate(q,np.ones((5,5),'u1'))>0)&g
def climb(C,Dt,Dw,c):
    """the city does not end at the foot of the hills along a ruler: its last quarters climb the slope, high up in the hollows and hardly at all on the spurs, with woods between them. What grows there is the city just below, thinned out by a pattern that belongs to the place, so that all photographs agree"""
    if c.p[2]<100:return C # from lower down the slope is seen as steep as a wall
    y,x=np.nonzero(np.isfinite(Dw)&(Dw>1900)&(Dw<9000))
    if len(y)<500:return C
    r=c.rays();a,b=y.min(),y.max()+1;D=np.where(np.isfinite(Dw[a:b]),Dw[a:b],0);X,Y,Z=(c.p[i]+r[a:b,:,i]*D for i in range(3));del r;R=np.hypot(X,Y);far=(D>1900)&(D<9000);up=far&(Z>31)&(R>2500);low=far&(Z<=31)
    G=np.hypot(X-c.p[0],Y-c.p[1]);w=np.zeros(far.shape,'u1');dz=Z[:-6]-Z[6:];dg=G[:-6]-G[6:];q=(dz>1.)&(np.abs(dg)<.5*dz)&far[:-6]&far[6:];w[3:-3]=q;up&=cv2.dilate(cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((5,5),'u1')),np.ones((15,7),'u1'))==0;del G,dz,dg,q # what goes straight up is a tower, no slope: seen over a few floors at a time
    if up.sum()<200:return C
    H=b-a;K=int(max(8,.075*c.f*.9))
    def vn(u,v,k):
        i,j=np.floor(u),np.floor(v);f,g=u-i,v-j;f,g=f*f*(3-2*f),g*g*(3-2*g);h=lambda p,q:(np.sin(p*127.1+q*311.7+k*74.7)*43758.5453)%1
        return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
    ln=np.full(c.w,-1);deep=np.zeros(c.w,int)
    for x in range(c.w):
        q=np.nonzero(up[:,x])[0]
        if not len(q):continue
        e=q[-1]
        if e+7<H and low[e+1:e+7,x].all():
            z_=np.nonzero(~low[e+1:e+1+K,x])[0];ln[x]=e;deep[x]=z_[0] if len(z_) else min(K,H-e-1)
    ok=np.nonzero(ln>=0)[0]
    if len(ok)<20:return C
    from scipy.ndimage import median_filter,minimum_filter
    P=C[a:b].copy();O=P.copy();m=len(ok);T=Dt[a:b];B=cv2.dilate((np.isfinite(T)&(T<1500)).astype('u1'),np.ones((5,5),'u1'));N_=np.zeros_like(B);L=median_filter(ln[ok].astype('f4'),41,mode='nearest');dp=minimum_filter(deep[ok],15);k=int(max(6,.018*c.f)) # a strip of the city this high is set on the slope again and again, each time from another place
    for i,x in enumerate(ok):
        q=np.arange(max(0,ln[x]-K),ln[x]+1);q=q[up[q,x]]
        if not len(q):continue
        j=np.maximum(np.round(L[i]-q).astype(int),0);w=j//k;j=j%k;i_=(i+int(c.w*.0155)*(1+w)+int(c.w*.0091)*w*w)%m;e=np.minimum(k,np.maximum(dp[i_],4));t=np.clip(np.round(L[i_]).astype(int)+e-(j%e),0,H-1);O[q,x]=P[t,ok[i_]];N_[q,x]=B[t,ok[i_]]
    q=np.nonzero(up&(Z<190));s=np.arctan2(Y[q],X[q])*4300;z=Z[q]-31;e=vn(s/900,s*0,1)*.72+vn(s/260,s*0,2)*.28;top=14+150*np.clip((e-.22)/.6,0,1)**1.5;d=1-z/top;m=d-.55*vn(s/75,z/16,3)-.45*vn(s/27,z/8,4)+.06;m=(m/.16).clip(0,1);m=m*m*(3-2*m)
    dt=Dt[a:b][q];m*=((~np.isfinite(dt))|(dt>1500))&(N_[q]==0);h=(.22+.34*(z/top).clip(0,1))[:,None];M=np.zeros(R.shape,'f4');M[q]=m*.9;M=cv2.GaussianBlur(M,(0,0),.6)[q][:,None];w=P[q]*(1-M)+(O[q]*(1-h)+P[q]*h)*M;C=C.copy();v=C[a:b];v[q]=w;return C
def specks(C,Dw,c):
    """houses on a hillside kilometres away are a few pixels small, and only their sunlit walls show: hard white dashes. Air, gardens and the lens melt them into the slope"""
    y=np.nonzero((np.isfinite(Dw)&(Dw>1500)&(Dw<3e4)).any(1))[0]
    if not len(y):return C
    a,b=max(0,y[0]-4),min(c.h,y[-1]+5);z=np.empty((b-a,c.w),'f4');r=c.rays()
    for i in range(a,b):z[i-a]=c.p[2]+r[i,:,2]*np.where(np.isfinite(Dw[i]),Dw[i],0)
    D=Dw[a:b];s_=lambda x,p,q:(lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1));k=np.where(np.isfinite(D),s_(D,1500,4200)*s_(z,30,60),0).astype('f4');del r,z
    if k.max()<.05:return C
    P=C[a:b];l=(P@np.array([.3,.59,.11],'f4'));n=max(3,int(round(c.w/3840*5))|1);m=cv2.medianBlur((l.clip(0,1)*255).astype('u1'),n if n<=7 else 7).astype('f4')/255;over=np.maximum(l-m-.022,0);g=1-.80*k*over/np.maximum(l,.02);P=P*g[...,None]
    # what is left of them must not stand out like snow: against the slope around, bright spots keep a third of their contrast
    s=9*c.w/3840;f=(k>.02).astype('f4');W=np.maximum(cv2.GaussianBlur(f,(0,0),s),1e-3)[...,None];Q=cv2.GaussianBlur(P*f[...,None],(0,0),s)/W;d=P-Q;e=(d@np.array([.3,.59,.11],'f4'))[...,None];t=1.35*np.clip(e,-.05,.026)+.22*np.maximum(e-.026,0)+.8*np.minimum(e+.05,0);d=d*np.where(np.abs(e)>1e-4,t/np.where(np.abs(e)>1e-4,e,1),1.35);P=P+(d-(P-Q))*k[...,None] # the woods between them keep their relief
    k=cv2.GaussianBlur(k*(over>.004),(0,0),1.5)[...,None]*.5;C=C.copy();C[a:b]=P*(1-k)+cv2.GaussianBlur(P,(0,0),.8*c.w/3840+.2)*k;return C
def lapping(n,c,Dw,Dt,pr):
    """the strip of mud and pebbles at the near shore. Seen from the lawn, blades of grass stand in front of it, and at its edge there is water where the light model already has earth: from any other side both would lie flat on the
    mud as long streaks -> where the photograph shows something that stands more than a finger's breadth above the ground, or the last hand's breadth before the water"""
    import bank
    o=np.zeros(Dw.shape,bool);mud=o.copy();k=(pr>=0)&(pr<len(KIND['stone']))&np.isfinite(Dw)&(Dw<60)
    if not k.any():return o,mud
    r=c.rays();i=np.where(k);P=c.p+r[i]*Dw[i][:,None];q=(P[:,1]<-171)&(P[:,1]>-192)&(P[:,0]>-38)&(P[:,0]<21)&(P[:,2]<.4)
    if not q.any():return o,mud
    i=(i[0][q],i[1][q]);P=P[q];s,d=bank.sd(P[:,0],P[:,1]);b,w,l=bank.lines(s);z=(d>w-.05)&(d<l+.10)&(s>bank.SPAN[0]+2)&(s<bank.SPAN[1]-2);up=(Dw[i]-Dt[i])*-r[i][:,2];m=z&((up>.025)|(d<w+.07));o[i[0][m],i[1][m]]=1;m=z&~m;mud[i[0][m],i[1][m]]=1;return o,mud
def lay(K,C,cf,lap,mud,c,reach=.012):
    """mud and pebbles go on under the blades: each place takes what the photograph shows of the strip mirrored at its nearest visible piece. Too far from any, the blades stay, for the photograph's own spot only"""
    from scipy.ndimage import distance_transform_edt as edt
    y,x=np.where(lap)
    if not len(y) or mud.sum()<50:cf[lap]=np.minimum(cf[lap],.1);K[lap]=C[lap];return 0
    a,b=max(0,y.min()-90),y.max()+60;src=cv2.erode(mud[a:b].astype('u1'),np.ones((2,2),'u1'))>0;D,i=edt(~src,return_indices=True);y=y-a;d=D[y,x];sy,sx=i[0][y,x],i[1][y,x];g=np.random.default_rng(5).random((src.shape[0]//5+2,src.shape[1]//5+2)).astype('f4');f=.35+.9*cv2.resize(g,(src.shape[1],src.shape[0]),interpolation=cv2.INTER_LINEAR)[y,x]
    ty,tx=np.round(sy+(sy-y)*f).astype(int),np.round(sx+(sx-x)*f).astype(int);ty,tx=ty.clip(0,src.shape[0]-1),tx.clip(0,src.shape[1]-1);q=src[ty,tx];ty,tx=np.where(q,ty,sy),np.where(q,tx,sx);near=d<reach*c.f;y=y+a
    K[y[near],x[near]]=C[ty[near]+a,tx[near]];cf[y[near],x[near]]=.6;n=~near;K[y[n],x[n]]=C[y[n],x[n]];cf[y[n],x[n]]=np.minimum(cf[y[n],x[n]],.1);return int(near.sum())
def pond(c,Dw,pr):
    """where the pond's water covers what the light model shows"""
    import bank
    o=np.zeros(Dw.shape,bool);k=(pr>=0)&(pr<len(KIND['stone']))&np.isfinite(Dw)&(Dw<220);i=np.where(k)
    if not len(i[0]):return o
    r=c.rays()[i];P=c.p+r*Dw[i][:,None];q=(P[:,2]<.055)&(P[:,2]>-.6)
    if not q.any():return o
    i=(i[0][q],i[1][q]);P=P[q];E=bank.rim(1.03,np.linspace(0,2*np.pi,441)[:-1]);x0,y0=E.min(0)-1;x1,y1=E.max(0)+1;s_=20.;m=np.zeros((int((y1-y0)*s_)+1,int((x1-x0)*s_)+1),'u1');cv2.fillPoly(m,[np.round((E-[x0,y0])*s_).astype('i4')],1)
    X=((P[:,0]-x0)*s_).round().astype(int);Y=((P[:,1]-y0)*s_).round().astype(int);g=(X>=0)&(X<m.shape[1])&(Y>=0)&(Y<m.shape[0]);g[g]=m[Y[g],X[g]]>0;o[i[0][g],i[1][g]]=1;return o
def ripples(K,C,cf,ok,W,rm,c):
    """behind a plant or a paw the water goes on: ripples run from side to side and every reflection hangs straight down, so each row carries on with its own water, mirrored at the nearest places to the left and right that the photograph shows"""
    e=max(3,int(.0011*c.w));W=cv2.erode(np.pad(W.astype('u1'),((0,e),(0,0))),np.ones((e+1,1),'u1'),anchor=(0,0))[:-e]>0 # the last rows before the shore belong to the blades that lean over the water
    T=W&(ok==0)&~rm
    if not T.any():return 0
    m=max(9,int(.0032*c.w))|1;V=cv2.dilate(cv2.erode((W&(ok>0)).astype('u1'),np.ones((1,m+2),'u1')),np.ones((1,m),'u1'))>0;h,w=W.shape;n=0;g=np.random.default_rng(9).random((h//2+2,w//24+2)).astype('f4');g=cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR);X=np.arange(w)
    for y in np.nonzero(T.any(1))[0]:
        v=V[y]
        if v.sum()<12:continue
        t=np.nonzero(T[y])[0];L=np.maximum.accumulate(np.where(v,X,-1))[t];R=np.minimum.accumulate(np.where(v,X,w)[::-1])[::-1][t];run=np.where(v,X,0);b=np.maximum.accumulate(np.where(v,-1,X));e=np.minimum.accumulate(np.where(v,w,X)[::-1])[::-1] # where the runs of visible water begin and end
        dl=np.where(L>=0,t-L,10**6);dr=np.where(R<w,R-t,10**6)
        q=np.minimum(dl,dr)<.045*c.w;t,L,R,dl,dr=t[q],L[q],R[q],dl[q],dr[q] # too far from any visible water: the earlier repair stays
        if not len(t):continue
        def side(at,run_,sg,d):k=np.maximum(run_,1);j=(d-1)%(2*k);j=np.where(j<k,j,2*k-1-j);return (at-sg*j).clip(0,w-1)
        Ls=np.where(L>=0,L,0);Rs=np.where(R<w,R,w-1);xl=side(Ls,Ls-b[Ls],1,np.minimum(dl,9999));xr=side(Rs,e[Rs]-Rs,-1,np.minimum(dr,9999));f=dr/(dl+dr);f=np.where(dl>10**5,0.,np.where(dr>10**5,1.,f));f=((f+(g[y,t]-.5)*.7-.5)*2.5+.5).clip(0,1)[:,None].astype('f4')
        K[y,t]=C[y,xl]*f+C[y,xr]*(1-f);cf[y,t]=np.maximum(cf[y,t],.5);n+=len(t)
    return n
SHADY=('ring4','ring5','ring6','ring7','ring11','ring12','ring13','ring14','cityU3','cityU4','cityU5') # the church from behind, in its own shade and behind haze: a little finer still
def calmlogs(L,pr,Dw,c,top=1.7,p=.35):
    """wet bark glistens in single pixels, which looks like tinsel once a photograph is shrunk: what is much brighter than the bark around it keeps only a part of that"""
    F=LOGS[0];on=(pr>=0)&(pr<len(F));m=on&F[np.where(on,pr,0)]
    if m.sum()<50:return 0
    y,x=np.where(m);a=(slice(max(0,y.min()-20),y.max()+21),slice(max(0,x.min()-20),x.max()+21));q=m[a].astype('f4');l=L[a][...,:3];Y=np.maximum(l@np.array([.2126,.7152,.0722],'f4'),1e-5);s_=float(np.clip(.045*c.f/np.median(Dw[m]),2.,9.))
    g=lambda v:cv2.GaussianBlur(v.astype('f4'),(0,0),s_);B=np.exp(g(np.log(Y)*q)/np.maximum(g(q),1e-3))*top;hi=(Y>B)&(q>0);f=np.where(hi,(B/Y)**(1-p),1.).astype('f4');l*=f[...,None];return int(hi.sum())
def heal(n,S,src='p',it=26,q=86,scale=1.,view=False):
    t=time.time();c=Cam(**PL[n]);L,Dt=source(n,src,c);assert L.shape[:2]==(c.h,c.w),(L.shape,c.h,c.w)
    if not os.path.exists('p_%s.exr'%n):raise SystemExit('missing')
    Dw,pr=depth(S,c,prim=True);kind=kinds(pr);R4=corners(S,c);near=things(Dw,kind,R4);wm=mats(pr) if src=='p' else None
    g_=L[...,1];q_=(g_>.13)&(L[...,0]<.2*g_)&(L[...,2]<.5*g_)&(Dt>25);L[q_]*=.3 # the lit crosses of the pharmacies: by day such a sign gives a tenth of what a sunlit wall does
    if src=='p' and n[:4] in('hero','raft') and n!='raftT4':import limevest;v_=limevest.dye(L,pr,len(MAT['stone']));print(n,'vest in lime',v_,'pixels') if v_ else 0
    if src=='p' and n[:4] in('hero','raft'):k_=calmlogs(L,pr,Dw,c);print(n,'glitter taken off the logs',k_,'pixels') if k_ else 0
    if src=='p' and n[:3]=='mas':import lionlay;k_=lionlay.put(L,Dt,pr,LION[0],c,n);print(n,'lower mane with the new grooves',k_,'pixels') if k_ else 0
    ho=None if wm is None else posters.before(L,Dt,Dw,wm,c)
    if wm is not None:patina.wear(L,Dt,Dw,wm,c,WORN)
    k_=cladding.soil(L,Dt,Dw,pr,c);print(n,'glazed panels of the cross',k_,'pixels') if k_ else 0
    if src=='p' and float(os.environ.get('RIG','1'))>0:import rig;k_=rig.dress(L,Dt,Dw,pr,c,float(os.environ.get('RIG','1')));print(n,'boards, mast and sheets',k_) if k_ else 0
    if src=='p' and float(os.environ.get('ROOF','1'))>0:import rig;k_=rig.terraces(L,Dt,Dw,pr,c,len(KIND['stone'])+len(KIND['crew']),float(os.environ.get('ROOF','1')));print(n,'roof terraces',k_,'pixels') if k_ else 0
    if wm is not None:patina.clear(L,Dt,c,n)
    if ho:posters.boards(ho,Dt,Dw,c,WORN,tone,EXP)
    C=gaps(climb(specks(tone(L,EXP).astype('f4'),Dw,c),Dt,Dw,c),pr,Dw,c);oh=overhang(C,Dt,pr,c);CF=crewfaces(pr,Dw);wc=worn(CF,Dw,c);other=(stray(C,pr,c)&~wc)|oh|brims(C,pr,CF,Dw,c);print(n,'felt over the edge of the cross',int(oh.sum()),'pixels') if oh.any() else 0;C,fm=felt.finish(C,pr,Dw,c,len(KIND['stone']));
    if n[:4] in('hero','raft','faca','lawn') and wm is not None:import fans;C,k_=fans.grilles(C,Dw,c.f,(pr>=len(KIND['stone'])+len(KIND['crew']))&np.isfinite(Dw)&(Dw<170)&(c.p[2]+c.rays()[...,2]*np.where(np.isfinite(Dw),Dw,0)>3.2));print(n,'fans behind grilles',k_)
    if n[:3]=='mas' and wm is not None:import touchup;C,k_=touchup.apply(C,pr,Dw,c,len(KIND['stone']));print(n,'pleats, plinth and number',k_,'pixels')
    fm=1-cv2.GaussianBlur(cv2.dilate(fm.astype('u1'),np.ones((3,3),'u1')).astype('f4'),(0,0),1.)[...,None];C=(C+(C-cv2.GaussianBlur(C,(0,0),1.))*np.where(CF['who']>=0,.15,.45 if n[:3]!='mas' else .3)[...,None].astype('f4')*fm).clip(0,1);C=calm(glassy(C,pr,Dw,c),kind==2);up,dz=flat(Dw,c);ok,eg=masks(Dt,Dw,1.,up,dz,porch(Dw,pr,c).astype('f4'));ok[(eg>0)|(beyond(Dw)&~wc)|aside(Dw,kind,near)|other]=0;ok[frayed(Dt,Dw,pr)&~wc]=0;lap,mud=lapping(n,c,Dw,Dt,pr) if src=='p' and n[:4] in('hero','raft') else (None,None);ok[far(Dt,Dw)&(near>1e5)]=1;ok[lap if lap is not None and c.p[1]>-194 else np.zeros(ok.shape,bool)]=0;zo=flow.seen(c,Dw,n) if src=='p' and flow.shows(n) else np.zeros(Dw.shape,bool);ok[zo]=0
    if wm is not None:u_=shaded(C,Dt,Dw,pr,wm,c,near)&~other&~zo;ok[u_]=1;print(n,'dark kept under brims',int(u_.sum()),'pixels')
    if n[:3]=='cro' and RUNNER[0] is not None: # the mats on the arms of the cross hang over its rim, a hand's breadth away from where the light model has them: there the photograph shows the right thing nevertheless
        i_=np.where((pr>=0)&(pr<len(RUNNER[0])),pr,0);on_=(pr>=0)&(pr<len(RUNNER[0]));u_=on_&RUNNER[0][i_]
        if u_.any():r_=int(np.clip(.30*c.f/float(np.median(Dw[u_])),2,40));v_=(cv2.dilate(u_.astype('u1'),np.ones((2*r_+1,)*2,np.uint8))>0)&on_&(u_|(GLAZE[0][np.where(on_&(pr<len(GLAZE[0])),pr,0)]==1))&np.isfinite(Dt)&(np.abs(Dw-Dt)<.45)&(ok==0)&~(cv2.dilate(((pr>=len(KIND['stone']))&(pr<len(KIND['stone'])+len(KIND['crew']))).astype('u1'),np.ones((9,9),np.uint8))>0);ok[v_]=1;print(n,'mats as photographed',int(v_.sum()),'pixels')
    if n[:3]=='cro':
        q_=stripend(Dt,Dw,c)
        if q_.any():ok[q_]=0;print(n,'overhanging strip',int(q_.sum()),'pixels')
    on=facing(S,c,Dw,pr);repair=lambda C_,ok_:fill(C_.astype('f4'),ok_,Dw.astype('f4'),it,*on)
    if ho:K,cf,k_,g_=posters.mend(ho,C,ok,repair);print(n,'hoarding mended before its posters',k_,'pixels, %.2f'%g_)
    else:K,cf=repair(C,ok)
    k_=mirrored(K,C,ok,cf,CF,Dw);print(n,'pile laid on again beside outlines',k_,'pixels') if k_ else 0
    K=even(K,((ok==0)&(cf>0)&(Dw>30)).astype('u1'),Dw.astype('f4'),*on,24)
    if src=='p' and n[:4] in('hero','raft'):k_=ripples(K,C,cf,ok,pond(c,Dw,pr),kind!=0,c);print(n,'water carried on behind plants and paws',k_,'pixels')
    if ho:posters.paste(ho,K)
    if zo.any():import streets;print(n,'street laid again under what stood there',int(streets.relay(K,zo,ok,Dw,c,tone,EXP).sum()),'of',int(zo.sum()),'pixels')
    ring=mesh(Dw,kind,near,c);clean=(ok>0)&(kind!=1)&~ring;wide=.048*c.f/np.maximum(cv2.erode(near,np.ones((13,13),np.uint8)),1);few=cv2.blur(clean.astype('f4'),(11,11))<np.interp(wide,[.5,.9],[.28,.06]);me=(ring|(clean&(cv2.dilate(ring.astype('u1'),np.ones((5,5),'u1'))>0)))&few;O,got=middling(C.astype('f4'),(clean&~me).astype('u1'),Dw.astype('f4'),(ring&~me).astype('u1'),6);got=got>0;K[got]=O[got];cf[got]=.9;me|=ring&~got
    from scipy.ndimage import distance_transform_edt,gaussian_filter
    none=(cf==0)&np.isfinite(Dw);i=distance_transform_edt(cf==0,return_distances=False,return_indices=True);K=K[i[0],i[1]];rm=rim(Dw,n[:3]=='mas')|slit(S,c,Dw,R4);K[me]=C[me];rm|=me;cf[rm]=0;cf=np.minimum(cf,gaussian_filter(cf,1.2)*1.15).clip(0,1);cf=np.where((ok>0)|rm,np.maximum(cf,.1),cf);cf[rm]=np.minimum(cf[rm],.1);cf[~np.isfinite(Dw)]=0
    lost=(cf<.1)&~rm&~zo&np.isfinite(Dw)&(((Dw-Dt<.3*Dw)&(Dw<900)) if n=='hero' else True);back=(lost|(none&rm))&~other&~zo;K[back]=C[back];cf[lost]=.1;# below .45 the page trusts a pixel only from where the photograph was taken; there it is right even where the light model is not
    if PL[n].get('nolawn'):cf=cf*(1-lawn(Dw,c))
    ha=halo(Dw,pr,c);cf[ha]=np.minimum(cf[ha],.032) # a last resort, from the very spot only
    gm=gleam(K,pr)
    if gm.any():cf[gm]=np.minimum(cf[gm],.1);print(n,'sun mirrored in painted steel',int(gm.sum()),'pixels')
    if n[:4] in('crow','beam','faca','hero','raft'): # a gap in the city behind something that the light model does not have: only its rim can be drawn over from the houses round about. Deeper in that would be fog; there another picture, or the light model itself, knows better
        q_=(pr>=len(KIND['stone'])+len(KIND['crew']))&np.isfinite(Dw)&(ok==0)&~rm&~zo&(cf>.1);q_&=distance_transform_edt(ok==0)>6*c.w/2400
        if q_.any():K[q_]=C[q_];cf[q_]=.1;print(n,'gaps in the city left open',int(q_.sum()),'pixels')
    if n[:4] in('aeri','ring','city'):cf[(ok==0)&~rm&(cf>(.09 if n[:4]=='aeri' else .1))]=.032 # what stands behind a tree here is in plain sight from another side. The picture with trees keeps none of their crowns either, where they are too broad to be filled in
    if zo.any():z_=zo&(cf>0)&~rm;cf[z_]=np.maximum(cf[z_],.8);print(n,'standing traffic painted out of',int(zo.sum()),'pixels, still empty',int((zo&(cf==0)).sum())) # the road closes again over what stood in the driving lanes when the picture was taken; other cars drive there now
    if n[:4] in('raft','lawn') and n not in FRESH and any(f.any() for f in CARF[1:]):cw=cars(pr);cf[cw]=np.minimum(cf[cw],.032) # these pictures still show the cars of before
    if lap is not None and lap.any():
        if c.p[1]<-194:cf[lap]=np.minimum(cf[lap],.1)
        print(n,'blades in front of the mud',int(lap.sum()),'pixels, laid with mud again',lay(K,C,cf,lap,mud&(ok>0),c) if c.p[1]>-194 else 0)
    if n[:3] in('mas','bea','cro','raf') and n not in FRESH:
        tw=turnedaway(pr)
        if tw.any():cf[tw]=0;print(n,'turned to the wall since',int(tw.sum()),'pixels')
    if n not in COURT and YARD[0] is not None and YARD[0].any():
        yd=yard(pr);yd=yd|(cv2.dilate(yd.astype('u1'),np.ones((3,3),'u1'))>0)&(ok==0)
        if yd.any():cf[yd]=0;print(n,'behind the church, taken before it was paved',int(yd.sum()),'pixels')
    # railings, aerials, parasols, chimneys and washing lines, which the light model lacks, are painted over, so that nobody sees them printed on the wall behind from another side. But where a place of the page opens, its picture shows exactly
    # what the camera saw: there every pixel that counts only from that very spot keeps its own colour, and so do the houses everywhere. Pictures that nobody ever looks at from their own spot need no such thing
    houses=pr>=len(KIND['stone'])+len(KIND['crew'])
    if n in HOME:
        o_=(cf>0)&((cf<=.1)|houses)&(ok==0)&~zo&~other&~ha&(CF['who']<0)&np.isfinite(Dw);o_&=cv2.dilate((CF['who']>=0).astype('u1'),np.ones((5,5),'u1'))==0
        if lap is not None:o_&=~lap
        o_&=~((kind==1)&(cv2.dilate((~np.isfinite(Dw)).astype('u1'),np.ones((3,3),'u1'))>0)) # a thin bar before the sky: its pixels are half sky already
        if n[:4]=='hero':o_&=(houses&(Dt>.93*Dw))|(cf<=.1)&(np.abs(Dt-Dw)<.2*Dw) # there the plants on the bank and the trees stand in front
        t_=o_&(np.abs(K-C).mean(-1)>.05);K=np.where(o_[...,None],C,K);cf[t_]=.1;print(n,'as the camera saw it, from its own spot only',int(t_.sum()),'pixels')
    elif n[:4] in('ring','city'): # deep inside such a place the paint is only fog: another picture, or the light model itself, knows better
        o_=houses&np.isfinite(Dw)&(ok==0)&~rm&~zo&(cf>0)&(distance_transform_edt(ok==0)>5*c.w/2400);K=np.where(o_[...,None],C,K);cf[o_]=.1;print(n,'gaps in the city left open',int(o_.sum()),'pixels')
    # slings and hoisting ropes: where one is hardly three pixels wide, these show its dark side and its bright rim in turns, and it would look like a dashed line. There the page draws it in its own colour
    j_=pr-len(KIND['stone']);sl=np.isfinite(Dw)&(j_>=0)&(j_<len(SLING[0]))&SLING[0][np.clip(j_,0,len(SLING[0])-1)]&(.04*c.f<(9. if re.search(r'^(crown|beam)(P|U)',n) else 4.2)*np.where(np.isfinite(Dw),Dw,1e5))
    if sl.any():cf[cv2.dilate(sl.astype('u1'),np.ones((3,3),'u1'))>0 if re.search(r'^(crown|beam)(P|U)',n) else sl]=0;print(n,'thin ropes left to the page',int(sl.sum()),'pixels') # with the pixel beside them, or a rope in front of the cross would still catch some of its colour
    K=K.astype('f4');near_=cv2.dilate(((kinds(pr)==1)&(Dw<40.)).astype('u1'),np.ones((3,3),'u1'))>0;ne=soft_edges(K,C,Dw,R4,(CF['who']>=0)|near_);ns=seams(K,pr,Dw,R4)
    if n[:3]=='mas' and float(os.environ.get('GAP','1'))>0:k_=vestgap(K,CF,Dw,c);print(n,'gap between vest and plush with an even border',k_,'pixels') if k_ else 0
    if os.environ.get('HEAL_DIFF'): # where this photograph, seen from its own spot, is not what the camera saw
        d_=(np.abs(K-C).mean(-1)>.05)&np.isfinite(Dw)&(cf>0);w_=d_&(CF['who']<0);cv2.imwrite('web/df_%s.png'%n,((np.where((d_&~zo)[...,None],np.where((CF['who']>=0)[...,None],np.float32([.2,.4,1.]),np.float32([1.,.1,.1])),C*.75)[...,::-1])*255).clip(0,255).astype('u1'));np.savez_compressed('web/df_%s.npz'%n,C=(C*255).clip(0,255).astype('u1'),K=(K*255).clip(0,255).astype('u1'),cf=(cf*255).astype('u1'),ok=ok);print(n,'differs from what the camera saw: %.3f of the surface, without the crew %.3f; trust there <=.1: %.2f, .1 to .9: %.2f'%(d_.sum()/np.isfinite(Dw).sum(),w_.sum()/np.isfinite(Dw).sum(),(w_&(cf<=.1)).sum()/max(w_.sum(),1),(w_&(cf>.1)&(cf<.9)).sum()/max(w_.sum(),1)))
    # the encoder's own knobs: more bits for faint texture in the shade, no smoothing of block edges, colour edges kept sharp. Twice the colour detail of the plain setting for five percent more bytes (enctest2.py)
    import webpenc;b_=webpenc.encode((np.dstack([K,cf]).clip(0,1)*255+.5).astype('u1'),q+3*(n in SHADY),sns_strength=100,filter_strength=0,use_sharp_yuv=1,method=6);open(OUT+'/p-%s.webp'%n,'wb').write(b_);fin=np.isfinite(Dw);print(n,'soft edges',ne,'and borders',ns,'valid %.3f repaired %.3f lost %.3f of surface'%((ok>0).sum()/fin.sum(),((cf>0)&(ok==0)).sum()/fin.sum(),((cf==0)&fin).sum()/fin.sum()),round(os.path.getsize(OUT+'/p-%s.webp'%n)/1e6,2),'MB',round(time.time()-t,1),'s',flush=True)
    return dict(near=float(np.nanpercentile(Dw[fin],.02)))
if __name__=='__main__':
    S=webscene();f='web/near.json';N=json.load(open(f)) if os.path.exists(f) else {}
    for n in sys.argv[1:]:N[n]=heal(n,S);json.dump(N,open(f,'w'))
