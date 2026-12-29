"""life on the flat roofs of the nearer city blocks: washing lines, tables under parasols, planters, sun beds, dishes, aerials, tanks, machines. Reads the finished roofs from the scene, keeps clear of whatever stands there.  rooflife.put() / rooflife.gone()"""
import bpy,math,numpy as np
from PIL import Image,ImageDraw
from mats import mk
hx=lambda h:np.array([x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in[int(h[i:i+2],16)/255 for i in(0,2,4)]])
CLOTH=[hx(c) for c in('F1EEE6','F1EEE6','EDEBE4','E9E6DD','5C7FA8','B8433A','D9C27A','2F3E55','8FA9C4','C77F8E','6E8F72','303036')]
SHADE=[hx(c) for c in('EFE9DA','EFE9DA','B5502E','2F6B45','D9C08A','3C5E86','E6E2D6','C98A2C')]
WOOD=[hx(c) for c in('8A6B4A','A58460','6A4A32','C9B08F')];POT=np.array([1.2,.7,.48]);LEAF=[.75,1.,1.25]
DISH=math.radians(135.);SENDER=math.radians(28.) # where the satellites stand, and the transmitter on the ridge
class Kit:
    def __init__(s):s.q={}
    def quad(s,m,a,b,c,d,col):s.q.setdefault(m,([],[]));s.q[m][0].append((a,b,c,d));s.q[m][1].append(col)
    def box(s,m,c,sz,yaw,col):
        k,n=math.cos(yaw),math.sin(yaw);h=np.array(sz)/2;P=[(c[0]+k*x*h[0]-n*y*h[1],c[1]+n*x*h[0]+k*y*h[1],c[2]+z*h[2]) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        for f in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):s.quad(m,*[P[i] for i in f],col)
    def drum(s,m,c,r,h,col,n=10,top=True):
        a=[(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.arange(n)*2*math.pi/n]
        for i in range(n):p,q=a[i],a[(i+1)%n];s.quad(m,(*p,c[2]),(*q,c[2]),(*q,c[2]+h),(*p,c[2]+h),col)
        if top:
            for i in range(0,n-2,2):s.quad(m,(*a[0],c[2]+h),(*a[i+1],c[2]+h),(*a[i+2],c[2]+h),(*a[(i+3)%n if i+3<n else 0],c[2]+h),col)
    def cone(s,m,c,r,z0,z1,col,n=8):
        a=[(c[0]+r*math.cos(t),c[1]+r*math.sin(t),z0) for t in np.arange(n)*2*math.pi/n]
        for i in range(0,n,2):s.quad(m,a[i],a[i+1],a[(i+2)%n],(c[0],c[1],z1),col)
    def leaves(s,c,r,n,g):
        d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=np.array(c)+d*r*np.array([1,1,.85])*g.random((n,1))**.4;u=g.normal(size=(n,3));u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(u,d);v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-6;k=r*g.uniform(.25,.5,(n,1));t=g.uniform(.6,1.3,n)
        for i in range(n):s.quad('leafc',tuple(p[i]-u[i]*k[i]),tuple(p[i]+v[i]*k[i]*.6),tuple(p[i]+u[i]*k[i]),tuple(p[i]-v[i]*k[i]*.6),(t[i],)*3)
def mesh(o):
    me=o.data;n=len(me.vertices);V=np.empty(n*3,'f4');me.vertices.foreach_get('co',V);t=len(me.polygons);T=np.empty(t*3,'i4');me.loops.foreach_get('vertex_index',T);return V.reshape(-1,3).astype('f8'),T.reshape(-1,3)
def roofs(coll):
    """the flat roofs (four corners each) and every triangle of the block"""
    R=[];A=[]
    for o in coll.objects:
        if o.type!='MESH' or o.name.startswith(('roofx','car4')):continue
        V,T=mesh(o);A.append(V[T]);names=[m.name.split('.')[0] if m else '' for m in o.data.materials];mi=np.empty(len(T),'i4');o.data.polygons.foreach_get('material_index',mi) # a block is one mesh of many materials, or one mesh for each
        X=V[T[np.isin(mi,[i for i,q in enumerate(names) if q=='rooff'])]]
        if len(X)<2:continue
        n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);a=np.linalg.norm(n,axis=1)/2;big=(a>14)&(np.abs(n[:,2])>1.98*a)&(X[:,:,2].min(1)>12);i=0
        while i<len(X)-1: # two triangles that share their first corner and the diagonal make a roof
            if big[i] and big[i+1] and np.allclose(X[i,0],X[i+1,0],atol=1e-3) and np.allclose(X[i,2],X[i+1,1],atol=1e-3):R.append(np.array([X[i,0],X[i,1],X[i,2],X[i+1,2]]));i+=2
            else:i+=1
    return R,np.concatenate(A)
C_=.2
class Free:
    """the free floor of a roof, in steps of twenty centimetres"""
    def __init__(s,R,A):
        s.p=R[0][:2];s.H=float(R[:,2].mean());u=R[1][:2]-s.p;s.u=u/np.linalg.norm(u);s.v=np.array([-s.u[1],s.u[0]]);L=(R[:,:2]-s.p)@np.stack([s.u,s.v],1)
        if L[2,1]<0:s.v=-s.v;L[:,1]*=-1
        s.o=L.min(0);n=np.ceil((L.max(0)-s.o)/C_).astype(int)+1;im=Image.new('L',(int(n[0]),int(n[1])),1);d=ImageDraw.Draw(im);d.polygon([tuple((q-s.o)/C_) for q in L],fill=0,outline=1)
        z0,z1=A[:,:,2].min(1),A[:,:,2].max(1);lo,hi=R[:,:2].min(0)-.3,R[:,:2].max(0)+.3;m=(z1>s.H+.2)&(z0<s.H+3.6)&(A[:,:,0].max(1)>lo[0])&(A[:,:,0].min(1)<hi[0])&(A[:,:,1].max(1)>lo[1])&(A[:,:,1].min(1)<hi[1]);Q=((A[m][:,:,:2]-s.p)@np.stack([s.u,s.v],1)-s.o)/C_
        for q in Q:d.polygon([tuple(x) for x in q],fill=1,outline=1)
        s.m=np.asarray(im).copy().astype(bool);s.yaw=math.atan2(s.u[1],s.u[0])
    def spot(s,w,d,g,edge=False,tries=26):
        """a free place for something w long and d deep: its middle, and whether it stands along the street"""
        for _ in range(tries):
            t=g.random()<.5;a,b=(w,d) if t else (d,w);na,nb=int(math.ceil(a/C_)),int(math.ceil(b/C_));H,W=s.m.shape
            if na+2>=W or nb+2>=H:continue
            x,y=int(g.integers(1,W-na-1)),int(g.integers(1,H-nb-1))
            if edge: # slide it to the parapet
                sx=(0,-1) if g.random()<.5 else (0,1)
                while 0<y+sx[1] and y+nb+sx[1]<H-1 and not s.m[y+sx[1]:y+nb+sx[1],x:x+na].any():y+=sx[1]
            if s.m[y:y+nb,x:x+na].any():continue
            s.m[y:y+nb,x:x+na]=True;c=s.o+np.array([x+na/2,y+nb/2])*C_;return s.p+s.u*c[0]+s.v*c[1],s.yaw+(0 if t else math.pi/2)
        return None
def dress(K,F,g,fine):
    R,U=g.random,g.uniform;H=F.H;pick=lambda L:L[int(R()*len(L))]
    def at(c,yaw,x,y,z):k,n=math.cos(yaw),math.sin(yaw);return (c[0]+k*x-n*y,c[1]+n*x+k*y,H+z)
    def box(m,c,yaw,x,y,z,sz,col):q=at(c,yaw,x,y,z);K.box(m,q,sz,yaw,col)
    for _ in range(int(g.choice([0,1,2,3],p=[.25,.35,.25,.15]))): # washing
        L=U(3.,6.);s=F.spot(L+.4,1.2,g)
        if s is None:continue
        c,y=s
        for e in(-L/2,L/2):box('iron',c,y,e,0,1.,(.06,.06,2.),(1,1,1));box('iron',c,y,e,0,1.95,(.05,.9,.05),(1,1,1))
        for r in(-.35,0.,.35):
            if fine:K.quad('iron',at(c,y,-L/2,r-.008,1.95),at(c,y,L/2,r-.008,1.95),at(c,y,L/2,r+.008,1.95),at(c,y,-L/2,r+.008,1.95),(1,1,1))
            x=-L/2+.15+R()*.5
            while x<L/2-.5:
                w=min(U(.35,1.7),L/2-.1-x);h=U(.45,1.45) if w<1.2 else U(1.,1.6)
                if R()<.72:sw=U(-.12,.12);K.quad('awning',at(c,y,x,r+sw,1.95-h),at(c,y,x+w,r+sw*U(.4,1.4),1.95-h*U(.94,1.)),at(c,y,x+w,r,1.94),at(c,y,x,r,1.94),pick(CLOTH)*U(.8,1.))
                x+=w+U(.04,.4)
    if R()<.42: # a table, chairs, a parasol
        s=F.spot(3.,2.8,g)
        if s:
            c,y=s;w=pick(WOOD) if R()<.6 else np.array([.75,.75,.72]);box('plastic',c,y,0,0,.73,(1.5,.85,.05),w)
            for a,b in((-.65,-.35),(.65,-.35),(.65,.35),(-.65,.35)):box('plastic',c,y,a,b,.35,(.06,.06,.7),w*.8)
            for a,b in((-.4,-.8),(.4,-.8),(-.4,.8),(.4,.8)):
                if R()<.85:a+=U(-.1,.1);b+=U(-.12,.2);box('plastic',c,y,a,b,.43,(.44,.44,.05),w);box('plastic',c,y,a,b+(.21 if b>0 else -.21),.68,(.44,.04,.5),w)
            if R()<.7:k=pick(SHADE);q=at(c,y,U(-.2,.2),U(-.2,.2),0);K.cone('awning',q[:2],U(1.25,1.6),H+2.15,H+2.62,k);K.box('iron',(q[0],q[1],H+1.3),(.05,.05,2.6),0,(1,1,1))
    for _ in range(int(g.choice([0,1,2],p=[.45,.35,.2]))): # planters by the parapet
        L=U(1.5,4.5);s=F.spot(L,.5,g,True)
        if s is None:continue
        c,y=s;n=int(L/.55);t=R()<.5
        for i in range(n):
            if R()<.15:continue
            x=-L/2+.3+i*.55;h=U(.28,.45);box('rooff',c,y,x,0,h/2,(.36,.36,h) if t else (.52,.34,h),POT*U(.8,1.15));K.leaves(at(c,y,x,0,h+U(.12,.4)),U(.2,.48),16 if fine else 7,g)
        if fine and R()<.35:box('plank',c,y,0,.24,.9,(L,.04,1.8),(1.05,.95,.8)) # a screen of cane
    if R()<.30: # sun beds, sometimes a paddling pool beside them
        for i in range(1+int(2*R())):
            s=F.spot(2.1,.8,g)
            if s:c,y=s;k=pick(CLOTH);box('plastic',c,y,.3,0,.3,(1.4,.62,.07),k);q=[at(c,y,-.4,-.31,.3),at(c,y,-.4,.31,.3),at(c,y,-.85,.31,.72),at(c,y,-.85,-.31,.72)];K.quad('plastic',*q,k)
        if R()<.35:
            s=F.spot(2.4,2.4,g)
            if s:K.drum('plastic',(*s[0],H+.01),1.1,.42,hx('4F8FC0'),12)
    for _ in range(int(g.choice([1,2,3,4],p=[.35,.3,.2,.15]))): # aerials, all looking at the transmitter
        s=F.spot(.5,.5,g)
        if s is None:continue
        c=s[0];h=U(2.6,5.2);K.box('galvp',(*c,H+h/2),(.045,.045,h),0,(1,1,1));d=SENDER+U(-.06,.06)
        for b in range(1+(R()<.5)):
            z=H+h-.15-.7*b;L=U(.7,1.35);K.box('galvp',(*c,z),(L,.03,.03),d,(1,1,1));N=int(L/.13)
            for i in range(N):
                w=(.55 if b==0 else .9)*(1-.45*i/N);x=-L/2+.1*i*L/(N*.1);k,n=math.cos(d),math.sin(d);K.quad('galvp',(c[0]+k*x-n*w/2,c[1]+n*x+k*w/2,z+.02),(c[0]+k*x+n*w/2,c[1]+n*x-k*w/2,z+.02),(c[0]+k*(x+.022)+n*w/2,c[1]+n*(x+.022)-k*w/2,z+.02),(c[0]+k*(x+.022)-n*w/2,c[1]+n*(x+.022)+k*w/2,z+.02),(1,1,1))
    for _ in range(int(g.choice([0,1,2,3],p=[.3,.35,.2,.15]))): # dishes, all looking south
        s=F.spot(.9,.9,g,R()<.6)
        if s is None:continue
        c=s[0];h=U(.7,1.6);r=U(.36,.6);K.box('galvp',(*c,H+h/2),(.05,.05,h),0,(1,1,1));e=math.radians(37);d=np.array([math.cos(DISH)*math.cos(e),math.sin(DISH)*math.cos(e),math.sin(e)]);a=np.array([-math.sin(DISH),math.cos(DISH),0.]);b=np.cross(d,a);m=np.array([*c,H+h])+d*.05;col=np.array([.78,.78,.76])*U(.75,1.);P=[m+(a*math.cos(t)+b*math.sin(t))*r+d*.1 for t in np.arange(12)*math.pi/6]
        for i in range(0,12,2):K.quad('plastic',tuple(P[i]),tuple(P[i+1]),tuple(P[(i+2)%12]),tuple(m),col)
        K.quad('iron',tuple(m-b*.02),tuple(m+b*.02),tuple(m+d*r*1.1+b*.02),tuple(m+d*r*1.1-b*.02),(1,1,1))
    if R()<.45: # a water tank on legs
        s=F.spot(1.5,1.5,g)
        if s:
            c,y=s;r,h=U(.45,.65),U(1.,1.6);K.drum('plastic',(*c,H+.55),r,h,pick([np.array([.72,.71,.67]),np.array([.60,.60,.56]),hx('5E7F9A'),np.array([.30,.30,.29])]),12)
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):box('iron',c,y,a*r*.6,b*r*.6,.28,(.07,.07,.56),(1,1,1))
    if R()<.4: # a row of machines, joined by a duct
        n=2+int(3*R());s=F.spot(n*1.15+.4,1.5,g)
        if s:
            c,y=s
            for i in range(n):x=(i-(n-1)/2)*1.15;box('plastic',c,y,x,-.2,.62,(.95,.42,1.),np.array([.72,.71,.68])*U(.8,1.));box('dark',c,y,x,-.42,.66,(.66,.02,.66),(1,1,1))
            box('sheet',c,y,0,.35,.34,(n*1.15,.36,.36),(1.3,1.3,1.28))
    for _ in range(int(4*R())): # gas bottles, crates, what one puts on the roof and forgets
        s=F.spot(.6,.6,g,True)
        if s is None:continue
        c,y=s
        if R()<.35:K.drum('plastic',(*c,H),.16,.52,hx('D2691E'),8)
        else:box('plastic',c,y,0,0,.2,(U(.3,.55),U(.3,.5),.4),pick([*WOOD,hx('7A7E80'),hx('B8433A'),hx('3C5E86')]))
def gone():
    n=0
    for o in [o for o in bpy.data.objects if o.name.startswith('roofx|')]:
        me=o.data;bpy.data.objects.remove(o)
        if not me.users:bpy.data.meshes.remove(me)
        n+=1
    return n
def put(kinds='NM'):
    print('removed',gone());tot=0
    for z in kinds:
        for i in range(8):
            c=bpy.data.collections.get('_src_blk%s%d'%(z,i))
            if not c:continue
            R,A=roofs(c);A=A[A[:,:,2].max(1)>12.2];g=np.random.default_rng(4200+i+100*(z=='M'));K=Kit();n=0
            for q in R:
                if q[:,2].mean()<12:continue
                F=Free(q,A)
                if (~F.m).mean()<.12:continue
                dress(K,F,g,z=='N');n+=1
            t=0
            for m,(Q,C) in K.q.items():
                P=np.array(Q,'f8');k=len(P);T=(np.arange(k)[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3);V=P.reshape(-1,3);o=mk('roofx|blk%s%d|%s'%(z,i,m),V,T,V[T.ravel(),:2],np.repeat(np.array(C,'f8'),4,0),m,0,None,40)
                if not isinstance(o,bpy.types.Object):o=bpy.data.objects.new('roofx|blk%s%d|%s'%(z,i,m),o)
                for l in list(o.users_collection):l.objects.unlink(o)
                c.objects.link(o);t+=len(T)
            tot+=t;print('blk%s%d'%(z,i),'roofs',len(R),'dressed',n,'triangles',t,flush=True)
    print('roof life:',tot,'triangles')
