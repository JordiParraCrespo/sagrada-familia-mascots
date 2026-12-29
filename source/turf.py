# a real lawn for the near bank: small patches of single grass blades, clover, daisies and fallen leaves, overlapped so no grid shows
import bpy,math,numpy as np,pickle
from mathutils import Matrix as X, Vector, Matrix
from scene2 import *;import mats
from mats import *
from site2 import pond_edge
pi=math.pi
def _reg():
    if 'turf' in mats.REG:return
    @reg('turf')
    def _(g,n):
        C=g.attr('tint').outputs[0];P=g.pos();big=g.noise(P,.55,4);c=g.mix(g.rng(big,.35,.68),C,g.mix(1.,C,(1.20,1.06,.72),'MULTIPLY'));c=g.mix(g.rng(g.noise(P,2.6,3),.5,.75,0,.55),c,g.mix(1.,c,(.62,.70,.66),'MULTIPLY'))
        tr=g.n('ShaderNodeBsdfTranslucent',{0:g.mix(1.,c,(1.45,1.5,.75),'MULTIPLY')}).outputs[0];g.set(Base_Color=c,Roughness=.42);g.b.inputs['Specular IOR Level'].default_value=.38;surf(g,g.n('ShaderNodeMixShader',{0:.38,1:g.b.outputs[0],2:tr}).outputs[0])
    @reg('petalw')
    def _(g,n):C=g.attr('tint').outputs[0];tr=g.n('ShaderNodeBsdfTranslucent',{0:C}).outputs[0];g.set(Base_Color=C,Roughness=.6);surf(g,g.n('ShaderNodeMixShader',{0:.3,1:g.b.outputs[0],2:tr}).outputs[0])
def _mesh(n,V,T,C,mat):
    me=bpy.data.meshes.new(n);me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f4').ravel());me.loops.add(len(T)*3);me.loops.foreach_set('vertex_index',np.asarray(T,'i4').ravel());me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype='i4'));me.polygons.foreach_set('loop_total',np.full(len(T),3,'i4'))
    a=me.attributes.new('tint','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel());me.polygons.foreach_set('use_smooth',np.ones(len(T),bool));me.materials.append(M(mat));me.update();me.validate();return me
def blades(r,n,size,L,tall=0.):
    """n curved blades, nine points each"""
    p=r.normal(0,size*.46,(n,2));yaw=r.uniform(0,2*pi,n);l=np.exp(r.normal(math.log(L),.36,n));k=r.random(n)<tall;l[k]*=r.uniform(1.5,2.4,k.sum());lean=np.abs(r.normal(.28,.24,n));cur=r.uniform(.1,.75,n);w=r.uniform(.0011,.0021,n)*(1+.5*k)
    t=np.array([0,.34,.64,.86,1.]);d=np.stack([np.cos(yaw),np.sin(yaw)],1);s=np.stack([-np.sin(yaw),np.cos(yaw)],1);tw=r.uniform(-.8,.8,n);V=np.zeros((n,9,3));C=np.zeros((n,9,3));q=0
    g=np.array([[.085,.125,.022],[.115,.150,.030],[.070,.112,.026],[.140,.160,.040]])[r.integers(0,4,n)]*r.uniform(.72,1.25,(n,1));dry=r.random(n)<.075;g[dry]=np.array([.30,.235,.105])*r.uniform(.6,1.15,(dry.sum(),1))
    for i,a in enumerate(t):
        f=l*(lean*a+cur*a*a);z=l*a*np.sqrt(np.maximum(1-(lean*.6+cur*a*.55)**2,.12));c=p+d*f[:,None];sh=(.38+.62*min(1,a*1.7))*(1+.18*a);h=w*(1-a**2.4*.86)
        if i<4:
            st=s*np.cos(tw*a)[:,None]+d*np.sin(tw*a)[:,None]
            for j,sg in enumerate((-1,1)):V[:,q,:2]=c+st*(h*sg)[:,None];V[:,q,2]=z;C[:,q]=g*sh;q+=1
        else:V[:,q,:2]=c;V[:,q,2]=z;C[:,q]=g*sh*1.05
    T=np.array([[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,7],[4,7,6],[6,7,8]]);T=(T[None]+np.arange(n)[:,None,None]*9).reshape(-1,3);return V.reshape(-1,3),T,C.reshape(-1,3)
def clover(r,n,size):
    V=[];T=[];C=[];o=0
    for i in range(n):
        x,y=r.normal(0,size*.4,2);h=r.uniform(.018,.045);R=r.uniform(.006,.011);a0=r.uniform(0,6);c=np.array([.055,.115,.028])*r.uniform(.75,1.3)
        for j in range(3):
            a=a0+j*2*pi/3;u=np.array([math.cos(a),math.sin(a)]);s=np.array([-u[1],u[0]]);P=[(0,0,0),(.55,.62,.25),(1.15,.55,.32),(1.25,0,.18),(1.15,-.55,.32),(.55,-.62,.25)]
            for (f,g,z) in P:q=np.array([x,y])+u*f*R+s*g*R;V.append((*q,h+z*R*.7));C.append(c*(1.15 if f<.1 else 1.))
            T+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)];o+=6
    return np.array(V),np.array(T),np.array(C)
def daisy(r):
    V=[];T=[];C=[];o=0;h=r.uniform(.085,.125);R=r.uniform(.011,.0145);tl=r.uniform(-.35,.35,2);up=np.array([tl[0],tl[1],1.]);up/=np.linalg.norm(up);e=np.cross(up,[1,0,0]);e/=np.linalg.norm(e);f=np.cross(up,e);c=np.array([tl[0]*h*.5,tl[1]*h*.5,h])
    n=17
    for i in range(n):
        a=i*2*pi/n+r.normal()*.05;u=e*math.cos(a)+f*math.sin(a);s=np.cross(up,u);dz=r.uniform(-.05,.22)
        for (q,w,z) in((.28,.05,0),(.75,.115,.5),(1.,.05,.8)):
            for sg in(-1,1):V.append(c+u*R*q+s*R*w*sg+up*R*dz*z);C.append((.80,.79,.76) if q>.3 else (.62,.62,.52))
        T+=[(o,o+1,o+3),(o,o+3,o+2),(o+2,o+3,o+5),(o+2,o+5,o+4)];o+=6
    k=o;V.append(c+up*R*.16);C.append((.75,.42,.03));o+=1
    for i in range(10):a=i*2*pi/10;V.append(c+(e*math.cos(a)+f*math.sin(a))*R*.36+up*R*.03);C.append((.62,.33,.02))
    T+=[(k,k+1+i,k+1+(i+1)%10) for i in range(10)];o+=10
    for z,q in((0,0),(1,1)):V+=[np.r_[c[:2]*z,h*z]+np.array([.0008*g,0,0]) for g in(-1,1)];C+=[(.07,.12,.03)]*2
    T+=[(o,o+1,o+3),(o,o+3,o+2)];return np.array(V),np.array(T),np.array(C)
def litter(r):
    """one fallen leaf, curled"""
    L=r.uniform(.022,.05);t=np.linspace(0,1,7);w=.30*np.sin(np.clip(t*.94+.04,0,1)*pi)**.8;c=np.array([[.34,.20,.07],[.42,.30,.09],[.22,.12,.05],[.30,.26,.08]])[r.integers(4)]*r.uniform(.8,1.25);b=r.uniform(-.5,.9);V=[];C=[]
    for a,q in zip(t,w):
        for s in(-1,0,1):V.append((L*(a-.5),L*q*s,L*(.22+b*(a-.5)**2+.22*abs(s)*q)));C.append(c*(.85 if s==0 else 1.))
    T=[]
    for i in range(6):
        for j in range(2):k=i*3+j;T+=[(k,k+3,k+4),(k,k+4,k+1)]
    return np.array(V),np.array(T),np.array(C)
def join(P):
    o=0;V,T,C=[],[],[]
    for v,t,c in P:V.append(v);T.append(t+o);C.append(c);o+=len(v)
    return np.vstack(V),np.vstack(T),np.vstack(C)
def soil_height():
    """height of the lawn under a point, from the park mesh itself"""
    from rays import scene as sc;O,_=pickle.load(open(D+'g_park.pkl','rb'));S=sc([(b[0].astype('f8'),b[1]) for k,b in O.items() if k[1] in('soil','dirt','soilw')])[0]
    def f(p):h=S.run(np.c_[p,np.full(len(p),6.)].astype('f4'),np.tile(np.array([[0,0,-1.]],'f4'),(len(p),1)),output=1);z=6-h['tfar'];z[h['primID']<0]=-9;return z
    return f
def build(box=(-36,40,-196.5,-183.6),eye=(3,-194.3),keep=.30):
    q_=bpy.data.collections.get('turf')
    if q_ and len(q_.objects)>100:print('turf is there already');return
    _reg();r=np.random.default_rng(77);c=coll('turf',True);sz=.24
    A=[_mesh('turfA%d'%i,*join([blades(r,430,sz,.043,.035),clover(r,int(r.integers(1,14)),sz)]),'turf') for i in range(10)]
    B=[_mesh('turfB%d'%i,*blades(r,170,sz,.050,.05),'turf') for i in range(6)]
    F=[_mesh('daisy%d'%i,*daisy(r),'petalw') for i in range(6)];Q=[_mesh('litter%d'%i,*litter(r),'petalw') for i in range(8)];hgt=soil_height()
    gx,gy=np.meshgrid(np.arange(box[0],box[1],sz),np.arange(box[2],box[3],sz));P=np.c_[gx.ravel(),gy.ravel()]+r.uniform(-.5,.5,(gx.size,2))*sz;E=pond_edge()[0];ins=np.zeros(len(P),bool)
    x,y=P.T;j=len(E)-1
    for i in range(len(E)):k=((E[i,1]>y)!=(E[j,1]>y))&(x<(E[j,0]-E[i,0])*(y-E[i,1])/(E[j,1]-E[i,1]+1e-12)+E[i,0]);ins^=k;j=i
    P=P[~ins];z=hgt(P);ok=(z>-.2)&(np.hypot(P[:,0]-eye[0],P[:,1]-eye[1])>.55);P=P[ok];z=z[ok];d=np.hypot(P[:,0]-eye[0],P[:,1]-eye[1])
    n=0
    for (px,py),pz,q in zip(P,z,d):
        near=q<11
        me=A[r.integers(10)] if near else B[r.integers(6)];o=ilink(me,X.Translation((px,py,pz-.004))@X.Rotation(r.uniform(0,2*pi),4,'Z')@X.Diagonal((1.,1.,r.uniform(.7,1.35) if near else r.uniform(.9,1.6),1.)),c,'turf');n+=1
    # daisies grow in drifts; leaves collect anywhere
    m=0
    for i in range(44):
        x0,y0=r.uniform(box[0]*.5,box[1]*.5),r.uniform(-193.4,-185);
        for k in range(int(r.integers(5,26))):
            p=np.array([[x0,y0]])+r.normal(0,.55,(1,2));h=hgt(p)[0]
            if h>0.1 and math.hypot(p[0,0]-eye[0],p[0,1]-eye[1])>1.:ilink(F[r.integers(6)],X.Translation((*p[0],h))@X.Rotation(r.uniform(0,6),4,'Z')@X.Scale(r.uniform(.8,1.2),4),c,'daisy');m+=1
    for i in range(420):
        p=np.array([[r.uniform(-18,22),r.uniform(-194,-184)]]);h=hgt(p)[0]
        if h>.1:ilink(Q[r.integers(8)],X.Translation((*p[0],h+r.uniform(.045,.075)))@X.Rotation(r.uniform(0,6),4,'Z')@X.Rotation(r.normal()*.5,4,'X'),c,'litter');m+=1
    # most of the old tufts go, a few wild ones stay
    if bpy.data.collections.get('park'):
        g=[o for o in list(bpy.data.collections['park'].objects) if o.name[:5]=='grass' and box[0]<o.location.x<box[1] and box[2]<o.location.y<box[3] and o.location.z>.13 and r.random()>keep]
        bpy.data.batch_remove(g);print('old tufts removed',len(g))
    print('turf',n,'patches',m,'flowers and leaves')
if __name__=='__main__':
    import sys;bpy.ops.wm.read_factory_settings(use_empty=True);world();O,_=pickle.load(open(D+'g_park.pkl','rb'));c=coll('p')
    for (g_,m_,s_),b in O.items():
        if m_ in('soil','dirt','soilw','water','lily','petal'):link(mk(m_,b[0],b[1],b[2],b[3],m_,s_,b[4],32),col=c)
    build()
    from pdefs import PL
    q=PL['hero'];a=sys.argv[1:];k=float(a[0]) if a else .5;cam(q['p'],q['t'],q['lens'],None,None,0,q['sy']);settings(int(1706*k),int(2560*k),int(a[1]) if len(a)>1 else 24,crop=(0,1,0,.135));bpy.context.scene.view_settings.exposure=.72;bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=2;shoot(D+'t.jpg')
