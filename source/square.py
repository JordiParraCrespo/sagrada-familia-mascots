"""the square behind the church (Plaça de la Sagrada Família), what stands on it: hedges, benches, a fountain, a playground, a kiosk, a café's parasols, the way down to the metro, parked cars.
build(2): for the photographs, build(1): what is large enough to matter in the page's simplified model.  World coordinates; the plan is drawn by sqplan.py"""
import math,numpy as np
from math import pi
O=np.array([-20.,133.,0.]);S,CH=61.5,18.5;Z=.17;HB=62.
def lathe(add,mat,c,prof,n,col,sm=1):
    a=np.arange(n)*2*pi/n;P=np.array(prof,float);V=np.stack([c[0]+P[:,None,0]*np.cos(a),c[1]+P[:,None,0]*np.sin(a),c[2]+np.repeat(P[:,None,1],n,1)],-1).reshape(-1,3);T=[]
    for i in range(len(P)-1):
        for k in range(n):q,w=i*n+k,i*n+(k+1)%n;T+=[(q,w,w+n),(q,w+n,q+n)]
    add(mat,V,T,None,col,sm)
def build(lv=2):
    import geo2,city2,importlib
    from geo2 import add,tubes
    geo2.reset(41);geo2.GROUP[0]='square';A=city2.Acc() if lv==2 else None;r=np.random.default_rng(1882);R=r.random;U=r.uniform;D=np.load('./sq_plan.npz')
    if lv!=2:
        class L(city2.Acc if not hasattr(city2,'A0') else city2.A0):pass
        A=L()
    W=lambda x,y,z=0.:(O[0]+x,O[1]+y,z)
    # the ground: one flat piece with cut corners, the plan lies on it as a picture; kerbstones round it
    o=[(-S+CH,-S),(S-CH,-S),(S,-S+CH),(S,S-CH),(S-CH,S),(-S+CH,S),(-S,S-CH),(-S,-S+CH)]
    if lv==2:add('sqground',[W(0,0,Z)]+[W(*q,Z) for q in o],[(0,1+k,1+(k+1)%8) for k in range(8)],None,(1,1,1))
    for k in range(8):a,b=o[k],o[(k+1)%8];A.quad('concrete',W(*a,-.02),W(*b,-.02),W(*b,Z),W(*a,Z),(.8,.8,.78))
    # hedges: a dark body with leaves all over it
    H,part=D['hedge'],D['part']
    for i in range(part.max()+1):
        h=H[part==i];n=len(h);d=np.gradient(h,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;q=np.stack([-d[:,1],d[:,0]],1);st=1 if lv==2 else 5;j=np.unique(np.r_[np.arange(0,n,st),n-1]);h,q=h[j],q[j];n=len(h)
        hh=(.86+.10*np.interp(np.arange(n),np.arange(0,n+6,6),r.random(n//6+2)[:len(np.arange(0,n+6,6))]))[:,None] if lv==2 else np.full((n,1),.90)
        ww=(.30+.05*r.random((n,1))) if lv==2 else np.full((n,1),.36);L_=[(h+q*ww*1.08,0*hh),(h+q*ww,hh*.86),(h+q*ww*.62,hh),(h-q*ww*.62,hh),(h-q*ww,hh*.86),(h-q*ww*1.08,0*hh)];V=np.stack([np.c_[p+O[:2],Z+z] for p,z in L_],1);m=6;I=np.arange(n*m).reshape(n,m);a_,b_,c_,d_=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];T=np.concatenate([np.stack([a_,c_,b_],-1).reshape(-1,3),np.stack([a_,d_,c_],-1).reshape(-1,3),[(I[0,0],I[0,k],I[0,k+1]) for k in range(1,m-1)],[(I[-1,0],I[-1,k+1],I[-1,k]) for k in range(1,m-1)]]);g=(.42,.42,.42) if lv==2 else (1,1,1)
        add('leafc' if lv==2 else 'hedge',V.reshape(-1,3),T,None,g)
        if lv==2:
            for k in range(n):
                for s in range(2):city2.clump(A,(O[0]+h[k,0]+U(-.2,.2),O[1]+h[k,1]+U(-.2,.2),Z+U(.32,.72)),.43,15,r)
    r=np.random.default_rng(1);R=r.random;U=r.uniform
    C=D['C'];ang=lambda t,rad,c=C:(c[0]+rad*math.cos(t),c[1]+rad*math.sin(t));T_=D['T'];free=lambda x,y,m=1.4:(np.hypot(T_[:,0]-x,T_[:,1]-y)>m).all()
    wood,green=(.23,.115,.05),(.035,.085,.055)
    def bench(x,y,yaw): # yaw: where it looks
        c,s=math.cos(yaw),math.sin(yaw);f=lambda a,b,z:W(x+c*a-s*b,y+s*a+c*b,Z+z)
        for a in(-.16,0,.16):A.box('plastic',f(a,0,.45),(.13,1.9,.045),yaw,wood)
        for z in(.62,.80):A.box('plastic',f(-.27-.05*(z>.7),0,z),(.04,1.9,.13),yaw,wood)
        for b in(-.75,.75):A.box('iron',f(-.04,b,.22),(.46,.05,.44),yaw);A.box('iron',f(-.29,b,.62),(.05,.05,.5),yaw)
    if lv==2:
        for k in range(16):
            t=(k+.5)*pi/8
            if k%2==0 or R()<.7:
                x,y=ang(t+U(-.03,.03),12.7)
                if free(x,y):bench(x,y,t+pi)
        for k in range(20):
            t=k*pi/10+.13;x,y=ang(t,29.2)
            if free(x,y) and R()<.75:bench(x,y,t+pi)
        for t in(2.6,3.3,4.0):x,y=ang(t,9.4,(40.5,-17.));bench(x,y,t+pi)
    # the fountain
    st_=(.52,.48,.41);w=(.02,.055,.055);c=W(C[0],C[1],Z)
    lathe(add,'concrete',c,[(5.55,0),(5.55,.42),(5.62,.44),(5.62,.52),(5.12,.52),(5.12,.02)],40 if lv==2 else 20,st_,0)
    lathe(add,'carp',c,[(5.12,.38),(.6,.38)],40 if lv==2 else 20,w,0)
    lathe(add,'concrete',c,[(1.05,.0),(1.05,.62),(.55,.8),(.38,1.4),(.5,1.72),(1.75,2.02),(1.86,2.16),(1.70,2.17),(.4,1.98),(.22,2.5),(.34,2.72),(.12,2.95),(.0,3.0)],24 if lv==2 else 10,st_,1);lathe(add,'carp',c,[(1.70,2.12),(.25,2.12)],24 if lv==2 else 10,w,0)
    # the playground: a tower with a slide, swings, a climbing dome under a sail
    red,yel,blu,wh=(.55,.045,.03),(.80,.42,.03),(.03,.16,.42),(.82,.79,.72);x,y=37.0,-20.5;P=lambda a,b,z:W(x+a,y+b,Z+z)
    for a in(-.8,.8):
        for b in(-.8,.8):A.box('plastic',P(a,b,1.6),(.11,.11,3.2),0,blu)
    A.box('plastic',P(0,0,1.5),(1.6,1.6,.08),0,yel);e=[P(-1.,-1.,3.15),P(1.,-1.,3.15),P(1.,1.,3.15),P(-1.,1.,3.15)]
    for k in range(4):A.quad('awning',e[k],e[(k+1)%4],P(0,0,4.15),P(0,0,4.15),red)
    A.box('plastic',P(0,.82,1.95),(1.5,.05,.75),0,red);A.box('plastic',P(-.82,0,1.95),(.05,1.5,.75),0,red);A.quad('plastic',P(.8,-.32,1.52),P(3.9,-.32,.25),P(3.9,.32,.25),P(.8,.32,1.52),yel);A.quad('plastic',P(.8,.32,1.50),P(3.9,.32,.23),P(3.9,-.32,.23),P(.8,-.32,1.50),yel)
    if lv==2:
        for b in(-.36,.36):A.quad('plastic',P(.8,b,1.50),P(3.9,b,.23),P(3.9,b,.42),P(.8,b,1.74),blu)
        for k in range(6):A.box('plastic',P(0,-.95-.09*(5-k),.2+.24*k),(.7,.05,.05),0,yel)
        x,y=43.6,-14.2
        for b in(-2.3,2.3):tubes('plastic',[P(-1.0,b,0),P(1.0,b,0)],[P(0,b*.92,2.35)]*2,.05,8,col=red)
        tubes('plastic',[P(0,-2.2,2.35)],[P(0,2.2,2.35)],.05,8,col=red)
        for b in(-1.05,1.05):
            tubes('iron',[P(0,b-.22,2.33),P(0,b+.22,2.33)],[P(.05,b-.22,.55),P(.05,b+.22,.55)],.012,5);A.box('dark',P(.05,b,.52),(.22,.5,.05),0)
        for (a,b,g) in((42.4,-21.4,red),(45.0,-21.0,(.10,.33,.12))):A.box('iron',W(a,b,Z+.2),(.12,.12,.4),0);A.box('plastic',W(a,b,Z+.55),(.95,.10,.42),R()*3,g);A.box('plastic',W(a,b,Z+.62),(.3,.30,.08),0,yel)
        t=(1+5**.5)/2;v=np.array([(0,1,t),(0,-1,t),(0,1,-t),(0,-1,-t),(1,t,0),(-1,t,0),(1,-t,0),(-1,-t,0),(t,0,1),(t,0,-1),(-t,0,1),(-t,0,-1)],float);v/=np.linalg.norm(v,axis=1,keepdims=True);d=np.linalg.norm(v[:,None]-v[None],axis=2);E=[(i,j) for i in range(12) for j in range(i) if d[i,j]<1.1];pt=[v[i] for i,j in E]+[(v[i]+v[j]) for i,j in E];mid=np.array([(v[i]+v[j])/np.linalg.norm(v[i]+v[j]) for i,j in E]);al=np.vstack([v,mid]);d=np.linalg.norm(al[:,None]-al[None],axis=2);E=[(i,j) for i in range(len(al)) for j in range(i) if d[i,j]<.64 and al[i,2]>-.12 and al[j,2]>-.12];q=al*2.0*[1,1,1.05]+W(34.5,-8.,Z+.15);tubes('plastic',[q[i] for i,j in E],[q[j] for i,j in E],.028,6,col=red)
    p=[(30.9,-6.2,3.1),(36.6,-12.4,3.6),(38.6,-4.6,2.7)]
    for a,b,h in (p if lv==2 else []):tubes('galvp',[W(a,b,0)],[W(a,b,Z+h)],.06,8)
    n=9 if lv==2 else 2;q=np.array([W(a,b,Z+h) for a,b,h in p]);g=lambda s,t:q[0]*(1-s-t)+q[1]*s+q[2]*t-np.array([0,0,1.])*2.6*(s*t+(1-s-t)*(s+t))*.55
    for i in range(n):
        for j in range(n-i):
            a,b,c_=g(i/n,j/n),g((i+1)/n,j/n),g(i/n,(j+1)/n);A.quad('awning',a,b,c_,c_,wh)
            if i+j<n-1:a=g((i+1)/n,(j+1)/n);A.quad('awning',b,a,c_,c_,wh)
    # a news stand and the café's parasols on the pavement at two corners, the metro at a third
    def eight(mat,x,y,r0,z0,r1,z1,col,n=8):
        for k in range(n):a,b=(k+.5)*2*pi/n,(k+1.5)*2*pi/n;A.quad(mat,W(x+r0*math.cos(a),y+r0*math.sin(a),z0),W(x+r0*math.cos(b),y+r0*math.sin(b),z0),W(x+r1*math.cos(b),y+r1*math.sin(b),z1),W(x+r1*math.cos(a),y+r1*math.sin(a),z1),col)
    r=np.random.default_rng(2);R=r.random;U=r.uniform;x,y=-49.5,-48.6;eight('plastic',x,y,1.75,Z,1.75,Z+2.5,green);eight('plastic',x,y,2.45,Z+2.42,2.3,Z+2.75,green);eight('sheet',x,y,2.3,Z+2.75,.25,Z+3.55,(.30,.42,.36));eight('sheet',x,y,.25,Z+3.55,.02,Z+4.0,(.30,.42,.36))
    if lv==2:
        for k in range(8):
            a=k*pi/4+pi/8
            if k%2==0:A.box('awning',W(x+2.15*math.cos(a-pi/8*0),y+2.15*math.sin(a),Z+2.1),(1.0,1.35,.04),a,(.55,.10,.06))
        for a in(.2,.9,2.4):A.box('plastic',W(x+2.6*math.cos(a),y+2.6*math.sin(a),Z+.6),(.35,1.1,1.1),a,(.7,.66,.6))
    r=np.random.default_rng(3);R=r.random;U=r.uniform
    for k in range(9):
        x,y=-48.8+3.35*(k%3)-1.4*(k//3)+U(-.25,.25),45.6+1.2*(k%3)+3.1*(k//3)+U(-.25,.25);r2=np.random.default_rng(50+k)
        if abs(x)+abs(y)>2*S-CH-3 or max(abs(x),abs(y))>S-2.2 or not free(x,y,1.):continue
        c2=(.80,.75,.64) if (k*7)%3 else (.42,.055,.045);eight('awning',x,y,1.55,Z+2.2,.03,Z+2.75,c2)
        if lv==2:
            eight('awning',x,y,1.55,Z+2.02,1.55,Z+2.2,np.array(c2)*.9);tubes('galvp',[W(x,y,Z)],[W(x,y,Z+2.7)],.03,6);lathe(add,'plastic',W(x,y,Z),[(.02,.73),(.42,.73),(.42,.70),(.02,.70)],14,(.7,.68,.63))
            for a in range(4):t=a*pi/2+r2.uniform(0,.4);A.box('plastic',W(x+.85*math.cos(t),y+.85*math.sin(t),Z+.45),(.42,.42,.05),t,(.35,.36,.36));A.box('plastic',W(x+1.05*math.cos(t),y+1.05*math.sin(t),Z+.70),(.04,.42,.42),t,(.35,.36,.36))
    if lv==2:
        x,y=48.3,-53.0;A.box('dark',W(x,y,Z+.006),(6.4,2.3,.012),0)
        for k in range(9):A.box('concrete',W(x-2.7+.45*k,y,Z+.012-0*.02),(.30,2.2,.004+.001*k),0,np.array([.62,.60,.56])*(1-.09*k))
        for a,b,l,yw in((0,1.2,6.5,0),(0,-1.2,6.5,0),(3.25,0,2.4,pi/2)):
            A.box('iron',W(x+a,y+b,Z+1.0),(l,.05,.06),yw);A.box('iron',W(x+a,y+b,Z+.12),(l,.05,.05),yw)
            for q in np.arange(-l/2,l/2+.01,.16):A.box('iron',W(x+a+(q if yw==0 else 0),y+b+(0 if yw==0 else q),Z+.55),(.018,.018,.9),0)
        A.box('iron',W(x-3.5,y+1.4,Z+1.6),(.09,.09,3.2),0);A.quad('plastic',W(x-3.5-.62,y+1.34,Z+3.3),W(x-3.5,y+1.34,Z+2.72),W(x-3.5+.62,y+1.34,Z+3.3),W(x-3.5,y+1.34,Z+3.88),(.62,.02,.02));A.quad('plastic',W(x-3.5+.62,y+1.46,Z+3.3),W(x-3.5,y+1.46,Z+2.72),W(x-3.5-.62,y+1.46,Z+3.3),W(x-3.5,y+1.46,Z+3.88),(.62,.02,.02))
    # the streets round it, as round every block: parked cars, lamps, containers, half the road's markings
    r=np.random.default_rng(4);R=r.random;U=r.uniform
    def car(kind,col,o,yaw): # as in webcity.py
        if lv==2:return city2.car(kind,col,o,yaw,A)
        L,W_,h=dict(hatch=(4.05,1.78,1.46),sedan=(4.6,1.82,1.42),suv=(4.5,1.86,1.64),van=(5.2,2.,2.),taxi=(4.6,1.82,1.44))[kind];A.box('carp',(o[0],o[1],o[2]+.55),(L,W_,.70),yaw,col if kind!='taxi' else (.02,.02,.02));c,s=math.cos(yaw),math.sin(yaw);A.box('carg',(o[0]-c*.25,o[1]-s*.25,o[2]+(h+.9)/2),(L*(.52 if kind!='van' else .8),W_*.82,h-.9),yaw,(1,1,1))
    for k in range(4):
        yw=k*pi/2;ca,sa=math.cos(yw),math.sin(yw);f=lambda t,d,z=0.:W(ca*t+sa*d,sa*t-ca*d,z)
        for t in np.arange(-38,39,5.5):
            if R()<.84:
                q=R();kind='taxi' if q<.06 else 'van' if q<.16 else 'suv' if q<.40 else 'sedan' if q<.62 else 'hatch';car(kind,city2.CARC[int(R()*10)],f(t+R()*.5,62.75,0),yw+(0 if k%2 else pi))
        if lv==2:
            for t in(-34,-12,12,34):a,b=f(t,60.6,Z),f(t,60.6,7.8);tubes('iron',[a],[b],.07,8);tubes('iron',[b],[f(t,62.4,8.3)],.05,6);A.box('plastic',f(t,62.6,8.3),(.35,.8,.14),yw,(.5,.5,.5))
            for t in np.arange(-46,47,1.):
                if abs(t)>40.5:A.box('mark',f(t,64,.004),(.5,3.4,.012),yw)
            for t in np.arange(-36,36,6.):A.box('mark',f(t,66.5,-.004),(2.4,.12,.012),yw)
        if k in(0,3):
            for g in range(4):A.box('plastic',f(24+g*1.9,60.3,Z+.72),(1.7,1.3,1.45),yw,((.10,.22,.12),(.55,.42,.05),(.08,.16,.35),(.33,.34,.34))[g])
    A.flush();B=geo2.BUF if lv==2 else geo2.BUF;return {k:(np.concatenate(b['V']),np.concatenate(b['T']),np.concatenate(b['U']),np.concatenate(b['C'])) for k,b in B.items()}
HEDGE=(.040,.062,.022)
def old(P):
    """faces of the green box that lay there before; P (n,3,3)"""
    return ((np.abs(P[...,0]+20)<61.8)&(np.abs(P[...,1]-133)<61.8)&(np.abs(P[...,2])<.4)).all(1)
def web():
    """the same for the page: corners, faces, colour (linear), normals, whether it is level ground, material.  Every face of what stands there has corners of its own, so that its light is its own"""
    import cv2;from web7 import col,ALB
    V,N,C,F,M,T=[],[],[],[],[],[];o=0
    for (g,m,s),(v,t,u,c) in build(1).items():
        p=v[t].astype('f8').reshape(-1,3);n=np.cross(p[1::3]-p[::3],p[2::3]-p[::3]);l=np.linalg.norm(n,axis=1);k=l>1e-6;p=p.reshape(-1,3,3)[k].reshape(-1,3);n=np.repeat(n[k]/l[k,None],3,0);cc=c[t].reshape(-1,3,3)[k].reshape(-1,3);a=np.array(HEDGE)*cc if m=='hedge' else np.minimum(col(m if m in ALB else 'plastic',cc),1)*.95
        V.append(p);N.append(n);C.append(a);F.append(np.zeros(len(p)));M+=[m if m!='hedge' else 'soil']*len(p);T.append(np.arange(len(p)).reshape(-1,3)+o);o+=len(p)
    # the ground: squares of three metres, cut at the corners, with the plan's colours
    im=cv2.cvtColor(cv2.imread('./sq_ground.png'),cv2.COLOR_BGR2RGB)[::-1].astype('f4')/255;im=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4);im=cv2.GaussianBlur(im,(0,0),1.0/(2*HB/len(im)));e=np.linspace(-S,S,42);gx,gy=np.meshgrid(e,e);q=np.stack([gx,gy],-1).reshape(-1,2);d=np.abs(q).sum(1)-(2*S-CH);w=np.maximum(d,0)[:,None]/2*np.sign(q);q=q-w # corners beyond the cut slide onto it
    I=np.arange(42*42).reshape(42,42);a,b,c,d=I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1];t=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);v=np.c_[q+O[:2],np.full(len(q),Z)];ar=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])[:,2];t=t[ar>1e-3];u,i=np.unique(t,return_inverse=True);v,q=v[u],q[u];t=i.reshape(-1,3)
    j=((q+HB)/(2*HB)*len(im)).astype(int).clip(0,len(im)-1);V.append(v);N.append(np.tile([0,0,1.],(len(v),1)));C.append(im[j[:,1],j[:,0]]);F.append(np.ones(len(v)));M+=['soil']*len(v);T.append(t+o)
    V,T,C,N,F,M=np.vstack(V),np.vstack(T),np.vstack(C),np.vstack(N),np.concatenate(F),np.array(M)
    # which side of a face is the open one: the side from which more of the sky is seen
    from rays import scene;Sc=scene([(V,T)])[0];k=np.where(F[T[:,0]]==0)[0];p,n=V[T[k]].mean(1),N[T[k,0]];rg=np.random.default_rng(3);see=[]
    for sg in(1,-1):
        c=np.zeros(len(k))
        for _ in range(24):d=rg.normal(size=p.shape);d/=np.linalg.norm(d,axis=1,keepdims=True);d*=np.sign((d*n*sg).sum(1))[:,None];c+=Sc.run((p+n*sg*.015).astype('f4'),d.astype('f4'),query='OCCLUDED')!=0
        see.append(c)
    f=see[1]>see[0];T[k[f]]=T[k[f]][:,::-1];N[T[k[f]].ravel()]*=-1;print('faces turned round',int(f.sum()),'of',len(k),dict(zip(*np.unique(M[T[k[f],0]],return_counts=True))) if f.any() else '')
    return V,T,C,N,F,M
if __name__=='__main__':
    for lv in(2,1):
        b=build(lv);print('level',lv,'faces',sum(len(v[1]) for v in b.values()),{k[1]:len(v[1]) for k,v in b.items()});V=np.concatenate([v[0] for v in b.values()]);print('  between',V.min(0).round(2),V.max(0).round(2))
    V,T,C,N,F,M=web();print('page: corners',len(V),'faces',len(T),'ground',int(F.sum()),'area of ground %.0f'%(np.linalg.norm(np.cross(V[T[F[T[:,0]]>0]][:,1]-V[T[F[T[:,0]]>0]][:,0],V[T[F[T[:,0]]>0]][:,2]-V[T[F[T[:,0]]>0]][:,0]),axis=1).sum()/2),'colours',{m:C[M==m].mean(0).round(3).tolist() for m in set(M)})
