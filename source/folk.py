"""people on the pavements, scooters at the corners, traffic in the streets, within half a kilometre of the church. Simple shapes: from the towers they are a few pixels tall.  folk.put() in the scene"""
import math,json,numpy as np,pickle
D_='./'
def tube(a,b,r0,r1,n=8,flat=1.,cap=.5):
    """a limb: round ends, from a to b"""
    a,b=np.array(a,float),np.array(b,float);w=b-a;L=np.linalg.norm(w);w/=L;u=np.cross(w,[0,1.,0]) if abs(w[1])<.9 else np.cross(w,[1.,0,0]);u/=np.linalg.norm(u);v=np.cross(w,u);R=[(-r0*cap,.0),(-r0*cap*.55,r0*.72),(0,r0),(L*.5,(r0+r1)/2),(L,r1),(L+r1*cap*.55,r1*.72),(L+r1*cap,.0)];V=[];T=[]
    for k,(s,r) in enumerate(R):
        for i in range(n):t=2*math.pi*i/n;V.append(a+w*s+u*math.cos(t)*r+v*math.sin(t)*r*flat)
    for k in range(len(R)-1):
        for i in range(n):p,q=k*n+i,k*n+(i+1)%n;T+=[(p,q,q+n),(p,q+n,p+n)]
    return np.array(V),np.array(T)
def ball(c,r,n=10,m=7):
    V=[];T=[]
    for j in range(m+1):
        f=math.pi*j/m
        for i in range(n):t=2*math.pi*i/n;V.append([c[0]+r[0]*math.sin(f)*math.cos(t),c[1]+r[1]*math.sin(f)*math.sin(t),c[2]+r[2]*math.cos(f)])
    for j in range(m):
        for i in range(n):p,q=j*n+i,j*n+(i+1)%n;T+=[(p,q+n,q),(p,p+n,q+n)]
    return np.array(V),np.array(T)
def boxy(c,s,yaw=0.):
    x=np.array([[a,b,d] for a in(-.5,.5) for b in(-.5,.5) for d in(-.5,.5)])*s;q=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1]]);T=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)];return x@q.T+np.array(c),np.array(T)
def join(L):
    V,T,C=[],[],[];o=0
    for(v,t),c in L:V.append(v);T.append(t+o);C.append(np.tile(np.array(c,float),(len(v),1)));o+=len(v)
    return np.vstack(V),np.vstack(T),np.vstack(C)
CL=[(.018,.024,.055),(.012,.012,.014),(.62,.61,.58),(.17,.17,.18),(.42,.34,.23),(.36,.03,.03),(.09,.10,.045),(.24,.37,.52),(.46,.27,.04),(.55,.50,.42),(.05,.16,.12),(.30,.10,.16),(.70,.69,.66),(.03,.03,.035)];TR=[(.035,.055,.11),(.055,.09,.17),(.014,.014,.016),(.10,.10,.11),(.30,.25,.17),(.03,.03,.04),(.45,.42,.36)];SK=[(.52,.31,.21),(.44,.25,.16),(.30,.16,.09),(.13,.065,.04)];HR=[(.012,.009,.007),(.05,.028,.014),(.012,.010,.009),(.30,.20,.09),(.32,.31,.30)]
def person(r,pose):
    k=r.uniform(.93,1.05)*(.68 if pose=='child' else 1.);top=CL[r.integers(len(CL))];leg=TR[r.integers(len(TR))];skin=SK[r.choice(4,p=[.45,.33,.14,.08])];hair=HR[r.choice(5,p=[.3,.3,.15,.1,.15])];shoe=[(.02,.02,.02),(.6,.6,.58),(.12,.07,.04)][r.integers(3)];sleeve=top if r.random()<.65 else skin;st={'walk':.27,'walk2':.16,'child':.18}.get(pose,.03);dress=r.random()<.12 and pose!='child';w=r.uniform(.92,1.12);L=[]
    for s in(-1,1):
        y=s*st;L.append((tube((s*.085,0,.90),(s*.09,y*.55,.50),.085*w,.062,8),skin if dress else leg));L.append((tube((s*.09,y*.55,.50),(s*.09,y-(.10 if y<-.1 else 0),.10+(.07 if y<-.1 else 0)),.062,.046,8),skin if dress else leg));L.append((boxy((s*.09,y+.045-(.10 if y<-.1 else 0),.045+(.06 if y<-.1 else 0)),(.095,.25,.085)),shoe))
    if dress:L.append((tube((0,0,.62),(0,0,1.02),.24*w,.15*w,10,.8,.1),top))
    L.append((tube((0,0,.93),(0,.01,1.33),.155*w,.175*w,10,.62,.55),top));L.append((tube((0,0,1.40),(0,.01,1.50),.055,.05,8),skin))
    if pose=='photo':arms=[((-.19,0,1.36),(-.21,.20,1.20),(-.06,.34,1.50)),((.19,0,1.36),(.21,.20,1.20),(.06,.34,1.50))]
    elif pose=='phone':arms=[((-.19,0,1.36),(-.23,-.03,1.08),(-.22,.03,.84)),((.19,0,1.36),(.24,.02,1.10),(.07,.26,1.22))]
    elif pose=='hips':arms=[((-.19,0,1.36),(-.36,-.03,1.14),(-.17,.05,.98)),((.19,0,1.36),(.36,-.03,1.14),(.17,.05,.98))]
    else:arms=[((s*.19,0,1.36),(s*.24,-s*st*.45,1.10),(s*.235,-s*st*.8+.05,.87)) for s in(-1,1)]
    for a,b,c in arms:L.append((tube(a,b,.058,.047,7),top));L.append((tube(b,c,.045,.036,7),sleeve));L.append((ball(c,(.042,.045,.05),6,4),skin))
    L.append((ball((0,.02,1.60),(.078,.098,.118),10,7),skin));L.append((ball((0,-.012,1.632),(.088,.103,.105),10,6),hair))
    q=r.random();ac=None
    if q<.22:ac=CL[r.integers(len(CL))];L.append((boxy((0,-.19,1.18),(.30,.17,.42)),ac)) # a rucksack
    elif q<.40:ac=CL[r.integers(len(CL))];L.append((boxy((.27,.02,.80),(.09,.30,.24)),ac)) # a bag
    elif q<.47:L.append((tube((0,.01,1.66),(0,.01,1.675),.19,.19,12,1.,.1),(.55,.48,.34))) # a straw hat
    V,T,C=join(L);return V*k,T,C,dict(k=float(k),top=top,leg=leg,skin=skin,hair=hair,shoe=shoe,sleeve=sleeve is top,dress=bool(dress),w=float(w),acc=float(q),acol=ac) # the last: what people5.py needs to know to sculpt the same person
def scooter(r,rider):
    col=[(.55,.03,.03),(.60,.60,.58),(.02,.02,.022),(.05,.12,.25),(.16,.17,.18),(.50,.34,.03)][r.integers(6)];K=(.016,.016,.017);L=[]
    for y in(-.62,.62):
        t=np.linspace(0,2*math.pi,13)[:-1];P=[(0,y+.245*math.cos(a),.245+.245*math.sin(a)*.99) for a in t];L+=[(tube(P[i],P[(i+1)%12],.052,.052,6,1.,.2),K) for i in range(12)]
    L.append((tube((0,-.72,.55),(0,-.12,.52),.15,.13,8,.95),col));L.append((tube((0,-.68,.74),(0,.02,.73),.13,.10,8,.5),K));L.append((boxy((0,.12,.30),(.30,.52,.07)),(.05,.05,.05)));L.append((tube((0,.62,.30),(0,.42,1.02),.05,.045,6),(.3,.3,.3)));L.append((tube((0,.52,.42),(0,.44,.92),.17,.13,8,.32),col));L.append((tube((-.32,.40,1.04),(.32,.40,1.04),.022,.022,6),K));L.append((boxy((0,-.86,.98),(.34,.32,.28)),K if r.random()<.5 else col))
    if rider:
        top=CL[r.integers(len(CL))];leg=TR[r.integers(len(TR))]
        for s in(-1,1):L.append((tube((s*.10,-.26,.82),(s*.15,.14,.74),.085,.065,7),leg));L.append((tube((s*.15,.14,.74),(s*.13,.14,.36),.06,.05,7),leg));L.append((tube((s*.19,-.22,1.32),(s*.26,.06,1.12),.055,.045,7),top));L.append((tube((s*.26,.06,1.12),(s*.28,.36,1.06),.045,.04,7),top))
        L.append((tube((0,-.28,.86),(0,-.22,1.28),.16,.18,9,.65),top));L.append((ball((0,-.18,1.56),(.125,.145,.14),10,7),[(.6,.6,.58),(.02,.02,.02),(.5,.03,.03)][r.integers(3)]))
    return join(L)
def bus():
    R=(.50,.02,.025);W=(.62,.61,.58);K=(.012,.014,.016);L=[(boxy((0,0,1.55),(2.5,12.,2.35)),R),(boxy((0,0,2.82),(2.42,11.9,.28)),W),(boxy((0,0,.42),(2.4,11.6,.35)),(.05,.05,.05)),(boxy((0,2.2,3.05),(1.7,2.6,.26)),(.45,.45,.45)),(boxy((0,-2.6,3.03),(1.6,1.9,.22)),(.45,.45,.45)),(boxy((0,6.0,1.95),(2.25,.06,1.45)),K),(boxy((0,-6.0,2.1),(1.9,.06,.9)),K)]
    for s in(-1,1):
        L.append((boxy((s*1.26,-.2,2.02),(.03,11.0,.95)),K))
        for y in(-3.4,3.6):L.append((tube((s*1.05,y,.5),(s*1.24,y,.5),.5,.5,14,1.,.05),K))
    return join(L)
def places(seed=5):
    """who stands where: kind, x, y, z, angle"""
    r=np.random.default_rng(seed);lay=[a for a in pickle.load(open(D_+'g_city_layout.pkl','rb')) if math.hypot(a[2]+20,a[3])<500];P=[];M=[];C=[]
    near=[(a[2],a[3]) for a in lay]+[(-20.,133.),(-20.,-133.),(-20.,0.)]
    for bx,by in near:
        d=math.hypot(bx+20,by);own=(bx,by)==(-20.,0.);green=bx==-20. and abs(by)==133.
        for k in range(4):
            y=k*math.pi/2;ca,sa=math.cos(y),math.sin(y);f=lambda t,q:(bx+ca*t+sa*q,by+sa*t-ca*q)
            n=r.poisson(15 if d<300 else 11)
            for _ in range(n):
                t=r.uniform(-43,43);q=r.uniform(58.2,60.9) if not own else 60.6;x_,y_=f(t,q)
                if own:continue # that pavement is the building site's fence
                a=y+(0 if r.random()<.5 else math.pi)-math.pi/2+r.normal()*.12;g=r.random()
                if g<.24: # two or three side by side
                    for j in range(int(r.integers(2,4))):P.append(('walk' if j%2 else 'walk2',x_+math.cos(a)*(j*.62-.5)+r.normal()*.08,y_+math.sin(a)*(j*.62-.5)+r.normal()*.08,.13,a))
                elif g<.36: # a pair that stopped to talk
                    P.append(('hips' if r.random()<.4 else 'stand',x_,y_,.13,a));P.append(('stand',x_-math.sin(a)*.95,y_+math.cos(a)*.95,.13,a+math.pi+r.normal()*.2))
                elif g<.42:P.append(('walk',x_,y_,.13,a));P.append(('child',x_+math.cos(a)*.5,y_+math.sin(a)*.5,.13,a))
                else:P.append((('walk','walk2','walk','phone','stand')[int(r.integers(5))],x_,y_,.13,a if g<.86 else r.uniform(0,6.28)))
            for t0 in(-44.5,44.5): # over the crossing
                for _ in range(int(r.poisson(1.5))):x_,y_=f(t0+r.normal()*1.3,r.uniform(62,71));P.append(('walk',x_,y_,.0,y+(math.pi if r.random()<.5 else 0)))
            if r.random()<.8 and not own: # scooters in a row at the cut corner
                a=y-math.pi/4;c0=math.cos(a);s0=math.sin(a);n=int(r.integers(4,12));m0=r.uniform(-5,5)
                for j in range(n):u=m0+(j-n/2)*.86;q=77.3;M.append((0,bx+s0*q+c0*u,by-c0*q+s0*u,.0,a+math.pi+r.normal()*.10))
            dr=0 if k%2 else math.pi # which way this side of the street drives
            for lane in((65.0,) if not own else (65.0,)):
                t=-40+r.uniform(0,14);red=r.random()<.36
                if red: # waiting at the lights
                    e=-1 if dr else 1;t=38.;m=int(r.integers(2,6))
                    for j in range(m):x_,y_=f(e*(t-j*5.9),lane);C.append((int(r.integers(1000)),x_,y_,.0,y+dr))
                while t<34 and not red:
                    if r.random()<.42:x_,y_=f(t,lane);C.append((int(r.integers(1000)),x_,y_,.0,y+dr))
                    elif r.random()<.30:x_,y_=f(t,lane+r.uniform(-.8,.8));M.append((1,x_,y_,.0,y+dr-math.pi/2))
                    t+=r.uniform(8,17)
    # round the fountain, on the paths and in the play area of the square; along the path of the pond's far side; before the fence of the building site
    for _ in range(64):a=r.uniform(0,6.28);q=r.uniform(8.8,14.5);P.append((('photo','stand','phone','walk','hips','child')[int(r.integers(6))],-20+q*math.cos(a),133+q*math.sin(a),.03,a+math.pi/2+r.normal()*.8))
    for _ in range(90):a=(int(r.integers(8))*math.pi/4)+r.normal()*.02;q=r.uniform(15,54);P.append((('walk','walk2')[int(r.integers(2))],-20+q*math.cos(a)-math.sin(a)*r.uniform(-1,1),133+q*math.sin(a)+math.cos(a)*r.uniform(-1,1),.03,a+(math.pi/2 if r.random()<.5 else -math.pi/2)))
    return P,M,C
def pond_edge(k=1.,n=720):
    """the outline of the pond, as in site2.py; the path round it runs between 1.10 and 1.19 of its size"""
    a=np.linspace(0,2*math.pi,n+1)[:-1];w=1+.05*np.sin(a*3+.6)+.035*np.sin(a*7+2.)+.02*np.sin(a*13);e=.62;return np.stack([-8+np.sign(np.cos(a))*np.abs(np.cos(a))**e*35*k*w,-140+np.sign(np.sin(a))*np.abs(np.sin(a))**e*46*k*w],-1)
def strollers(seed=77):
    """visitors on the path round the pond, away from the place where the viewer stands: most on the far side, looking up at the towers or strolling along"""
    r=np.random.default_rng(seed);L=[pond_edge(k) for k in(1.115,1.145,1.175)];n=len(L[0]);P=[];T=[];spots=[]
    def free(x,y,d=.55):return all(math.hypot(x-a,y-b)>d for a,b in T)
    def put_(k,x,y,a):
        if free(x,y) and y>-166:P.append((k,x,y,.165,a));T.append((x,y))
    tries=0
    while len(P)<58 and tries<600:
        tries+=1;j=int(r.integers(n));lane=int(r.integers(3));x,y=L[lane][j];far=y>-110
        if y<-160 or (not far and r.random()<.45) or any(abs(j-q)<7 for q in spots):continue
        d=L[lane][(j+3)%n]-L[lane][j-3];t=math.atan2(d[1],d[0])-math.pi/2+(0 if r.random()<.5 else math.pi);g=r.random();spots.append(j);nx,ny=math.cos(t),math.sin(t) # nx, ny: to the right of someone who walks this way
        look=math.atan2(-30.-y,-2.-x)-math.pi/2 # towards the facade
        if g<.30: # strolling, alone or in twos and threes
            for q in range(int(r.choice([1,2,2,3]))):put_('walk' if q%2 else 'walk2',x+nx*(q*.62-.5)+r.normal()*.07,y+ny*(q*.62-.5)+r.normal()*.07,t+r.normal()*.07)
        elif g<.62: # stopped to look up, one of them takes a picture
            for q in range(int(r.choice([1,2,2,3,4]))):put_(('photo','stand','hips','photo')[q],x+math.cos(look)*(q*.72-.6)+r.normal()*.10,y+math.sin(look)*(q*.72-.6)+r.normal()*.22,look+r.normal()*.22)
        elif g<.74: # a picture of friends with the towers behind them
            put_('photo',x,y,look);ux,uy=-math.sin(look),math.cos(look)
            for q in range(int(r.choice([1,2,2]))):put_('stand' if q else 'hips',x+ux*2.1+math.cos(look)*(q*.6-.3),y+uy*2.1+math.sin(look)*(q*.6-.3),look+math.pi+r.normal()*.12)
        elif g<.86: # with a child
            put_('walk',x,y,t);put_('child',x+nx*.55,y+ny*.55,t+r.normal()*.15)
        else:put_(('phone','stand','walk')[int(r.integers(3))],x,y,t if r.random()<.6 else r.uniform(0,6.28))
    return P
NUM=dict(walk=12,walk2=9,stand=8,phone=5,hips=4,photo=4,child=4)
def crowd():
    """the shapes, and which of them stands where (position, angle, size): people, scooters, cars and buses.  The same every time"""
    r=np.random.default_rng(11);P,M,C=places();H={k:[person(r,k) for i in range(n)] for k,n in NUM.items()};S=[[scooter(r,0) for i in range(7)],[scooter(r,1) for i in range(6)]];A=[];Bk=[]
    for k,x,y,z,a in P:q=r.uniform(.94,1.06);A.append((k,int(r.integers(len(H[k]))),x,y,z,a,q))
    for g,x,y,z,a in M:Bk.append((g,int(r.integers(len(S[g]))),x,y,z,a))
    import os
    if os.path.exists(D_+'strollers.on'): # numbers of their own, so that everybody else stays the same
        r=np.random.default_rng(91)
        for k,x,y,z,a in strollers():q=r.uniform(.94,1.06);H[k].append(person(r,k));A.append((k,len(H[k])-1,x,y,z,a,q)) # each of them a person of their own
    clear=lambda x,y:not(-90<x<52 and -206<y<-166) # the lawn before the pond and the street behind it: that is where the viewer stands
    A=[a for a in A if clear(a[2],a[3])];Bk=[b for b in Bk if clear(b[2],b[3])];C=[c for c in C if clear(c[1],c[2])]
    return H,S,A,Bk,C
def put():
    import bpy
    from mathutils import Matrix
    from mats import mk,ilink,M as mat_
    col=bpy.data.collections.get('folk')
    if col:
        for o in list(col.objects):bpy.data.objects.remove(o)
    else:col=bpy.data.collections.new('folk');bpy.context.scene.collection.children.link(col)
    for c in [c for c in bpy.data.collections if c.name.startswith('_src_folk')]:
        for o in list(c.objects):me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
        bpy.data.collections.remove(c)
    H,S,A,Bk,C=crowd();me=lambda n,s,m='awning':mk(n,s[0].astype('f4'),s[1].astype('i4'),None,s[2].astype('f4'),m,0,None,40)
    import os
    if os.path.exists(D_+'people.on'): # sculpted people (people5.py) in the places of the simple ones
        from mats import reg
        @reg('folk5')
        def _(g,n): # cloth, skin, leather: the colour of each part, uneven as real things are, with the grain of a weave
            P=g.n('ShaderNodeTexCoord').outputs['Object'];c=g.attr('tint').outputs[0];n1=g.noise(P,9.,5,.62);n2=g.noise(P,46.,3);c=g.mix(g.rng(n1,.32,.70),g.mix(1.,c,(.78,.78,.80),'MULTIPLY'),g.mix(1.,c,(1.14,1.13,1.10),'MULTIPLY'))
            g.set(Base_Color=c,Roughness=.80,Normal=g.bump(g.add(g.mul(n1,.010),g.mul(n2,.0022)),1.,.8),Sheen_Weight=.12);g.b.inputs['Specular IOR Level'].default_value=.32
        Z=np.load(D_+'people5.npz');H={k:[mk('folk_%s%d'%(k,i),Z['V_%s_%d'%(k,i)],Z['T_%s_%d'%(k,i)],None,Z['C_%s_%d'%(k,i)].astype('f4')/65535.,'folk5',1,None,62) for i in range(len(v))] for k,v in H.items()};print('sculpted people',sum(len(v) for v in H.values()))
    else:H={k:[me('folk_%s%d'%(k,i),p) for i,p in enumerate(v)] for k,v in H.items()}
    S=[[me('folk_s%s%d'%('cr'[g],i),p,'plastic') for i,p in enumerate(v)] for g,v in enumerate(S)];B=me('folk_bus',bus(),'plastic')
    for k,i,x,y,z,a,q in A:ilink(H[k][i],Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(q,4),col)
    for g,i,x,y,z,a in Bk:ilink(S[g][i],Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'),col)
    import cars3
    K=cars3.protos();nb=0
    for s,x,y,z,a in C:
        if s<45:ilink(B,Matrix.Translation((x,y,z))@Matrix.Rotation(a-math.pi/2,4,'Z'),col);nb+=1
        else:
            for m in K[s%len(K)]:ilink(m,Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'),col)
    bpy.context.view_layer.update();print('people',len(A),'scooters',len(Bk),'cars',len(C)-nb,'buses',nb,'objects',len(col.objects))
def loft(V,C,cuts,axis,n=4,round_=1.):
    """a simple hull with the outline of a shape: at every cut the box round what lies near it, as a ring of n corners; colours from the shape"""
    o=[a for a in(0,1,2) if a!=axis];R=[];K=[];h=V[:,axis];g=np.asarray(cuts,float);d=np.r_[g[1]-g[0],np.minimum(np.diff(g)[:-1],np.diff(g)[1:]),g[-1]-g[-2]] if len(g)>2 else np.full(len(g),g[-1]-g[0])
    for c,w in zip(g,d):
        q=np.abs(h-c)<=max(.55*w,.04)
        if not q.any():q=np.abs(h-c)<=np.abs(h-c).min()+.02
        lo,hi=V[q][:,o].min(0),V[q][:,o].max(0);m,e=(lo+hi)/2,(hi-lo)/2*round_;t=(np.arange(n)+.5)*2*math.pi/n;p=np.zeros((n,3));u=np.c_[np.cos(t),np.sin(t)];u=u/np.abs(u).max(1,keepdims=True) if n==4 else u;p[:,o]=m+u*e;p[:,axis]=c;R.append(p);K.append(np.tile(C[q].mean(0),(n,1)))
    P=np.vstack(R);T=[]
    for j in range(len(g)-1):
        for i in range(n):a,b=j*n+i,j*n+(i+1)%n;T+=[(a,b,b+n),(a,b+n,a+n)]
    for j in(0,len(g)-1):T+=[(j*n,j*n+i,j*n+i+1) for i in range(1,n-1)]
    T=np.array(T);q=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);f=(q*(P[T].mean(1)-P.mean(0))).sum(1)<0;T[f]=T[f][:,::-1];return P,T,np.vstack(K)
def stick(a,b,r,k):
    """a round bar from a to b with k sides, open at the ends"""
    d=(b-a)/np.linalg.norm(b-a);u=np.cross(d,[1.,0,0] if abs(d[0])<.7 else [0,1.,0]);u/=np.linalg.norm(u);v=np.cross(d,u);w=np.arange(k)*2*math.pi/k;c=np.outer(np.cos(w),u)*r+np.outer(np.sin(w),v)*r
    return np.vstack([a+c,b+c]),np.array([q for i in range(k) for q in((i,(i+1)%k,k+(i+1)%k),(i,k+(i+1)%k,k+i))])
def block8(c,s):
    P=np.array([(x,y,z) for z in(-.5,.5) for y in(-.5,.5) for x in(-.5,.5)])*np.array(s)+np.array(c,float);return P,np.array([(0,2,3),(0,3,1),(4,5,7),(4,7,6),(0,1,5),(0,5,4),(2,6,7),(2,7,3),(0,4,6),(0,6,2),(1,3,7),(1,7,5)])
def web(R=300.):
    """the same street life with few faces, for the page and for fitting the photographs to it: corners, faces, colour (linear), normals"""
    import cars3
    from web7 import vn,col,ALB
    H,S,A,Bk,C=crowd();h_={k:[loft(v[0],v[2],np.array([0,.45,.88,1.12,1.36,1.47,1.60,1.76])*v[0][:,2].max()/1.76,2) for v in q] for k,q in H.items()};s_=[[loft(v[0],v[2],[-1.02,-.70,-.25,.15,.42,.62,.88],1) for v in q] for q in S];K=[]
    for p in ([] if cars3.new() else cars3.arrays()): # the shapes of cars4.py have their own simple outlines, below
        V=np.vstack([a[0] for a in p.values()]).astype('f8');c=np.vstack([np.minimum(col(m if m in ALB else 'plastic',np.asarray(a[3])[:,:3].astype('f8') if len(a[3])==len(a[0]) else np.ones((len(a[0]),3))),1) for (m,_),a in p.items()]);x0,x1=V[:,0].min(),V[:,0].max();y0,y1=V[:,1].min(),V[:,1].max();ax=0 if x1-x0>y1-y0 else 1;a0,a1=(x0,x1) if ax==0 else (y0,y1);u=a0+(a1-a0)*np.array([0,.03,.17,.27,.40,.55,.72,.84,.97,1.]);low=V[:,2]<.62*V[:,2].max();b1=loft(V[low],c[low],u,ax);top=V[:,2]>.55*V[:,2].max();t0,t1=V[top][:,ax].min(),V[top][:,ax].max();hi=V[:,2]>.93*V[:,2].max();g0,g1=V[hi][:,ax].min(),V[hi][:,ax].max();b2=loft(V[top],c[top],np.unique(np.round([t0,(t0+g0)/2,g0,(g0+g1)/2,g1,(g1+t1)/2,t1],3)),ax,4,.93);K.append((np.vstack([b1[0],b2[0]]),np.vstack([b1[1],b2[1]+len(b1[0])]),np.vstack([b1[2],b2[2]])))
    if cars3.new(): # the shapes of cars4.py have their own simple outlines
        import cars4
        K=[]
        for k,(_,c_) in zip(cars3.NEW,cars3.KIND):
            L_=cars4.hull(k,cars4.CARC[c_]);o_=np.r_[0,np.cumsum([len(l[1]) for l in L_])];K.append((np.vstack([l[1] for l in L_]),np.vstack([l[2]+q for l,q in zip(L_,o_)]),np.vstack([l[3] for l in L_])))
    bv=bus();b=loft(bv[0],bv[2],[-6.03,-5.9,-2.,2.,5.9,6.03],1);V,T,N,L=[],[],[],[];o=0;near=lambda x,y:math.hypot(x+20,y)<R
    def add(p,x,y,z,a,q=1.):
        nonlocal o
        v,t,c=p;co,si=math.cos(a),math.sin(a);v=(v*q)@np.array([[co,si,0],[-si,co,0],[0,0,1]])+[x,y,z];V.append(v);T.append(t+o);L.append(c);n=v-v.mean(0);n[:,2]*=.6;N.append(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9));o+=len(v)
    import flow
    free=lambda x,y:flow.on() and bool(flow.lanes(x,y)) # the driving lanes belong to the moving cars
    n=[0,0,0]
    for k,i,x,y,z,a,q in A:
        if near(x,y) and not free(x,y) and not(flow.walks() and flow.walker(k,x,y)):add(h_[k][i],x,y,z,a,q);n[0]+=1
    for g,i,x,y,z,a in Bk:
        if near(x,y) and not free(x,y):add(s_[g][i],x,y,z,a);n[1]+=1
    for s,x,y,z,a in C:
        if near(x,y) and not free(x,y):add(b if s<45 else K[s%len(K)],x,y,z,a-math.pi/2 if s<45 else a);n[2]+=1
    # the lamps along the pavements, as city2.street() puts them up (the four sides of a block are alike, so its quarter turns do not matter)
    m_=0;rod=lambda a,b,r,k:(lambda t:(t[0],t[1]))(stick(np.array(a,float),np.array(b,float),r,k));iron=np.array(ALB['iron'][:3] if 'iron' in ALB else(.03,.032,.035),float)*1.
    P_=[rod((0,0,0),(0,0,7.67),.07,5),rod((0,0,7.67),(0,-1.8,8.17),.05,4),block8((0,-2.0,8.17),(.35,.8,.14))];o_=np.r_[0,np.cumsum([len(p[0]) for p in P_])];LV=np.vstack([p[0] for p in P_]);LT=np.vstack([np.asarray(p[1])+q for p,q in zip(P_,o_)]);LC=np.vstack([np.tile(iron,(len(P_[0][0])+len(P_[1][0]),1)),np.tile([.34,.34,.34],(len(P_[2][0]),1))])
    for b_ in json.load(open(D_+'web/out/scene.json'))['blocks']:
        if b_[0][0]!='N' or not near(b_[1],b_[2]):continue
        for k in range(4):
            y=k*math.pi/2;ca,sa=math.cos(y),math.sin(y)
            for t in(-34,-12,12,34):add((LV,LT,LC),b_[1]+ca*t+sa*60.6,b_[2]+sa*t-ca*60.6,.13,y);m_+=1
    print('street lamps',m_)
    print('people, scooters, cars for the page',n);return np.vstack(V),np.vstack(T),np.vstack(L),np.vstack(N)
if __name__=='__main__':
    V,T,C,N=web();print(len(V),'corners',len(T),'faces',V.min(0).round(1),V.max(0).round(1),'colour',C.mean(0).round(3))
