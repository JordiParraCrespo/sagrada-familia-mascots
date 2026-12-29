# the mascot: a physical, human-sized creature (unit = one "pixel" of the mascot; scale .25 -> 2 m wide)
import bpy,numpy as np,math
from mathutils import Matrix as X,Vector
from mats import *
import mats
pi=math.pi
def ss_(t):t=np.clip(t,0,1);return t*t*(3-2*t)
_r=np.random.default_rng(5);_g=_r.random((64,64,64))
def n3(P):
    P=np.asarray(P,float);i=np.floor(P).astype(int);f=P-i;f=f*f*(3-2*f);s=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):s=s+_g[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return s
def f3(P,o=3):
    s=0;a=.5
    for k in range(o):s=s+a*n3(np.asarray(P)*2.03**k+11.3*k);a*=.5
    return s
def rbox(half,r,n=40,puff=0.):
    """rounded box as a welded cube-sphere grid: V,T,N"""
    h=np.array(half,float);V=[];T=[];t=np.linspace(-1,1,n+1);k=0
    for ax in range(3):
        for sg in(-1,1):
            u,v=np.meshgrid(t,t,indexing='ij');q=np.zeros((n+1,n+1,3));q[...,ax]=sg;q[...,(ax+1)%3]=u;q[...,(ax+2)%3]=v
            I=np.arange((n+1)**2).reshape(n+1,n+1)+k;a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];t1=np.stack([a,b,c],-1).reshape(-1,3);t2=np.stack([a,c,d],-1).reshape(-1,3);tt=np.vstack([t1,t2]);T.append(tt if sg>0 else tt[:,::-1]);V.append(q.reshape(-1,3));k+=(n+1)**2
    V=np.vstack(V);T=np.vstack(T);key=np.round(V*1e5).astype(np.int64);_,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);V=V[idx];T=inv.reshape(-1)[T]
    # spread samples so that the rounded edge gets enough points
    e=r/h;S=np.sign(V)*(1-(1-np.abs(V))**1.35);P=S*h;C=np.clip(P,-(h-r),h-r);D=P-C;L=np.linalg.norm(D,axis=1,keepdims=True);Nn=D/np.maximum(L,1e-9)
    ax=np.abs(V).argmax(1);flat=(L[:,0]<1e-9);Nn[flat]=0;Nn[np.where(flat)[0],ax[flat]]=np.sign(V[np.where(flat)[0],ax[flat]])
    P=C+Nn*r
    if puff:
        w=np.prod(1-np.clip(np.abs(P)/h,0,1)**4*.999,axis=1);P=P+Nn*puff*np.maximum.reduce([(1-(P[:,(a+1)%3]/h[(a+1)%3])**2)*(1-(P[:,(a+2)%3]/h[(a+2)%3])**2)*(np.abs(Nn[:,a])>.7) for a in range(3)])[:,None]
    return P,T,Nn
def boxuv(V,T):
    P=V[T];n=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));k=n.argmax(1)[:,None];return np.stack([np.where(k==0,P[...,1],P[...,0]),np.where(k==2,P[...,1],P[...,2])],-1).reshape(-1,2)
def part(name,V,T,mat,uvs=.25,sm=2,U=None,C=None):
    return mk(name,V,T,(boxuv(V,T) if U is None else U)*uvs,C,mat,sm)
CLAY='C9643F'
@reg('clawd')
def _(g,n):
    # coral soft vinyl: fine pebble grain, dust on top, scuffed edges, grime near the feet
    P=g.n('ShaderNodeTexCoord').outputs['Object'];ri=g.n('ShaderNodeObjectInfo').outputs['Random'];off=g.n('ShaderNodeCombineXYZ',{0:g.mul(ri,37.),1:g.mul(ri,91.),2:g.mul(ri,53.)}).outputs[0];Q=g.vm('ADD',P,off)
    n1=g.noise(Q,.55,6);n2=g.noise(Q,3.2,7,.68);o=g.sep(g.attr('occ').outputs['Vector']) # occ: x=edge wear, y=height 0..1, z=1
    c=g.mix(g.rng(n1,.3,.7),lin('BF5A36'),lin('D4704A'));z=g.sep(g.nrm())[2]
    scuff=g.mul(g.rng(n2,.56,.68),g.rng(o[0],.25,.9));c=g.mix(g.mul(scuff,.55),c,lin('E3A58A'))
    dust=g.mul(g.rng(z,.35,1.),g.rng(g.add(n1,g.mul(n2,.5)),.55,.95,.15,.75));c=g.mix(dust,c,lin('C9B79C'))
    low=g.rng(g.add(o[1],g.mul(g.m('SUBTRACT',n2,.5),.55)),.34,.02,0,.8);c=g.mix(low,c,lin('6B4E3A'))
    st=g.rng(g.noise(g.vm('MULTIPLY',Q,(1.6,1.6,.16)),1.,5),.56,.72,0,.35);c=g.mix(st,c,g.mix(1.,c,(.62,.55,.5),'MULTIPLY'))
    vo=g.n('ShaderNodeTexVoronoi',{'Vector':Q,'Scale':17.},feature='SMOOTH_F1').outputs[0];sc=g.n('ShaderNodeTexNoise',{'Vector':g.vm('MULTIPLY',Q,(1,5,1)),'Scale':2.6,'Detail':2.}).outputs[0];scr=g.rng(g.m('ABSOLUTE',g.m('SUBTRACT',sc,.5)),.0035,.0);scr=g.mul(scr,g.rng(n1,.5,.6));c=g.mix(g.mul(scr,.5),c,lin('E8B9A2'))
    h=g.add(g.mul(vo,.010),g.add(g.mul(n2,.03),g.mul(scr,-.006)));rough=g.add(g.rng(n2,.3,.7,.40,.60),g.mul(g.add(dust,low),.3))
    g.set(Base_Color=c,Roughness=rough,Normal=g.bump(h,1.,.8),Subsurface_Weight=.12,Subsurface_Scale=.22,Subsurface_Radius=(1.,.35,.2));g.b.inputs['Specular IOR Level'].default_value=.45
def grime(g,c,P,dirt=.5,dz=0.):
    """dust settling on top, mud splashed up from the feet; P in mascot units"""
    ri=g.n('ShaderNodeObjectInfo').outputs['Random'];Q=g.vm('ADD',P,g.n('ShaderNodeCombineXYZ',{0:g.mul(ri,37.),1:g.mul(ri,91.),2:g.mul(ri,53.)}).outputs[0]);z=g.add(g.sep(P)[2],dz);n1=g.noise(Q,.7,6,.62);n2=g.noise(Q,3.,5,.65)
    c=g.mix(1.,c,g.mix(g.rng(n1,.3,.7),(.94,.93,.93),(1.05,1.04,1.03)),'MULTIPLY')
    top=g.mul(g.rng(z,5.6,6.7),g.rng(n1,.35,.7,.15,.8));c=g.mix(g.mul(top,.8*dirt),c,lin('BFA98A'))
    pat=g.rng(g.add(n1,g.mul(n2,.45)),.78,.98,0,.38*dirt);c=g.mix(pat,c,lin('A98B6C'))
    low=g.rng(g.add(z,g.mul(g.m('SUBTRACT',n2,.5),2.6)),2.5,.4,0,.85*dirt);return g.mix(low,c,lin('5E4634'))
DZ={'':0.,'a':3.6,'l':1.5}
def wet(g,c):
    """fur that stands in the pond drinks the water up a hand's breadth: darker and shiny there"""
    P=g.pos();s=g.sep(P);return g.mul(g.rng(g.add(s[2],g.mul(g.m('SUBTRACT',g.noise(P,7.,4),.5),.16)),.30,.15),g.rng(s[1],-155.,-158.))
@reg('felt','felta','feltl')
def _(g,n):
    P=g.n('ShaderNodeTexCoord').outputs['Object'];n2=g.noise(P,9.,5,.7);c=g.mix(g.rng(n2,.3,.7),lin('DE6C3C'),lin('EE8A5A'));c=grime(g,c,P,.32,DZ[n[4:]]);wt=wet(g,c);c=g.mix(wt,c,g.mix(1.,c,(.34,.27,.24),'MULTIPLY'))
    g.set(Base_Color=c,Roughness=1.,Normal=g.bump(n2,.05,1.),Sheen_Weight=.4,Sheen_Roughness=.5,Sheen_Tint=lin('F0B79C'));g.b.inputs['Specular IOR Level'].default_value=.05
@reg('fuzz','fuzza','fuzzl')
def _(g,n):
    P=g.n('ShaderNodeTexCoord').outputs['Object'];hi=g.n('ShaderNodeHairInfo').outputs;c=g.mix(hi['Random'],lin('EE7644'),lin('FB9F6C'));c=grime(g,c,P,.32,DZ[n[4:]]);c=g.mix(g.rng(hi['Intercept'],0.,1.,.0,.40,False),g.mix(1.,c,(.88,.85,.83),'MULTIPLY'),lin('FFC8A2'));wt=wet(g,c);c=g.mix(wt,c,g.mix(1.,c,(.36,.28,.25),'MULTIPLY'))
    g.set(Base_Color=c,Roughness=g.m('SUBTRACT',.9,g.mul(wt,.62)),Specular_IOR_Level=g.add(.12,g.mul(wt,.5)))
@reg('eye')
def _(g,n):g.set(Base_Color=(.006,.005,.005,1),Roughness=.09,Coat_Weight=.6,Coat_Roughness=.03)
def hatm(col):
    def f(g,n):
        P=g.n('ShaderNodeTexCoord').outputs['Object'];ri=g.n('ShaderNodeObjectInfo').outputs['Random'];Q=g.vm('ADD',P,g.n('ShaderNodeCombineXYZ',{0:g.mul(ri,31.),1:g.mul(ri,17.)}).outputs[0]);n1=g.noise(Q,1.1,6);n2=g.noise(Q,6.,8,.72);c=g.mix(g.rng(n1,.35,.7,0,.35),lin(col),g.mix(1.,lin(col),(.7,.62,.55),'MULTIPLY'))
        z=g.sep(g.nrm())[2];d=g.mul(g.rng(z,.2,1.),g.rng(g.add(n1,g.mul(n2,.6)),.62,1.02,.05,.7));c=g.mix(d,c,lin('C2B197'));scr=None # scratches: short, straight and fine, in a few directions, where the shell has been knocked about
        for k,(a,b,l) in enumerate(((.5,.2,1.),(-.7,.6,1.3),(1.5,-.3,.9))):
            r=g.n('ShaderNodeVectorRotate',{'Vector':Q,'Rotation':(a,b,.9*k)},rotation_type='EULER_XYZ').outputs[0];s_=g.rng(g.n('ShaderNodeTexNoise',{'Vector':g.vm('MULTIPLY',r,(l,46.,34.)),'Scale':1.,'Detail':1.}).outputs[0],.735,.765);scr=s_ if scr is None else g.m('MAXIMUM',scr,s_)
        scr=g.mul(scr,g.rng(n1,.40,.60));c=g.mix(g.mul(scr,.5),c,lin('F3EBDD'))
        g.set(Base_Color=c,Roughness=g.add(g.rng(n2,.3,.7,.2,.42),g.mul(d,.45)),Normal=g.bump(g.add(g.mul(n2,.0035),g.mul(scr,-.006)),1.,.6),Subsurface_Weight=.05,Subsurface_Scale=.1);g.b.inputs['Specular IOR Level'].default_value=.55
    return f
for k,c in dict(haty='E5A50A',hato='DB4B12',hatw='E9E6DD',hatb='1F5FA8',hatg='3E7C3A').items():REG[k]=hatm(c)
@reg('hivis','hiviso')
def _(g,n):
    v=g.uv();P=g.n('ShaderNodeTexCoord').outputs['Object'];C=g.attr('tint').outputs[0];s=g.n('ShaderNodeSeparateColor',{0:C}).outputs;n1=g.noise(P,.9,6);w=g.img('rough_linen','disp',v,1.)
    base=lin('B9D21A') if n=='hivis' else lin('F0641A');c=g.mix(g.rng(n1,.42,.75,0,.5),base,g.mix(1.,base,(.55,.5,.42),'MULTIPLY'));c=g.mix(g.rng(g.noise(P,3.,6,.7),.58,.72,0,.45),c,lin('8E7F68'))
    o=g.sep(P);uz=g.mul(g.sep(v)[1],4.);ax=g.m('ABSOLUTE',o[0]);bz=g.m('ABSOLUTE',g.m('SUBTRACT',uz,2.62));bx=g.m('ABSOLUTE',g.m('SUBTRACT',ax,2.72));up_=g.rng(uz,2.60,2.62);ed=lambda d,h:g.rng(d,h+.008,h-.008)
    ref=g.m('MAXIMUM',ed(bz,.21),g.mul(ed(bx,.19),up_));st_=g.m('MAXIMUM',g.mul(ed(bz,.195),g.rng(bz,.165,.175)),g.mul(g.mul(ed(bx,.175),g.rng(bx,.145,.155)),up_));st_=g.mul(st_,g.rng(g.m('FRACT',g.mul(g.add(g.sep(v)[0],g.sep(v)[1]),26.)),.30,.36));c=g.mix(g.rng(s[1],.45,.55),c,g.mix(1.,base,(.42,.42,.36),'MULTIPLY'));c=g.mix(ref,c,(.42,.43,.44));wt=wet(g,c);c=g.mix(wt,c,g.mix(1.,c,(.55,.52,.46),'MULTIPLY'));g.set(Base_Color=c,Roughness=g.mix(ref,(.9,)*3,(.38,)*3),Metallic=g.mul(ref,.55),Normal=g.bump(g.add(g.add(g.mul(w,.004),g.mul(st_,-.012)),g.add(g.mul(ref,.010),g.mul(g.noise(P,2.4,4),.02))),1.,.8),Sheen_Weight=.25)
@reg('leather')
def _(g,n):
    P=g.n('ShaderNodeTexCoord').outputs['Object'];n1=g.noise(P,1.6,6,.62);n2=g.noise(P,9.,5,.7);z=g.sep(P)[2];c=g.mix(g.rng(n1,.32,.72),lin('4A2A15'),lin('8A5630'));c=g.mix(g.rng(n2,.60,.78,0,.45),c,lin('B98A5C'));grain=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':34.},feature='SMOOTH_F1').outputs[0]
    e=g.m('ABSOLUTE',g.m('SUBTRACT',g.m('ABSOLUTE',g.m('SUBTRACT',z,1.62)),.125));x=g.add(g.sep(P)[0],g.sep(P)[1]);st=g.mul(g.rng(e,.016,.010),g.rng(g.m('FRACT',g.mul(x,9.)),.30,.36));c=g.mix(st,c,lin('D8C39A'))
    g.set(Base_Color=c,Roughness=g.rng(n2,.3,.7,.38,.58),Normal=g.bump(g.add(g.mul(grain,.004),g.mul(st,.012)),1.,.7),Coat_Weight=.12,Coat_Roughness=.35)
@reg('rubber')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];n1=g.noise(P,2.,6);g.set(Base_Color=g.mix(g.rng(n1,.45,.7),(.02,.02,.022),lin('8C7A62')),Roughness=.65)
@reg('ceram')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];g.set(Base_Color=g.mix(g.rng(g.noise(P,2.,5),.55,.75,0,.4),lin('E9E4D8'),lin('A08B6D')),Roughness=.18,Coat_Weight=.4)
BZ=(1.4,6.6)
def body_occ(V,half,c):
    q=np.sort(np.abs(V-c)/np.array(half),1);edge=np.clip((q[:,1]-.72)/.26,0,1);return np.c_[edge,(V[:,2])/6.6,np.ones(len(V))]
def parts():
    P={};c=np.array([0,0,4.]);h=(4,2.3,2.6)
    V,T,Nn=rbox(h,.42,72,puff=.10);V=V+Nn*((f3(V*.55)-.45)*.16)[:,None];V=V+c;P['body']=mk('c_body',V,T,boxuv(V,T)*.25,None,'clawd',2,body_occ(V,h,c))
    for nm,hf,r,cc,zz in(('leg',(.5,.58,.95),.2,(0,0,-.72),0),('arm',(1.2,.70,.66),.3,(.95,0,0),1)):
        V,T,Nn=rbox(hf,r,22);V=V+Nn*((f3(V*1.3+7)-.45)*.07)[:,None]+np.array(cc);oc=body_occ(V,hf,np.array(cc));oc[:,1]=(V[:,2]+1.5)/6.6 if nm=='leg' else .6;P[nm]=mk('c_'+nm,V,T,boxuv(V,T)*.25,None,'clawd',2,oc)
    V,T,_=rbox((.40,.14,.69),.12,10);P['eye']=mk('c_eye',V,T,None,None,'eye',2)
    # gum boots and gloves for some of the crew
    V,T,_=rbox((.62,.72,.62),.2,16);V[:,2]-=1.12;V[:,1]-=.08;P['boot']=mk('c_boot',V,T,boxuv(V,T),None,'rubber',2)
    # hard hat: shell with brim, raised rib and side slots
    n=220;m=70;a=np.linspace(0,2*pi,n+1)[:-1];t=np.linspace(0,1,m);A_,T_=np.meshgrid(a,t,indexing='ij')
    rr=np.interp(T_,[0,.04,.10,.16,.2,.3,.45,.6,.75,.88,1],[3.36,3.42,3.38,3.0,2.78,2.72,2.6,2.3,1.75,.95,0]);zz=np.interp(T_,[0,.04,.10,.16,.2,.3,.45,.6,.75,.88,1],[-.1,-.02,.06,.16,.26,.75,1.35,1.95,2.4,2.62,2.68])
    x=np.cos(A_)*rr;y=np.sin(A_)*rr*.86;front=np.clip(-np.sin(A_),0,1)**3;bk=ss_((.20-T_)/.10);y=y-front*.55*bk;zz=zz-front*.12*bk
    rib=1/(1+np.exp((np.abs(x)-.42)/.05))*.13+1/(1+np.exp((np.abs(np.abs(x)-1.15)-.16)/.04))*.07;rib=rib*ss_((zz-.55)/.5);y=y*(1+rib*.45);zz=zz+rib*np.clip(zz/2.68,0,1)**2
    G=np.stack([x,y,zz],-1);I=np.arange(n*m).reshape(n,m);J=np.vstack([I,I[:1]]);aa,b,cc,d=J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:];F=np.vstack([np.stack([aa,b,cc],-1).reshape(-1,3),np.stack([aa,cc,d],-1).reshape(-1,3)]);G=G.reshape(-1,3)
    inn=G*np.array([.97,.97,1])-np.array([0,0,.09]);V=np.vstack([G,inn]);k=len(G);e=np.arange(n);f_=(e+1)%n;rim=np.vstack([np.stack([e*m,f_*m+k,f_*m],1),np.stack([e*m,e*m+k,f_*m+k],1)]);T=np.vstack([F,F[:,::-1]+k,rim])
    for q in 'yowbg':P['hat'+q]=mk('c_hat'+q,V,T,None,None,'hat'+q,1,angle=60)
    # hi-vis vest: sewn panels wrapped round the body, armholes, open front, bound edges
    hx,hy,r0=4.0,2.3,.42
    def loop(d):
        R=r0+d;seg=[((-.42,-hy-d),(-hx+r0,-hy-d))];pts=[]
        def arc(cx,cy,a0,a1):return [(cx+R*math.cos(q),cy+R*math.sin(q)) for q in np.linspace(a0,a1,9)]
        pts=[(-.42,-hy-d),(-hx+r0,-hy-d)]+arc(-hx+r0,-hy+r0,-pi/2,-pi)[1:]+[(-hx-d,hy-r0)]+arc(-hx+r0,hy-r0,pi,pi/2)[1:]+[(hx-r0,hy+d)]+arc(hx-r0,hy-r0,pi/2,0)[1:]+[(hx+d,-hy+r0)]+arc(hx-r0,-hy+r0,0,-pi/2)[1:]+[(.42,-hy-d)]
        return np.array(pts)
    m=460;n=64;p0=loop(.0);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p0,axis=0).T))];q=np.linspace(0,L[-1],m);cx=np.stack([np.interp(q,L,p0[:,k]) for k in(0,1)],1);tn=np.gradient(cx,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);nn=np.stack([tn[:,1],-tn[:,0]],1);nn*=np.sign((nn*cx).sum(1,keepdims=True)+1e-9)
    side=np.abs(cx[:,0])>hx-.3;yy=cx[:,1];arm=np.exp(-((yy+.3)/1.02)**6)*side;top=np.where(yy<-hy+.05,3.86,np.interp(yy,[-hy,-1.4,1.2,2.3],[3.78,3.78,4.9,5.35]));top=top*(1-arm)+2.86*arm;neck=np.clip((1.9-np.abs(cx[:,0]))/1.48,0,1)*(yy<-hy+.05);top=top-neck**1.4*1.05
    k_=np.ones(9)/9;top=np.convolve(np.pad(top,4,'edge'),k_,'valid');hem=1.90+.05*np.sin(q*2.1)
    t=np.linspace(0,1,n);Z=hem[:,None]+(top-hem)[:,None]*t;Q_=np.stack([np.repeat(cx[:,None,0],n,1),np.repeat(cx[:,None,1],n,1),Z],-1)
    wr=.13+.16*(f3(np.stack([Q_[...,0]*.9,Q_[...,1]*.9,Z*.45],-1))-.35)+.13*np.abs(np.sin(q[:,None]*1.35+2.6*n3(Q_*.6)))**2*np.clip((3.2-Z)/1.7,0,1)+.05*np.sin(q[:,None]*4.2+Z*1.2)*np.clip((2.6-Z)/1.,0,1)
    wr=np.maximum(wr,.15)+.07
    out=Q_+np.concatenate([nn[:,None]*wr[...,None],np.zeros((m,n,1))],-1);inn=Q_+np.concatenate([nn[:,None]*(wr[...,None]-.05),np.zeros((m,n,1))],-1)
    I=np.arange(m*n).reshape(m,n);a_,b_,c_,d_=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];F=np.vstack([np.stack([a_,b_,c_],-1).reshape(-1,3),np.stack([a_,c_,d_],-1).reshape(-1,3)]);k=m*n;ed=[]
    for e in(I[:,0],I[:,-1][::-1],I[0][::-1],I[-1]):ed+=[np.stack([e[:-1],e[:-1]+k,e[1:]+k],1),np.stack([e[:-1],e[1:]+k,e[1:]],1)]
    V=np.vstack([out.reshape(-1,3),inn.reshape(-1,3)]);T=np.vstack([F,F[:,::-1]+k]+ed)
    if ((V[F[:,1]]-V[F[:,0]])[len(F)//4]@np.r_[0,0,1])>9:pass
    ex=np.abs(Q_[...,0]);st=((np.abs(Z-2.42)<.23)|((np.abs(ex-2.72)<.21)&(Q_[...,1]<0)&(Z>2.42))|((np.abs(ex-2.72)<.21)&(Q_[...,1]>0)&(Z>2.42)));du=np.minimum(q,q[-1]-q);bind=(du[:,None]<.10)|(Z-hem[:,None]<.10)|(top[:,None]-Z<.09)
    C=np.stack([st*1.,bind*1.,st*0.],-1).reshape(-1,3);C=np.vstack([C,C]).astype('f4');uvv=np.stack([np.repeat(q[:,None],n,1),Z],-1).reshape(-1,2);uvv=np.vstack([uvv,uvv])
    for w in('hivis','hiviso'):P[w]=mk('c_'+w,V,T,uvv[T].reshape(-1,2)*.25,C,w,2)
    # belt with pouches
    V,T,Nn=rbox((4,2.3,.17),.12,60);B=[((V*np.array([1.024,1.038,1])+np.array([0,0,1.62])),T)]
    for(px,py,w) in((-2.75,-2.72,.52),(2.95,-2.70,.44),(-1.6,2.7,.6)):
        s_=-1 if py<0 else 1
        for hh,cc in(((w,.23,.52),(px,py,1.22)),((w*1.06,.27,.2),(px,py+s_*.03,1.62)),((.07,.05,.07),(px,py+s_*.32,1.5))):v2,t2,_=rbox(hh,.10 if hh[0]>.1 else .045,12);B.append((v2+np.array(cc),t2))
    k=0;VS=[];TS=[]
    for v_,t_ in B:VS.append(v_);TS.append(t_+k);k+=len(v_)
    V=np.vstack(VS);T=np.vstack(TS);P['belt']=mk('c_belt',V,T,boxuv(V,T),None,'leather',2);B=[]
    for hh,cc in(((.30,.035,.035),(0,-2.45,1.86)),((.30,.035,.035),(0,-2.45,1.38)),((.035,.035,.27),(-.28,-2.45,1.62)),((.035,.035,.27),(.28,-2.45,1.62)),((.17,.03,.028),(.11,-2.47,1.62))):v2,t2,_=rbox(hh,.025,6);B.append((v2+np.array(cc),t2))
    k=0;VS=[];TS=[]
    for v_,t_ in B:VS.append(v_);TS.append(t_+k);k+=len(v_)
    P['buckle']=mk('c_buckle',np.vstack(VS),np.vstack(TS),None,None,'galv',2)
    return P
def fuzz(me,n,L,seed=1,name='fuzz',rad=.0042,mat='fuzz',under=None):
    """short, fine plush nap with a brushed direction field"""
    r=np.random.default_rng(seed);V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);T=np.zeros(len(me.polygons)*3,'i4');me.polygons.foreach_get('vertices',T);T=T.reshape(-1,3)
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];N_=np.cross(b-a,c-a);ar=np.linalg.norm(N_,axis=1);N_/=ar[:,None]+1e-12;k=r.choice(len(T),n,p=ar/ar.sum());u=r.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];p=a[k]+(b[k]-a[k])*u[:,:1]+(c[k]-a[k])*u[:,1:]
    if under is not None: # no nap where a garment lies on it
        from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
        v=np.zeros(len(under.vertices)*3,'f4');under.vertices.foreach_get('co',v);t=np.zeros(len(under.polygons)*3,'i4');under.polygons.foreach_get('vertices',t);S=rs.EmbreeScene();TriangleMesh(S,v.reshape(-1,3),t.reshape(-1,3));z=S.run((p-N_[k]*.02).astype('f4'),N_[k].astype('f4'),query='DISTANCE');o_=z>.9;p,k=p[o_],k[o_];n=len(p)
    fld=np.stack([f3(p*.9+o,3)-.44 for o in(0,31.7,77.1)],1)*3.2;cl=np.stack([n3(p*4.+o)-.5 for o in(5,41,83)],1)*1.3;d=N_[k]*1.15+fld*.42+cl*.45+r.normal(size=(n,3))*.28+np.array([0,0,-.45]);d/=np.linalg.norm(d,axis=1,keepdims=True);dn=(d*N_[k]).sum(1,keepdims=True);d=d+N_[k]*np.maximum(.35-dn,0);d/=np.linalg.norm(d,axis=1,keepdims=True)
    l=L*r.uniform(.55,1.2,(n,1));q=np.stack([p-N_[k]*l*.15,p+(d*.5+N_[k]*.15)*l,p+d*l],1)
    hc=bpy.data.hair_curves.new(name);hc.add_curves([3]*n);hc.attributes['position'].data.foreach_set('vector',q.astype('f4').ravel());at=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',(np.tile([1.,.9,.35],n)*rad).astype('f4'));hc.materials.append(M(mat));return hc
def pose(m):
    """list of (part, matrix); props come back as ('P:name', matrix)"""
    T=lambda *a:X.Translation(a);R=lambda a,ax:X.Rotation(a,4,ax);q=m['pose'];sit=q in('sit','wave_sit');p=m.get('prop','');head=p in('block','beam','bagc')
    B=(T(0,0,-1.45) if sit else X())@R(m.get('lean',0.),'X')@R(m.get('tilt',0.),'Y');L=[('body',B)]
    for i,x in enumerate((-3.35,-1.85,1.85,3.35)):
        f=m.get('step',0.)*(1 if i%2 else -1);W=B@T(x,-1.9,1.75)@R(math.radians(-68+6*math.sin(x*5)),'X') if sit else T(x,-f*.5,1.5)@R(f,'X');L.append(('leg',W))
        if m.get('boot'):L.append(('boot',W))
    for x in(-2.1,2.1):L.append(('eye',B@T(x,-2.36,4.75)))
    h=m['hat']
    if h and not head:L.append(('hat'+h,B@T(0,.05,6.56)@R(m.get('hr',.05),'Y')@R(m.get('hp',-.03),'X')))
    if m.get('vest'):L.append((m['vest'],B))
    if m.get('belt'):L+=[('belt',B),('buckle',B)]
    r,l,f0={'stand':(.15,-.2,.15),'hammer':(.80,.05,.45),'cheer':(1.05,1.05,0),'wave':(1.10,-.25,0),'carry':(1.28,1.28,0),'sit':(-.12,-.2,1.0),'wave_sit':(1.10,-.3,.2),'pull':(-.05,-.05,1.0),'reach':(.55,.55,0),'chisel':(.80,.34,.30)}[q];r+=m.get('ar',0);l+=m.get('al',0);fr=m.get('fwd',f0);fl=m.get('fwl',.95 if q=='chisel' else .2 if q=='wave_sit' else fr)
    if p=='plan':r,l,fr,fl=.12,.12,1.12,1.12
    up=lambda a:ss_(max(a,0)/1.2) # raised arms leave the body higher and further out, so that they read
    AR=B@T(3.75+.55*up(r),-.3-.35*fr,3.6+1.0*up(r))@R(-r,'Y')@R(-fr,'Z');AL=B@T(-3.75-.55*up(l),-.3-.35*fl,3.6+1.0*up(l))@R(l,'Y')@R(pi,'Z')@R(fl,'Z');L+=[('arm',AR),('arm',AL)]
    if q=='chisel':L.append(('P:chisel',AL@T(1.95,-.1,.1)));p='hammer' if p=='chisel' else p
    if p:
        if head:L.append(('P:'+p,B@T(0,0,6.62)))
        elif p in('mug','bread','apple','radio'):L.append(('P:'+p,AR@T(1.75,-.25,.62)@R(fr,'Z')@R(r,'Y'))) # stays upright
        elif p=='plan':L.append(('P:plan',B@T(0,-3.0,3.7)@R(-.62,'X')))
        elif p in('level','roller'):L.append(('P:'+p,AR@T(1.72,0,.9)@R(r,'Y')@R(pi/2+.06,'Y')))
        else:L.append(('P:'+p,AR@T(1.72,0,0)@R(max(r,0)*1.3,'Y')))
    return L
