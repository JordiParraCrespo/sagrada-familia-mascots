"""people who can walk, made from the sculpted visitors of people5.py: every corner knows which limb it belongs to and how much it follows hip, knee and ankle, or shoulder and elbow.
figures() -> list of dicts; python3 walkfig.py prints what there is and draws a contact sheet of a few steps (walkfig.jpg)"""
open('/proc/self/oom_score_adj','w').write('1000')
import sys,types,math,numpy as np
_m=types.ModuleType('sdf')
for _n in('cone','ell','rough','_n','mesh','rot','I3'):setattr(_m,_n,None)
sys.modules.setdefault('sdf',_m) # the sculpting itself is not needed here
import folk,people5
from qem import thin
D_='./'
def who():
    """what make() of people5.py decided for each of them before it began to sculpt: joints and clothes"""
    H=folk.crowd()[0];n=0;L=[]
    for k,F in H.items():
        for i,p in enumerate(F):
            if k in('walk','walk2','child'):
                dec=p[3];r=np.random.default_rng(1000+n);child=k=='child';f=bool(dec['dress'] or r.random()<.5);J=people5.pose_(k,r,child);0. if child else max(0.,r.normal(-.1,.55));long_=dec['sleeve']
                kind='dress' if dec['dress'] else (r.choice(['shirt','jacket','hoodie','coat','jumper'],p=[.27,.28,.17,.09,.19]) if long_ else 'tee');low='none' if dec['dress'] else ('shorts' if not long_ and r.random()<.42 else ('skirt' if f and r.random()<.16 else r.choice(['slim','straight','wide'],p=[.45,.42,.13])))
                L.append(dict(k=k,i=i,n=n,dec=dec,J=J,kind=str(kind),low=str(low),f=f,near=i>=folk.NUM[k]))
            n+=1
    return L
SMOOTH=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def seg(p,a,b):
    """distance to the line from a to b, and how far along it"""
    d=b-a;l=np.linalg.norm(d);t=((p-a)@d)/l/l;q=np.clip(t,0,1);return np.linalg.norm(p-a-q[:,None]*d,axis=1),t*l
def weights(P,T,J):
    """limb (1 2 legs, 3 4 arms; left first), and three weights: hip knee ankle, or shoulder elbow 0"""
    A=lambda v:np.asarray(v,float);n=len(P);lean=J['lean'];best=np.full(n,9.);limb=np.zeros(n,int);raw=np.zeros((n,3))
    yb=lean*(P[:,2]-.92)/.5;tor=np.sqrt((P[:,0]/.172)**2+((P[:,1]-yb)/.118)**2);tor=np.where((P[:,2]>.93)&(P[:,2]<1.47),tor,9.)
    tor=np.where((P[:,2]<=.93)&(P[:,2]>.80),np.minimum(np.sqrt((P[:,0]/.185)**2+(P[:,1]/.135)**2),2.),tor);best=tor.copy()
    for s in(0,1): # arms
        a,b,c=A(J['sh'][s]),A(J['el'][s]),A(J['wr'][s]);h=c+(c-b)/np.linalg.norm(c-b)*.15;d1,t1=seg(P,a,b);d2,t2=seg(P,b,h);d=np.minimum(d1/.064,d2/.056);k=(d<best)&(P[:,0]*(-1,1)[s]>.02);best=np.where(k,d,best);limb[k]=3+s
    for s in(0,1): # legs
        a,b,c=A(J['hip'][s]),A(J['kn'][s]),A(J['an'][s]);t=J['pit'][s];toe=c+np.array([0,.14*math.cos(t),.14*math.sin(t)])+np.array([0,.05*math.sin(t),-.05*math.cos(t)]);d=np.minimum(np.minimum(seg(P,a,b)[0]/.088,seg(P,b,c)[0]/.066),seg(P,c,toe)[0]/.062);k=(d<best)&(P[:,2]<.86);best=np.where(k,d,best);limb[k]=1+s
    free=limb==0;up=P[:,2]>1.05;side=(P[:,0]>0).astype(int);arm=limb>2;limb=np.where(free,np.where(up,3+side,1+side),limb)
    hi=(limb<3)&(P[:,2]>.80);limb=np.where(hi,1+side,limb) # above the crotch each side goes with its own leg
    for s in(0,1):
        a,b,c=A(J['hip'][s]),A(J['kn'][s]),A(J['an'][s]);u=(b-a)/np.linalg.norm(b-a)+(c-b)/np.linalg.norm(c-b);u/=np.linalg.norm(u);t=J['pit'][s];sh=(c-b)/np.linalg.norm(c-b);dn=np.array([0,math.sin(t),-math.cos(t)]);v=sh+dn;v/=np.linalg.norm(v);k=limb==1+s
        w1=1-SMOOTH(.755,.985,P[:,2]);w1*=np.where(P[:,2]>.77,SMOOTH(-.004,.055,np.abs(P[:,0])),1);raw[k,0]=w1[k];raw[k,1]=SMOOTH(-.075,.075,(P-b)@u)[k];raw[k,2]=SMOOTH(-.030,.030,(P-c)@v+.004)[k]
        a,b,c=A(J['sh'][s]),A(J['el'][s]),A(J['wr'][s]);d=(b-a)/np.linalg.norm(b-a);u=d+(c-b)/np.linalg.norm(c-b);u/=np.linalg.norm(u);k=(limb==3+s)&arm;raw[k,0]=SMOOTH(-.01,.13,(P-a)@d)[k];raw[k,1]=SMOOTH(-.05,.05,(P-b)@u)[k]
    raw[(limb<3)&(P[:,2]>.70),1:]=0;raw[(limb<3)&(P[:,2]>.30),2]=0
    e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.vstack([e,e[:,::-1]]);cnt=np.maximum(np.bincount(e[:,0],minlength=n),1)
    for _ in range(5): # nobody's jacket tears under the arm
        m=np.bincount(e[:,0],raw[e[:,1],0]*(limb[e[:,0]]==limb[e[:,1]]),minlength=n)/cnt;q=(limb>2)|(P[:,2]>.77);raw[:,0]=np.where(q,.5*raw[:,0]+.5*m,raw[:,0])
    raw[P[:,2]>1.47,0]=0
    for s in(0,1):
        if J.get('strap')==s:raw[limb==3+s]=0 # a hand on the strap stays there
    return limb,raw
def occluded(P,N,T,h=.03,dirs=40):
    """how much of the sky each corner sees past the figure itself"""
    lo=P.min(0)-.12;S=np.ceil((P.max(0)+.12-lo)/h).astype(int);G=np.zeros(S,bool);r=np.random.default_rng(1);c=P[T]
    for _ in range(6):b=r.dirichlet((1,1,1),len(T));q=np.floor((np.einsum('ij,ijk->ik',b,c)-lo)/h).astype(int);G[tuple(q.T)]=True
    z=1-2*(np.arange(dirs)+.5)/dirs;a=np.arange(dirs)*2.399963;d=np.c_[np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z];up=np.zeros(len(P));al=up.copy()
    for v in d:
        w=np.maximum(N@v,0)*(.55+.45*v[2]);o=np.ones(len(P),bool)
        for t in np.arange(.075,.52,h*.9):
            q=np.floor((P+N*.02+v*t-lo)/h).astype(int);ok=((q>=0)&(q<S)).all(1);o&=~(ok&G[tuple(q.clip(0,S-1).T)])
        g=np.where((v[2]<0)&(P[:,2]>1e-3),1.,1.);up+=w*o*g;al+=w
    return np.clip(up/np.maximum(al,1e-6),0,1)
def normals(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.zeros_like(P)
    for k in range(3):
        for j in range(3):N[:,j]+=np.bincount(T[:,k],n[:,j],minlength=len(P))
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def shells(V,T):
    """the separate bodies a figure is made of"""
    f=np.arange(len(V))
    while True:
        m=f[T].min(1);g=f.copy();np.minimum.at(g,T.ravel(),np.repeat(m,3));g=g[g]
        if (g==f).all():return f
        f=g
def thinned(V,T,C,goal):
    """each body with its share of the faces"""
    if len(T)<=goal:return V,T,C
    s=shells(V,T)[T[:,0]];O=[];A=lambda t:np.linalg.norm(np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]),axis=1).sum();ids,cn=np.unique(s,return_counts=True);w=np.array([A(T[s==i])**.8 for i in ids]);n=np.maximum(goal*w/w.sum(),0);o=0;Vs=[];Ts=[];Cs=[]
    for i,g in zip(ids,n):
        t=T[s==i];q,inv=np.unique(t,return_inverse=True);v,t=V[q],inv.reshape(-1,3);c=C[q]
        if g<5:continue # too small to be seen from there
        if len(t)>g:v2,t=thin(v,t,max(8,int(g)),edge=20.);v2=np.asarray(v2,float);j=np.empty(len(v2),int)
        else:v2=v;j=None
        if j is not None:
            for a in range(0,len(v2),256):j[a:a+256]=((v2[a:a+256,None]-v[None])**2).sum(2).argmin(1)
            c=c[j]
        Vs.append(v2);Ts.append(np.asarray(t)+o);Cs.append(c);o+=len(v2)
    return np.vstack(Vs),np.vstack(Ts),np.vstack(Cs)
SHIFT=.012 # people5.make() puts the soles on the ground at the end
def figure(w,faces=(1800,520,150)):
    Z=np.load(D_+'people5.npz');q='%s_%d'%(w['k'],w['i']);k=w['dec']['k'];V=Z['V_'+q].astype(float)/k;T=Z['T_'+q].astype(int);C=Z['C_'+q].astype(float)/65535.;J={a:([np.asarray(x,float)+[0,0,SHIFT] for x in b] if a in('hip','kn','an','sh','el','wr') else b) for a,b in w['J'].items()};out=[]
    top,leg=np.asarray(w['dec']['top'],float),np.asarray(w['dec']['leg'],float)
    for f in faces:
        v,t,c=thinned(V,T,C,f);limb,W=weights(v,t,J);N=normals(v,t);ao=occluded(v,N,t);cloth=np.zeros(len(v),int);col=c.copy()
        for z,u in((2,leg),(1,top)): # cloth that can have another colour on another person
            m=c@u/(u@u);e=np.abs(c-m[:,None]*u).max(1)/max(u.max(),.02);b=(e<.03)&(m>.35)&(m<1.02)&((v[:,2]<1.03) if z==2 else (v[:,2]>.70)&(v[:,2]<1.54));cloth[b]=z;col[b]=m[b,None]
        out.append(dict(V=v*k,T=t,N=N,C=col,ao=ao,limb=limb,W=W,cloth=cloth))
    R=lambda a,b:math.atan2(b[1]-a[1],a[2]-b[2]);j={a:[x*k for x in J[a]] for a in('hip','kn','an','sh','el','wr')};rest=[[R(j['hip'][s],j['kn'][s]),R(j['kn'][s],j['an'][s]),J['pit'][s],R(j['sh'][s],j['el'][s]),R(j['el'][s],j['wr'][s])] for s in(0,1)]
    return dict(name=q,lods=out,J=j,rest=rest,k=k,strap=J.get('strap'),top=top,leg=leg,child=w['k']=='child')
def usable():return [w for w in who() if w['low'] not in('skirt','none') and w['kind'] not in('coat','dress')]
if __name__=='__main__':
    L=who();U=usable();print(len(L),'who walk,',len(U),'with free legs; sculpted finely:',[(w['k'],w['i'],w['kind'],w['low'],'strap' if 'strap' in w['J'] else '') for w in U if w['near']])
