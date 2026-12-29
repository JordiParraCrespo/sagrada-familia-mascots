"""a work belt that looks buckled: a broad strap lying on the plush, its free end drawn through the frame, held by the pin and a loop. Units: 1 = 1/8 of a mascot's width.
build() gives the pieces before the body's softening is applied, put(me_belt,me_buckle) writes them into the renderer's meshes"""
import numpy as np
from math import pi
ZC,HH=1.56,.25          # middle and half height of the strap
OUT,TH=.165,.10         # how far its face lies outside the body, how thick it is
HX,HY,RC=4.0,2.3,.50
def path(d,n=460):
    """round the body, at the distance d outside it: starts at the middle of the front and runs to the left (−x)"""
    R=RC+d;def_=[];arc=lambda cx,cy,a0,a1:[(cx+R*np.cos(q),cy+R*np.sin(q)) for q in np.linspace(a0,a1,17)]
    p=[(0,-HY-d),(-HX+RC,-HY-d)]+arc(-HX+RC,-HY+RC,-pi/2,-pi)[1:]+arc(-HX+RC,HY-RC,pi,pi/2)+arc(HX-RC,HY-RC,pi/2,0)+arc(HX-RC,-HY+RC,0,-pi/2)+[(0,-HY-d)]
    p=np.array(p);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];q=np.linspace(0,L[-1],n);c=np.stack([np.interp(q,L,p[:,k]) for k in(0,1)],1);t=np.gradient(c,axis=0);t[0]=t[-1]=[-1,0];t/=np.linalg.norm(t,axis=1,keepdims=True);nn=np.stack([t[:,1],-t[:,0]],1);nn*=np.sign((nn*c).sum(1,keepdims=True)+1e-9);return c,nn,q
def prof(h,th,e=.022,m=11):
    """cross-section of leather: (outwards, up), closed; slightly domed"""
    z=np.linspace(-h+e,h-e,m);o=.012*(1-(z/h)**2);return np.array([(-th,-h+e*.6),(-th*.5,-h),(-e*.9,-h)]+[(a,b) for a,b in zip(o,z)]+[(-e*.9,h),(-th*.5,h),(-th,h-e*.6)])
def sweep(c,nn,q,off,h,th,close=False,wave=None,cap=True):
    """leather along a line: c, nn in plan, off its face's distance from the line, h half height along the way (number or list)"""
    h=np.broadcast_to(np.asarray(h,float),(len(c),));V=[];U=[]
    for i in range(len(c)):
        p=prof(h[i],th);z=ZC+p[:,1]+(0 if wave is None else wave[i]);o=(off[i] if np.ndim(off) else off)+p[:,0];V.append(np.c_[c[i,0]+nn[i,0]*o,c[i,1]+nn[i,1]*o,z]);U.append(np.c_[np.full(len(p),q[i]),p[:,1]/HH])
    m=len(p);n=len(c);V=np.vstack(V);U=np.vstack(U);I=np.arange(n*m).reshape(n,m);J=np.roll(I,-1,1);a,b,d,e=I[:-1],I[1:],J[1:],J[:-1];T=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,e],-1).reshape(-1,3)])
    if cap:
        for k,s in((0,1),(n-1,-1)):r=I[k];T=np.vstack([T]+[[(r[0],r[j+1],r[j])[::s] if s>0 else (r[0],r[j],r[j+1])] for j in range(1,m-1)])
    return V,T,U
def tube(P,r,n=12,close=False,flat=1.):
    P=np.asarray(P,float);k=len(P);t=(np.roll(P,-1,0)-np.roll(P,1,0)) if close else np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);u=np.tile([0,-1.,0],(k,1));u-=(u*t).sum(1,keepdims=True)*t;u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(t,u);a=np.arange(n)*2*pi/n;r=np.broadcast_to(np.asarray(r,float),(k,));V=(P[:,None]+(u[:,None]*np.cos(a)[None,:,None]*flat+w[:,None]*np.sin(a)[None,:,None])*r[:,None,None]).reshape(-1,3);T=[]
    for i in range(k if close else k-1):
        for j in range(n):p,q,s,x=i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j;T+=[(p,q,s),(p,s,x)]
    if not close:
        for i,s in((0,-1),(k-1,1)):V=np.vstack([V,P[i]+t[i]*r[i]*.5*s]);T+=[(i*n+j,i*n+(j+1)%n,len(V)-1)[::-s] for j in range(n)]
    return V,np.array(T)
def build():
    """[(points, faces, uv, material)] of the belt, and of the buckle"""
    c,nn,q=path(0.);B=[];w=.018*np.sin(q*.9)+.010*np.sin(q*2.3+1)
    V,T,U=sweep(c,nn,q,OUT,HH,TH,cap=False,wave=w);B.append((V,T,U,'belthide'))
    line=lambda x:(np.c_[x,np.full(len(x),-HY)],np.tile([0,-1.],(len(x),1)),-x)
    # the free end: comes from under the frame's right side, climbs over its left side, lies on the strap to its tip
    x=np.linspace(.62,-1.62,96);o=OUT+.012+.070*np.exp(-((x+.02)/.30)**2)+.050*np.exp(-((x+.36)/.13)**2)+.040/(1+np.exp((x+.25)/.05))+.008*np.sin(x*9);tip=np.clip((x+1.62)/.24,0,1);h=.225*np.sqrt(np.clip(1-(1-tip)**2,.0,1))+.004;h=np.minimum(h,.225);st=x>.30;h[st]=.225
    a,b,s=line(x);wv=np.interp(s,q,w)+.012*(x<-.5)*(x+.5);V,T,U=sweep(a,b,s+20,o,h,.055,wave=wv);U[:,1]*=HH/.225*.985;B.append((V,T,U,'belthide'));top=lambda X:float(np.interp(-X,-x,o))
    # the loop that holds it
    x2=np.linspace(-.80,-.99,5);a,b,s=line(x2);V,T,U=sweep(a,b,s*0+40+s,top(-.9)+.034,.292,.10,wave=np.interp(s,q,w));U[:,1]=.5+0*U[:,1];B.append((V,T,U,'belthide'))
    # punched holes
    for k in range(5):
        X=-.02-.215*k
        if abs(X+.895)<.13:continue
        a=np.arange(14)*2*pi/14;V=np.c_[X+.030*np.cos(a),np.full(14,-HY-top(X)-.0145),ZC+.030*np.sin(a)];V=np.vstack([V,[X,-HY-top(X)-.0145,ZC]]);T=np.array([(j,14,(j+1)%14) for j in range(14)]);B.append((V,T,np.zeros((15,2)),'dark'))
    # pouches, as before but farther out
    from clawd import rbox
    for(px,py,wd) in((-2.75,-2.72,.52),(2.95,-2.70,.44),(-1.6,2.7,.6)):
        s_=-1 if py<0 else 1
        for hh,cc in(((wd,.23,.52),(px,py,1.22)),((wd*1.06,.27,.2),(px,py+s_*.03,1.62)),((.07,.05,.07),(px,py+s_*.32,1.5))):v2,t2,_=rbox(hh,.10 if hh[0]>.1 else .045,12);v2=v2+np.array(cc)+[0,s_*.060,-.03];B.append((v2,t2,v2[:,[0,2]]*.5,'leather'))
    # the frame: right side over the strap, left side under it
    fx,fz,rr=.37,.325,.11;P=[]
    for cx,cz,a0 in((fx-rr,fz-rr,0),(-fx+rr,fz-rr,pi/2),(-fx+rr,-fz+rr,pi),(fx-rr,-fz+rr,1.5*pi)):
        for t in np.linspace(a0,a0+pi/2,7):X=cx+rr*np.cos(t);P.append((X-.0,-HY-(OUT+.030+(.085+.026)*np.clip((X+.30)/.52,0,1)**1.3),ZC+cz+rr*np.sin(t)))
    G=[tube(P,.050,14,True,.82)]
    # the pin: out of the hole, over the frame's right side
    x=np.linspace(-.04,.46,16);y=OUT+np.interp(x,[-.04,.04,.18,.37,.46],[.060,.135,.165,.196,.170]);G.append(tube(np.c_[x,-HY-y,np.full(16,ZC+.004)],np.interp(x,[-.04,.40,.46],[.034,.030,.020]),10))
    return B,G
def packed():
    import soft;B,G=build();V,T,U,M=[],[],[],[];k=0
    for v,t,u,m in B:V.append(v);T.append(np.asarray(t)+k);U.append(u);M+=[m]*len(t);k+=len(v)
    g,h,k=[],[],0
    for v,t in G:g.append(v);h.append(t+k);k+=len(v)
    return soft.body(np.vstack(V)),np.vstack(T),np.vstack(U),np.array(M),soft.body(np.vstack(g)),np.vstack(h)
def hide():
    from mats import reg,lin
    @reg('belthide')
    def _(g,n):
        P=g.n('ShaderNodeTexCoord').outputs['Object'];uv=g.n('ShaderNodeTexCoord').outputs['UV'];s=g.sep(uv);u,v=s[0],g.m('ABSOLUTE',s[1]);n1=g.noise(P,1.5,6,.62);n2=g.noise(P,8.,5,.7);c=g.mix(g.rng(n1,.32,.72),lin('3E2110'),lin('74431F'));c=g.mix(g.rng(n2,.60,.80,0,.42),c,lin('A97A48'))
        c=g.mix(g.rng(v,.90,.99,0,.75),c,lin('24130A'));e=g.m('ABSOLUTE',g.m('SUBTRACT',v,.80));st=g.mul(g.rng(e,.050,.034),g.rng(g.m('FRACT',g.mul(u,8.5)),.28,.34));gr=g.rng(e,.085,.05);c=g.mix(g.mul(gr,.5),c,lin('2A170C'));c=g.mix(st,c,lin('D9C49C'));grain=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':62.},feature='SMOOTH_F1').outputs[0]
        g.set(Base_Color=c,Roughness=g.rng(n2,.3,.7,.36,.55),Normal=g.bump(g.add(g.add(g.mul(grain,.0022),g.mul(gr,-.010)),g.mul(st,.016)),1.,.7),Coat_Weight=.14,Coat_Roughness=.32)
def meshes():
    """the two meshes for the renderer"""
    from mats import mk,M as mat;hide();V,T,U,M,g,h=packed();names=['belthide','leather','dark'];a=mk('c_belt3',V,T,U[T].reshape(-1,2),None,'belthide',1,None,40)
    for m in names[1:]:a.materials.append(mat(m))
    a.polygons.foreach_set('material_index',np.array([names.index(m) for m in M],'i4'));a.update();b=mk('c_buckle3',g,h,None,None,'galv',2);print('belt',len(T),'buckle',len(h));return a,b
if __name__=='__main__':
    V,T,U,M,g,h=packed();print('belt',len(V),len(T),V.min(0).round(2),V.max(0).round(2),'buckle',len(g),len(h),g.min(0).round(2),g.max(0).round(2))
