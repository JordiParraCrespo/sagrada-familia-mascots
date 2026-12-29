# Eixample blocks: real openings, balconies, shops, roof terraces, cars; three levels of detail
import geo2,math,pickle,sys,time
from geo2 import *
def hx(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return np.array([x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c])
WALL=[hx(c) for c in('E6D3AE','DDB67E','D3BB8E','E0B898','CFC8B8','C98E66','EFE8DA','BFBD9E','D9C7A4','E9DCC0','C9A877','B98A66','E4D6C2','D8CBB4')]
BRICK=[hx(c) for c in('A9684A','8E5238','B87F5C','9A6047')]
PARTY=[hx(c) for c in('C2A27C','B98F68','D8CCB6','A79A88','9C6248','CDBB9C','BCA58A')]
ROOF=[hx(c)/.75 for c in('A2553A','96492F','B06A4A','8D5742','B9805F','A89A8A','7E4A38','AD5F42','C4C0B8')]
SHUT=[hx(c) for c in('3F5B44','6A4A32','D9D2C2','8A6B4A','4D5F66','B9A98C','7C3B2C','55704F')]
AWN=[hx(c) for c in('2F6B45','D9C08A','B5502E','E2DCCB','3C5E86','8C2A22','C98A2C')]
class Acc:
    def __init__(s):s.q={};s.b={}
    def quad(s,m,a,b,c,d,col=(1,1,1)):s.q.setdefault(m,[]).append((a,b,c,d));s.q.setdefault(m+'#',[]).append(col)
    def box(s,m,c,sz,yaw=0.,col=(1,1,1)):s.b.setdefault(m,[]).append((*c,*sz,yaw,*col))
    def flush(s):
        for m in [k for k in s.q if k[-1]!='#']:
            P=np.array(s.q[m],float);n=len(P);C=np.array(s.q[m+'#'],float);T=(np.arange(n)[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3);L1=np.linalg.norm(P[:,1]-P[:,0],axis=1);L2=np.linalg.norm(P[:,3]-P[:,0],axis=1);o=geo2.rng.random((n,2))*7
            if m=='win' or m=='shutter':uv=np.stack([np.stack([0*L1,0*L1],1),np.stack([L1,0*L1],1),np.stack([L1,L2],1),np.stack([0*L1,L2],1)],1);add(m,P,T,uv[:,[0,1,2,0,2,3]].reshape(-1,2),np.repeat(C,4,0))
            else:add(m,P,T,None,np.repeat(C,4,0))
        for m,B in s.b.items():B=np.array(B,float);boxes(m,B[:,:3],B[:,3:6],B[:,6],B[:,7:10])
        s.q={};s.b={}
class NoAcc(Acc):
    def quad(s,*a,**k):0
    def box(s,*a,**k):0
    def flush(s):0
YARD={}
def yard(A,seed,det):
    import yards;return yards.yard(A,seed,det)
def facade(A,p,q,z0,fl,fh,st,col,r,det,rear=False,shop=True):
    """wall from p to q (2D, outward normal on the right-hand side), fl floors"""
    p=np.array(p,float);q=np.array(q,float);w=np.linalg.norm(q-p);u=(q-p)/w;n=np.array([u[1],-u[0]]);yaw=math.atan2(u[1],u[0]);P=lambda s,z,d=0.:(p[0]+u[0]*s+n[0]*d,p[1]+u[1]*s+n[1]*d,z);R=r.random
    pitch,ww,sill,head={'A':(2.9,1.15,.12,2.65),'B':(3.4,2.1,.95,2.35),'C':(2.6,2.35,.7,2.7),'R':(3.1,1.9,.5,2.5)}[st];nb=max(1,int(round(w/pitch)));pt=w/nb;ww=min(ww,pt-.5);H=z0+fl*fh;g0=1 if shop else 0;wm='wall';trim=np.minimum(col*1.12+.02,1.);sc=SHUT[int(R()*len(SHUT))];rd=.30;fr=np.array([.85,.83,.78]) if R()<.6 else hx('5A4636')
    xs=[(b+.5)*pt for b in range(nb)]
    # piers and spandrels
    z1=z0+g0*fh+(.6 if g0 else 0);edges=[0.]+[x+s*ww/2 for x in xs for s in(-1,1)]+[w]
    for k in range(0,len(edges),2):A.quad(wm,P(edges[k],z1),P(edges[k+1],z1),P(edges[k+1],H),P(edges[k],H),col)
    for b,x in enumerate(xs):
        a0,a1=x-ww/2,x+ww/2;zp=z1
        for j in range(g0,fl):
            zf=z0+j*fh+(.6 if g0 else 0);s0,s1=zf+sill,min(zf+head,zf+fh-.3)
            if zf+fh>H+1.:continue
            A.quad(wm,P(a0,zp),P(a1,zp),P(a1,s0),P(a0,s0),col);zp=s1
            lit=R();cur=(R()**1.6*.9,R(),0)
            if det==0:A.quad('win',P(a0,s0,.0),P(a1,s0,.0),P(a1,s1,.0),P(a0,s1,.0),cur)
            else:
                for a,b_,c,d in((P(a0,s0),P(a0,s0,-rd),P(a0,s1,-rd),P(a0,s1)),(P(a1,s0,-rd),P(a1,s0),P(a1,s1),P(a1,s1,-rd)),(P(a0,s1,-rd),P(a1,s1,-rd),P(a1,s1),P(a0,s1)),(P(a0,s0),P(a1,s0),P(a1,s0,-rd),P(a0,s0,-rd))):A.quad(wm,a,b_,c,d,col*.95)
                A.quad('win',P(a0,s0,-rd),P(a1,s0,-rd),P(a1,s1,-rd),P(a0,s1,-rd),cur)
                if det>1:
                    for a,b_ in((x-.03,x+.03),(a0,a0+.06),(a1-.06,a1)):A.quad('plastic',P(a,s0,-rd+.04),P(b_,s0,-rd+.04),P(b_,s1,-rd+.04),P(a,s1,-rd+.04),fr)
                    A.quad('plastic',P(a0,s1-.55,-rd+.045),P(a1,s1-.55,-rd+.045),P(a1,s1-.49,-rd+.045),P(a0,s1-.49,-rd+.045),fr)
            if R()<(.5 if st!='C' else .15):
                f=.25+.75*R();zz=s1-(s1-s0)*f;dd=-rd+.10 if det else .02;A.quad('shutter',P(a0,zz,dd),P(a1,zz,dd),P(a1,s1,dd),P(a0,s1,dd),sc if R()<.8 else SHUT[int(R()*len(SHUT))])
            elif st=='A' and det and R()<.5: # open folding shutters against the wall
                for sg in(-1,1):e=x+sg*(ww/2);f_=sorted((e,e+sg*.42));A.quad('shutter',P(f_[0],s0,.05),P(f_[1],s0,.05),P(f_[1],s1,.05),P(f_[0],s1,.05),sc)
            if st=='A':
                if det:A.box('cornice',P(x,s1+.16,.06),(ww+.5,.18,.20),yaw,trim)
                bw=ww+.95;c=P(x,zf+.02,.40);A.box('cornice',c,(bw,.85,.14),yaw,trim*.92)
                if det:
                    rail(A,P,x-bw/2,x+bw/2,zf+.09,.78,det,r)
                    if R()<.16:A.quad('awning',P(a0-.2,s1+.05,.05),P(a1+.2,s1+.05,.05),P(a1+.2,s1-.75,.95),P(a0-.2,s1-.75,.95),AWN[int(R()*7)])
        A.quad(wm,P(a0,zp),P(a1,zp),P(a1,H),P(a0,H),col)
    if st in 'BR' and not(rear and R()<.35): # balcony bands
        solid=R()<.45;bc=col*.9 if R()<.5 else BRICK[int(R()*4)];k0=.4 if st=='B' else .15;aw=AWN[int(R()*7)];dep=1.35 if st=='B' else 1.1;gl=st=='R' and R()<.55
        for j in range(g0,fl):
            zf=z0+j*fh+(.6 if g0 else 0);A.box('cornice',P(w/2,zf-.02,dep/2),(w-k0*2,dep,.22),yaw,trim)
            if gl:
                A.quad('win',P(k0,zf+1.0,dep),P(w-k0,zf+1.0,dep),P(w-k0,zf+2.6,dep),P(k0,zf+2.6,dep),(R()*.6,R(),0));A.quad(wm,P(k0,zf,dep),P(w-k0,zf,dep),P(w-k0,zf+1.,dep),P(k0,zf+1.,dep),trim);A.box('cornice',P(w/2,zf+2.72,dep/2),(w-k0*2,dep+.1,.2),yaw,trim)
                if det:
                    for x in np.arange(k0,w-k0+.1,1.05):A.box('plastic',P(x,zf+1.8,dep+.02),(.08,.07,1.7),yaw,(.86,.85,.82))
            elif solid:A.box('wall',P(w/2,zf+.5,dep-.06),(w-k0*2,.12,1.0),yaw,bc)
            else:rail(A,P,k0,w-k0,zf+.09,dep-.05,det,r)
            if R()<.4 and det:x=pt*int(R()*nb);A.quad('awning',P(x+.1,zf+2.55,.1),P(x+pt-.1,zf+2.55,.1),P(x+pt-.1,zf+1.75,dep+.35),P(x+.1,zf+1.75,dep+.35),aw)
            if det>1 and R()<.7:x=k0+R()*(w-k0*2);clump(A,P(x,zf+.6,dep-.3),.35+.3*R(),14,r)
    if g0: # shop floor
        A.quad(wm,P(0,H),P(w,H),P(w,H+.02),P(0,H+.02),col);zt=z0+3.55;ns=max(1,int(round(w/4.6)));ps=w/ns;base=col*.8 if R()<.6 else hx('8D857A');A.quad('wall',P(0,zt),P(w,zt),P(w,z1),P(0,z1),col*.97)
        for k in range(ns):
            a,b=k*ps+.35,(k+1)*ps-.35;A.quad('wall',P(k*ps,z0),P(a,z0),P(a,zt),P(k*ps,zt),base);A.quad('wall',P(b,z0),P((k+1)*ps,z0),P((k+1)*ps,zt),P(b,zt),base);t=R()
            if t<.3:A.quad('shutter',P(a,z0,-.12),P(b,z0,-.12),P(b,zt,-.12),P(a,zt,-.12),hx('8E9194')*(.7+.5*R()))
            else:A.quad('win',P(a,z0,-.4),P(b,z0,-.4),P(b,zt,-.4),P(a,zt,-.4),(R()*.25,.5,0));A.box('plastic',P((a+b)/2,zt-.42,-.1),(b-a,.12,.75),yaw,AWN[int(R()*7)]*.8 if R()<.7 else (.75,.74,.7))
            if t>.62 and det:A.quad('awning',P(a,zt-.6,.05),P(b,zt-.6,.05),P(b,zt-1.25,1.5),P(a,zt-1.25,1.5),AWN[int(R()*7)])
        A.box('cornice',P(w/2,z1-.12,.18),(w,.5,.28),yaw,trim)
    if st=='A':
        A.box('cornice',P(w/2,H-.18,.28),(w,.75,.36),yaw,trim);A.box('cornice',P(w/2,H-.55,.12),(w,.36,.22),yaw,trim)
        if det>1:
            x=np.arange(.35,w,.7)
            for s in x:A.box('cornice',P(s,H-.46,.36),(.18,.34,.26),yaw,trim)
    else:A.box('cornice',P(w/2,H-.1,.1),(w,.4,.24),yaw,trim)
    return H
def rail(A,P,a,b,z,d,det,r):
    I='iron';m=(a+b)/2;p0=np.array(P(a,z,d));p1=np.array(P(b,z,d));yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    A.box(I,P(m,z+1.0,d),(b-a,.05,.05),yaw);A.box(I,P(m,z+.08,d),(b-a,.03,.03),yaw)
    for x in(a,b):A.box(I,P(x,z+1.0,d/2),(.04,d,.05),yaw);A.box(I,P(x,z+.5,d),(.04,.04,1.),yaw)
    if det>1:
        for x in np.arange(a+.13,b,.13):A.box(I,P(x,z+.53,d),(.022,.022,.92),yaw)
        for x in(a,b):
            for q in np.arange(.13,d,.15):A.box(I,P(x,z+.53,q),(.022,.022,.92),yaw)
    elif det==1:
        for x in np.arange(a+.3,b,.32):A.box(I,P(x,z+.53,d),(.05,.03,.92),yaw)
def clump(A,c,s,n,r,m='leafc',flat=.8):
    d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=np.array(c)+d*s*np.array([1,1,flat])*r.random((n,1))**.4;u=r.normal(size=(n,3));u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(u,d);v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-6;k=s*r.uniform(.22,.45,(n,1));g=r.uniform(.6,1.3,n)
    for i in range(n):A.quad(m,tuple(p[i]-u[i]*k[i]),tuple(p[i]+v[i]*k[i]*.6),tuple(p[i]+u[i]*k[i]),tuple(p[i]-v[i]*k[i]*.6),(g[i],g[i],g[i]))
def roofs(A,p,q,qi,pi_,H,col,r,det):
    """parapets and everything that stands on a Barcelona roof terrace"""
    R=r.random;p,q,qi,pi_=[np.array(x,float) for x in(p,q,qi,pi_)];u=(q-p)/np.linalg.norm(q-p);yaw=math.atan2(u[1],u[0]);rc=ROOF[int(R()*len(ROOF))];A.quad('rooff',(*p,H),(*q,H),(*qi,H),(*pi_,H),rc)
    B=lambda s,t:(p*(1-s)+q*s)*(1-t)+(pi_*(1-s)+qi*s)*t;w=np.linalg.norm(q-p);dp=np.linalg.norm(pi_-p);trim=col*1.05
    for a,b,h in((p,q,1.05),(q,qi,.8+.9*R()),(qi,pi_,1.0),(pi_,p,.8+.9*R())):d=b-a;L=np.linalg.norm(d);c=(a+b)/2;y=math.atan2(d[1],d[0]);A.box('wall',(c[0],c[1],H+h/2),(L,.24,h),y,trim);A.box('cornice',(c[0],c[1],H+h+.03),(L+.1,.36,.08),y,(.78,.62,.5) if R()<.5 else trim)
    if R()<.7:s=.3+.4*R();a,b=B(s,.05),B(s,.95);c=(a+b)/2;d=b-a;A.box('wall',(c[0],c[1],H+.5),(np.linalg.norm(d),.16,1.0),math.atan2(d[1],d[0]),trim)
    # stair head, sometimes with a second volume
    for k in range(1+(R()<.55)):
        c=B(.2+.6*R(),.3+.4*R());s=(3+2.5*R(),2.8+2.5*R(),2.5+.8*R());wc=trim if R()<.6 else PARTY[int(R()*7)];A.box('wall',(c[0],c[1],H+s[2]/2),s,yaw,wc);A.box('rooff',(c[0],c[1],H+s[2]+.06),(s[0]+.3,s[1]+.3,.14),yaw,ROOF[int(R()*9)])
        if det:n=np.array([u[1],-u[0]]);dd=c+n*(s[1]/2+.02);A.box('plastic',(dd[0],dd[1],H+1.05),(.85,.05,2.05),yaw,SHUT[int(R()*8)]);e=c+u*(s[0]/2+.02);A.box('win',(e[0],e[1],H+1.6),(.05,.9,.8),yaw,(.1,.5,0))
        if R()<.35:A.box('plastic',(c[0],c[1],H+s[2]+.75),(1.3,1.3,1.2),yaw,(.62,.62,.6))
    # skylight over the stairwell and light wells
    if R()<.75:
        c=B(.25+.5*R(),.2+.6*R());L,W=3.4+2*R(),2.;A.box('wall',(c[0],c[1],H+.4),(L,W,.8),yaw,trim);a=u*L/2;n=np.array([-u[1],u[0]])*W/2;z=H+.8
        for sg in(-1,1):A.quad('win',(*(c-a+n*sg),z),(*(c+a+n*sg),z),(*(c+a),z+.9),(*(c-a),z+.9),(.55,1.,0))
        for sg in(-1,1):A.quad('sheet',(*(c+a*sg-n),z),(*(c+a*sg+n),z),(*(c+a*sg),z+.9),(*(c+a*sg),z+.9),(1.2,1.2,1.2))
        if det:
            for t in np.linspace(-1,1,6):
                for sg in(-1,1):e0=c+a*t+n*sg;e1=c+a*t;A.quad('plastic',(*(e0-u*.04),z+.02),(*(e0+u*.04),z+.02),(*(e1+u*.04),z+.92),(*(e1-u*.04),z+.92),(.8,.8,.78))
    if R()<.8:c=B(.15+.7*R(),.2+.6*R());A.box('wall',(c[0],c[1],H+.45),(3.2,2.6,.9),yaw,trim);A.box('dark',(c[0],c[1],H+.5),(2.8,2.2,.84),yaw)
    for k in range(2+int(3*R())): # chimney stacks
        c=B(.06+.88*R(),.08+.84*R());h=1.2+1.4*R();m=int(1+2*R());A.box('wall',(c[0],c[1],H+h/2),(.5*m+.2,.55,h),yaw,BRICK[int(R()*4)]/.86 if R()<.5 else trim);A.box('cornice',(c[0],c[1],H+h+.08),(.5*m+.4,.75,.12),yaw,(.7,.62,.52))
        if det:
            for g in range(m):e=c+u*(g-(m-1)/2)*.5;A.box('rooff',(e[0],e[1],H+h+.32),(.24,.24,.4),yaw,(1.2,.7,.5))
    if det:
        for k in range(1+int(4*R())):c=B(.08+.84*R(),.06+.88*R());A.box('plastic',(c[0],c[1],H+.55),(.9,.38,.85),yaw+(pi/2)*(R()<.5),(.72,.71,.68));A.box('iron',(c[0],c[1],H+.08),(1.,.5,.12),yaw)
        for k in range(1+int(2*R())): # aerials
            c=B(.1+.8*R(),.1+.8*R());h=3+2.5*R();A.box('galvp',(c[0],c[1],H+h/2),(.05,.05,h),yaw)
            for g in range(5):A.box('galvp',(c[0],c[1],H+h-.1-.22*g),(.9-.1*g,.025,.025),yaw+R()*.05)
        if R()<.16: # solar panels
            c=B(.35+.3*R(),.35+.3*R())
            for g in range(3+int(4*R())):e=c+u*(g*1.15-2);n=np.array([-u[1],u[0]]);A.quad('solar',(*(e-n*.8),H+.35),(*(e+u*1.05-n*.8),H+.35),(*(e+u*1.05+n*.7),H+1.25),(*(e+n*.7),H+1.25))
        if R()<.5: # terrace life: awning, pots
            c=B(.2+.6*R(),.12);A.box('awning',(c[0],c[1],H+2.5),(4,2.6,.05),yaw,AWN[int(R()*7)])
            for sx in(-1.9,1.9):
                for sy in(-1.2,1.2):e=c+u*sx+np.array([-u[1],u[0]])*sy;A.box('iron',(e[0],e[1],H+1.25),(.06,.06,2.5),yaw)
        if det>1 and R()<.7:
            for k in range(int(3+6*R())):c=B(.04+.92*R(),.05 if R()<.6 else .95);A.box('rooff',(c[0],c[1],H+.2),(.45,.45,.4),yaw,(1.3,.75,.5));clump(A,(c[0],c[1],H+.75),.35+.35*R(),16,r)
def building(A,p,q,qi,pi_,r,det,nb=None):
    R=r.random;fl=int(r.choice([5,6,6,7,7,8,8,9]));fh=3.35;st=r.choice(['A','A','A','A','B','B','C']) if R()<.95 else 'C';col=WALL[int(R()*len(WALL))]*(.85+.3*R());col=BRICK[int(R()*4)]/.86 if st in 'BC' and R()<.45 else col;p,q,qi,pi_=[np.array(x,float) for x in(p,q,qi,pi_)];H0=.0
    H=facade(A,p,q,H0,fl,fh,st,col,r,det);rc=WALL[int(R()*len(WALL))];Hr=facade(A,qi,pi_,H0+3.6,fl-1,fh,'R',rc*.96,r,min(det,1),True,False);H=max(H,H0)
    # rear wall top-up, party walls
    A.quad('wall',(*qi,Hr),(*pi_,Hr),(*pi_,H),(*qi,H),rc);A.quad('wall',(*qi,0),(*pi_,0),(*pi_,H0+3.6),(*qi,H0+3.6),rc*.8);pc=PARTY[int(R()*7)]*(.85+.3*R())
    for a,b in((q,qi),(pi_,p)):A.quad('wallt',(*a,0),(*b,0),(*b,H),(*a,H),pc)
    if R()<.42 and st!='C': # attic floor set back from the street
        n=(pi_-p)/np.linalg.norm(pi_-p);k=3.2;P_,Q_=p+n*k,q+n*k;Pi,Qi=pi_-n*2.8,qi-n*2.8;H2=facade(A,P_,Q_,H,1,3.0,'R',col*1.05,r,det,True,False);A.quad('rooff',(*p,H),(*q,H),(*qi,H),(*pi_,H),ROOF[int(R()*9)])
        for a,b in((Q_,Qi),(Qi,Pi),(Pi,P_)):A.quad('wall',(*a,H),(*b,H),(*b,H2),(*a,H2),col*1.02)
        d=q-p;c=(p+q)/2;A.box('wall',(c[0],c[1],H+.5),(np.linalg.norm(d),.24,1.0),math.atan2(d[1],d[0]),col*1.05);d=qi-pi_;c=(pi_+qi)/2;A.box('wall',(c[0],c[1],H+.5),(np.linalg.norm(d),.24,1.0),math.atan2(d[1],d[0]),col*1.05);roofs(A,P_,Q_,Qi,Pi,H2,col,r,det)
    else:roofs(A,p,q,qi,pi_,H,col,r,det)
# ------------------------------------------------------------------ cars
def car(kind,col,o,yaw,A2):
    """lofted car body; front towards +x before rotation"""
    L,W,tp={'hatch':(4.05,1.78,0),'sedan':(4.6,1.82,1),'suv':(4.5,1.86,2),'van':(5.2,2.0,3),'taxi':(4.6,1.82,1)}[kind];x=np.linspace(-L/2,L/2,27);t=(x+L/2)/L
    roof={0:([0,.03,.10,.30,.55,.70,.86,.97,1],[.62,.95,1.28,1.47,1.44,1.02,.86,.70,.55]),1:([0,.03,.17,.30,.45,.60,.74,.92,.98,1],[.60,.93,1.0,1.36,1.44,1.38,.98,.80,.66,.55]),2:([0,.03,.09,.28,.58,.72,.90,.98,1],[.70,1.1,1.50,1.66,1.62,1.13,.98,.78,.6]),3:([0,.02,.06,.4,.74,.88,.97,1],[.8,1.85,1.98,2.02,1.95,1.18,.92,.6])}[tp]
    zr=np.interp(t,*roof);belt=np.minimum(np.interp(t,[0,.2,.7,1],[.92,.92,.88,.70])+{0:0,1:0,2:.12,3:.22}[tp],zr);w=W/2*np.interp(t,[0,.05,.2,.8,.94,1],[.86,.96,1,1,.92,.74]);gh=np.clip((zr-belt)/.45,0,1);ins=1-.17*gh;S=[]
    for k in range(27):
        a=w[k];S.append([(0,.24),(a*.93,.24),(a*.99,.42),(a*1.0,.62),(a*.985,belt[k]),(a*ins[k]*1.0,max(zr[k]-.10,belt[k])),(a*ins[k]*.86,zr[k]),(0,zr[k]+.015)])
    S=np.array(S);m=S.shape[1];V=np.concatenate([np.stack([np.repeat(x[:,None],m,1),S[...,0],S[...,1]],-1),np.stack([np.repeat(x[:,None],m,1),-S[...,0],S[...,1]],-1)[:,::-1]],1);c,s=math.cos(yaw),math.sin(yaw);Rm=np.array([[c,-s,0],[s,c,0],[0,0,1]]);tr=lambda P:P@Rm.T+np.array(o);n=2*m;I=np.arange(27*n).reshape(27,n);J=np.c_[I,I[:,:1]];a_,b_,c_,d_=J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:]
    gl=np.zeros((26,n),bool);side=(gh[:-1]>.35)&(gh[1:]>.35);pil=np.zeros(26,bool);pil[[int(26*q) for q in({0:(.36,.56),1:(.42,.56),2:(.34,.54),3:(.62,)}[tp])]]=1
    if tp==3:side&=t[:-1]>.62
    for q in(4,n-6):gl[:,q]=side&~pil
    slope=np.abs(np.diff(zr))/(L/26);sc=(slope>.30)&(gh[:-1]+gh[1:]>.25)&(gh[:-1]+gh[1:]<1.95)
    for q in(5,6,n-8,n-7):gl[:,q%n]|=sc
    Vt=tr(V.reshape(-1,3));tc=np.broadcast_to(np.asarray(col,float),(len(Vt),3)).copy()
    if kind=='taxi':tc[:]=(.012,.012,.014);dr=(np.abs(V.reshape(-1,3)[:,0]+.05)<1.05)&(V.reshape(-1,3)[:,2]<.93)&(np.abs(V.reshape(-1,3)[:,1])>.5);tc[dr]=(.85,.50,.02)
    for msk,mt in((~gl,'carp'),(gl,'carg')):T=np.concatenate([np.stack([a_[msk],b_[msk],c_[msk]],-1),np.stack([a_[msk],c_[msk],d_[msk]],-1)]);u,inv=np.unique(T,return_inverse=True);add(mt,Vt[u],inv.reshape(-1,3),np.zeros((len(T)*3,2)),tc[u],1)
    for e in(0,26):add('carp',Vt[I[e]],[(0,k,k+1) for k in range(1,n-1)],np.zeros(((n-2)*3,2)),tc[I[e]])
    for sx in(-.31,.30):
        for sy in(-1,1):p0=np.array([sx*L,sy*(W/2-.20),.31]);p1=np.array([sx*L,sy*(W/2+.005),.31]);tubes('rubberc',[tr(p0)],[tr(p1)],.315,14);tubes('galvp',[tr(p1)],[tr(p1+[0,sy*.012,0])],.19,10)
    for sy in(-1,1):A2.box('lampr',tr(np.array([-L/2+.06,sy*W*.36,.78 if tp<3 else 1.0])),(.10,.32,.14),yaw);A2.box('lampw',tr(np.array([L/2-.17,sy*W*.34,.63])),(.16,.34,.12),yaw)
CARC=[(.62,.62,.60),(.55,.56,.57),(.03,.03,.035),(.16,.17,.18),(.30,.31,.32),(.75,.74,.71),(.35,.03,.025),(.03,.07,.20),(.08,.10,.12),(.42,.38,.30)]
def bus(o,yaw,A,col=(.42,.03,.03)):
    c,s=math.cos(yaw),math.sin(yaw);f=lambda x,y,z:(o[0]+c*x-s*y,o[1]+s*x+c*y,o[2]+z);cboxes('carp',[f(0,0,1.75)],(12,2.55,2.7),.18,yaw=[yaw],col=col);A.box('carg',f(0,0,1.95),(11.4,2.60,1.15),yaw);A.box('carg',f(5.9,0,1.9),(.28,2.2,1.6),yaw);A.box('carp',f(0,0,3.2),(7,1.7,.3),yaw,(.7,.7,.7))
    for x in np.linspace(-5,5,8):A.box('carp',f(x,0,1.95),(.12,2.63,1.2),yaw,(.03,.03,.03))
    for x in(-3.4,3.6):
        for y in(-1,1):tubes('rubberc',[f(x,y*1.0,.48)],[f(x,y*1.29,.48)],.48,14)
def street(A,r,det,h2=56.5):
    """pavement with chamfered corners, kerb, lamps, half road markings, parked and moving cars"""
    R=r.random;S=61.5;c=18.5;o=[(-S+c,-S),(S-c,-S),(S,-S+c),(S,S-c),(S-c,S),(-S+c,S),(-S,S-c),(-S,-S+c)];V=[(0,0,.13)]+[(*q,.13) for q in o];add('walk',V,[(0,1+k,1+(k+1)%8) for k in range(8)])
    for k in range(8):a,b=o[k],o[(k+1)%8];A.quad('concrete',(*a,-.02),(*b,-.02),(*b,.135),(*a,.135),(.8,.8,.78))
    if det==0:
        for k in range(4):
            y=k*pi/2;ca,sa=math.cos(y),math.sin(y)
            for t in np.arange(-38,39,5.4):
                if R()<.8:A.box('carp',(ca*t+sa*62.7,sa*t-ca*62.7,.75),(4.1,1.75,1.1),y,CARC[int(R()*10)])
        return
    for k in range(4):
        y=k*pi/2;ca,sa=math.cos(y),math.sin(y);f=lambda t,d,z=0.:(ca*t+sa*d,sa*t-ca*d,z)
        for t in np.arange(-38,39,5.5):
            if R()<.86:
                q=R();kind='taxi' if q<.06 else 'van' if q<.16 else 'suv' if q<.40 else 'sedan' if q<.62 else 'hatch';car(kind,CARC[int(R()*10)],f(t+R()*.5,62.75,0),y+(0 if k%2 else pi),A)
        if det:
            for t in(-34,-12,12,34):
                a,b=f(t,60.6,.13),f(t,60.6,7.8);tubes('iron',[a],[b],.07,8);tubes('iron',[b],[f(t,62.4,8.3)],.05,6);A.box('plastic',f(t,62.6,8.3),(.35,.8,.14),y,(.5,.5,.5))
            for t in np.arange(-46,47,1.):
                if abs(t)>40.5:A.box('mark',f(t*1.0,64,.004-.0),(.5,3.4,.012),y)
            for t in np.arange(-36,36,6.):A.box('mark',f(t,66.5,-.004),(2.4,.12,.012),y)
            for g in range(int(1+2*R())):t=-30+60*R();q=R();car('taxi' if q<.35 else 'hatch' if q<.7 else 'suv',CARC[int(R()*10)],f(t,65.0,0),y+(0 if k%2 else pi),A)
            if R()<.5:
                for g in range(3):A.box('plastic',f(26+g*1.9,61.0,.85),(1.7,1.3,1.45),y,((.10,.22,.12),(.55,.42,.05),(.08,.16,.35))[g])
def block(name,seed,det):
    GROUP[0]=name;r=np.random.default_rng(seed);A=Acc();R=r.random;h2=56.5;c=20.;o=np.array([(-h2+c,-h2),(h2-c,-h2),(h2,-h2+c),(h2,h2-c),(h2-c,h2),(-h2+c,h2),(-h2,h2-c),(-h2,-h2+c)],float);dpt=19.
    for k in range(8):
        a,b=o[k],o[(k+1)%8];L=np.linalg.norm(b-a);u=(b-a)/L;nn=np.array([-u[1],u[0]])
        if k%2:cuts=[0,L] if R()<.45 else [0,L*(.4+.2*R()),L]
        else:
            cuts=[0]
            while cuts[-1]<L-17:cuts.append(cuts[-1]+r.uniform(9.5,17))
            cuts=[x*L/cuts[-1] if len(cuts)>1 else x for x in cuts] if L-cuts[-1]<6 else cuts+[L]
        for s0,s1 in zip(cuts[:-1],cuts[1:]):
            p,q=a+u*s0,a+u*s1;pi_,qi=p+nn*dpt,q+nn*dpt
            if k%2: # corner plots are wedge shaped
                f=lambda s:a+nn*dpt*1.02+u*(L*.5+(s-L*.5)*.44);pi_,qi=f(s0),f(s1)
            building(A,p,q,qi,pi_,r,det)
    # courtyard: the first draft's sheds are only drawn from the random numbers, so that streets and trees stay as they are; what really stands there is in yards.py
    g=h2-dpt+.2;A.quad('rooff',(-g,-g,3.6),(g,-g,3.6),(g,g,3.6),(-g,g,3.6),(.75,.68,.62));B_=A if det==0 else NoAcc()
    for k in range(9):
        x,y=r.uniform(-g+6,g-6,2);s=r.uniform(5,14,2);z=3.6+R()*3;B_.box('wall',(x,y,z/2+.3),(s[0],s[1],z+.6),0,PARTY[int(R()*7)]);B_.box('rooff' if R()<.6 else 'sheet',(x,y,z+.65),(s[0]+.3,s[1]+.3,.12),0,ROOF[int(R()*9)])
        if R()<.6 and det:B_.box('win',(x,y,z+.95),(s[0]*.6,1.2,.6),0,(.5,1,0))
    if R()<.6:
        x,y=r.uniform(-14,14,2);B_.box('soil',(x,y,3.7),(18,14,.12))
        for k in range(26 if det else 8):clump(B_,(x+r.uniform(-8,8),y+r.uniform(-6,6),4.5+R()*3.5),1.2+1.6*R(),60 if det else 26,r)
    if det:YARD[name]=yard(A,seed,det)
    street(A,r,det)
    if det<2: # built-in street trees for distant blocks
        for k in range(4):
            y=k*pi/2;ca,sa=math.cos(y),math.sin(y)
            for t in np.arange(-38,39,8.):
                h=r.uniform(8,12);x_,y_=ca*t+sa*60.,sa*t-ca*60.
                for g in range(5 if det else 3):clump(A,(x_+r.normal()*1.3,y_+r.normal()*1.3,h*(.62+.09*g)),2.3 if det else 2.9,34 if det else 14,r)
    A.flush();GROUP[0]='static'
def tower(A,c,w,d,h,col,r):
    p=np.array(c[:2]);o=[p+np.array(q)*np.array([w,d])/2 for q in((-1,-1),(1,-1),(1,1),(-1,1))];fl=int(h/3.3)
    for k in range(4):facade(A,o[k],o[(k+1)%4],0,fl,3.3,'C' if k%2 else 'B',col,r,0,False,False)
    roofs(A,*o,fl*3.3,col,r,0)
def ridge(mat,pts,h,wd,seed,n=140,m=26):
    """long hill along a polyline"""
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];t=np.linspace(0,L[-1],n);c=np.stack([np.interp(t,L,pts[:,k]) for k in(0,1)],1);tn=np.gradient(c,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);nn=np.stack([-tn[:,1],tn[:,0]],1);s=np.linspace(-1,1,m)
    X=c[:,None]+nn[:,None]*(s[None,:,None]*wd);e=np.clip(np.minimum(t/L[-1],1-t/L[-1])*5,0,1)[:,None]**.8;Z=h*np.clip(1-np.abs(s)**1.35,0,1)[None]*e*(.55+.9*fbm(X[...,0]/1300+seed,X[...,1]/1300,5))*(1+.22*(fbm(X[...,0]/260+seed*3,X[...,1]/260,4)-.5));grid(mat,np.stack([X[...,0],X[...,1],Z-6],-1))
def city():
    for i in range(7):block('blkN%d'%i,100+i,2);print('near',i,ntris(),flush=True)
    for i in range(6):block('blkM%d'%i,200+i,1)
    print('mid',ntris(),flush=True)
    for i in range(6):block('blkF%d'%i,300+i,0)
    GROUP[0]='static';r=np.random.default_rng(9)
    grid('asphalt',np.stack([*np.meshgrid(np.linspace(-2750,5200,40),np.linspace(-5200,5200,50),indexing='ij'),np.zeros((40,50))],-1),uv=np.stack(np.meshgrid(np.linspace(-2750,5200,40),np.linspace(-5200,5200,50),indexing='ij'),-1),sm=0)
    grid('sea',np.stack([*np.meshgrid(np.linspace(-46000,-2740,30),np.linspace(-46000,46000,30),indexing='ij'),np.full((30,30),-2.)],-1),sm=0)
    ridge('hills',[(5600,-5200),(6100,-2200),(5700,900),(5200,3600),(3900,6400),(2400,8800)],640,1900,1.3);ridge('hills',[(7800,-3000),(8200,1500),(7300,6000),(5200,10500)],900,2400,4.1);ridge('hills',[(-1900,4500),(-900,4900),(100,4700)],330,820,7.7,70,22);ridge('hills',[(-1500,14500),(1500,13000),(4200,12000)],900,2600,9.2)
    A=Acc();ins=[]
    for k in range(70):
        a=r.uniform(0,2*pi);d=r.uniform(900,3900);x,y=d*math.cos(a),d*math.sin(a)
        if x<-2500:continue
        tower(A,(x,y),r.uniform(16,26),r.uniform(14,22),r.uniform(42,78),WALL[int(r.integers(14))] if r.random()<.7 else BRICK[int(r.integers(4))]/.86,r)
    A.flush()
def layout():
    """block instances: (kind, variant, x, y, quarter-turns)"""
    r=np.random.default_rng(21);P=133.;I=[]
    for i in range(-20,40):
        for j in range(-38,39):
            x,y=-20+i*P,j*P
            if (i==0 and j in(-1,0,1)) or x<-2700:continue
            d=math.hypot(x+20,y);g=max(abs(i),abs(j))
            if x>4700-abs(y)*.12 or (y>4100 and -1950<x<150 and y<5300):continue
            k='N' if g<=2 or (g<=3 and j>0 and i<=0) else 'M' if g<=9 else 'F';n=7 if k=='N' else 6;v=int(r.integers(n));t=int(r.integers(4))
            if d>2600 and r.random()<.5:I.append((k,v,x+r.normal()*12,y+r.normal()*12,t+r.uniform(-.25,.25)))
            else:I.append((k,v,x,y,t))
    return I
if __name__=='__main__':
    t=time.time();reset(31);city();import church2;church2.INST.clear();church2.save('g_city.pkl',occ=False);pickle.dump(layout(),open('g_city_layout.pkl','wb'),protocol=4);n={}
    for (g,m,s),b in BUF.items():n[g]=n.get(g,0)+sum(len(t) for t in b['T'])
    print(n,round(time.time()-t,1),'s',len(layout()),'blocks')
