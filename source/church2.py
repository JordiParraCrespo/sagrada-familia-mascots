# the basilica (metres, z up, crossing at the origin, Nativity facade towards -y)
import geo2
from geo2 import *
INST=[]  # (kind, variant, x,y,z, yaw, scale)
def hf(mapf,s,z,D,M,mask,names,col=None):
    S,Z=np.meshgrid(s,z,indexing='ij');P=mapf(S,Z,D);m=mask[:-1,:-1]&mask[1:,1:]&mask[1:,:-1]&mask[:-1,1:];mm=np.maximum.reduce([M[:-1,:-1],M[1:,1:],M[1:,:-1],M[:-1,1:]])
    for k,n in enumerate(names):grid(n,P,mask=m&(mm==k))
def plane_map(o,yaw):
    ca,sa=math.cos(yaw),math.sin(yaw);return lambda S,Z,D:np.stack([o[0]+S*ca+D*sa,o[1]+S*sa-D*ca,o[2]+Z],-1)
def slabs(mat,cx,cy,rf,L,var=.13):
    L=np.asarray(L,float);P=np.zeros((len(L),8,3))
    for i,(u,v,w) in enumerate([(a,b,c) for a in(0,1) for b in(0,1) for c in(0,1)]):
        a=L[:,0+u];k=L[:,2+v];z=L[:,4+w]+(1-v)*L[:,6];r=rf(L[:,4+w])*k;P[:,i]=np.stack([cx+np.cos(a)*r,cy+np.sin(a)*r,z],-1)
    P+=geo2.rng.normal(size=(len(P),1,3))*.012;hexas(mat,P,var=var)
GLYPH={}
def glyphs(txt,size=64):
    from PIL import Image,ImageDraw,ImageFont
    f=None
    for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try:f=ImageFont.truetype(p,size);break
        except OSError:pass
    out=[]
    for ch in txt:
        im=Image.new('L',(size,size),0);d=ImageDraw.Draw(im);b=d.textbbox((0,0),ch,font=f) if f else (0,0,8,8);d.text(((size-b[2]-b[0])/2,(size-b[3]-b[1])/2),ch,fill=255,font=f);a=np.asarray(im.resize((12,16)))>110;out.append(a)
    return out
def lettering(cx,cy,rf,a0,ztop,txt,mat='mW',h=1.35,k=1.045):
    """raised mosaic capitals reading downwards on one facet"""
    L=[]
    for i,g in enumerate(glyphs(txt)):
        zt=ztop-i*h*1.12
        for r in range(16):
            for c in range(12):
                if g[r,c]:
                    w=h*.62/12;R=float(rf(zt));da=w/R;a=a0+(c-6)*da;L.append((a-da*.52,a+da*.52,k-.06,k,zt-(r+1)*h/16,zt-r*h/16+.004,0))
    if L:slabs(mat,cx,cy,rf,L,.05)
def mitre(cx,cy,zc,Rr,a,b,g,R3=None):
    """folded shield with cross, ringed by white glass balls"""
    n=48;P=[]
    for k in range(n):
        t=k*2*pi/n;q=Rr*(1+.10*math.cos(4*t));f_=.10*math.cos(8*t);P.append([[math.cos(t)*q*f,d+(f_ if .6<f<1.02 else 0)*np.sign(d),math.sin(t)*q*f] for f,d in((.40,-.32),(.52,-.62),(.72,-.72),(.88,-.55),(1,-.20),(1,.20),(.88,.55),(.72,.72),(.52,.62),(.40,.32),(.40,-.32))])
    P=np.array(P)+np.array([cx,cy,zc])
    for s,m in(((0,3),a),((2,5),g),((4,6),b),((5,8),g),((7,10),a),((9,11),b)):grid(m,P[:,s[0]:s[1]],True)
    for k in range(16):t=k*pi/8+pi/16;sphere('mW',(cx+math.cos(t)*Rr*1.08,cy,zc+math.sin(t)*Rr*1.08),.40 if k%2 else .29,14)
    for r in(0,pi/2):
        for s in(-1,1):cboxes(b,[(cx,cy,zc)],(.36,.62,Rr*1.62),.07,tilt=ry(r))
    for r in(pi/4,-pi/4):cboxes('mW',[(cx,cy,zc)],(.22,.5,Rr*1.25),.05,tilt=ry(r))
def neck(cx,cy,z,b):
    # carries the shield: without it the ornament would hang in the air above its cap
    lathe(b,[(.82,z+17.16),(.64,z+17.40),(.50,z+17.60),(.47,z+17.80),(.60,z+17.92),(.60,z+18.05),(.46,z+18.16),(.34,z+18.40)],8,(cx,cy,0))
def belltower(cx,cy,H,R,mat,z0=0,zo=34,cut=None,col=('mY','mR','mG'),rot=0,N=12,words=None):
    HP=H-25;rt=1.75;rf=lambda z:rt+(R-rt)*np.clip(1-np.clip(np.asarray(z,float)/HP,0,1)**2.35,0,1);top=min(cut or HP,HP);zz=np.linspace(z0,top,120);da=2*pi/N;r_=geo2.rng
    with uvmode('cyl',cx,cy,R):
        lathe(mat,[(rf(z)*.9,z) for z in np.linspace(z0,min(zo,top),40)]+[(0,min(zo,top))],72,(cx,cy,0))
        if top>zo:lathe('dark',[(rf(z)*.60,z) for z in np.linspace(zo,top,14)],18,(cx,cy,0))
        for i in range(N):
            a=i*da+rot
            for h,k0,k1 in((.150,.7,.955),(.085,.9,1.035)):
                r=rf(zz)*(1+.004*np.sin(zz*7.3+i));P=np.stack([np.stack([cx+np.cos(a+s*h)*r*k,cy+np.sin(a+s*h)*r*k,zz],-1) for s,k in((-1,k0),(-1,(k0+k1)/2),(-.86,k1),(0,k1*1.006),(.86,k1),(1,(k0+k1)/2),(1,k0))]);grid(mat,P,True);e=P[:,-1];add(mat,e,[[0,j,j+1] for j in range(1,6)])
        for zb in np.arange(8,min(zo,top),7.5):lathe(mat,[(rf(zb)*.9,zb),(rf(zb)*1.05,zb+.16),(rf(zb)*1.075,zb+.3),(rf(zb)*1.075,zb+.55),(rf(zb)*1.04,zb+.66),(rf(zb)*1.05,zb+.8),(rf(zb)*.9,zb+1)],72,(cx,cy,0))
    # stone louvres climbing in a spiral
    L=[];step=4.6
    for i in range(N):
        a0=i*da+rot+.115;a1=(i+1)*da+rot-.115;z=zo-step+(i%N)/N*step*2
        while z<top:
            for zb,zt,k0,k1,t in((0,.9,.72,.945,0),(1.55,1.78,.62,.985,.62),(2.35,2.58,.62,.985,.62),(3.15,3.38,.62,.985,.62),(3.95,4.15,.62,.985,.62)):
                if z+zb>zo-1.2 and z+zt+t<top+.6:
                    am=(a0+a1)/2+r_.uniform(-.02,.02);L.append((a0,am-.002,k0,k1,z+zb,z+zt,t));L.append((am+.002,a1,k0,k1,z+zb,z+zt,t))
            z+=step
    # narrow lancets in the solid lower part
    if L:slabs(mat,cx,cy,rf,L)
    if cut:
        A_=[];B_=[]
        for i in range(72):a=i*pi/36;r=float(rf(top))*(.8 if i%2 else .95);p=np.array([cx+math.cos(a)*r,cy+math.sin(a)*r,top-.5]);A_.append(p);B_.append(p+[r_.normal()*.03,r_.normal()*.03,1.5+.7*(i%3)])
        tubes('steelB',A_,B_,.022,6);
        for q in(.5,1.1):
            t=np.linspace(0,2*pi,49);r=float(rf(top))*.95;c=np.stack([cx+np.cos(t)*r,cy+np.sin(t)*r,np.full(49,top+q)],1);tubes('steelB',c[:-1],c[1:],.018,6)
        return rf
    if words:
        for i in range(0,N):
            a=(i+.5)*da+rot
            if math.sin(a)<.35:lettering(cx,cy,rf,a,HP-2.2,words[i%len(words)])
    a,b,g=col;z=HP
    lathe(mat,[(1.75,z-.4),(2.35,z-.1),(2.5,z+.15),(2.5,z+.7),(2.2,z+.85),(1.9,z+1.2)],36,(cx,cy,0))
    lathe(b,[(1.9,z+1.2),(2.25,z+2.4),(1.95,z+3.6),(1.5,z+5.2)],6,(cx,cy,0),rot);lathe('mW',[(1.5,z+5.2),(1.8,z+5.5),(1.75,z+5.7),(1.35,z+5.9)],24,(cx,cy,0));lathe(a,[(1.35,z+5.9),(1.28,z+8),(1.15,z+11),(.98,z+13.4),(.8,z+15.4)],6,(cx,cy,0),rot+.3)
    for k in range(6):
        t=k*pi/3+rot
        for zz_ in(7.2,9.4,11.6,13.6):q=1.05*(1-.045*(zz_-7));sphere('dark',(cx+math.cos(t+.3+pi/6)*q,cy+math.sin(t+.3+pi/6)*q,z+zz_),.33,12,(1,1,1.6));lathe(b,[(.40,-.05),(.48,0),(.40,.05)],16,(0,0,0)) if 0 else None
        sphere('mW',(cx+math.cos(t)*1.6,cy+math.sin(t)*1.6,z+6),.36,14)
    lathe(b,[(.8,z+15.4),(1.35,z+16.2),(1.1,z+16.8),(.75,z+17.3)],8,(cx,cy,0));neck(cx,cy,z,b);mitre(cx,cy,z+20.6,2.5,a,b,g);lathe(b,[(.5,z+23.1),(.7,z+23.8),(.35,z+24.4),(0,z+25)],8,(cx,cy,0));return rf
def spire(cx,cy,z0,z1,R,rt,N,rows,mat='stonenew',pw=2.0):
    H=z1-z0;rf=lambda z:rt+(R-rt)*(1-np.clip((np.asarray(z,float)-z0)/H,0,1)**pw);zs=z0+H*np.linspace(0,1,rows+1)**.93;A=2*pi/N;V=[];T=[];G=[];GT=[];HO=[];FR=[]
    def pt(a,z,k):r=rf(z)*k;return np.array([cx+math.cos(a)*r,cy+math.sin(a)*r,z])
    for j in range(rows):
        za,zb=zs[j],zs[j+1];h=zb-za
        for i in range(N):
            a0=i*A+(j%2)*A/2;am=a0+A/2;a1=a0+A;kr,kv=1.06,.955;hw=A*.175;c=[pt(a0,za,kv),pt(am,za,kr),pt(a1,za,kv),pt(a1,zb,kr),pt(am,zb,kv),pt(a0,zb,kr)]
            pr=((-1,.2,1),(1,.2,1),(.94,.45,1),(.72,.66,1),(0,.86,1),(-.72,.66,1),(-.94,.45,1));o=[pt(am+hw*u,za+w*h,1.045) for u,w,_ in pr];mi=[pt(am+hw*u*.82,za+(.2+(w-.2)*.86+.03)*h,.985) for u,w,_ in pr];inn=[pt(am+hw*u*.70,za+(.2+(w-.2)*.78+.06)*h,.80) for u,w,_ in pr]
            n=len(V);V+=c+o+mi+inn;O=6;t=[(0,1,O),(1,O+1,O),(1,2,O+1),(2,O+2,O+1),(2,3,O+2),(3,O+3,O+2),(3,4,O+3),(4,O+4,O+3),(4,5,O+5),(4,O+5,O+4),(5,O+6,O+5),(5,0,O+6),(0,O,O+6)]
            for lv in(0,1):
                for k in range(7):l=(k+1)%7;p,q=O+lv*7,O+lv*7+7;t+=[(p+k,p+l,q+l),(p+k,q+l,q+k)]
            T+=[(x+n,y+n,w+n) for x,y,w in t];g=len(G);G+=inn;GT+=[(g,g+k,g+k+1) for k in range(1,6)]
            HO.append((am-hw*1.3,am+hw*1.3,.95,1.17,za+.10*h,za+.16*h,.25))
            for s in(-1,1):a_,b_=sorted((am,am+s*hw*1.2));HO.append((a_,b_,.98,1.14,za+.70*h,za+.74*h,.12*h))
            HO.append((am-A*.03,am+A*.03,1.0,1.12,za+.86*h,za+1.12*h,.3))
    with uvmode('cyl',cx,cy,R):
        add(mat,V,T);add('glass',G,GT);zz=np.linspace(z0,z1,90);r=rf(zz)
        for i in range(N):a=i*A;P=np.stack([np.stack([cx+np.cos(a+s*.045)*r*k,cy+np.sin(a+s*.045)*r*k,zz],-1) for s,k in((-1,.9),(-1,1.07),(-.6,1.10),(.6,1.10),(1,1.07),(1,.9))]);grid(mat,P,True)
    slabs(mat,cx,cy,rf,HO,.1);return rf
def star12(c,r,mat='star'):
    ph=(1+5**.5)/2;ico=[]
    for a in(-1,1):
        for b in(-ph,ph):ico+=[(0,a,b),(a,b,0),(b,0,a)]
    for d in ico:
        d=np.array(d)/np.linalg.norm(d);u=np.cross(d,[.3,.5,.81]);u/=np.linalg.norm(u);w=np.cross(d,u);V=[np.array(c)+d*r]+[np.array(c)+d*r*.38+r*.27*(math.cos(t)*u+math.sin(t)*w) for t in np.arange(5)*2*pi/5];add(mat,V,[(0,1+k,1+(k+1)%5) for k in range(5)]);struts('steelW',[V[0]]*5,V[1:],.10)
    sphere(mat,c,r*.42,16)
def crossarm(p,d,L,w,open_end=False,panels=True):
    """one arm of the great cross: twisted square prism, flared end, glazed-ceramic panels in steel frames"""
    p=np.array(p,float);d=np.array(d,float);u=np.array([0,0,1.]) if abs(d[2])<.5 else np.array([1.,0,0]);v=np.cross(d,u);prof=[(0,.62),(.16,.55),(.35,.50),(.52,.53),(.68,.64),(.80,.84),(.88,1.0),(.94,1.0),(1.,.86)]
    rows=[(np.interp(t,[q[0] for q in prof],[q[1] for q in prof])*w,t) for t in np.linspace(0,1,15)];ch=.30
    def ring(h,t,off=0.):
        q=[]
        for k in range(4):
            a=pi/4+k*pi/2
            for s in(-1,1):b=a+s*ch;R=h*1.414/math.cos(ch)*.94+off;q.append(p+d*L*t+R*(math.cos(b)*u+math.sin(b)*v))
        return np.array(q)
    core=np.array([ring(h,t,-.05) for h,t in rows]).transpose(1,0,2);grid('steelW',core,True,sm=0)
    if not panels:return
    # individual glazed panels with open joints
    Q=[]
    for i in range(len(rows)-1):
        a,b=ring(*rows[i]),ring(*rows[i+1])
        for k in range(8):
            l=(k+1)%8;c=[a[k],a[l],b[l],b[k]];wide=k%2==1
            if wide and 2<=i<=9 and i not in(5,6):continue # glazing strip
            m=sum(c)/4;e=.985 if not wide else .975
            n_=np.cross(c[1]-c[0],c[3]-c[0]);n_/=np.linalg.norm(n_);n_*=np.sign(n_@(m-(p+d*L*(rows[i][1]+rows[i+1][1])/2)));cc=[m+(x-m)*e for x in c]
            if wide:
                m1,m2=(cc[0]+cc[1])/2,(cc[3]+cc[2])/2;j=(cc[1]-cc[0])*.012
                for A_ in((cc[0],m1-j,m2-j,cc[3]),(m1+j,cc[1],cc[2],m2+j)):Q.append([A_[0]-n_*.05,A_[0]+n_*.02,A_[1]-n_*.05,A_[1]+n_*.02,A_[3]-n_*.05,A_[3]+n_*.02,A_[2]-n_*.05,A_[2]+n_*.02])
            else:A_=cc;Q.append([A_[0]-n_*.05,A_[0]+n_*.02,A_[1]-n_*.05,A_[1]+n_*.02,A_[3]-n_*.05,A_[3]+n_*.02,A_[2]-n_*.05,A_[2]+n_*.02])
    Q=np.array(Q);hexas('ceramic',Q,var=.07)
    # glazing strips and their steel frames on the four faces
    for k in(1,3,5,7):
        l=(k+1)%8
        for i0,i1 in((2,5),(7,10)):
            a=[ring(*rows[i],.0) for i in range(i0,i1+1)]
            for i in range(len(a)-1):
                f=lambda R,t:R[k]+(R[l]-R[k])*t;add('glassx',[f(a[i],.10),f(a[i],.90),f(a[i+1],.90),f(a[i+1],.10)],[(0,1,2),(0,2,3)]);struts('steelW',[f(a[i],.08),f(a[i],.92),f(a[i],.5)],[f(a[i+1],.08),f(a[i+1],.92),f(a[i+1],.5)],.07)
                struts('steelW',[f(a[i],.08)],[f(a[i],.92)],.06)
            struts('steelW',[f(a[-1],.08)],[f(a[-1],.92)],.06)
    e=ring(*rows[-1]);m=e.mean(0)
    if open_end:
        for k in range(8):struts('steelB',[e[k]*.93+m*.07],[e[(k+1)%8]*.93+m*.07],.10)
        struts('steelB',[e[0],e[2]],[e[4],e[6]],.10)
    else:add('ceramic',np.vstack([[m+d*.12],e]),[(0,1+k,1+(k+1)%8) for k in range(8)])
FR=[('mR','mR'),('mO','mY'),('mG','mG'),('mY','mO'),('mR','mO')]
def pinnacle(c,h,r,mat='stonenew',fruit=True):
    x,y,z=c;k0=geo2.rng;tw=k0.uniform(0,pi)
    with uvmode('cyl',x,y,r):
        lathe(mat,[(r,0),(r*1.22,.02*h),(r*1.25,.05*h),(r*.95,.085*h),(r*.80,.2*h),(r*.64,.49*h),(r*.92,.525*h),(r*1.02,.55*h),(r*.90,.575*h),(r*.45,.60*h),(r*.26,.80*h),(r*.10,.96*h),(0,h)],8,c,tw)
        for k in range(8):a=tw+k*pi/4;struts(mat,[(x+math.cos(a)*r*1.0,y+math.sin(a)*r*1.0,z+.06*h)],[(x+math.cos(a)*r*.66,y+math.sin(a)*r*.66,z+.50*h)],.11*r+.03)
    if fruit:
        f=FR[int(k0.integers(5))];n=20
        for k in range(n):
            t=k/n;a=k*2.39996+tw;rr=r*(.92-.72*t);s=r*(.44-.17*t)*k0.uniform(.88,1.12);p=(x+math.cos(a)*rr,y+math.sin(a)*rr,z+h*(.60+.35*t));sphere(f[0] if k%4 else f[1],p,s,14)
            if k%5==0:q=np.array(p);d=np.array([math.cos(a),math.sin(a),.35]);sphere('mC',q+d*s*1.05,s*.6,8,(1.,.45,.8),rz(a))
        for k in range(7):a=tw+k*2*pi/7;sphere('mC',(x+math.cos(a)*r*1.05,y+math.sin(a)*r*1.05,z+h*.585),r*.36,8,(1.3,.5,.35),rz(a)@ry(-.4))
def bay(o,yaw,w,h,gable=True,lz=5,mat='stonenew',dq=.13):
    ht=h+(6.5 if gable else 0);s=np.arange(-w/2,w/2+.01,dq);s=np.append(s[:-1],w/2);z=np.arange(0,ht+.1,dq);X,Z=np.meshgrid(s,z,indexing='ij');ax=np.abs(X);D=np.zeros_like(X);M=np.zeros(X.shape,int);e=w/2-ax
    D+=1.5*ss(1.05,.75,e)*(1-.35*Z/h)+.25*ss(.5,.35,np.abs(e-.5));D+=.16*(np.abs((Z%3.1)-1.55)<.09)*ss(1.05,.75,e)
    for zz in(lz-1.2,h-.8):D+=.55*ss(.5,.3,np.abs(Z-zz))+.12*(np.abs(Z-zz-.62)<.1)
    hw=w/2-1.7;cx=hw/2+.15;zt=lz+(h-lz)*.52;hwl=hw/2-.12;pt=np.clip((Z-(zt-2.6))/2.6,0,1);lw=hwl*np.sqrt(1-pt);dl=np.abs(ax-cx);lan=(dl<lw)&(Z>lz)&(Z<zt);rim=(dl<lw+.38)&(Z>lz-.3)&(Z<zt+.45);rim2=(dl<lw+.2)&(Z>lz-.15)&(Z<zt+.25)
    D=np.where(rim,.42,D);D=np.where(rim2,.12,D);D=np.where(lan,-.8,D);g=lan&(dl>.09)&((Z-lz)%1.35>.15);M=np.where(g,1,M);D=np.where(lan&~g,-.55,D)
    zr=lz+(h-lz)*.76;R=min(hw,(h-lz)*.2);r=np.hypot(X,Z-zr);D=np.where(r<R+.45,.62,D);D=np.where(r<R+.2,.3,D);D=np.where(r<R,-.35,D);an=np.arctan2(Z-zr,X);p=(an+pi)%(pi/4)-pi/8;pr=np.hypot(r*np.cos(p)-R*.68,r*np.sin(p));petal=(pr<R*.25)|(r<R*.30);pe2=(pr<R*.31)|(r<R*.36);D=np.where(pe2,-.55,D);D=np.where(petal,-.95,D);M=np.where(petal,1,M)
    mask=np.ones(X.shape,bool)
    if gable:
        G=(w/2)*(1-(Z-h)/6.5);mask=(Z<h)|(ax<G);ed=(Z>h-.5)&(ax>G-.75);D=np.where(ed,.78,D);D=np.where((Z>h-.5)&(ax>G-1.05)&~ed,.3,D);o3=np.hypot(X,(Z-h-1.7));D=np.where(o3<1.15,.35,D);D=np.where(o3<.9,-.6,D);M=np.where(o3<.9,1,M)
    D+=.10*(fbm(X*1.3+o[0],Z*1.3)-.5);pm=plane_map(o,yaw)
    with uvmode('plane',o[0],o[1],yaw):hf(pm,s,z,D,M,mask,[mat,'glass'])
    if gable:
        t=pm(np.array(0.),np.array(ht-.6),np.array(0.));pinnacle(t,7,.75,mat);t=pm(np.array(w/2),np.array(h),np.array(.3));pinnacle(t,11,.95,mat)
        for s_ in(-1,1): # crockets on the gable slopes
            for q in np.linspace(.08,.92,8):p=pm(np.array(s_*(w/2)*(1-q)),np.array(h+6.5*q),np.array(.72));cboxes(mat,[p+[0,0,.18]],(.34,.5,.5),.09,yaw=[yaw],tilt=ry(-s_*.7),var=.1)
def roof(x0,x1,yh,z0,z1,mat='rooft'):
    for s in(-1,1):
        L=math.hypot(yh,z1-z0);P=np.array([[[x,s*yh*(1-t),z0+(z1-z0)*t] for t in np.linspace(0,1,2)] for x in(x0,x1)]);uv=np.array([[[x,t*L] for t in(0,1)] for x in(x0,x1)]);grid(mat,P,uv=uv,flip=s>0)
def church(nat=True):
    Y=30
    for i,(x,H,R) in enumerate(((-18.6,98.4,4.5),(-6.6,107,4.7),(6.6,107,4.7),(18.6,98.4,4.5))):
        belltower(x,-Y,H,R,'stoneold',col=(('mY','mR','mG'),('mO','mR','mY'))[i%2],rot=.13,words=('SANCTVS','HOSANNA','EXCELSIS'))
        belltower(x,Y,H+5,R,'stonemid',col=(('mO','mY','mR'),('mY','mO','mG'))[i%2],rot=.13)
    for y in(-Y,):
        with uvmode('plane',0,y,0):
            P=np.array([[[x,y+d,46+zz+1.6*(1-(x/2.4)**2)] for d,zz in((-1.1,0),(-1.1,2.2),(-.8,2.2),(-.8,.9),(.8,.9),(.8,2.2),(1.1,2.2),(1.1,0),(-1.1,0))] for x in np.linspace(-2.4,2.4,17)]);grid('stoneold',P,sm=0)
    # passion portico
    for k in range(6):
        x=(k-2.5)*6.6;tubes('stonenew',[(x*1.18,Y+16,0)],[(x,Y+9,17)],.85,14);lathe('stonenew',[(1.6,0),(1.1,1.2),(.9,3)],14,(x*1.18,Y+16,0))
    for zc,hh,yy,W_ in((20,7,14,22),(28,9,12,20)):
        P=np.array([[[x,Y+y,z+hh*(1-abs(x)/W_)] for y,z in((3,zc),(yy,zc-3.5),(yy,zc-2),(3,zc+2),(3,zc))] for x in np.linspace(-W_,W_,23)]);grid('stonenew',P,sm=0)
    x=(np.arange(18)-8.5)*2.1;zb=18+7*(1-np.abs(x)/22);tubes('stonenew',np.stack([x,0*x+Y+12,zb],1),np.stack([x*.95,0*x+Y+9.5,zb+7],1),.3,8)
    box('stonenew',(0,Y+1,13),(40,3,26));box('bronze',(0,Y+2.7,4.5),(8,.5,9))
    for sx in(-1,1):
        for y in(-21.5,21.5):bay((sx*21,y,0),sx*pi/2,9,38,True)
    with uvmode('box'):box('stonenew',(0,0,20),(40,54,39.8))
    for s in(-1,1):
        P=np.array([[[s*20*(1-t),y,39+15*t] for t in(0,1)] for y in(-29,29)]);uv=np.array([[[y,t*25] for t in(0,1)] for y in(-29,29)]);grid('rooft',P,uv=uv,flip=s<0)
    x0,x1,n=-66,-21,6;w=(x1-x0)/n
    for i in range(n):
        x=x0+w*(i+.5);bay((x,-22.5,0),0,w,30);bay((x,22.5,0),pi,w,30);bay((x,-9.5,31),0,w,17,True,lz=3);bay((x,9.5,31),pi,w,17,True,lz=3)
        for sg in(-1,1):add('rooft',[(x-w/2,sg*22.5,30),(x+w/2,sg*22.5,30),(x+w/2,sg*9.5,34),(x-w/2,sg*9.5,34),(x,sg*16,40)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)] if sg<0 else [(1,0,4),(2,1,4),(3,2,4),(0,3,4)])
        for sg in(-1,1): # flying buttresses
            xx=x-w/2;t=np.linspace(0,1,9);A_=np.stack([0*t+xx,sg*(22.2-12.5*t),29+9.5*t+2.2*np.sin(t*pi)],1);struts('stonenew',A_[:-1],A_[1:],.6,1.0,var=.08)
    box('stonenew',((x0+x1)/2,0,15),(x1-x0-.6,43.6,29.8));box('stonenew',((x0+x1)/2,0,38),(x1-x0-.6,17.8,20));roof(x0,-15,9.5,48,57)
    # ridge: stone crest with small lanterns
    for x in np.arange(x0+1,-16,1.5):cboxes('stonenew',[(x,0,57.15)],(1.44,.7,.5),.06,var=.1)
    ac=(20,0);N=7;Rr=22
    for i in range(N):
        a=-pi/2+(i+.5)*pi/N;ww=2*Rr*math.tan(pi/2/N);bay((ac[0]+math.cos(a)*Rr,math.sin(a)*Rr,0),a+pi/2,ww,30,True,mat='stoneold');ww2=2*11*math.tan(pi/2/N);bay((ac[0]+math.cos(a)*11,math.sin(a)*11,30),a+pi/2,ww2,16,True,lz=3,mat='stonemid');a0=a-pi/2/N;R2=Rr/math.cos(pi/2/N)
        for q in(a0,a0+pi/N):struts('stonemid',[(ac[0]+math.cos(q)*R2,math.sin(q)*R2,30)],[(ac[0]+math.cos(q)*11.5,math.sin(q)*11.5,42)],.8)
    lathe('rooft',[(22,30),(11,35)],2*N,(ac[0],0,0));lathe('rooft',[(11,46),(0,58)],2*N,(ac[0],0,0));lathe('stonenew',[(21.4,0),(21.4,30)],2*N,(ac[0],0,0));lathe('stonenew',[(10.7,30),(10.7,46)],2*N,(ac[0],0,0))
    lathe('stonenew',[(19,38),(18.5,50),(15,58),(9,62)],12,(0,0,0),star=.04)
    for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        c=(sx*12.6,sy*12.6);spire(*c,40,119,5.9,1.9,8,17,pw=2.1);lathe('stonenew',[(1.9,119),(2.5,119.7),(2.7,120),(2.6,120.6),(2.2,121.5)],24,(*c,0));lathe('mY',[(2.2,121.5),(1.9,123.4),(1.5,125)],6,(*c,0));lathe('mW',[(1.5,125),(2.0,125.4),(2.2,125.8),(1.9,126.2),(1.2,126.6)],24,(*c,0));INST.append(('evang',i,c[0],c[1],126.5,0.,1.))
    spire(22,0,44,122,6.6,2.0,10,17,pw=2.1);lathe('stonenew',[(2,122),(2.8,122.6),(3,123),(2.8,123.6),(2.3,124.5)],24,(22,0,0))
    for k in range(3):a=k*2*pi/3+.5;tubes('steelW',[(22+2*math.cos(a),2*math.sin(a),124)],[(22+.4*math.cos(a),.4*math.sin(a),133)],.25,10)
    star12((22,0,135),3.9)
    spire(0,0,56,150,9.4,3.1,12,20,pw=2.0)
    lathe('stonenew',[(3.1,150),(3.9,150.6),(4.4,151.2),(4.4,151.6),(4.2,152.4),(3.2,153.2),(2.4,154)],36,(0,0,0));lathe('ceramic',[(2.4,154),(2.0,155.4),(1.9,157)],4,(0,0,0),pi/4)
    for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):crossarm((0,0,161),np.array(d),6.7,1.62)
    crossarm((0,0,161),(0,0,-1),5,1.6);cboxes('ceramic',[(0,0,161)],(3.25,3.25,3.25),.35);crossarm((0,0,162.4),(0,0,1),1.3,1.2,open_end=True,panels=False)
    if nat:nativity_dress()
def nativity_dress():
    import nativ
    V,T=nativ.build(NV[0]);add('carved',V,T,uv=np.zeros((len(T)*3,2)),sm=2)
    for r in nativ.FIG:INST.append(('fig',int(r[0]),float(r[1]),float(r[2]),float(r[3]),float(r[5]),float(r[4])))
    yf=nativ.YF
    for x,y,z in nativ.CORB:lathe('stoneold',[(.05,-1.0),(.12,-.75),(.20,-.45),(.42,-.12),(.46,0),(0,.02)],12,(x,y-.12,z));lathe('stoneold',[(.0,1.0),(.18,1.02),(.42,.86),(.40,1.05),(.16,1.5),(.05,1.9)],6,(x,y+.02,z+1.25))
    for q,p in enumerate(nativ.PORT): # doors, glass, tracery
        xc=p['xc'];db=float(nativ.dmap(xc+.3,3.)[0]);y=yf-db+.85;big=q==2;gap=.42 if big else .22
        for s in(-1,1):
            cx=xc+s*(gap+p['dw']/2);X_=np.linspace(-p['dw']/2,p['dw']/2,40);Z_=np.linspace(0,p['dz'],110);A_,B_=np.meshgrid(X_,Z_,indexing='ij');lf=fbm(A_*5.5+cx,B_*5.5,3);d=.22*np.clip((lf-.42)*3.2,0,1);grid('bronze',np.stack([cx+A_,y-d,B_],-1))
        n=(-1,0,1) if big else (-1,1)
        for s in n:
            cx=s*1.45 if big else xc+s*.7;z0,z1=(14.6,19.4) if big else (8.6,12.2);yy=yf-float(nativ.dmap(xc+.3,(z0+z1)/2)[0])+.8;box('glass',(cx,yy,(z0+z1)/2),(1.15,.05,z1-z0));zs=np.arange(z0,z1,.62);struts('stoneold',np.stack([0*zs+cx-.55,0*zs+yy-.1,zs],1),np.stack([0*zs+cx+.55,0*zs+yy-.1,zs],1),.07);struts('stoneold',[(cx,yy-.1,z0)],[(cx,yy-.1,z1)],.09)
        if big:
            yy=yf-float(nativ.dmap(0,22.4)[0])+1.1;box('glass',(0,yy,22),(2.8,.05,2.8));t=np.arange(12)*pi/6;tubes('stoneold',np.stack([.35*np.cos(t),0*t+yy-.15,22+.35*np.sin(t)],1),np.stack([1.35*np.cos(t),0*t+yy-.15,22+1.35*np.sin(t)],1),.06,6)
    # pedestal column between the doors, the two palm columns with trumpeters
    db=float(nativ.dmap(.3,3.)[0])
    def shaft(x,y,z0,z1,r,mat='stoneold',tw=5,n=60):
        t=np.linspace(0,1,70);a=np.arange(n)*2*pi/n;A_,T_=np.meshgrid(a,t,indexing='ij');R=r*(1-.10*T_)*(1+.075*np.abs(np.sin((A_+T_*tw)*5)));grid(mat,np.stack([x+np.cos(A_)*R,y+np.sin(A_)*R,z0+(z1-z0)*T_],-1),True,uv=np.stack([np.repeat((np.arange(n+1)*2*pi/n*r)[:,None],70,1),np.tile(z0+(z1-z0)*t,(n+1,1))],-1))
    shaft(0,yf-db-.55,0,6.6,.34);lathe('stoneold',[(.36,6.4),(.55,6.7),(1.15,7.3),(1.5,7.7),(1.55,7.95),(0,7.98)],28,(0,yf-db-.9,0),sx=1.25)
    for sg in(-1,1):
        x=sg*7.35;y=yf-6.6;lathe('stoneold',[(1.15,0),(1.2,.35),(.95,.6),(1.0,.8),(.72,1.1),(.62,1.4)],28,(x,y,0));sphere('stoneold',(x,y-.5,.42),.85,16,(1,1.25,.55));shaft(x,y,1.3,13.6,.62,tw=sg*7)
        for k in range(22): # palm fronds
            a=k*2.39996;l=1.15+.35*(k%3);t=np.linspace(0,1,7);r_=.5+l*t**1.1;z_=13.4+1.5*np.sin(t*2.1)+.05*k;c=np.stack([x+np.cos(a)*r_,y+np.sin(a)*r_,z_],1);struts('stoneold',c[:-1],c[1:],.34*(1-.75*t[:-1]),.09)
        lathe('stoneold',[(.6,13.2),(.95,14.2),(1.45,15.1),(1.5,15.5),(0,15.55)],24,(x,y,0))
        for k,(dx,yw) in enumerate(((-.62,.55),(.62,-.55))):INST.append(('fig',8,x+dx,y-.25,15.5,yw*1.0,1.28))
        for x_ in(sg*(12.7-4.9),sg*(12.7+4.9)):
            shaft(x_,yf-4.4,.9,6.3,.36,tw=5);lathe('stoneold',[(.62,0),(.65,.5),(.42,.95)],20,(x_,yf-4.4,0));lathe('stoneold',[(.36,6.1),(.7,6.9),(.75,7.2),(0,7.25)],20,(x_,yf-4.4,0));INST.append(('fig',12 if x_*sg<12 else 0,x_,yf-4.4,7.2,0,1.05))
    # tree of life: glazed cypress with alabaster doves
    c=np.array([0,yf-1.5,51.]);k0=geo2.rng;n=2600;t=k0.random(n)**.8;a=k0.uniform(0,2*pi,n);prof=lambda t:2.75*np.sin(np.clip(t*1.02+.10,0,1)*pi)**.7*(1-t*.52);R=prof(t)*(1+.12*np.sin(a*7+t*22))*k0.uniform(.86,1.04,n);p=c+np.stack([np.cos(a)*R,np.sin(a)*R,t*14.5],1)
    out=np.stack([np.cos(a),np.sin(a),0*a],1);d=out*.42+np.array([0,0,1.])+k0.normal(size=(n,3))*.16;d/=np.linalg.norm(d,axis=1,keepdims=True);sd=np.cross(d,out);sd/=np.linalg.norm(sd,axis=1,keepdims=True);l=k0.uniform(.55,.95,(n,1))*(1-.35*t[:,None]);w=l*.30;nn=np.cross(sd,d)
    V=np.stack([p-d*l*.35,p+sd*w-d*l*.02+nn*.05,p+d*l*.65,p-sd*w-d*l*.02+nn*.05,p+nn*-.12*l],1);I=np.arange(n)[:,None]*5;g=k0.uniform(.55,1.3,(n,1))*np.array([1,1,1]);add('mC',V,np.concatenate([I+q for q in((0,1,4),(1,2,4),(2,3,4),(3,0,4))]),uv=np.zeros((n*12,2)),col=np.repeat(g,5,0))
    lathe('mC',[(prof(t)*.86,51+14.5*t) for t in np.linspace(0,1,24)],24,(c[0],c[1],0))
    for k in range(21):t=.10+.78*k/21;aa=-pi/2+1.35*math.sin(k*2.4);q=prof(t)+.12;INST.append(('dove',k%3,c[0]+math.cos(aa)*q,c[1]+math.sin(aa)*q,51+14.5*t,aa+pi/2+(k%3-1)*.7,.8+.25*(k%2)))
    cboxes('mR',[(0,c[1],67.2)],(.55,.55,4.2),.08);cboxes('mR',[(0,c[1],68.6)],(3.1,.55,.6),.08)
    for s in(1,-1):cboxes('mY',[(0,c[1]-.16,67.8)],(.32,.32,3.0),.06,tilt=ry(s*.8))
    INST.append(('dove',1,0,c[1],69.4,0,1.6))
NV=[.07]
def save(f,occ=True):
    import pickle
    O={}
    for k,b in BUF.items():O[k]=[np.concatenate(b['V']),np.concatenate(b['T']),np.concatenate(b['U']),np.concatenate(b['C']),None]
    for k,b in O.items(): # a face drawn twice in the same place would shadow itself
        if k[1]=='carved':continue
        q=np.round(b[0][b[1]].astype('f8')*2000).astype(np.int64);h=(q*np.array([73856093,19349663,83492791])).sum(2);h=np.sort(h,1);_,i=np.unique(h[:,0]*1000003+h[:,1]*8191+h[:,2],return_index=True)
        if len(i)<len(h):print('  dropped',len(h)-len(i),'doubled faces in',k[:2]);i.sort();b[1]=b[1][i];b[2]=b[2].reshape(-1,3,2)[i].reshape(-1,2)
    if occ:weather(O)
    pickle.dump((O,INST),open(f,'wb'),protocol=4);print('saved',f,sum(len(v[1]) for v in O.values()),'tris',len(INST),'inst')
def _job(a):
    lo,hi=a;G=_G;r=np.random.default_rng(lo);P,N_,S=G['P'][lo:hi],G['N'][lo:hi],G['S'];n=len(P);up=np.where(np.abs(N_[:,2:3])>.9,[[1.,0,0]],[[0,0,1.]]).astype('f4');X=np.cross(up,N_);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Y=np.cross(N_,X);cav=np.zeros(n,'f4');ex=np.zeros(n,'f4');ew=np.zeros(n,'f4')+1e-4;rot=r.random(n)*2*pi;ns=G['ns']
    for i in range(ns):
        u=(i+r.random(n))/ns;ph=i*2.399963+rot;R=np.sqrt(u);d=(X*(R*np.cos(ph))[:,None]+Y*(R*np.sin(ph))[:,None]+N_*np.sqrt(1-u)[:,None]).astype('f4');h=S.run(P,d,output=1);t=np.where(h['primID']>=0,h['tfar'],1e4);cav+=np.minimum(t/G['rng'],1)**.6;w=np.maximum(d[:,2]+.25,0);ex+=w*(t>30);ew+=w
    return np.stack([cav/ns,ex/ew,np.ones(n,'f4')],1)
_G={}
def weather(O,ns=22,rng_=2.4,skip=('dark','glass','glassx')):
    import multiprocessing as mp,time;from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    t0=time.time();V=[];T=[];o=0
    for k,b in O.items():V.append(b[0]);T.append(b[1]+o);o+=len(b[0])
    V=np.vstack(V).astype('f4');T=np.vstack(T).astype('i4');q=np.array([[-400,-400,-.05],[400,-400,-.05],[400,400,-.05],[-400,400,-.05]],'f4');T=np.vstack([T,np.array([[0,1,2],[0,2,3]],'i4')+len(V)]).astype('i4');V=np.vstack([V,q]);S=rs.EmbreeScene();TriangleMesh(S,V,T);S.run(np.array([[0,0,500]],'f4'),np.array([[0,0,1]],'f4'),query='OCCLUDED')
    ks=[k for k in O if k[1] not in skip];Ps=[];Ns=[]
    for k in ks:
        v,t=O[k][0].astype('f4'),O[k][1];fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v)
        for j in range(3):
            for a in range(3):n[:,a]+=np.bincount(t[:,j],fn[:,a],len(v)).astype('f4')
        n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;Ps.append(v+n*.035);Ns.append(n)
    P=np.vstack(Ps).astype('f4');N_=np.vstack(Ns).astype('f4');_G.update(P=P,N=N_,S=S,ns=ns,rng=rng_);J=[(i,min(i+50000,len(P))) for i in range(0,len(P),50000)]
    with mp.get_context('fork').Pool(4) as p:R=np.vstack(p.map(_job,J,chunksize=1))
    o=0
    for k,p in zip(ks,Ps):O[k][4]=R[o:o+len(p)];o+=len(p)
    print('weathering',len(P),'verts',round(time.time()-t0,1),'s',R.mean(0))
if __name__=='__main__':
    import sys,time;t=time.time();NV[0]=float(sys.argv[1]) if len(sys.argv)>1 else .07;reset();church();print('built',time.time()-t,ntris());save('g_church.pkl');print(time.time()-t)
