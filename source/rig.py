"""boards, crane mast and sheets of the building site, worked over in the photographs at the place where each of them is:
boards get their grain along their length, knots and an iron band round each end, and lose the pink and green clouds; the mast is painted steel again (no brown clouds as on planed wood), with bolts, worn corners and thin runs of rust;
sheets hang from their eyelets in folds and still show how they were folded in the packet.  dress(light, distances in the photograph, distances in the light model, face every pixel shows, camera) changes the light in place"""
import numpy as np,numba as nb,math
from patina import noise,fbm,sm
D_='./web/';_P=None
SUN=np.array([.7027,-.6327,.3256]);KINDS={'plank':1,'cl_timber':1,'cl_woodnew':1,'steelY':2,'cl_steelY':2,'cl_awning':3}
def parts():
    """for every face of the building: the part it belongs to and whether it lies on its broad side (0), its narrow side (1) or its end (2); for every part its middle, axes (long, wide, thin), half its size and what it is"""
    global _P
    if _P is None:
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
        z=np.load(D_+'b_stone.npz');V=z['V'].astype(float);T=z['T'];M=z['M'][T[:,0]];pid=np.full(len(T),-1,'i4');side=np.zeros(len(T),'i4');Q=[];n0=0
        for m,k in KINDS.items():
            f=np.flatnonzero(M==m)
            if not len(f):continue
            t=T[f];u,i=np.unique(np.round(V[t.ravel()]/.002).astype(int),axis=0,return_inverse=True);i=i.reshape(-1,3);n=len(u);l=cc(coo_matrix((np.ones(2*len(i)),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),shape=(n,n)),directed=False)[1]
            P=u*.002;o=np.argsort(l);cut=np.r_[0,np.flatnonzero(np.diff(l[o]))+1,n];e=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12;lf=l[i[:,0]];A=np.zeros((len(cut)-1,3,3))
            for j,(a,b) in enumerate(zip(cut[:-1],cut[1:])):
                p=P[o[a:b]];c=p.mean(0)
                if k==3: # a sheet: along, and up
                    w=np.linalg.svd(p-c,full_matrices=False)[2];nn=w[2];x=np.cross([0,0,1.],nn);h=np.linalg.norm(x);x=x/h if h>.3 else w[0];y=np.cross(nn,x);y=y*(1 if y[2]>=0 else -1);R=np.array([x,y,nn])
                else:
                    R=np.linalg.svd(p-c,full_matrices=False)[2]
                    if R[0][np.abs(R[0]).argmax()]<0:R[0]*=-1
                    if k==2 and abs(R[0][2])>.9: # an upright of the mast: its sides stand square to the crane
                        g=np.unique(np.round(e[lf==j]@np.eye(3),2),axis=0);g=g[np.abs(g[:,2])<.3];R[1]=g[0]/np.linalg.norm(g[0]) if len(g) else R[1];R[1]-=R[0]*(R[1]@R[0]);R[1]/=np.linalg.norm(R[1]);R[2]=np.cross(R[0],R[1])
                q=(p-c)@R.T;lo,hi=q.min(0),q.max(0);c=c+((lo+hi)/2)@R;H=(hi-lo)/2;flat=k==3 and (H[2]>.35*min(H[0],H[1]) or min(H[0],H[1])<.3);A[j]=R;Q.append(np.r_[c,R.ravel(),H,0 if flat else k,(c@[12.9898,78.233,37.719])%97.])
            pid[f]=n0+lf;side[f]=np.abs(np.einsum('nij,nj->ni',A[lf],e)).argmax(1)*-1+2;n0+=len(cut)-1
        side=np.where(side<0,0,side);_P=(np.r_[pid,-1],np.r_[side,0].astype('i4'),np.array(Q));print('boards, bars and sheets of the site',n0,'parts',flush=True)
    return _P
@nb.njit(fastmath=True,cache=True)
def height(a,b,W,H,s):
    """how far a sheet, hung from eyelets along its upper edge, stands out from its plane (a along, b up, metres)"""
    n=max(1.,round(2*W/1.05));gap=2*W/n;h=0.;t=(a+W)/gap;i=math.floor(t+.5);d=H-b
    for j in (i-1,i,i+1): # folds that run out from the eyelets like rays
        if j<0 or j>n:continue
        x=a+W-j*gap;r=math.sqrt(x*x+d*d)+.02;th=math.atan2(x,d+.02);h+=.036*math.exp(-r/(.62*H+.45))*min(1.,r/.16)*math.cos(th*(6.5+1.7*math.sin(s+j*2.3))+s*1.3+j*1.9)
    q=t-math.floor(t);sag=.18*gap*(4*q*(1-q));e=d-sag;h+=.024*math.exp(-max(d,0)/(.5*H+.30))*math.sin(e*2*math.pi/.36+s)*(4*q*(1-q)) # and slack between them
    h+=.052*(noise(a*1.15+s,b*.42+3,s*.7)-.5)*2*min(1.,d/.5)+.030*(noise((a+.62*b)*2.3+s,(b-.62*a)*.55+s,s+9.)-.5)*2*min(1.,d/.4)+.010*(noise(a*4.1+s,b*2.1,s)-.5)*2+.0035*(noise(a*11.+s,b*8.,s+5)-.5)*2
    for v,L in((a+s*.07,.60),(b+s*.05,.52)): # how it was folded in its packet
        g=abs(v/L-math.floor(v/L+.5))*L;sg=1 if (math.floor(v/L+.5))%2<1 else -1;h+=sg*(.0062*math.exp(-g/.030)+.085*max(0.,.25*L-g)*.55)
    return h
@nb.njit(parallel=True,fastmath=True,cache=True)
def _dress(L,Y0,Z,I,S,Q,F,p,R,f,cx,cy,sun,am):
    H_,W_=Z.shape
    for i in nb.prange(H_):
        for j in range(W_):
            k=I[i,j]
            if k<0:continue
            q=Q[k];kind=int(q[15])
            if kind==0:continue
            D=Z[i,j];uu=(j+.5-cx)/f;vv=(cy-i-.5)/f;px=D/f
            x=p[0]+D*(R[0,0]*uu+R[1,0]*vv+R[2,0])-q[0];y=p[1]+D*(R[0,1]*uu+R[1,1]*vv+R[2,1])-q[1];z=p[2]+D*(R[0,2]*uu+R[1,2]*vv+R[2,2])-q[2]
            a=x*q[3]+y*q[4]+z*q[5];b=x*q[6]+y*q[7]+z*q[8];c=x*q[9]+y*q[10]+z*q[11];ha,hb,hc=q[12],q[13],q[14];s=q[16];sd=S[i,j]
            rx,ry,rz=uu*R[0,0]+vv*R[1,0]+R[2,0],uu*R[0,1]+vv*R[1,1]+R[2,1],uu*R[0,2]+vv*R[1,2]+R[2,2];rn=math.sqrt(rx*rx+ry*ry+rz*rz)
            r,g,bl=L[i,j,0],L[i,j,1],L[i,j,2];Y=.2126*r+.7152*g+.0722*bl
            if Y<=1e-6:continue
            if kind<3: # the clouds of colour go: what remains is the one hue that this material has at this brightness
                l=math.log(Y);m=F[kind-1];w=m[4];ar=m[0]+m[1]*l;ab=m[2]+m[3]*l;dr=math.log(max(r,1e-7)/max(g,1e-7))-ar;db=math.log(max(bl,1e-7)/max(g,1e-7))-ab
                if kind==2:
                    k_=min(max(dr,0.),.6)*1.45;Y*=math.exp(min(k_,.55));ar-=.085;ab-=.20 # rust that lay in clouds like the grain of planed wood
                nr=math.exp(ar+dr*(1-w));nb_=math.exp(ab+db*(1-w));n_=.2126*nr+.7152+.0722*nb_;r,g,bl=Y*nr/n_,Y/n_,Y*nb_/n_
            if kind==1:
                e=0.;t=b if sd!=1 else c
                if sd<2:
                    # slant of the view: along a board the grain is only seen as fine as the pixel is long there
                    co=abs((rx*(q[9] if sd==0 else q[6])+ry*(q[10] if sd==0 else q[7])+rz*(q[11] if sd==0 else q[8]))/rn)+.05;ac=px/ (co if abs(rx*q[6]+ry*q[7]+rz*q[8])>abs(rx*q[3]+ry*q[4]+rz*q[5]) else 1.)
                    kx=math.floor((a+s)/.83);kp=(kx+.5+.6*(noise(kx*7.7+s,1.3,s)-.5))*.83-s;kq=(noise(kx*3.1,s,9.1)-.5)*1.5*hb;kn=noise(kx*5.3,s*1.7,2.2);dx=a-kp;dy=(t-kq);rr=math.sqrt(dx*dx/9+dy*dy);bend=.022*math.exp(-(dx*dx/.030+dy*dy/.0022))*(1 if dy>0 else -1)*(kn>.48)
                    tt=t+bend+.006*(noise(a*.9+s,t*4,s)-.5)
                    for fr,am_ in((9.,.17),(21.,.20),(47.,.22),(103.,.20),(210.,.14)):
                        so=min(1.,max(0.,(1./fr)/(2.2*ac)-.35))
                        if so>0:e+=am_*so*(noise(a*fr*.045+s*3+fr,tt*fr+s,fr*.37)-.5)*2
                    e+=.10*(noise(a*.7+s,s*.3,4.4)-.5)*2+.05*(noise(a*3.1+s,t*9.,7.)-.5)*2
                    if kn>.48:
                        ks=.012+.010*noise(kx*2.2,s,3.3)
                        if px<ks*1.6:e-=.62*math.exp(-(rr/ks)**2*3.)*min(1.,ks/px*.8)
                    cr=abs(t-(noise(s,2.1,.7)-.5)*hb-.012*(noise(a*1.6+s,3.,s)-.5)) # one long crack from an end inwards
                    if noise(s*1.9,5.5,1.)>.52 and a>ha*(.15+.5*noise(s,8.,2.)):e-=.55*math.exp(-(cr/max(.0022,.6*ac))**2)*min(1.,.0035/ac)
                    e-=.10*sm(noise(a*1.4+s*2,t*3.+s,1.7),.58,.86) # where mortar and boots left it dull
                else:e+=.22*(noise(b*60+s,c*60,s)-.5)*2*min(1.,.016/px)-.12
                t1=ha-abs(a)
                if ha>.55 and hb>.07 and sd<2 and t1<.050 and t1>.003: # the iron band round the end of a board
                    o=min(1.,.045/(1.4*px))*.85;v=.66+.22*noise(a*30,t*17+s,s);yy=Y*v;r=r*(1-o)+o*yy*1.10;g=g*(1-o)+o*yy;bl=bl*(1-o)+o*yy*.84;e*=1-o
                    if t1>.044:e-=.35*o
                pv=noise(s*13.7,s*3.1,.5)-.5;ph=noise(s*7.9,s*5.3,8.5)-.5;e+=.42*pv;w_=math.exp(e*am);r*=w_*(1+.10*ph*am);g*=w_*(1+.015*e);bl*=w_*(1+.10*min(e,.3)-.16*ph*am)
            elif kind==2:
                e=0.
                if ha>1. and hb>.05: # the uprights: corners rubbed bright, dirt in long thin runs
                    ed=min(hb-abs(b),hc-abs(c)) if sd==2 else (hb-abs(b) if sd==0 else hc-abs(c));e+=.16*math.exp(-(ed/max(.006,.55*px))**2)*min(1.,.010/px)
                    zz=z+q[2];aa=a if abs(q[5])>.8 else 0.
                    if abs(q[5])>.8:
                        t=b if sd==0 else c;up=q[5]>0;run=noise(t*46+s,zz*.40+s,sd*3.3)*.6+noise(t*90+s,zz*.8,sd*5.1)*.4;hang=sm(run,.64,.88)*min(1.,.020/px);r*=1-.10*hang*am;g*=1-.13*hang*am;bl*=1-.10*hang*am
                e+=.05*(noise(a*5+s,b*9.,c*9.+s)-.5)*2;w_=math.exp(e*am);r*=w_;g*=w_;bl*=w_
            else:
                st=max(.006,1.1*px);h0=height(a,b,ha,hb,s);ga=(height(a+st,b,ha,hb,s)-height(a-st,b,ha,hb,s))/(2*st);gb=(height(a,b+st,ha,hb,s)-height(a,b-st,ha,hb,s))/(2*st)
                face=1. if (rx*q[9]+ry*q[10]+rz*q[11])<0 else -1. # which side of it we see
                nx=q[9]*face-(q[3]*ga+q[6]*gb)*face;ny=q[10]*face-(q[4]*ga+q[7]*gb)*face;nz=q[11]*face-(q[5]*ga+q[8]*gb)*face;nn=math.sqrt(nx*nx+ny*ny+nz*nz);nx/=nn;ny/=nn;nz/=nn
                l0=(q[9]*sun[0]+q[10]*sun[1]+q[11]*sun[2])*face;l1=nx*sun[0]+ny*sun[1]+nz*sun[2];lit=min(1.,max(0.,(Y/Y0[2]-.32)/.4));thr=abs(l0)
                # in the sun: how squarely it is met; in the shade the sky from above and the ground from below
                sh0=.30+.12*q[11]*face;sh1=.30+.42*nz+.16*(l1-l0)-.12*(nz-q[11]*face)
                if l0>.05:v=(max(l1,0.)+.24*(1+.6*nz))/(l0+.24*(1+.6*q[11]*face))
                else:v=1+1.1*(-l1+l0)+.5*(nz-q[11]*face) # the sun shines through from behind
                v=lit*v+(1-lit)*max(.35,1+1.25*(nz-q[11]*face)+.55*(l1-l0));v=min(max(v,.30),1.75)
                e=.55*math.log(v)*2*.5+.45*math.log(v)
                # fold shade: hollows get less sky
                e+=6.*min(0.,h0-.004)*.9
                d=min(ha-abs(a),hb-abs(b))
                e-=.20*math.exp(-((d-.045)/max(.004,.6*px))**2)*min(1.,.006/px+.25)+.05*(d<.045) # the hem and its seam
                n=max(1.,round(2*ha/1.05*2));gp=2*ha/n;xa=(a+ha)/gp;xa=(xa-math.floor(xa+.5))*gp;yb=hb-abs(b)-.028;rr=math.sqrt(xa*xa+yb*yb);o=min(1.,.014/px*1.1)
                e-=1.5*o*math.exp(-(rr/max(.0085,.45*px))**2);e+=.30*o*math.exp(-((rr-.018)/max(.005,.5*px))**2)
                run=sm(noise(a*7.+s,b*.7+s,3.1)*.6+noise(a*17+s,b*1.4,1.1)*.4,.55,.85);du=.10*run+.16*sm(fbm(a*1.3+s,b*1.3,s,3),.50,.80)+.10*sm(.5-(b+hb)/(2*hb),.1,.5)
                w_=math.exp(e*am);r*=w_*(1-.75*du);g*=w_*(1-.85*du);bl*=w_*(1-1.05*du)
            L[i,j,0]=r;L[i,j,1]=g;L[i,j,2]=bl
def _line(L,m,Y):
    """the hue of a material as a straight line over its brightness: log(red/green) and log(blue/green), robust against clouds"""
    q=L[m].astype(float);l=np.log(np.maximum(Y[m],1e-6));out=[]
    k=np.random.default_rng(1).choice(len(q),min(60000,len(q)),replace=False);q,l=q[k],l[k]
    for ch in(0,2):
        y=np.log(np.maximum(q[:,ch],1e-7)/np.maximum(q[:,1],1e-7));w=np.ones(len(y))
        for _ in range(8):A=np.c_[np.ones(len(l)),l];b=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];r=y-A@b;w=1/np.maximum(np.abs(r),.02)**.5
        out+=[b[0],float(np.clip(b[1],-.25,.25))];
        if abs(b[1])>.25:out[-2]=float(np.median(y-out[-1]*l))
    return out
def dress(L,Dt,Dw,pr,c,amount=1.,back=False):
    pid,side,Q=parts();n=len(pid)-1;f=np.where((pr>=0)&(pr<n),pr,n);I=pid[f].astype('i4');Z=np.where(np.isfinite(Dw)&(Dw<400),Dw,1e6).astype('f4')
    T=np.where(np.isfinite(Dt),Dt,1e6);I[(Z>=1e5)|(np.abs(T-Z)>.02*Z+.25)]=-1;kind=np.where(I>=0,Q[np.maximum(I,0),15],0).astype(int)
    if (kind>0).sum()<60:return 0
    Y=L@np.array([.2126,.7152,.0722],'f4');F=np.zeros((2,5));Y0=np.ones(3)
    for k,w in((1,.80),(2,.86)):
        m=kind==k
        if m.sum()>400:F[k-1]=_line(L,m,Y)+[w]
        elif m.any():I[m]=-1
    m=kind==3;Y0[2]=np.percentile(Y[m],92) if m.sum()>50 else 1.
    X=L.astype('f4').copy();_dress(X,Y0,Z,I,side[f].astype('i4'),Q,F,c.p.astype('f8'),c.R.astype('f8'),float(c.f),float(c.cx),float(c.cy),SUN,float(amount));L[...]=X;return {k:int((I[kind==j]>=0).sum()) for j,k in((1,'boards'),(2,'mast'),(3,'sheets'))}
# ---- roof terraces of the city --------------------------------------------------------------------------------------------------
@nb.njit(parallel=True,fastmath=True,cache=True)
def _roofs(L,Z,M,E,p,R,f,cx,cy,am):
    H,W=Z.shape
    for i in nb.prange(H):
        for j in range(W):
            if M[i,j]<.02:continue
            D=Z[i,j];u=(j+.5-cx)/f;v=(cy-i-.5)/f;px=D/f
            x=p[0]+D*(R[0,0]*u+R[1,0]*v+R[2,0]);y=p[1]+D*(R[0,1]*u+R[1,1]*v+R[2,1]);z=p[2]+D*(R[0,2]*u+R[1,2]*v+R[2,2])
            # every house has its own height, and with it its own terrace: how old it is and what it is covered with
            zi=math.floor(z*4+.5);bx=math.floor((x+20)/133.4+.5);by=math.floor(y/133.4+.5);h=noise(zi*17.3+.5,bx*7.7+.5,by*5.1+.5);h=min(max((h-.5)*2.1+.5,0.),1.);g_=noise(zi*9.1+.5,bx*3.3+.5,by*8.9+4.5);g_=min(max((g_-.5)*2.1+.5,0.),1.)
            r,g,b=L[i,j,0],L[i,j,1],L[i,j,2];red=sm(r/max(g,1e-6),1.35,1.9);Y=.25*r+.65*g+.10*b;w=M[i,j]*am
            # view slants: across a pixel lie more metres of roof along the line of sight
            sl=max(abs(R[0,2]*u+R[1,2]*v+R[2,2])/math.sqrt(u*u+v*v+1),.08);pl=px/sl;fi=1/math.sqrt(px*pl);e=0.
            q=.283;row=math.floor(y/.142);tx=math.floor(x/q+.5*(row%2));fine=min(1.,max(0.,(.30*fi-1.)/1.6));e+=.17*fine*(noise(tx*3.7+.5,row*5.3+.5,h*50)-.5)*2+.05*(noise(x*1.9,y*1.9,h*9)-.5)*2 # tiles, laid in bond, no two fired alike
            c4=4.1+2.2*g_;a1=abs((x+h*9)/c4-math.floor((x+h*9)/c4+.5))*c4;a2=abs((y+g_*7)/c4-math.floor((y+g_*7)/c4+.5))*c4;jw=.035;pj=.6*math.sqrt(px*pl);e-=.46*max(math.exp(-(a1/max(jw,pj))**2),math.exp(-(a2/max(jw,pj))**2))*min(1.,jw/pj)*sm(E[i,j]*math.sqrt(px*pl),.7,1.7) # joints that let it breathe
            wet=fbm(x*.21+h*40,y*.21,z*.3,3);old=fbm(x*.63+9,y*.63,z,4);e-=.40*sm(wet,.50,.72)*(.6+.6*g_)+.26*sm(old,.52,.78);rim=abs(wet-.565);e-=.22*math.exp(-(rim/max(.006,.10*px))**2)*min(1.,.05/px+.2) # where the rain stood, and the rim it left
            e+=.30*(h-.5);e-=.42*math.exp(-E[i,j]*math.sqrt(px*pl)/.34) # dirt gathers along the parapet
            kx=math.floor(x/2.7+h*3);ky=math.floor(y/1.9+g_*3);mend=noise(kx*4.3+.5,ky*6.1+.5,zi*1.3+.5);patch=0.
            if mend>.74:
                fx=x/2.7+h*3-kx;fy=y/1.9+g_*3-ky;patch=1. if .08<fx<.92 and .1<fy<.86 else 0.
            t=math.exp(e*w);r*=t;g*=t;b*=t
            if red>0: # weathered terracotta is dusty and pale; some terraces were painted over with grey or silver sealing, a few with red rubber
                Y1=.25*r+.65*g+.10*b;k=red*w*(.20+.30*g_);kind=h
                if kind>.80:k=red*w*(.86-.10*sm(old,.45,.7));T0,T1,T2=1.10,1.0,.86;Y1*=1.12
                elif kind<.17:k=red*w*.10;T0,T1,T2=1.4,.9,.7
                else:T0,T1,T2=1.42,.90,.62;Y1*=1.06
                if patch>0:k=max(k,red*w*.72);T0,T1,T2=1.16,.98,.80;Y1*=1.10+.5*(mend-.74)
                n=.25*T0+.65*T1+.10*T2;r=r*(1-k)+k*Y1*T0/n;g=g*(1-k)+k*Y1*T1/n;b=b*(1-k)+k*Y1*T2/n
            elif patch>0:r*=1-.16*w;g*=1-.16*w;b*=1-.14*w
            L[i,j,0]=r;L[i,j,1]=g;L[i,j,2]=b
def terraces(L,Dt,Dw,pr,c,start,amount=1.):
    """start: the first face of the houses in the light model"""
    import cv2
    Z=np.where(np.isfinite(Dw)&(Dw<620),Dw,1e6).astype('f4');m=(pr>=start)&(Z<1e5)&np.isfinite(Dt)
    if m.sum()<500:return 0
    P=c.p+c.rays().astype('f4')*np.where(Z<1e5,Z,0)[...,None];a=np.zeros_like(P);b=np.zeros_like(P);a[:,1:-1]=P[:,2:]-P[:,:-2];b[1:-1]=P[2:]-P[:-2];n=np.cross(a,b);nz=np.abs(n[...,2])/(np.linalg.norm(n,axis=-1)+1e-9)
    f=m&(nz>.985)&(P[...,2]>9.)&(np.abs(Dt-Dw)<.012*Z+.4);f=cv2.morphologyEx(f.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))
    if f.sum()<200:return 0
    E=cv2.distanceTransform(f,cv2.DIST_L2,5);s=np.minimum(E/1.5,1.).astype('f4')*np.clip((620-Z)/220,0,1);X=L.astype('f4').copy();_roofs(X,Z,s.astype('f4'),E.astype('f4'),c.p.astype('f8'),c.R.astype('f8'),float(c.f),float(c.cx),float(c.cy),float(amount));L[...]=X;return int(f.sum())
