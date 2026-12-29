"""the plush as it was photographed.  Its orange is that of the mark (217 119 87 in full sun), its curls and the dark between them are what makes it look like a toy on a table: brushing it,
dyeing it or dusting it afterwards only ever made it look painted.  So nothing is left here but that no two of them are quite the same shade, and that a printed sheet of paper is whole.
finish(picture in display values, which face every pixel shows, distances, camera, number of the first crew face)"""
import numpy as np,cv2,json,os
from scipy.ndimage import find_objects
SKIP=(150,) # the carver is photographed so close that nothing is missing
D_='./'
def faces():
    if not hasattr(faces,'a'):
        z=np.load(D_+'web/b_crew.npz');t=z['T'][:,0];e=z['V'][z['T']];e=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);faces.n=(e/(np.linalg.norm(e,axis=1)[:,None]+1e-20)).astype('f4');s=np.array([m['s'] for m in json.load(open(D_+'web/out/scene.json'))['crew']],'f4');faces.a=(z['M'][t]=='felt',np.where(z['B'][t]>3,(z['B'][t]-4)//8,-1),s)
    return faces.a
def kinds_():
    if not hasattr(kinds_,'a'):z=np.load(D_+'web/b_crew.npz');kinds_.a=z['M'][z['T'][:,0]].astype('U20')
    return kinds_.a
def own(i,p):
    """no two of them are alike: a factor on the colour (display values) for the batch of plush"""
    g=np.random.default_rng(9000+i);l,h,b=g.random(3);near=p[1]<-150 or p[2]>140 or abs(p[2]-78.94)<.5 or (p[1]<-50 and p[2]<1);a=.40 if near or i in(92,93) else 1. # those two stand side by side in full sun
    k=(1.015,.975,1.018,.978,1.014,.980)[i] if i<6 and abs(p[2]-78.94)<.5 else 1. # the six on the beam sit shoulder to shoulder: cloth from two bales, so that one can tell them apart in the sun from the front
    return k*(1+a*.14*(l-.5))*np.array([1+a*.02*(h-.5),1+a*.09*(h-.5),1-a*.10*(b-.5)],'f4')
def crisp(C,k1,k2):
    """a photograph that is shown enlarged loses the shade between the tufts first: what lies between one and three pixels is brought out, brightness only"""
    g=lambda s:cv2.GaussianBlur(C,(0,0),s);l=lambda X:(X@np.array([.3,.59,.11],'f4'))[...,None];a,b=l(g(1.1)),l(g(3.2));L=l(C);return (C*(1+(k1*(L-a)+k2*(a-b))/np.maximum(L,.08)).clip(.6,1.5)).clip(0,1)
def level(X,g,ppm,w):
    """where the sun lights the pile evenly from the front it has hardly any shade between its fibres: that shade is brought up to what the rest of the coat has, or, where all of it is lit like that,
    to what the others show at this size. g: this mascot's felt; ppm: pixels per metre; w: how many pixels wide it is"""
    p=int(.03*ppm)+4;m=cv2.erode(np.pad(g,p).astype('u1'),np.ones((3,3),'u1')).astype('f4');u=(slice(p,-p),slice(p,-p))
    if m.sum()<900:return X
    B=lambda x,s:cv2.GaussianBlur(x,(0,0),s);N=lambda x,s:B(x*m,s)/np.maximum(B(m,s),1e-3);l=np.pad(np.log(np.maximum(X@np.array([.25,.65,.10],'f4'),.004)).astype('f4'),p,mode='edge')
    d=N(l,.0016*ppm+.45)-N(l,.012*ppm+.8);v=np.sqrt(np.maximum(N(d*d,.030*ppm+1.),1e-8));t=max(float(np.percentile(v[m>0],50)),float(np.interp(w,[110,150,300,420],[0,.046,.058,.068])))
    k=N(np.clip(t/v,1.,float(np.interp(w,[260,420],[2.35,1.85]))),.03*ppm+1.);return X*np.exp((k-1)*d*m)[u][...,None]
def sample():
    """the plush of the page: real pile, path traced under light from above, lower left and lower right, 3 units wide, in ever coarser copies; brightness against its average"""
    if not hasattr(sample,'a'):
        from PIL import Image
        f=os.environ.get('PILE',D_+'web/out/plush.webp');a=np.asarray(Image.open(f).convert('RGB'))[...,1].astype('f4')/255;n=a.shape[0]//2;q=np.stack([a[:n,:n],a[:n,n:],a[n:,:n]],-1)[::-1]**2;q=q/q.mean((0,1));L=[q.copy()]
        while L[-1].shape[0]>8:L.append(L[-1].reshape(L[-1].shape[0]//2,2,L[-1].shape[1]//2,2,3).mean((1,3)))
        sample.a=L
    return sample.a
def turned():
    if not hasattr(turned,'a'):turned.a=np.array(json.load(open(D_+'web/turn.json')),'f4').reshape(-1,8)
    return turned.a
SUN=np.array([.7015,-.6314,.3307],'f4')
def coat():
    """a piece of the carver's own coat, 5.53 units of a toy wide, light from the right and above (coattile.py), in ever coarser copies"""
    if not hasattr(coat,'a'):
        L=[np.load(D_+'web/coat_tile.npy').astype('f4')]
        while L[-1].shape[0]>8:n=L[-1].shape[0]//2;L.append(L[-1].reshape(n,2,n,2,3).mean((1,3)))
        coat.a=L
    return coat.a
def woven(p,q,W,sun,s,Dw,f,seed):
    """that coat as it lies on this piece of the picture; the light on its tufts comes from the side on which this part of the toy has the sun"""
    L=coat();foot=(lay.d or float(np.median(Dw[np.isfinite(Dw)])))/f/(lay.s or float(np.median(s)))/5.53*1024;l=float(np.clip(np.log2(max(foot,1.))-.45,0,len(L)-1.01));i=int(l);R=0;o=(seed*1.37%5.53,seed*2.11%5.53)
    for m,(U,V,a) in enumerate(((p[...,1]*q[...,0],p[...,2],sun[...,1]*q[...,0]),(-p[...,0]*q[...,1]+1.11,p[...,2]+1.11,-sun[...,0]*q[...,1]),(p[...,0]+2.13,p[...,1]+2.13,sun[...,0]))):
        g=1. if float(np.median(a))>0 else -1.;T=0
        for x,y in((i,1-(l-i)),(i+1,l-i)):N=L[x].shape[0];T=T+y*cv2.remap(L[x],np.mod((U*g+o[0])/5.53*N-.5,N).astype('f4'),np.mod((-V+o[1])/5.53*N-.5,N).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        R=R+W[...,m:m+1]*T
    return R
def lay(v,pr,Dw,c,n0,lit,seen,seed=0):
    """how the pile of the page's own sample lies on this piece of the picture: brightness against its average, for every pixel of felt (1 elsewhere). It lies the same way in every photograph,
    since every part of a mascot carries it in its own coordinates (web/turn.json, from turnout.cjs)"""
    z=lay.z if hasattr(lay,'z') else None
    if z is None:q=np.load(D_+'web/b_crew.npz');z=lay.z={k:q[k] for k in('V','N','T','B')}
    P=(c.p+seen*Dw[v][...,None]).astype('f4');j=np.clip(pr[v]-n0,0,len(z['T'])-1);t=z['T'][j];A,B,C=(z['V'][t[...,k]].astype('f4') for k in range(3));e,f,g=B-A,C-A,P-A
    d00,d01,d11,d20,d21=((x*y).sum(-1) for x,y in((e,e),(e,f),(f,f),(g,e),(g,f)));k=np.maximum(d00*d11-d01*d01,1e-14);b1=((d11*d20-d01*d21)/k).clip(0,1);b2=((d00*d21-d01*d20)/k).clip(0,1);n=z['N'][t[...,0]]*(1-b1-b2)[...,None]+z['N'][t[...,1]]*b1[...,None]+z['N'][t[...,2]]*b2[...,None]
    r=turned()[z['B'][t[...,0]].clip(0,len(turned())-1)];u,w,o,s=-r[...,:3],r[...,3:4],r[...,4:7],np.maximum(r[...,7:8],1e-3);back=lambda a:a+2*np.cross(u,w*a+np.cross(u,a))
    p,n,sun=back(P-o)/s,back(n),back(np.broadcast_to(SUN,P.shape));n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6);W=n**8;W/=W.sum(-1,keepdims=True)+1e-9;W=np.maximum(W-.04,0);W/=W.sum(-1,keepdims=True)+1e-9;q=np.sign(n)
    lay.p=p.astype('f4');lay.P=P
    if TUFT>0:lay.t=woven(p,q,W,sun,s[...,0],Dw[v],c.f,seed)
    pyr=sample();foot=(lay.d or float(np.median(Dw[v][np.isfinite(Dw[v])])))/c.f/(lay.s or float(np.median(s)))/3*1024;l=float(np.clip(np.log2(max(foot,1.))-.35,0,len(pyr)-1.01));i=int(l);R=np.zeros(P.shape[:2],'f4')
    for m,(U,V,a,b) in enumerate(((p[...,1]*q[...,0],p[...,2],sun[...,1]*q[...,0],sun[...,2]),(-p[...,0]*q[...,1]+1.11,p[...,2]+1.11,-sun[...,0]*q[...,1],sun[...,2]),(p[...,0]+2.13,p[...,1]+2.13,sun[...,0],sun[...,1]))):
        h=np.hypot(a,b);a,b=a/np.maximum(h,1e-3),b/np.maximum(h,1e-3);k=lit*np.clip(h/.35,0,1);w3=1/3+(np.stack([1+2*b,1+2*(-.866*a-.5*b),1+2*(.866*a-.5*b)],-1)/3-1/3)*k[...,None];T=0
        for x,y in((i,1-(l-i)),(i+1,l-i)):N=pyr[x].shape[0];T=T+y*cv2.remap(pyr[x],np.mod(U/3*N-.5,N).astype('f4'),np.mod(V/3*N-.5,N).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        R+=W[...,m]*(T*w3).sum(-1)
    return R
lay.d=lay.s=0. # how far away the toy itself is, and how large: whatever else stands in the same piece of the picture must not decide how coarse its coat is
CRISP=float(os.environ.get('CRISP','1'))
HUE=(np.array([.77,1.18,2.2],'f4'),np.array([.55,.70,.88],'f4'),np.array([.49,1.22,2.2],'f4')) # how red, green and blue go along with the contrast between threads and gaps: in the shade; in the sun for light tips (which stay orange, never pink or white) and for dark gaps
SUNNY=float(os.environ.get('SUNNY','1.1'));SHADY=float(os.environ.get('SHADY','1.35'));FLAT=.7;Y3=np.array([.25,.65,.10],'f4')
def pile(X,g,ppm,w,R,lit):
    """in the shade, and wherever else the noise filter has brushed the pile away, a toy looks like clay: what is missing there of the contrast that plush has at this size comes from the page's own sample.
    In full sun from the front a coat is soft and even: more than that made pebbles of it. On the smallest toys the filter has drawn wrinkles instead of threads; those give way to pile"""
    p=int(.03*ppm)+4;m=cv2.erode(np.pad(g,p).astype('u1'),np.ones((3,3),'u1')).astype('f4');u=(slice(p,-p),slice(p,-p))
    if m.sum()<160:return X
    B=lambda x,s:cv2.GaussianBlur(x,(0,0),s);N=lambda x,s:B(x*m,s)/np.maximum(B(m,s),1e-3);G=lambda x:np.pad(np.log(np.maximum(x,.004)).astype('f4'),p,mode='edge');band=lambda l:N(l,.0016*ppm+.45)-N(l,.012*ppm+.8);far=.030*ppm+1.5
    d,e=band(G(X@Y3)),band(G(np.where(g,R,1.)));fl=FLAT*float(np.interp(w,[110,200],[1,0]));own_=np.sqrt(np.maximum(N(d*d,far),1e-9))*(1-fl);has=np.sqrt(np.maximum(N(e*e,far),1e-9));q=1.6*float(np.median(has[m>0]));e=q*np.tanh(e/q) # no pepper: the darkest gaps are held back
    t=float(np.interp(w,[36,60,110,150,300,420],[0,.022,.036,.042,.052,.060]))*(1.2*SHADY+(SUNNY-1.2*SHADY)*np.pad(lit,p,mode='edge')) # as deep as in the raw photographs of toys that stand in the open shade
    a=N(np.sqrt(np.maximum(t*t-own_*own_,0))/np.maximum(has,.25*float(np.median(has[m>0]))),.02*ppm+1.).clip(0,2.2);h=lit[...,None];k=(a*e*m)[u][...,None]
    return X*np.exp((np.where(k>0,k*(HUE[0]+(HUE[1]-HUE[0])*h),k*(HUE[0]+(HUE[2]-HUE[0])*h))-(fl*d*m)[u][...,None]).clip(-.9,.5))
TUFT=float(os.environ.get('TUFT','1'));NAP=float(os.environ.get('NAP','1'));SIDE=float(os.environ.get('SIDE','1'))
FINE=(.004,.28);DEEP=[float(x) for x in os.environ.get('DEEP','.55,1.,.95,.80').split(',')] # a coat that is seen small keeps the whole of its light and dark, down to the single pixel (tuftref.py: the carver's own, shrunk to that size)
SWAP=float(os.environ.get('SWAP','0'));SHARE=float(os.environ.get('SHARE','1'));GOAL=float(os.environ.get('GOAL','.218'));RIPE=float(os.environ.get('RIPE','1'))
def ripe(X,g,ppm,w):
    """the sun from the front bleaches a small toy to salmon pink; the carver's coat, shrunk to the same size, is a deep orange (200 107 54): its tips are pale as well, but the gaps between them are not"""
    # a toy that is seen larger gets as much of it as its own colour lacks: where the sun strikes it, blue is to be a good .31 of red, and green to lie a good third of the way from blue to red, as in the carver's coat
    m=g.astype('f4');q=.05*ppm+1.5;n=np.maximum(cv2.GaussianBlur(m,(0,0),q),1e-3);l=cv2.GaussianBlur((X@Y3)*m,(0,0),q)/n;h=((l-.34)/.20).clip(0,1);h=h*h*(3-2*h)
    f=(np.array([1.085,.966,.765],'f4')*.93-1)*float(np.interp(w,[30,150,260],[1.,.8,0.]));k=(h>.5)&g
    if w>150 and RIPE>0 and k.sum()>150:
        R,G,B=X[k].mean(0);b=float(B/R);t=float((G-B)/max(R-B,.02));b1=min(b,.33+.22*max(b-.33,0));t1=.355+.4*(t-.355);a=RIPE*float(np.interp(b,[.33,.40],[0.,1.]));f=f+(np.array([1.+.012*a,(b1+t1*(1-b1))/(G/R),b1/b],'f4')-1)*a*float(np.interp(w,[150,260],[0.,1.]))
        if os.environ.get('TELL'):print('coat',tufts.i,'wide',round(w),'blue/red %.2f hue %.2f'%(b,t),'->',(f+1).round(2),flush=True)
    return np.where(g[...,None],X*(1+f*h[...,None]),X)
def tufts(X,g,ppm,w,R,lit):
    """with the sun behind the camera a coat shows hardly any shade between its tufts, and the toy looks like a painted sponge. What is missing there of the light and dark that the carver's coat has at the same size
    is laid on from a piece of that very coat (R), the same way in every photograph; a coat that has enough of it, as in the light from the side, is left alone"""
    p=int(.12*ppm)+6;m=cv2.erode(np.pad(g,p).astype('u1'),np.ones((3,3),'u1')).astype('f4');u=(slice(p,-p),slice(p,-p))
    if m.sum()<300:return X
    B=lambda x,s:cv2.GaussianBlur(x,(0,0),s);N=lambda x,s:B(x*m,s)/np.maximum(B(m,s),1e-3);G=lambda x:np.pad(np.log(np.maximum(x,.004)).astype('f4'),p,mode='edge');band=lambda l:N(l,FINE[0]*ppm+FINE[1])-N(l,.05*ppm+1.5);far=.07*ppm+2.
    Q=X/(1-np.minimum(X,.97));d,e=band(G(Q@Y3)),band(G(np.where(g,R@Y3,1.)));own_=np.sqrt(np.maximum(N(d*d,far),1e-9));has=np.sqrt(np.maximum(N(e*e,far),1e-9));L=np.pad(lit,p,mode='edge')
    if w<260: # the shadow of a tube, or the rounding of an edge, is not pile. How much a small coat has of its own is therefore measured between single pixels, and with one number for the whole toy
        z=lambda l:N(l,FINE[0]*ppm+FINE[1])-N(l,.010*ppm+.9);a_,b_=z(G(Q@Y3)),z(G(np.where(g,R@Y3,1.)));part=float(np.percentile(np.sqrt(np.maximum(N(a_*a_,far),1e-9))[m>0],30))/max(float(np.median(np.sqrt(np.maximum(N(b_*b_,far),1e-9))[m>0])),.02);j_=float(np.interp(w,[150,260],[1.,0.]));own_=own_*(1-j_)+j_*np.minimum(part,1.2)*has
        if os.environ.get('TELL'):print('coat',tufts.i,'wide',round(w),'pixels',int(m.sum()),'has',round(float(np.median(has[m>0])),3),'own part',round(part,2),'lit',round(float(np.median(L[m>0])),2),flush=True)
    sw=SWAP*float(np.interp(w,[130,200],[0.,1.]))
    if sw>0: # what these photographs show at this size of a coat of their own are flakes, all of one size: the noise filter has drawn them. They are taken out, down to the rounding of the body and the lie of the pile, and the carver's coat takes their place
        big=.029*w+1.5;own=G(Q@Y3);d=(N(own,.45)-N(own,big))*m;Q=Q*np.exp(-sw*d[u][...,None]);e=band(G(np.where(g,R@Y3,1.)));has=np.sqrt(np.maximum(N(e*e,far),1e-9));own_=own_*(1-sw)
    t=TUFT*float(np.interp(w,[26,40,110,150],DEEP))*(1+(SHARE-1)*sw)*(.62+.38*L)*has;k=(np.sqrt(np.maximum(t*t-own_*own_,0))/np.maximum(has,.05)).clip(0,1);k=N(k,.03*ppm+1.)[u][...,None]*cv2.GaussianBlur(g.astype('f4'),(0,0),.8)[...,None]*g[...,None]
    R=np.clip(R,.05,3.5);Q=Q*R**k;goal=GOAL*float(np.interp(w,[130,170,420,520],[0.,1.,1.,0.]))
    if goal>0: # the noise filter has combed coats of this size flat: their clumps are there, the single fibres are not. The finest layer of the carver's coat is laid over them, until light and dark from pixel to pixel come close to its own (.26) at that size
        q=(N(np.pad(X@Y3,p,mode='edge'),2.)>.42)&(m>0)
        if q.sum()>200:
            F=lambda l:float((l-N(l,.9))[q].std());E=np.log(np.where(g[...,None],R,1.)).astype('f4');E=np.stack([(lambda e:(e-N(e,.010*ppm+.9)).clip(-1.1,.8))(np.pad(E[...,i],p,mode='edge')) for i in range(3)],-1);f0,f1=F(G(Q@Y3)),F(E@Y3);a=float(np.clip(np.sqrt(max(goal*goal-f0*f0,0.))/max(f1,.03),0.,1.25))
            if os.environ.get('TELL'):print('coat',tufts.i,'wide',round(w),'from pixel to pixel',round(f0,3),'layer',round(f1,3),'taken',round(a,2),flush=True)
            Q=Q*np.exp(E[u]*(a*(.32+.68*lit)*cv2.GaussianBlur(g.astype('f4'),(0,0),.8)*g)[...,None])
    return Q/(1+Q)
def _soft(q,seed):
    r=np.random.default_rng(seed);G=r.random((32,32,32)).astype('f4');i=np.floor(q).astype(int);f=q-i;f=f*f*(3-2*f);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+G[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return o.astype('f4')
def nap(p,i,lit):
    """hands have been over every plush toy: in patches its pile lies one way or the other, and is a little lighter or darker there. A factor on the colour"""
    q=p+np.array([31.7*(i%7),17.3*(i%11),9.1*(i%5)],'f4');q=q+1.1*np.stack([_soft(q*.55,1),_soft(q*.55,2),_soft(q*.55,3)],-1);n=np.tanh(3.2*(_soft(q*np.array([.62,.62,.40],'f4'),4)*.7+_soft(q*np.array([1.5,1.5,.95],'f4'),5)*.3-.5)*2)
    return np.exp(NAP*(.030+.030*lit)*n)[...,None]
def beside():
    if not hasattr(beside,'a'):
        z=np.load(D_+'web/b_crew.npz');w=np.where(z['B']>3,(z['B']-4)//8,-1);k=(w>=0)&np.isin(z['M'],['felt','hivis','hiviso']);beside.a=(z['V'][k].astype('f4'),w[k]);beside.c={}
    return beside.a
def near_shade(P,g,i,s_,pos):
    """two toys side by side take the light of the sky from each other: a factor on the colour, darkest where they touch and gone half a metre further on"""
    V,W=beside();near=[j for j in range(len(pos)) if j!=i and np.linalg.norm(np.subtract(pos[j],pos[i]))<14*s_]
    if not near:return None
    from scipy.spatial import cKDTree
    if i not in beside.c:q=V[np.isin(W,near)];beside.c[i]=cKDTree(q) if len(q) else None
    t=beside.c[i]
    if t is None:return None
    ys,xs=np.where(g);k=max(1,int(np.sqrt(g.sum()/6000)));a=(ys//k)*100003+xs//k;_,f,inv=np.unique(a,return_index=True,return_inverse=True);d,_=t.query(P[ys[f],xs[f]],distance_upper_bound=2.6*s_);d=np.where(np.isfinite(d),d,9.);v=np.exp(-(d/(1.1*s_))**2).astype('f4');o=np.zeros(g.shape,'f4');o[ys,xs]=v[inv];m=g.astype('f4');q=k*1.2+.5
    o=cv2.GaussianBlur(o*m,(0,0),q)/np.maximum(cv2.GaussianBlur(m,(0,0),q),1e-3);return np.exp(-SIDE*.24*o)[...,None]
RICH=float(os.environ.get('RICH','.34'));TAKE=float(os.environ.get('TAKE','.12'));CALM=.45
def rich(X,g,ppm):
    """orange cloth in full sun from the front: the tone curve bleaches it to a pale pink, which no camera does. It gets the colour back that it has where the sun strikes it from the side. How much is judged by the
    surroundings, and every thread goes along with them, so that the pile stays exactly as deep as in the photograph; stray reds and pinks are drawn towards the orange of the toy, and no thread is white.
    (The page does the same to the light that it works out itself: rich() in shaders.js)"""
    m=g.astype('f4');s=.035*ppm+1.;w=np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-3);A=cv2.GaussianBlur(X*m[...,None],(0,0),s)/w[...,None];l=(A@Y3)[...,None];h=((l-.42)/.36).clip(0,1);h=h*h*(3-2*h);Z=X*(((l+(A-l)*(1+RICH*h))*(1-TAKE*h))/np.maximum(A,.02)).clip(.4,1.3)
    r=np.maximum(Z[...,0]-Z[...,2],.02);t=(Z[...,1]-Z[...,2])/r;b=g&(Z[...,0]>.25);d=.5*(float(np.median(t[b])) if b.sum()>30 else .31)+.155;y=Z@Y3
    Z=np.stack([Z[...,0],np.minimum(Z[...,2]+(t+(d-t)*CALM)*r,.84*Z[...,0]),np.minimum(Z[...,2],.70*Z[...,0])],-1);return np.where(g[...,None],Z*(y/np.maximum(Z@Y3,.01))[...,None],X).clip(0,1).astype('f4')
def tips(C,g,ppm):
    """what the light model takes for plush but the photograph shows as cloth stays as it is; a tuft tip that the sun has bleached, with plush all round it, is plush all the same"""
    R,G,B=C[...,0],C[...,1],C[...,2];g=g&~((G-B>.5*(R-B))&(R-B>.4*R)&(R>.25));q=(G<.80*R)|(C.max(-1)<.07);r=.05*ppm+1.2;f=lambda x:cv2.GaussianBlur(x.astype('f4'),(0,0),r);n=np.maximum(f(g),1e-3);q|=(G<.93*R)&(B<.90*G)&(f(q&g)/n>.35);return g&(q|((G<=1.02*R)&(f(q&g)/n>.55)))
PAINT={'haty':(.42,.775),'hato':(.30,.475),'hiviso':(.30,.49),'hivis':(.45,1.1)};DRESS=float(os.environ.get('DRESS','1'))
def dress(O,ok,j,who,Dw,s,c):
    """the same light from the front bleaches an orange vest to coral, and yellow and red helmets to chalk: they get back as much colour as they lack, judged on each piece by its mean where the sun strikes it.
    What is white or grey on them (the glint of the sky, the reflecting bands, the badge, stone dust) stays as it is"""
    k=kinds_()[j]
    for a,(b0,g0) in PAINT.items():
        J=np.where(ok&(k==a),who[j]+1,0).astype(np.int32)
        for i,b in enumerate(find_objects(J)):
            if b is None or i>=len(s):continue
            q=J[b]==i+1
            if q.sum()<60:continue
            X=O[b];ppm=c.f/max(float(np.median(Dw[b][q])),.1);m=q.astype('f4');e=.03*ppm+1.;n=np.maximum(cv2.GaussianBlur(m,(0,0),e),1e-3);l=cv2.GaussianBlur((X@Y3).astype('f4')*m,(0,0),e)/n;h=((l-.38)/.24).clip(0,1);h=h*h*(3-2*h);d=((X[...,0]-X[...,2]-.10)/.14).clip(0,1);d=d*d*(3-2*d);z=q&(h>.5)&(d>.5)
            if z.sum()<30:continue
            R,G,B=X[z].mean(0);p,g=float(B/R),float(G/R);f=np.array([1.,min(1.,(g0+.35*max(g-g0,0.))/g),min(1.,(b0+.25*max(p-b0,0.))/p)],'f4')
            if os.environ.get('TELL') and q.sum()>400:print('dress',i,a,(np.array([R,G,B])*255).round().astype(int),'blue/red %.2f green/red %.2f'%(p,g),'->',f.round(2),flush=True)
            O[b]=np.where(q[...,None],X*(1+(f-1)*DRESS*(h*d)[...,None]),X)
CLOSE=None # where the picture shows toys that were taken again close up (closelay.py): their coat has real threads and tufts, and nothing is laid over it
LEVEL=[float(x) for x in os.environ.get('LEVEL','60,110').split(',')]
def finish(C,pr,Dw,c,n0):
    F,who,s=faces();pos=[m['p'] for m in json.load(open(D_+'web/out/scene.json'))['crew']];j=pr-n0;ok=(j>=0)&(j<len(F))&np.isfinite(Dw);j=np.where(ok,j,0);m=ok&F[j];I=np.where(m,who[j]+1,0).astype(np.int32);O=C.copy();rays_=c.rays().astype('f4')
    if DRESS>0:dress(O,ok,j,who,Dw,s,c)
    for i,b in enumerate(find_objects(I)):
        if b is None or i>=len(s):continue
        y0,y1,x0,x1=max(0,b[0].start-3),min(C.shape[0],b[0].stop+3),max(0,b[1].start-3),min(C.shape[1],b[1].stop+3);v=(slice(y0,y1),slice(x0,x1));g=I[v]==i+1
        if g.sum()<12:continue
        g=tips(O[v],g,c.f/max(float(np.median(Dw[v][g])),.1))
        if g.sum()<12:continue # small and far away in the haze: nothing of its orange is left
        a=(cv2.GaussianBlur(g.astype('f4'),(0,0),.7)*g)[...,None];X=O[v]*(1-a+a*own(i,pos[i]));w=8*s[i]*c.f/max(float(np.median(Dw[v][g])),.1)
        if RICH>0:X=rich(X,g,c.f/max(float(np.median(Dw[v][g])),.1))
        k=CRISP*float(np.interp(w,[60,170],[.55,0.]))*float(np.interp(w,[14,30],[0.,1.])) # only the smallest ones: the photographs of the others have real fibres now, and sharpening turns them into pebbles
        near_=CLOSE is not None and float(CLOSE[v][g].mean())>.8
        if w>LEVEL[1] and i in SKIP or near_ and w>LEVEL[0]:X=level(X.clip(0,1).astype('f4'),g,c.f/max(float(np.median(Dw[v][g])),.1),w) # elsewhere it would only blow up what the noise filter has left
        if w>26 and i not in SKIP:
            Z=X.clip(0,1).astype('f4');y=Z@np.array([.25,.65,.10],'f4');sun=cv2.GaussianBlur(np.clip((y-.30)/.18,0,1).astype('f4'),(0,0),2.);ppm=c.f/max(float(np.median(Dw[v][g])),.1);lay.d=float(np.median(Dw[v][g]));lay.s=float(s[i]);R_=lay(v,pr,np.where(np.isfinite(Dw),Dw,9e3).astype('f4'),c,n0,sun,rays_[v],i);tufts.i=i;X=Z if near_ else pile(Z,g,ppm,w,R_,sun);X=tufts(X.clip(0,1).astype('f4'),g,ppm,w,lay.t,sun) if TUFT>0 and not near_ else X;X=ripe(X,g,ppm,w) if TUFT>0 else X;X=np.where(g[...,None],X*nap(lay.p,i,sun),X) if NAP>0 and w>90 else X
        if k>.02:
            e=max(1,int(round(w/60)));q=cv2.erode(cv2.copyMakeBorder(g.astype('u1'),e+1,e+1,e+1,e+1,cv2.BORDER_CONSTANT),np.ones((2*e+1,2*e+1),'u1'))[e+1:-e-1,e+1:-e-1];q=cv2.GaussianBlur(q.astype('f4'),(0,0),.8*e)[...,None]*a;X=X+(crisp(X.clip(0,1).astype('f4'),.8*k,.7*k)-X)*q
        O[v]=X
    if SIDE>0: # everything soft on them, vests too; the small ones up on the scaffolds as well
        J=np.where(ok,who[j]+1,0).astype(np.int32);soft_=np.isin(kinds_()[j],['felt','hivis','hiviso','leather'])
        for i,b in enumerate(find_objects(J)):
            if b is None or i>=len(s) or i in SKIP:continue
            g=(J[b]==i+1)&soft_[b]
            if g.sum()<60 or 8*s[i]*c.f/max(float(np.median(Dw[b][g])),.1)<24:continue
            h=near_shade((c.p+rays_[b]*np.where(np.isfinite(Dw[b]),Dw[b],0)[...,None]).astype('f4'),g,i,s[i],pos)
            if h is not None:O[b]=np.where(g[...,None],O[b]*h,O[b])
    import mended;O,k=mended.paper(O.clip(0,1).astype('f4'),pr,n0)
    if k:print('drawing made whole',k,'pixels')
    return O,m
