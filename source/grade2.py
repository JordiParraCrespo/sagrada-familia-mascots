# finishing of the stills: exposure, Blender's own tone curve, gentle lens and film character
import numpy as np,cv2,sys,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from tone import tone
from heal import read
from PIL import Image
EX=dict(hero=.72,beam=.5,facade=.62,crown=.55,mason=.78,aerial=.5,heroW=.72)
SRC={k:v for k,v in dict(mason='gd_mason.exr',beam='gd_beam.exr',crown='gd_crown.exr',facade='gs_facade.exr',aerial='gs_aerial.exr',hero='gs_hero.exr',heroW='gs_heroW.exr').items() if os.path.exists(v)} # the stills with an open lens, and those taken with the trees in one go
def clouded(L,x,y,z,D,q,J):
    """shadows of clouds over the quarters further off and over the hills, as in the page (clouded() in shaders.js). L: light of the scene, x y z: places, D: distances, q: directions"""
    import math
    r=np.hypot(x,y);on=(r>700)&(r<7e4)
    if not on.any():return L
    S=J['sun'];z_=np.maximum(z[on],0);p=np.stack([x[on]-S[0]/S[2]*z_,y[on]-S[1]/S[2]*z_],1).astype('f8');h=np.array(S[:2])/math.hypot(*S[:2]);p=np.stack([(p@h)*.6,h[0]*p[:,1]-h[1]*p[:,0]],1);R=lambda c,s:np.stack([c*p[:,0]-s*p[:,1],s*p[:,0]+c*p[:,1]],1);h_=lambda i:(np.sin(i@np.array([127.1,311.7]))*43758.5453)%1
    def puff(p):
        i=np.floor(p);f=p-i;f=f*f*(3-2*f);o=lambda a,b:h_(i+[a,b]);return (o(0,0)*(1-f[:,0])+o(1,0)*f[:,0])*(1-f[:,1])+(o(0,1)*(1-f[:,0])+o(1,1)*f[:,0])*f[:,1]
    s_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));s=(s_(.56*puff(p/980+17.39)+.27*puff(R(.8,.6)/370+1.7)+.17*puff(R(.36,.93)/140),.53,.64)*s_(r[on],700,1200)).astype('f4')[:,None]
    A=np.array(J['air'],'f4');n=len(A);u=(np.arctan2(q[on][:,1],q[on][:,0])/(2*math.pi)%1)*n-.5;i=np.floor(u).astype(int);w=(u-i)[:,None];a=A[i%n]*(1-w)+A[(i+1)%n]*w
    t=np.exp(-D[on]*np.exp(-z_/420)*J['beta']).astype('f4')[:,None];a=a*(1-t);l=np.maximum(L[on]-a,L[on]*.15)/t;Y=np.maximum(l@np.array([.25,.65,.10],'f4'),1e-4)*6.861;k=np.where(Y<.3,.88,.264*(np.maximum(Y,.3)/.3)**.60/Y)[:,None]
    l=l*(1+(np.array([.92,.99,1.13],'f4')*k-1)*s);o=L.copy();o[on]=np.where(s>.01,l*t+a*(1-.12*s),L[on]).astype(L.dtype);return o
def air(L,Z,c):
    """what lies kilometres away fades into the colour of the sky just above the horizon, exactly as in the page (distant() and SKY_FRAG in shaders.js)"""
    import json,math
    J=json.load(open('web/out/scene.json'));rim=np.array(J['rim'],'f4')/6.861;n=len(rim);t=((np.arange(n)+.5)/n-math.atan2(J['sun'][1],J['sun'][0])/(2*math.pi)+2.5)%1-.5;rim=(rim*(1+np.exp(-(t*360/30)**2)[:,None]*np.array([1.25,1.12,.85],'f4'))).astype('f4');out=L.copy();ray=c.rays()
    for y0 in range(0,len(L),200): # in strips, to spare the memory
        q=ray[y0:y0+200];l=np.linalg.norm(q,axis=-1);z=Z[y0:y0+200];sky=~np.isfinite(z)|(z>7e4);u=(np.arctan2(q[...,1],q[...,0])/(2*math.pi)%1)*n-.5;i=np.floor(u).astype(int);w=(u-i)[...,None];r=rim[i%n]*(1-w)+rim[(i+1)%n]*w
        D=np.where(sky,0,z)*l;h=c.p[2]+q[...,2]*np.where(sky,0,z);e=np.maximum(D-450,0)*1.55e-4*np.exp(-np.maximum(h,0)/300);gx=c.p[0]+q[...,0]*np.where(sky,0,z);gy=c.p[1]+q[...,1]*np.where(sky,0,z);s_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));e=e+1.15*s_(np.hypot(gx,gy)*(1+.10*np.sin(gx*.0011+1.7*np.sin(gy*.0008))),1500,5700)*s_(gx,-2700,-1300)*np.exp(-np.maximum(h,0)/75);cl=clouded(L[y0:y0+200],gx,gy,h,D,q,J);f=1-np.exp(-e-e*e);f=np.where(f<.004,0,f);el=np.degrees(np.arcsin(q[...,2]/l));f=np.where(sky,np.exp(-np.maximum(el,0)*.8),f)[...,None];out[y0:y0+200]=np.where(sky[...,None],L[y0:y0+200],cl)*(1-f)+r*f
    return out.astype('f4')
def clouds(L,Z,c):
    """sunlit clouds as bright as in the page's sky (clouds.py)"""
    import math
    if not os.path.exists('skygain.npz'):return L
    g=np.load('skygain.npz')['g'].astype('f4');h,w=g.shape[:2];g=np.concatenate([g,g[:,:1]],1);out=L.copy();ray=c.rays()
    for y0 in range(0,len(L),200):
        q=ray[y0:y0+200];l=np.linalg.norm(q,axis=-1);z=Z[y0:y0+200];sky=~np.isfinite(z)|(z>7e4);el=np.degrees(np.arcsin(q[...,2]/l));u=((np.arctan2(q[...,1],q[...,0])/(2*math.pi))%1*w).astype('f4');v=((1-(el+2)/92)*h-.5).astype('f4');k=cv2.remap(g,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);out[y0:y0+200]=L[y0:y0+200]*np.where(sky[...,None],k,1.)
    return out
def untone(d):
    """the light that the tone curve turns into these display values (newsky.py wrote them with two thirds of a stop)"""
    if not hasattr(untone,'g'):untone.g=np.geomspace(1e-4,40,3000);untone.t=tone(np.repeat(untone.g[:,None],3,1)[None].astype('f4')*2**.5)[0][:,1].astype('f8')
    d=np.clip(d,.003,.985);inv=lambda q:np.interp(q,untone.t,untone.g).astype('f4');q=d.astype('f8').copy()
    for _ in range(5):q+=d-tone(inv(q)*2**.5)
    return inv(q)
def fine(c,u,y,keep={}):
    """the clouds twice as sharp, from the eight pictures of finesky.py; blended as in SKY_FRAG. u: share of the way round, y: row of sky.jpg"""
    t=(y-955)/1024;k=(u%1)*8;i=np.floor(k).astype(int)%8;s_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));m=(s_(t,0,.05)*s_(t,1,.95)).astype('f4');o=c
    for j in np.unique(i[m>0]):
        f='web/out/sky-%d.jpg'%j
        if j not in keep:keep[j]=np.asarray(Image.open(f).convert('RGB')) if os.path.exists(f) else None
        if keep[j] is None:continue
        q=cv2.remap(keep[j],(1+(k-np.floor(k))*2048-.5).astype('f4'),(1+t*2048-.5).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255;w=(m*(i==j))[...,None];o=o*(1-w)+q*w
    return o
def resky(L,Z,c):
    """the page's own sky (sky.jpg) instead of the rendered one; what stands before it keeps soft edges: an edge pixel that is part sky exchanges just that part"""
    import math
    T=np.asarray(Image.open('web/out/sky.jpg').convert('RGB')).astype('f4')/255;h,w=T.shape[:2];T=np.concatenate([T,T[:,:1]],1);ray=c.rays();N=np.empty_like(L)
    for y0 in range(0,len(L),200):
        q=ray[y0:y0+200];l=np.linalg.norm(q,axis=-1);el=np.degrees(np.arcsin(q[...,2]/l));u=((np.arctan2(q[...,1],q[...,0])/(2*math.pi))%1*w-.5).astype('f4');v=((1-(el+2)/92)*h-.5).astype('f4');q=cv2.remap(T,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);N[y0:y0+200]=untone(fine(q,(u+.5)/w,(v+.5)/h*2093))
    sky=(~np.isfinite(Z)|(Z>7e4)).astype('f4');k=np.ones((5,5),'u1');rim=(cv2.dilate(sky,k)>0)&(sky==0) # pixels beside the sky: the old sky near them, and what they would be without it
    w=cv2.blur(sky,(7,7));So=cv2.blur(L*sky[...,None],(7,7))/np.maximum(w,1e-4)[...,None];solid=(cv2.erode(1-sky,k)>0).astype('f4');ws=cv2.blur(solid,(11,11));F=cv2.blur(L*solid[...,None],(11,11))/np.maximum(ws,1e-4)[...,None]
    d=F-So;a=((L-So)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-6);a=np.where((ws>.01)&((d*d).sum(-1)>1e-4),a.clip(0,1),np.where(np.abs(L-So).sum(-1)<.25*So.sum(-1),0.,1.)) # how much of the pixel is solid
    share=np.where(sky>0,1.,np.where(rim,1-a,0.)).astype('f4')[...,None];O=L+(N-np.where(sky[...,None]>0,L,So))*share;return np.maximum(O,0).astype('f4')
def weather(n,L,Z,c):
    """soot, rain, single stones, faded paint, posters and stone dust, as in the page (patina.py)"""
    import heal,patina
    if not hasattr(plush,'S'):plush.S=heal.webscene()
    Zw,pr=heal.depth(plush.S,c,prim=True);L=L.astype('f4').copy()
    if n=='mason':import lionlay;print('lower mane with the new grooves',lionlay.put(L,np.asarray(Z,'f4'),pr,heal.LION[0],c,n),'pixels')
    patina.wear(L,np.asarray(Z,'f4'),Zw,heal.mats(pr),c,heal.WORN);import cladding;cladding.soil(L,np.asarray(Z,'f4'),Zw,pr,c);return L
def look(c):
    # cool open shade, whites that reach the paper, orange felt that keeps its colour in full sun: the same as film() in shaders.js
    s=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));l=(c@np.array([.25,.65,.10],'f4'))[...,None]
    leafy=s((c[...,1:2]-c[...,2:])/np.maximum(l,.05),.10,.28)*s(c[...,1:2]/np.maximum(c[...,:1],.01),.90,1.);c=c+s(l,0.,.16)*(1-s(l,.26,.62))*(1-s(c[...,2:]-c[...,:1],-.05,.10))*.35*(1-.9*leafy)*np.array([-.022,.010,.062],'f4');c=c*(1+.075*s(l,.55,.95));W_=np.array([.25,.65,.10],'f4');l=(c@W_)[...,None];hi=c.max(-1,keepdims=True);pale=1-c.min(-1,keepdims=True)/np.maximum(hi,.004);c=c+(l*np.array([1.08,.985,.90],'f4')-c)*(.62*(1-s(pale,.44,.60))*s(pale,.10,.24)*s(l,0,.05)*(1-s(l,.20,.42))*(c[...,1:2]>=c[...,2:])*(c[...,:1]>=c[...,1:2]));l=(c@W_)[...,None];c=c*(1+.20*np.exp(-7*l)*(np.array([.96,1.,1.10],'f4')*(1-leafy)+np.array([1.03,1.,.92],'f4')*leafy))+.40*np.array([.010,.013,.019],'f4')*np.exp(-14*l);l=(c@W_)[...,None];hi=c.max(-1,keepdims=True);lo=c.min(-1,keepdims=True)
    return l+(c-l)*(1+.13*s((hi-lo)/np.maximum(hi,1e-3),.30,.48)*s(c[...,:1]-c[...,1:2],.12,.26)*s(l,.40,.62))
def leaves(L,Z,f='t2_heroWH.exr'):
    # the wide still of the park: the picture without trees, and before it the trees from their own, much finer picture. What stands in front of a tree hides it
    from treeplate import load,lift
    C,T=load(f);h,w=L.shape[:2];C=np.nan_to_num(np.asarray(C,'f4'));A=np.maximum(C[...,3:4],1e-3);C=np.concatenate([lift(C[...,:3]/A)*A,np.clip((C[...,3:4]-.03)/.82,0,1)],-1);C=cv2.resize(np.nan_to_num(np.asarray(C,'f4')),(w,h),interpolation=cv2.INTER_AREA);T=cv2.erode(cv2.resize(np.asarray(T,'f4').clip(0,1e9),(w,h),interpolation=cv2.INTER_NEAREST),np.ones((3,3),'u1'))
    free=cv2.GaussianBlur((T<np.where(np.isfinite(Z),Z,1e9)*1.002+.2).astype('f4'),(0,0),.6)[...,None];a=C[...,3:4].clip(0,1);print('trees cover %.3f'%(a*free).mean());return L*(1-a*free)+C[...,:3]*free
def shaded_leaves(L,Z,c):
    """the jacarandas by the pond stand in the shadow of a house: their tiny leaves mirrored the blue sky there and came out pale blue-grey. In the page, and in nature, they are the dark olive green of their neighbours"""
    T=((-21,-191.5),(25.,-178.),(33,-163),(-48,-160),(-47,-130),(31,-136),(33,-112),(-49,-104));s_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    P=c.p+c.rays()*np.where(np.isfinite(Z),Z,1e6)[...,None];m=np.zeros(Z.shape,'f4')
    for x,y in T:m=np.maximum(m,1-s_(np.hypot(P[...,0]-x,P[...,1]-y),9.5,12.))
    l=L@np.array([.25,.65,.10],'f4');b=L[...,2]/np.maximum(L[...,0],1e-4);g=L[...,1]/np.maximum(L[...,0],1e-4);m*=s_(P[...,2],2.2,3.6)*(1-s_(P[...,2],19.,22.))*s_(b,1.05,1.25)*s_(g,1.02,1.12)*(1-s_(l,.06,.10));m=cv2.GaussianBlur(m.astype('f4'),(0,0),.6)
    r=np.random.default_rng(7);q=lambda s:(lambda a:a/a.std())(cv2.GaussianBlur(r.normal(size=l.shape).astype('f4'),(0,0),s));k=np.exp(.15*q(.8)+.13*q(2.2)) # single sprays of leaves, some turned to the light, some away from it
    d=np.minimum(l,.0160*(np.maximum(l,1e-5)/.0260)**.6)*k;t=np.array([.80,1.07,.88],'f4');t=t/(t@np.array([.25,.65,.10],'f4'));print('leaves in the shade cover %.4f'%m.mean())
    return (L*(1-m[...,None])+d[...,None]*t*m[...,None]).astype('f4')
def settle(n,L,Z,c):
    """what lies behind the plane of focus is blurred by the lens, and the rays that drew it were too few: specks where a lens gives a smooth blur. They are averaged over a quarter of the lens's own circle, sharp things in front stay as they are"""
    from pdefs import PL
    q=PL[n];f=q['lens'];N=q.get('fstop');zf=q.get('focus')
    if not N:return L
    h,w=L.shape[:2];z=np.where(np.isfinite(Z),Z,1e5).astype('f4');z=cv2.medianBlur(np.minimum(z,3e4),5);full=f*f/N/(zf*1000-f)/36*max(w,h if h>w else w);C=full*np.clip((z-zf)/z,0,1);far=(z>zf*1.22).astype('f4');ring=far
    far=cv2.erode(far,np.ones((3,3),'u1'));ring=cv2.dilate(ring,np.ones((3,3),'u1'))*(1-far);L=np.where(ring[...,None]>0,cv2.medianBlur(L.astype('f4'),3),L);s=.27*cv2.GaussianBlur(C*far,(0,0),2.)/np.maximum(cv2.GaussianBlur(far,(0,0),2.),1e-3) # width of the averaging
    step=[0.,.45,.75,1.1,1.6,2.3,3.2];out=L.copy();prev=L;B=np.minimum(L,24.)*far[...,None]
    for a,b in zip(step[:-1],step[1:]):
        g=cv2.GaussianBlur(B,(0,0),b)/np.maximum(cv2.GaussianBlur(far,(0,0),b),1e-3)[...,None];t=np.clip((s-a)/(b-a),0,1)[...,None];out=np.where(s[...,None]>a,prev*(1-t)+g*t,out);prev=g
    print('lens blur at infinity %.1f px, averaged over up to %.1f px'%(full,s.max()));return L*(1-far[...,None])+out*far[...,None]
def toys(L,Z,n,c):
    """the mascots from their close-ups (closelay.py), with every tuft of their coat; round about them the picture stays as the open lens drew it"""
    import closelay,felt
    felt.CLOSE=None
    if n not in('beam','crown','hero'):return L
    Z=np.asarray(Z,'f4');l,z,A=closelay.lay(L[...,:3],Z,n,c,4,1.1)
    if A is None:return L
    m=A&(z<dict(beam=26,crown=45,hero=60)[n])&(np.abs(z-Z)<.012*Z+.05);m=cv2.erode(cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((3,3),'u1')),np.ones((3,3),'u1'));felt.CLOSE=m>0;m=cv2.GaussianBlur(m.astype('f4'),(0,0),.8)[...,None];print(n,'toys from close up',int(felt.CLOSE.sum()),'pixels');L=L.copy();L[...,:3]=L[...,:3]*(1-m)+l[...,:3]*m;return L
def lin(n):
    from heal import Cam;from pdefs import PL
    if n=='heroW' and n not in SRC and os.path.exists('t2_heroWH.exr'):
        L,Z=read('p_heroC.exr');c=Cam(**PL['heroC']);return air(leaves(resky(weather(n,np.nan_to_num(L).astype('f4'),Z,c),Z,c),Z),Z,c)
    L,Z=read(SRC.get(n,'p_%s.exr'%n))
    if n not in SRC and os.path.exists('p_%sX.exr'%n):
        # the corrected scene was photographed without the trees in front; those come from the picture taken just before, wherever it differs from its own version without trees
        X,_=read('p_%sX.exr'%n);X=cv2.resize(X,(L.shape[1],L.shape[0]),interpolation=cv2.INTER_AREA);K=X;d=np.abs(np.log((np.nan_to_num(L).clip(0)+.01)/(np.nan_to_num(K).clip(0)+.01))).max(-1).astype('f4');m=(cv2.GaussianBlur(d,(0,0),1.3)>.22).astype('u1')
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'u1'));m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),'u1')).astype('f4'),(0,0),1.)[...,None];print(n,'trees cover %.3f'%m.mean());L=X*(1-m)+L*m
    c=Cam(**PL[n]);L=toys(np.nan_to_num(L).astype('f4'),Z,n,c);L=air(resky(weather(n,np.nan_to_num(L).astype('f4'),Z,c),Z,c),Z,c)
    if n=='aerial':L=shaded_leaves(L,Z,c)
    return settle(n,L,Z,c) if SRC.get(n,'')[:3]=='gd_' else L
def plush(n,D):
    """the same calm pile and deep orange as in the page (felt.py)"""
    import heal,felt
    from pdefs import PL
    if not hasattr(plush,'S'):plush.S=heal.webscene()
    c=heal.Cam(**PL['heroC' if n=='heroW' else n]);Z,pr=heal.depth(plush.S,c,prim=True);D=felt.finish(D,pr,Z,c,len(heal.KIND['stone']))[0]
    if n[:3]=='mas':import touchup;D=touchup.apply(D,pr,Z,c,len(heal.KIND['stone']))[0]
    return D
def grade(n,seed=1,ev=None,save=True,vig=.22,q=93):
    L=np.nan_to_num(lin(n)).clip(0,400)*2**(EX[n] if ev is None else ev);h,w=L.shape[:2];s=max(h,w)/2400
    b=np.minimum(L,12.);hl=np.maximum(b-1.1,0);g=cv2.GaussianBlur(hl,(0,0),5*s)*.55+cv2.GaussianBlur(hl,(0,0),22*s)*.30+cv2.GaussianBlur(hl,(0,0),80*s)*.15 # halation and veiling glare
    L=L+g*np.array([.12,.075,.05],'f4')+cv2.GaussianBlur(b,(0,0),160*s)*.006
    y,x=np.mgrid[0:h,0:w].astype('f4');cx,cy=(w-1)/2,(h-1)/2;r2=((x-cx)**2+(y-cy)**2)/(cx*cx+cy*cy)
    L=L*(1-vig*r2**1.1)[...,None]
    C=np.empty_like(L) # a trace of lateral colour fringing
    for k,m in((0,1+.00022),(1,1.),(2,1-.00022)):C[...,k]=cv2.remap(L[...,k],cx+(x-cx)/m,cy+(y-cy)/m,cv2.INTER_CUBIC)
    D=plush(n,tone(C.clip(0,None)).astype('f4'));D=D+.10*(D*D*(3-2*D)-D);l=(D@np.array([.25,.65,.10],'f4'))[...,None];sh=(1-l)**3;D=D+sh*np.array([-.006,-.001,.007],'f4');D=look(l+(D-l)*1.05)
    import shade;D=shade.page(D);l=(D@np.array([.25,.65,.10],'f4'))[...,None] # open shade is lifted, place by place, as in the page
    u=cv2.GaussianBlur(D,(0,0),1.1*s);D=D+(D-u)*.35 # scan sharpening
    r=np.random.default_rng(seed);gn=cv2.GaussianBlur(r.normal(size=(h,w)).astype('f4'),(0,0),.75*s);gn/=gn.std();gc=cv2.GaussianBlur(r.normal(size=(h,w,3)).astype('f4'),(0,0),.9*s);gc/=gc.std();amp=.0074*(4*l*(1-l)).clip(0,1)**.6+.0018;D=D+amp*(gn[...,None]*.8+gc*.35)
    im=Image.fromarray((D.clip(0,1)*255+.5).astype('u1'));
    if save:im.save('web/out/photo-%s.jpg'%n,quality=q,subsampling=0,optimize=True);print(n,im.size,round(os.path.getsize('web/out/photo-%s.jpg'%n)/1e6,2),'MB')
    return im
if __name__=='__main__':
    for n in sys.argv[1:]:grade(n)
