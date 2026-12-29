"""present-day visitors, sculpted: a posed body in trousers, shorts, skirts, shirts, jackets and coats with folds at the joints; shoes with soles, hands, a face that catches the light, hair, caps, rucksacks, bags, phones.
metres, feet at z=0, facing +y, 1.75 m before scaling.  make(dec,pose,seed,v) -> corners, faces, colours (linear).  python3 people5.py  builds all of folk.crowd() into people5.npz"""
import math,sys,numpy as np
from sdf import cone,ell,rough,_n,mesh,rot,I3
A=lambda *a:np.array(a,float)
D_='./'
def nrm(a):a=np.asarray(a,float);return a/(np.linalg.norm(a)+1e-12)
class Vol:
    def __init__(s,lo,hi,v):s.v=v;s.o=np.array(lo,float);s.F=np.full([int((h-l)/v)+2 for l,h in zip(lo,hi)],9.,'f4');s.g=None
    def c(s,a,b,ra,rb=None,k=.02,sub=False):cone(s.F,s.o,s.v,A(*a),A(*b),float(ra),float(ra if rb is None else rb),float(k),sub)
    def e(s,c,r,R=I3,k=.02,sub=False):ell(s.F,s.o,s.v,A(*c),A(*r),np.asarray(R,float).T.copy(),float(k),sub)
    def chain(s,P,r,k=.01):
        r=np.full(len(P),float(r)) if np.ndim(r)==0 else r
        for a,b,p,q in zip(P[:-1],P[1:],r[:-1],r[1:]):s.c(a,b,p,q,k)
    def xyz(s):
        if s.g is None:s.g=np.meshgrid(*[np.arange(n,dtype='f4')*s.v+o for n,o in zip(s.F.shape,s.o)],indexing='ij')
        return s.g
    def add(s,f,k=.02):h=np.maximum(k-np.abs(s.F-f),0)/k;s.F=(np.minimum(s.F,f)-h*h*k*.25).astype('f4')
    def cut(s,f):s.F=np.maximum(s.F,f).astype('f4')
    def box(s,c,h,r,R=I3,k=.01):
        X=s.xyz();p=np.stack([x-q for x,q in zip(X,c)],-1)@np.asarray(R,'f4');q=np.abs(p)-(np.asarray(h,'f4')-r);s.add(np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r,k)
    def mesh(s):
        F=s.F;F[0]=F[-1]=1;F[:,0]=F[:,-1]=1;F[:,:,0]=F[:,:,-1]=1
        if F.min()>=0:return np.zeros((0,3)),np.zeros((0,3),int)
        V,T=mesh(F,s.o,s.v);return V,T[:,::-1] # faces outwards
def folds(q,a,b,ra,rb,n,r,amp=.0075,near=1.,flat=1.):
    """ridges that run slantwise round a limb, closer together towards the joint at b"""
    a,b=A(*a),A(*b);d=b-a;L=np.linalg.norm(d);d/=L;u=nrm(np.cross(d,[.0,.99,.02]));w=np.cross(d,u)*flat
    for i in range(n):
        t=1-(1-r.uniform(.02,.98))**1 if near==0 else 1-abs(r.normal(0,.34));t=min(max(t,.05),.97);f=r.uniform(0,6.28);s=r.uniform(.5,1.15)*(1 if r.random()<.5 else -1);P=[]
        for j in range(4):
            h=t*L+(j/3-.5)*r.uniform(.05,.10);g=f+s*(j/3-.5)*1.7;R=ra+(rb-ra)*min(max(h/L,0),1);P.append(a+d*h+(u*math.cos(g)+w*math.sin(g))*(R-.001))
        q.chain(P,[amp*.5,amp,amp,amp*.5],.018)
def pose_(p,r,child):
    """joints: hips, knees, ankles with the foot's turn and pitch; shoulders, elbows, wrists; how the head is held"""
    J=dict(hip=[A(s*.088,0,.92) for s in(-1,1)],sh=[A(s*.176,-.005,1.396) for s in(-1,1)],turn=[-.12,.12],pit=[0.,0.],nod=0.,yaw=r.normal(0,.22),lean=0.,hold=None);st={'walk':.27,'walk2':.17,'child':.18}.get(p)
    if st:
        J['kn']=[A(-.082,-st*.10+.02,.480),A(.084,st*.66,.508)];J['an']=[A(-.080,-st-.05,.105+.22*max(st-.1,0)),A(.082,st+.01,.088)];J['pit']=[-.62 if st>.2 else -.34,.20 if st>.2 else .1];J['lean']=.022;J['el']=[A(-.232,.035,1.148),A(.232,-.125,1.160)];J['wr']=[A(-.205,.205,.965),A(.236,-.205,.918)];J['turn']=[-.08,.10]
        if r.random()<.22 and p!='child':i=int(r.integers(2));s=(-1,1)[i];J['el'][i]=A(s*.225,-.05,1.155);J['wr'][i]=A(s*.115,.135,1.335);J['strap']=i # a hand on the strap
    else:
        i=int(r.integers(2));s=(-1,1)[i];J['kn']=[None,None];J['an']=[None,None];J['kn'][i]=A(s*.080,.012,.492);J['an'][i]=A(s*.074,-.012,.085);J['kn'][1-i]=A(-s*.118,.062,.496);J['an'][1-i]=A(-s*.150,r.uniform(.0,.06),.085);J['turn'][1-i]=-s*r.uniform(.2,.5)
        for q in(0,1):J['hip'][q][0]+=s*.014
        h=lambda s:(A(s*.232,-.035,1.152),A(s*.232,.035,.905))
        if p=='photo':J['el']=[A(s*.215,.150,1.190) for s in(-1,1)];J['wr']=[A(s*.070,.335,1.470) for s in(-1,1)];J['nod']=-.16;J['hold']='photo';J['yaw']=0
        elif p=='hips':J['el']=[A(s*.375,-.075,1.165) for s in(-1,1)];J['wr']=[A(s*.176,.030,.990) for s in(-1,1)];J['nod']=r.uniform(-.38,.05)
        elif p=='phone':a,b=h(-1);J['el']=[a,A(.222,.000,1.140)];J['wr']=[b,A(.085,.235,1.205)];J['nod']=.46;J['hold']='phone';J['yaw']=0
        else:
            m=r.choice(['hang','pocket','cross','shade','bottle','strap'],p=[.18,.30,.16,.13,.11,.12]);J['nod']=r.uniform(-.42,.02);e=[h(-1),h(1)]
            if m=='pocket':e=[(A(s*.268,-.085,1.165),A(s*.178,.052,.945)) for s in(-1,1)]
            elif m=='cross':e=[(A(s*.232,.075,1.170),A(-s*.055,.165+.03*(s>0),1.185+.03*(s>0))) for s in(-1,1)]
            elif m=='shade':q=int(r.integers(2));s=(-1,1)[q];e[q]=(A(s*.315,.125,1.490),A(s*.085,.145,1.655));J['nod']=-.40
            elif m=='bottle':q=int(r.integers(2));s=(-1,1)[q];e[q]=(A(s*.225,.005,1.155),A(s*.165,.215,1.165));J['hold']=('bottle',q)
            elif m=='strap':q=int(r.integers(2));s=(-1,1)[q];e[q]=(A(s*.228,-.03,1.155),A(s*.118,.135,1.340));J['strap']=q
            J['arms']=m;J['el']=[e[0][0],e[1][0]];J['wr']=[e[0][1],e[1][1]]
    if J['lean']:
        for k in('sh','el','wr'):J[k]=[p_+[0,J['lean']*(p_[2]-.92)/.5,0] for p_ in J[k]]
    return J
def make(dec,pose,seed,v=.0155,faces=9000):
    r=np.random.default_rng(1000+seed);U=r.uniform;child=pose=='child';f=bool(dec['dress'] or r.random()<.5);w=dec['w'];J=pose_(pose,r,child);stout=0. if child else max(0.,r.normal(-.1,.55));top,leg,skin,hair=[A(*dec[k]) for k in('top','leg','skin','hair')];white=A(.70,.69,.66);O=[]
    out=lambda q,c:O.append((*q.mesh(),c))
    long_=dec['sleeve'];kind='dress' if dec['dress'] else (r.choice(['shirt','jacket','hoodie','coat','jumper'],p=[.27,.28,.17,.09,.19]) if long_ else 'tee');low='none' if dec['dress'] else ('shorts' if not long_ and r.random()<.42 else ('skirt' if f and r.random()<.16 else r.choice(['slim','straight','wide'],p=[.45,.42,.13])))
    if child and kind=='coat':kind='jacket'
    lift=J['an'];cw=.92 if f else 1.;hw=w*(1.03 if f else .97)
    # ---- legs
    lo,hi=(-.42,-.48,-.02),(.42,.50,1.12);S=Vol((-.46,-.48,-.01),(.46,.52,1.80),v*.92)
    if low in('slim','straight','wide'):
        q=Vol(lo,hi,v);e={'slim':(-.012,-.010),'straight':(0.,.004),'wide':(.010,.022)}[low]
        for h,k,a in zip(J['hip'],J['kn'],J['an']):
            q.c(h,k,.086*hw+e[0]*.5+stout*.006,.063+e[0],.03);q.c(k,a+A(0,0,.012),.061+e[0],.052+e[1],.02);folds(q,h,k,.083*hw,.061+e[0],5,r);folds(q,k,a,.060+e[0],.050+e[1],7,r,.0085);folds(q,a,k,.052+e[1],.060,3,r,.007)
        q.e((0,-.012,.925),(.158*hw,.112+.01*stout,.115),k=.03);[q.e((s*.066,-.062,.905),(.080,.066,.082),k=.03) for s in(-1,1)];folds(q,(-.10,.05,.86),(.10,.05,.86),.03,.03,4,r,.006,0);rough(q.F,_n,q.o,q.v,.0026,19.,2,.05,seed*.7);out(q,leg)
    elif low=='shorts':
        q=Vol((-.36,-.36,.40),(.36,.42,1.12),v)
        for h,k in zip(J['hip'],J['kn']):
            e=h+(k-h)*.80;q.c(h,e,.093*hw,.084,.03);folds(q,h,e,.09,.083,5,r)
        q.e((0,-.012,.925),(.160*hw,.116,.115),k=.03);[q.e((s*.066,-.062,.905),(.080,.066,.082),k=.03) for s in(-1,1)];X,Y,Z=q.xyz()
        for s,h,k in zip((-1,1),J['hip'],J['kn']):d=nrm(k-h);t=(X-h[0])*d[0]+(Y-h[1])*d[1]+(Z-h[2])*d[2]-np.linalg.norm(k-h)*.80;q.F=np.where(np.abs(X-(h[0]+k[0])/2)<.10,np.maximum(q.F,t),q.F).astype('f4')
        rough(q.F,_n,q.o,q.v,.0026,19.,2,.05,seed*.7);out(q,leg)
    if low in('shorts','skirt','none'):
        for h,k,a in zip(J['hip'],J['kn'],J['an']):S.c(h,k,.070,.050,.02);S.c(k,a,.047,.034,.02);m=k+(a-k)*.30;S.e(m+A(0,-.018,0),(.047,.050,.095),k=.02)
    if low=='skirt' or kind in('dress','coat'):
        hem={'skirt':U(.50,.66),'dress':U(.42,.62),'coat':U(.52,.66)}[low if low=='skirt' else kind];q=Vol((-.42,-.42,hem-.04),(.42,.42,1.16),v);X,Y,Z=q.xyz();t=np.clip((1.04-Z)/(1.04-hem),0,1);fl=.075 if kind!='coat' else .040;rx=(.140 if kind!='coat' else .165)*hw+.030*np.minimum(t*3,1)+fl*t;ry=(.112 if kind!='coat' else .135)+.022*np.minimum(t*3,1)+fl*.9*t;yc=.5*(J['an'][0][1]+J['an'][1][1])*t*.35
        th=np.arctan2(X,Y-yc);n=int(r.integers(6,10));ph=U(0,6);w_=t*(.010+.010*(kind=='dress'))*(np.sin(th*n+ph+1.2*np.sin(Z*5+ph))+.5*np.sin(th*(n+3)-ph+Z*4));q.add((np.sqrt((X/rx)**2+((Y-yc)/ry)**2)-1)*np.minimum(rx,ry)*.92-w_,.02);q.cut(hem-Z+.008*np.sin(th*3+ph));q.cut(Z-1.08)
        if kind=='coat':q.c((0,.30,hem-.1),(0,.17,1.02),.030,.008,.004,True)
        rough(q.F,_n,q.o,q.v,.0022,17.,2,.05,seed*.9);out(q,top if low!='skirt' else leg)
    # ---- shoes
    q=Vol((-.36,-.52,-.012),(.36,.58,.34),v*.72);B=Vol((-.36,-.52,-.012),(.36,.58,.34),v*.72);boot=long_ and r.random()<.22
    for a,t,p in zip(J['an'],J['turn'],J['pit']):
        R=rot('z',-t)@rot('x',p);c=a+R@A(0,.048,-.050);L=lambda x,y,z:c+R@A(x,y,z);q.e(L(0,.0,.012),(.0445,.130,.040),R,.015);q.e(L(0,-.070,.030),(.0385,.050,.050),R,.02);q.c(a+R@A(0,-.012,-.012),a+R@A(0,-.004,.022 if not boot else .075),.0435,.042,.015)
        X,Y,Z=q.xyz();d=R@A(0,0,1.);h=(X-c[0])*d[0]+(Y-c[1])*d[1]+(Z-c[2])*d[2];q.F=np.where((np.abs(X-c[0])<.12)&(np.abs(Y-c[1])<.22),np.maximum(q.F,-.016-h),q.F).astype('f4');X,Y,Z=B.xyz();h=(X-c[0])*d[0]+(Y-c[1])*d[1]+(Z-c[2])*d[2];lx=(X-c[0])*R[0,0]+(Y-c[1])*R[1,0]+(Z-c[2])*R[2,0];ly=(X-c[0])*R[0,1]+(Y-c[1])*R[1,1]+(Z-c[2])*R[2,1];e=np.sqrt((lx/.0460)**2+(ly/.1325)**2);B.add(np.maximum((e-1)*.045,np.abs(h+.022)-.0110),.002)
    sh=A(*dec['shoe']);out(q,sh);out(B,white if r.random()<.62 and not boot else A(.03,.028,.026))
    # ---- upper body
    hem=U(.86,.92) if kind in('tee','shirt') else (U(.84,.90) if kind!='dress' else .98);thick=dict(jacket=.013,hoodie=.012,coat=.016,jumper=.006).get(kind,0.);lean=J['lean'];q=Vol((-.50,-.34,.76),(.50,.56,1.74),v);g=lambda x,y,z:A(x,y+lean*(z-.92)/.5,z)
    q.e(g(0,-.004,.965),(.150*hw+thick+.006*stout,.108+thick+.012*stout,.135),k=.04);q.e(g(0,.002,1.110),(.132*w*cw+thick+.014*stout,.100+thick+.018*stout,.165),k=.05);q.e(g(0,-.006,1.285),(.158*w*(.95 if f else 1.)+thick,.108+thick,.165),k=.05);q.c(J['sh'][0]*[.80,1,1],J['sh'][1]*[.80,1,1],.056+thick,.056+thick,.05);[q.c(g(s*.030,-.022,1.468),J['sh'][i]*[.74,1,1]+A(0,0,.014),.032+thick*.5,.036+thick*.5,.045) for i,s in enumerate((-1,1))]
    X,Y,Z=q.xyz();px=(J['hip'][0][0]+J['hip'][1][0])/2;hx=np.interp(Z,[.80,.93,1.03],[.203*hw,.194*hw,.150*hw]).astype('f4')+thick+.008*stout;hy=np.interp(Z,[.80,.93,1.03],[.136,.129,.106]).astype('f4')+thick+.014*stout;ho=np.sqrt(((X-px*np.clip((1.05-Z)/.12,0,1))/hx)**2+((Y+.006)/hy)**2);q.add(np.maximum((ho-1)*hy,np.maximum(Z-1.03,.78-Z)),.045)
    if f:[q.e(g(s*.066,.082,1.265),(.058,.048+thick,.060),k=.04) for s in(-1,1)]
    if stout>.3:q.e(g(0,.060,1.040),(.125,.085+.03*stout,.125),k=.05)
    bare=[]
    for i,s in enumerate((-1,1)):
        a,b,c=J['sh'][i],J['el'][i],J['wr'][i];d=nrm(c-b)
        if long_ and kind!='dress' or (kind=='dress' and long_):q.c(a,b,.056+thick,.047+thick,.03);q.c(b,c-d*.012,.046+thick,.036+thick*.8,.015);folds(q,a,b,.055+thick,.047+thick,6,r,.0075);folds(q,c,b,.037+thick,.046+thick,6,r,.0075)
        else:
            m=a+(b-a)*.58;q.c(a,m,.060,.060,.03);folds(q,a,m,.058,.060,3,r,.006);X,Y,Z=q.xyz();e=nrm(b-a);t=(X-a[0])*e[0]+(Y-a[1])*e[1]+(Z-a[2])*e[2];l=np.linalg.norm(m-a);p2=(X-a[0]-t*e[0])**2+(Y-a[1]-t*e[1])**2+(Z-a[2]-t*e[2])**2;q.F=np.where((t>l*.5)&(p2<.095**2)&(np.abs(X)>.165),np.maximum(q.F,t-l),q.F).astype('f4');S.c(a+(b-a)*.35,b,.044,.038,.02);S.c(b,c,.038,.027,.012)
        bare.append((c,d))
    folds(q,g(-.02,.0,1.24),g(.01,.0,.94),.128*w*cw+thick,.146*hw+thick,10,r,.0080,0,.74+.10*stout)
    if kind=='hoodie':q.e(g(0,-.110,1.425),(.098,.056,.088),k=.03);q.chain([g(.075*math.cos(a),.010+.070*math.sin(a),1.472+.012*math.sin(a+1.6)) for a in np.linspace(-.5,3.64,9)],.020,.012)
    if kind in('shirt','jacket','coat'):q.chain([g(.060*math.cos(a),.002+.056*math.sin(a),1.482-.016*max(math.sin(a),0)) for a in np.linspace(-4.2,1.06,12)],.013+thick*.4,.008)
    X,Y,Z=q.xyz();op=kind in('jacket','coat') and r.random()<.72
    if op:q.c(g(0,.175+.02*stout,.72),g(0,.160+.02*stout,1.08),.062,.056,.004,True);q.c(g(0,.160+.02*stout,1.08),g(0,.150,1.28),.056,.048,.004,True);q.c(g(0,.150,1.28),g(0,.088,1.470),.048,.036,.004,True)
    elif kind in('tee','jumper','dress'):q.e(g(0,.055,1.505),(.062,.062,.040 if not f else .058),k=.006,sub=True)
    q.cut(hem+.012*np.sin(np.arctan2(X,Y)*2+seed)-Z);rough(q.F,_n,q.o,q.v,.0030,16.,3,.05,seed*1.1);VT=q.mesh();C=np.tile(top,(len(VT[0]),1))
    r.random();r.random()
    if kind in('jacket','coat') and not op:p=VT[0];C[(np.abs(p[:,0])<.008)&(p[:,1]>0)]*=.45 # the zip
    O.append((*VT,C))
    if op:
        q=Vol((-.24,-.20,.78),(.24,.30,1.56),v);[q.e(g(*c),e,k=.05) for c,e in(((0,-.004,.965),(.140*hw,.108+.012*stout,.135)),((0,.002,1.110),(.124*w*cw,.103+.018*stout,.165)),((0,-.006,1.285),(.145*w,.112,.165)))];folds(q,g(0,0,1.22),g(0,0,.93),.118,.134,6,r,.006,0,.78);X,Y,Z=q.xyz();q.cut(hem+.03-Z);q.e(g(0,.060,1.505),(.058,.058,.050),k=.006,sub=True);out(q,[white,A(.16,.17,.19),A(.05,.055,.07),A(.42,.45,.50),A(.35,.06,.05)][int(r.integers(5))])
    # ---- neck, hands
    N=g(0,-.012,1.43);H0=g(0,.012,1.600);S.c(N,H0+A(0,-.020,-.050),.053 if not f else .047,.047 if not f else .042,.02);S.e(g(0,.0,1.455),(.085,.062,.040),k=.03)
    for i,(c,d) in enumerate(bare):
        s=(-1,1)[i]
        if J.get('arms')=='pocket' and not J.get('strap')==i:continue
        R=np.stack([nrm(np.cross(d,[0,0,1.]) if abs(d[2])<.9 else A(0,1,0)),A(0,0,0),d],1);R[:,1]=np.cross(R[:,2],R[:,0]);S.c(c-d*.03,c+d*.02,.026,.026,.01);S.e(c+d*.062,(.036,.020,.050),R,.012);S.e(c+d*.108+R[:,1]*.010,(.031,.016,.042),R,.012);S.c(c+d*.035+R[:,0]*(-s)*.022,c+d*.085+R[:,0]*(-s)*.046+R[:,1]*.012,.013,.010,.01)
    X,Y,Z=S.xyz();out(S,skin)
    # ---- head
    hv=min(v*.60,.0095);Rh=rot('z',J['yaw'])@rot('x',-J['nod']);kh=1.17 if child else 1.;q=Vol((-.13,-.15,-.17),(.13,.16,.15),hv);fw=.94 if f else 1.
    q.e((0,-.018,.025),(.074*fw,.092,.088));q.e((0,.022,-.028),(.057*fw,.068,.080),k=.03);q.e((0,.036,-.072),(.040*fw,.043,.034),k=.025);q.e((0,.070,-.098),(.018,.015,.013),k=.02)
    for s in(-1,1):q.c((s*.006,.0865,.012),(s*.044*fw,.070,.012),.0085,.007,.012);q.e((s*.046*fw,.058,-.030),(.018,.018,.015),k=.02);q.e((s*.0290,.095,-.006),(.019,.016,.0125),k=.008,sub=True);q.e((s*.0285,.0775,-.007),(.0145,.0115,.0095),k=.003);q.e((s*.076*fw,-.006,-.012),(.009,.018,.028),k=.008)
    q.c((0,.083,.006),(0,.1085,-.031),.0075,.0115,.010);q.e((0,.0925,-.0580),(.021,.011,.0075),k=.005);q.e((0,.0905,-.0700),(.016,.010,.0075),k=.005);p,t=q.mesh();C=np.tile(skin,(len(p),1))
    def near(c,e):return (((p-A(*c))/A(*e))**2).sum(1)<1
    for s in(-1,1):C[near((s*.0285,.086,-.006),(.0125,.012,.0062))]=A(.045,.032,.026);C[near((s*.030,.088,.0125),(.020,.016,.0052))]=C[near((s*.030,.088,.0125),(.020,.016,.0052))]*.35+hair*.65;C[near((s*.040,.066,-.034),(.024,.026,.018))]*=A(1.10,.90,.88)
    C[near((0,.098,-.064),(.021,.016,.0085))]*=A(1.0,.58,.56)
    if not f and not child and r.random()<.38:b=(p[:,2]<-.044)&(p[:,1]>.0)&(p[:,1]+p[:,2]*.2>.002);C[b]=C[b]*.42+hair*.58 # a beard
    O.append(((p*kh)@Rh.T+H0,t,C));hs=r.choice(['long','pony','bun','bob','short'],p=[.44,.20,.10,.18,.08]) if f else r.choice(['short','thin','curly','long'],p=[.66,.16,.12,.06]);gear=r.choice(['none','cap','straw','sun'],p=[.62,.16,.05,.17]);gear='straw' if .40<=dec['acc']<.47 else gear;h=Vol((-.17,-.22,-.34),(.17,.17,.18),hv*1.1);X,Y,Z=h.xyz();th=.0105 if hs!='thin' else .0055
    h.e((0,-.020,.031),(.075*fw+th,.094+th,.086+th),k=.01);h.cut(Y-.010-np.maximum(Z-.036,0)*2.1);h.cut(-.066-Z)
    if hs in('long','bob'):L=.17 if hs=='long' else .115;h.e((0,-.048,-.075),(.088*fw,.062,L),k=.03);[h.c((s*.076*fw,-.004,.030),(s*.082*fw,.006,-.10 if hs=='bob' else -.17),.017,.014,.02) for s in(-1,1)]
    elif hs=='pony':h.c((0,-.112,.040),(0,-.142,-.020),.022,.026,.02);h.c((0,-.142,-.020),(0,-.128,-.150),.026,.010,.02)
    elif hs=='bun':h.e((0,-.104,.066),(.034,.034,.031),k=.012)
    elif hs=='curly':
        for i in range(70):
            z=1-1.5*(i+.5)/70;a=i*2.39996;x,y=math.sqrt(max(1-z*z,0))*math.cos(a),math.sqrt(max(1-z*z,0))*math.sin(a);c=A(x*.086,-.020+y*.104,.030+z*.098)
            if c[1]<.012+max(c[2]-.036,0)*2.0:h.e(c,(.018,.018,.017),k=.006)
    if gear=='cap':h.cut(Z-.052)
    elif gear=='straw':h.cut(Z-.070)
    rough(h.F,_n,h.o,h.v,.0040,46.,2,.04,seed*1.9);p,t=h.mesh();vr=np.random.default_rng(seed).random((8,));O.append(((p*kh)@Rh.T+H0,t,np.clip(hair*(1+.35*np.sin(p[:,[0]]*210+p[:,[1]]*90+vr[0]*6)),0,1)))
    def hd(q,c):p,t=q.mesh();O.append(((p*kh)@Rh.T+H0,t,np.tile(c,(len(p),1))))
    if gear=='cap':q=Vol((-.13,-.15,-.02),(.13,.24,.16),hv);q.e((0,-.016,.040),(.088,.107,.086));q.cut(.034-q.xyz()[2]);q.e((0,.118,.040),(.064,.066,.0085),rot('x',-.12),.008);hd(q,A(*[(.02,.03,.07),(.03,.03,.03),(.55,.54,.50),(.30,.05,.04),(.20,.20,.16)][int(r.integers(5))]))
    elif gear=='straw':q=Vol((-.23,-.25,.0),(.23,.24,.20),hv*1.2);q.e((0,-.01,.066),(.190,.200,.0125),k=.01);q.e((0,-.012,.090),(.090,.103,.074),k=.018);q.cut(q.xyz()[2]-.150);p,t=q.mesh();C=np.tile(A(.52,.43,.27),(len(p),1));C[(p[:,2]>.080)&(p[:,2]<.106)&(np.hypot(p[:,0],p[:,1]+.012)<.125)]=A(.05,.05,.06);O.append(((p*kh)@Rh.T+H0,t,C))
    if (gear=='sun' or (gear!='none' and r.random()<.4)) and not child:q=Vol((-.10,.03,-.05),(.10,.13,.04),hv*.8);[q.e((s*.031,.093,-.004),(.0245,.0065,.0190),rot('z',-s*.20),.002) for s in(-1,1)];q.c((-.012,.100,.002),(.012,.100,.002),.0045,.0045,.003);[q.c((s*.055,.088,.002),(s*.078,.010,.004),.0042,.0042,.002) for s in(-1,1)];hd(q,A(.012,.012,.013))
    # ---- what they carry
    acc=dec['acc'];ac=A(*dec['acol']) if dec.get('acol') is not None else A(.03,.03,.035)
    if acc<.22: # a rucksack with a front pocket and two straps
        q=Vol((-.30,-.46,.86),(.30,.24,1.54),v);yb=-.125-thick;q.box(g(0,yb-.075,1.205),(.150,.078,.225),.055,k=.01);q.box(g(0,yb-.160,1.120),(.115,.030,.105),.025,k=.012);q.chain([g(-.03,yb-.09,1.43),g(0,yb-.10,1.455),g(.03,yb-.09,1.43)],.009,.004)
        for s in(-1,1):q.chain([g(s*.075,yb-.01,1.400),g(s*.092,-.055,1.492+thick*.6),g(s*.098,.045,1.468+thick*.6),g(s*.102,.112+thick,1.375),g(s*.118,.112+thick,1.240),g(s*.140,.040,1.100),g(s*.120,yb,1.030)],.0155,.006)
        folds(q,g(0,yb-.08,1.35),g(0,yb-.08,1.02),.13,.14,5,r,.006,0);out(q,ac)
    elif acc<.40: # a bag at the hip, its strap over the other shoulder
        s=1;q=Vol((-.34,-.30,.68),(.40,.34,1.56),v);q.box(g(s*.255,.015,.880),(.048,.150,.110),.030,rot('y',-.10),.01);P=[g(s*.235,-.10,.965),g(s*.10,-.125-thick,1.160),g(-s*.045,-.105-thick,1.370),g(-s*.092,-.020,1.484+thick*.6),g(-s*.062,.092+thick,1.395),g(s*.075,.125+thick+.02*stout,1.180),g(s*.225,.10,.970)];q.chain(P,.0125,.006);out(q,ac)
    if J['hold']=='photo':c=(J['wr'][0]+J['wr'][1])/2+A(0,.055,.070);q=Vol(c-.12,c+.12,v*.45);q.box(c,(.077,.0062,.038),.004);out(q,A(.015,.015,.017))
    elif J['hold']=='phone':d=nrm(J['wr'][1]-J['el'][1]);c=J['wr'][1]+d*.10+A(0,.0,.035);q=Vol(c-.11,c+.11,v*.45);q.box(c,(.038,.0062,.076),.004,rot('x',.75));out(q,A(.015,.015,.017))
    elif isinstance(J['hold'],tuple):i=J['hold'][1];d=nrm(J['wr'][i]-J['el'][i]);c=J['wr'][i]+d*.09;q=Vol(c-.15,c+.17,v*.5);q.c(c-A(0,0,.075),c+A(0,0,.055),.031,.031,.004);q.c(c+A(0,0,.06),c+A(0,0,.115),.022,.013,.01);out(q,[A(.30,.42,.50),A(.45,.44,.42),A(.05,.09,.13)][int(r.integers(3))])
    V,T,C,o=[],[],[],0
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    tot=sum(len(t) for _,t,_ in O)
    for a,t,c in O:
        if not len(t):continue
        c=np.asarray(c,float)
        if faces and tot>faces: # fewer faces where the surface is flat
            n,m=fs.simplify(a.astype('f4'),t.astype('i4'),target_count=max(60,int(len(t)*faces/tot)),agg=5)
            if len(m)>20:
                if c.ndim==2:c=c[cKDTree(a).query(n)[1]]
                a,t=n.astype(float),m
        V.append(a);T.append(t+o);C.append(np.tile(c,(len(a),1)) if c.ndim==1 else c);o+=len(a)
    V,T,C=np.vstack(V),np.vstack(T),np.vstack(C);V[:,2]-=V[:,2].min();k=dec['k'];return V*k,T,C
def crowd5(vs=.0150,vg=.0190):
    """everybody of folk.crowd(), as single corner, face and colour lists"""
    import folk,time
    H=folk.crowd()[0];out={};n=0;t0=time.time()
    for k,L in H.items():
        for i,p in enumerate(L):
            near=i>=folk.NUM[k];V,T,C=make(p[3],k,n,vs if near else vg,9500 if near else 4500);out['V_%s_%d'%(k,i)]=V.astype('f4');out['T_%s_%d'%(k,i)]=T.astype('i4');out['C_%s_%d'%(k,i)]=(C.clip(0,1)*65535).round().astype('u2');n+=1
    return out,n,time.time()-t0
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');o,n,t=crowd5();np.savez(D_+'people5.npz',**o);print(n,'people',sum(len(o[k]) for k in o if k[0]=='T'),'faces',round(t),'s')
