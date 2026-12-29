"""small repairs on the photographs of the carver. Each is tied to a place in the scene, so that all the pictures of it agree:
the corner of the vest that was gathered into stripes as even as a zebra's, the tool marks on the plinth, which looked like a printed pattern,
and the number painted across a drill hole
carver(C, P, what, scale): C picture (page colours), P places, what: 1 vest, 2 lion and plinth, 3 the block; scale: pixels per metre there"""
import numpy as np,cv2
W=np.array([.25,.65,.10],'f4')
def _noise(P,s,seed):
    """soft random numbers 0 ... 1, about one change every s metres, the same from everywhere"""
    r=np.random.default_rng(seed);G=r.random((32,32,32)).astype('f4');q=P/s;i=np.floor(q).astype(int);f=q-i;f=f*f*(3-2*f);o=np.zeros(P.shape[:-1],'f4')
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o+=G[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*(np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])).astype('f4')
    return o
def _ramp(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def _calm(C,m,a,fine,wide):
    """takes the share a out of all the light and dark between the two sizes, within the mask"""
    m=m.astype('f4')
    if m.sum()<40:return C
    l=np.log(np.clip(C@W,1e-3,.985)/(1-np.clip(C@W,1e-3,.985))+.02).astype('f4');G=lambda s:cv2.GaussianBlur(l*m,(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-4)
    d=(G(max(fine,.5))-G(wide))*a*m;x=C/np.maximum(1-np.minimum(C,.985),1e-3);y=np.maximum(x@W,1e-4);n=np.maximum((np.exp(l-d)-.02),.2*y);x=x*(n/y)[...,None];return np.where(d[...,None]!=0,x/(1+x),C).astype('f4')
def carver(C,P,what,scale):
    C=C.copy();x,y,z=P[...,0],P[...,1],P[...,2]
    # 1 the gathered corner of the vest: some folds stay, most are pulled flat, no two alike
    v=(what==1)&(x>-3.80)&(x<-3.2)&(y<-58.25)&(z>.5)&(z<1.02)
    if v.sum()>200:
        k=max(1,int(round(.0045*scale)));e=np.ones((2*k+1,)*2,np.uint8);q=np.minimum(C,.985);q=q/(1-q);grey=v&(cv2.morphologyEx((v&(q[...,2]>.62*q[...,1])).astype('u1'),cv2.MORPH_CLOSE,e)>0);grey&=cv2.morphologyEx(grey.astype('u1'),cv2.MORPH_OPEN,e)>0;lime=v&(cv2.dilate(grey.astype('u1'),np.ones((3,3),np.uint8))==0)&(q[...,0]<1.5*q[...,1])
        n=_noise(P,.055,3);C=_calm(C,grey,_ramp(x,-3.72,-3.60)*(.10+.72*_ramp(n,.40,.62)),.0022*scale,.040*scale);C=_calm(C,lime,_ramp(x,-3.62,-3.46)*(.40+.40*_ramp(n,.35,.6)),.0030*scale,.030*scale)
    # 2 the plinth: the claw chisel went over some places only once
    p=(what==2)&(z<.93)&(z>.60)&(y<-57.8)
    if p.sum()>200:C=_calm(C,p,.30+.60*_ramp(_noise(P,.11,5),.35,.65),.0022*scale,.022*scale)
    # 3 no paint in the hole
    h=(what==3)&(x>-5.230)&(x<-5.180)&(z>.40)&(z<.72)
    if h.sum()>60:
        q=C/np.maximum(1-np.minimum(C,.985),1e-3);l=q@W;red=q[...,0]/np.maximum(q[...,1],1e-4);d=h&(l<.5*np.median(l[h]))
        r=max(1,int(round(.022*scale)));hole=h&(cv2.morphologyEx(d.astype('u1'),cv2.MORPH_CLOSE,np.ones((2*r+1,1),np.uint8))>0);dark=d&(red<1.5)
        if dark.sum()>20:
            f=dark.astype('f4');s_=.012*scale;w=cv2.GaussianBlur(f,(0,0),s_);fill=cv2.GaussianBlur(q*f[...,None],(0,0),s_)/np.maximum(w,1e-4)[...,None];t=hole&~dark&(w>1e-3);t=cv2.GaussianBlur(t.astype('f4'),(0,0),.6)[...,None]*hole[...,None];q=q*(1-t)+fill*t;C=np.where(t>0,q/(1+q),C).astype('f4')
    return C
MAIN=dict(p=(-1.39,-61.98,1.28),w=2250,shift=(-75,-130),file='web/coat.npz') # masR2 sees the spot best; its good pile lies 75 pixels to the left and 130 further up
def coat(C,P,felt,c,scale):
    """4 beside the vest the pile was left out of the scene, so that it should not poke through the cloth; under the raised arm one sees that spot as bare velvet.
    It gets the light and dark of a piece of real pile from the same side of the body, taken from one photograph (MAIN, which has to be done first); the others get the same tufts at the same places"""
    x,y,z=P[...,0],P[...,1],P[...,2];b=felt&(x>-2.42)&(y>-58.22)&(y<-57.76)&(z>.74)&(z<1.20)
    if b.sum()<60:return C,0
    q=C/np.maximum(1-np.minimum(C,.985),1e-3);f=felt.astype('f4');k=max(1,int(round(.006*scale)));inner=cv2.erode(felt.astype('u1'),np.ones((2*k+1,)*2,np.uint8)).astype('f4');lean=.4
    G=lambda u,m:cv2.GaussianBlur(u,(0,0),sigmaX=max(m*scale*lean,.8),sigmaY=max(m*scale,.8));low=lambda v,w,m:(lambda a,n:a/(n[...,None] if a.ndim==3 else n))(G(v*(w[...,None] if v.ndim==3 else w),m),np.maximum(G(w,m),1e-3))
    L=low(q,f,.045);tuft=np.log(np.maximum(q,1e-3))-np.log(np.maximum(L,1e-3));d=np.log(np.maximum(q@W,1e-3))-np.log(np.maximum(L@W,1e-3));r=np.sqrt(np.maximum(low(d*d,inner,.03),0)) # how much light and dark the coat has here; its ragged hem does not count
    e=felt&(z>1.20)&(z<1.6)&(y<-58.12)&(x>-2.45);ref=float(np.median(r[e])) if e.sum()>40 else float(np.median(r[felt]));yy,xx=np.where(b)
    if c.w==MAIN['w'] and np.allclose(c.p,MAIN['p'],atol=.02):
        sx,sy=xx+MAIN['shift'][0],yy+MAIN['shift'][1];ok=(sx>=0)&(sy>=0);ok&=inner[np.maximum(sy,0),np.maximum(sx,0)]>0;g=np.where(ok[:,None],tuft[np.maximum(sy,0),np.maximum(sx,0)],0)
        t=(1-_ramp(r[b]/max(ref,1e-3),.50,1.0))*(1-_ramp(z[b],1.10,1.20))*_ramp(y[b],-58.22,-58.14)*ok;M=np.zeros(b.shape+(4,),'f4');M[b]=np.concatenate([g,t[:,None]],1);M[...,3]=cv2.GaussianBlur(M[...,3],(0,0),2.5)*b
        x0,x1,y0,y1=xx.min(),xx.max()+1,yy.min(),yy.max()+1;np.savez_compressed(D_+MAIN['file'],M=M[y0:y1,x0:x1],at=np.array([c.off[0]+x0,c.off[1]+y0]),ref=ref);g,t=M[b][:,:3],M[b][:,3]
    else:
        from pdefs import PL;from rays import Cam
        m=np.load(D_+MAIN['file']);px,py,_=Cam(**PL['masR2']).proj(P[b].astype('f8'));px=(px-m['at'][0]-.5).astype('f4')[None];py=(py-m['at'][1]-.5).astype('f4')[None];v=np.stack([cv2.remap(m['M'][...,i],px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[0] for i in range(4)],1)
        g,t=v[:,:3],v[:,3]*(1-_ramp(r[b]/max(ref,1e-3),.60,1.1))
    g=np.where(g<0,-1.1*np.tanh(-g/1.1),.6*np.tanh(g/.6));n=np.exp(np.clip(np.log(np.maximum(q[b],1e-3))+(g-.7*np.clip(tuft[b],-.5,.5))*t[:,None],-7,6));o=C.copy();o[b]=(n/(1+n)).astype('f4');return o,int((t>.3).sum())
D_='./'
def _codes():
    if not hasattr(_codes,'a'):
        z=np.load(D_+'web/b_stone.npz');m=z['M'][z['T'][:,0]];
        import os
        if os.environ.get('BARE'):m=m[~np.char.startswith(m.astype('U20'),'cl_')] # as in heal.webscene()
        s=np.zeros(len(m),'u1');s[m=='lion']=2;s[m=='stonenew']=3;z=np.load(D_+'web/b_crew.npz');k=(z['M'][z['T'][:,0]]=='hivis').astype('u1');_codes.a=(s,k)
    return _codes.a
def _felt():
    if not hasattr(_felt,'a'):z=np.load(D_+'web/b_crew.npz');_felt.a=z['M'][z['T'][:,0]]=='felt'
    return _felt.a
def apply(C,pr,Dw,c,n0):
    """C as heal() has it, pr: which face of the light scene, n0: number of the first face of the crew"""
    s,k=_codes();w=np.zeros(pr.shape,'u1');a=(pr>=0)&(pr<len(s));w[a]=s[pr[a]];a=(pr>=n0)&(pr<n0+len(k));w[a]=k[pr[a]-n0]
    if not w.any():return C,0
    ys,xs=np.where(w>0);b=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));P=(c.p+c.rays()[b]*np.where(np.isfinite(Dw[b]),Dw[b],0)[...,None]).astype('f4')
    w=np.where((np.abs(P-np.float32([-4.2,-58,1.2]))<np.float32([2.2,1.6,1.6])).all(-1),w[b],0);v=w==1
    if v.sum()<400:return C,0
    q=C[b].astype('f4');scale=c.f/float(np.median(Dw[b][v]));o=carver(q,P,w,scale);fe=_felt();e=pr[b]-n0;e=np.where((e>=0)&(e<len(fe)),fe[np.clip(e,0,len(fe)-1)],False)&(np.abs(P-np.float32([-4.2,-58,1.2]))<np.float32([2.2,1.6,1.6])).all(-1)
    c.off=(b[1].start,b[0].start);o,k_=coat(o,P,e,c,scale)
    if k_:print('   pile on the bare spot under the arm',k_,'pixels')
    C=C.copy();C[b]=o;return C,int((np.abs(o-q).max(-1)>.004).sum())
