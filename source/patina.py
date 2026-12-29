"""what a hundred winters do to stone and paint: soot where the rain does not reach, washed streaks, blocks of slightly different stone, faded and rusting crane paint.
Every value depends on the place in the world alone, so all photographs of a wall agree.
wear(light, distances in the photograph, distances in the light model, material of every pixel, camera) changes the light in place; the materials are those of names()"""
import numpy as np,numba as nb,math,cv2,os
GROUND=.172 # how high the ground lies round the carver
NEW5=os.path.exists('./five.on')
CLASS={'carved':1,'statue':1,'stoneold':2,'stonemid':3,'stonenew':4,'steelY':5,'steelR':6,'steelB':6,'hoard':7,'net':8,'galv':9,'plank':10,'steelBl':6,'asphalt':11,'dirt':11,'lion':11,'toolbox':11,'hammerp':11,'trowelp':11,'bag':11,'woodnew':11,'felt':12,'glass':13,'glassx':13}
YARD={'cl_plastic':14,'cl_carp':14,'plastic':14,'cl_concrete':16} # cabins, silo, van and barriers on the site
def names(M):
    """a small number for every name of a material"""
    u,i=np.unique(M,return_inverse=True);c=np.array([YARD.get(str(a),CLASS.get(str(a).removeprefix('cl_'),0)) for a in u],'u1');c[np.isin(c,(5,6,8))&NEW5]=0;return c[i] # painted steel and nets are worn in the scene itself since gen5.py
@nb.njit(inline='always')
def h3(i,j,k):
    n=(i*374761393+j*668265263+k*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return float((n^(n>>16))&0xffff)/65535.
@nb.njit(fastmath=True)
def noise(x,y,z):
    fx=math.floor(x);fy=math.floor(y);fz=math.floor(z);i=int(fx);j=int(fy);k=int(fz);x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z)
    a=h3(i,j,k)*(1-x)+h3(i+1,j,k)*x;b=h3(i,j+1,k)*(1-x)+h3(i+1,j+1,k)*x;c=h3(i,j,k+1)*(1-x)+h3(i+1,j,k+1)*x;d=h3(i,j+1,k+1)*(1-x)+h3(i+1,j+1,k+1)*x
    return (a*(1-y)+b*y)*(1-z)+(c*(1-y)+d*y)*z
@nb.njit(fastmath=True)
def fbm(x,y,z,n):
    s=0.;w=.5;t=0.
    for _ in range(n):s+=w*noise(x,y,z);t+=w;x=x*2.03+11.3;y=y*2.03+5.7;z=z*2.03+3.1;w*=.5
    return s/t
@nb.njit(inline='always')
def sm(x,a,b):
    t=(x-a)/(b-a);t=0. if t<0 else 1. if t>1 else t;return t*t*(3-2*t)
@nb.njit(parallel=True,fastmath=True,cache=True)
def _wear(L,Z,Q,M,p,R,f,cx,cy,board,bx,bz,amount,tip,foot,fx0,fy0,fs,wall,wx0,wy0,ws):
    H,W=Z.shape;S=np.array([0.,1.,1.,.78,.56]);FH,FW=foot.shape;WH,WW=wall.shape
    for i in nb.prange(H):
        for j in range(W):
            m=M[i,j]
            if m==0:continue
            D=Z[i,j];u=(j+.5-cx)/f;v=(cy-i-.5)/f
            x=p[0]+D*(R[0,0]*u+R[1,0]*v+R[2,0]);y=p[1]+D*(R[0,1]*u+R[1,1]*v+R[2,1]);z=p[2]+D*(R[0,2]*u+R[1,2]*v+R[2,2]);px=D/f
            r=g=b=1.
            if m==13: # leaded windows: old glass is grey with soot and rain and gives back only a part of the bright sky, or its panes look like polished tin
                l=.25*L[i,j,0]+.65*L[i,j,1]+.10*L[i,j,2]
                n=l;k=1.
                if l>.030:n=.030+.062*(1.-math.exp(-(l-.030)/.22))+.012*math.log(1.+l);k=n/l # even a pane that mirrors the sun itself only gleams
                a=.40 # and what colour the sun finds in it is mostly dust
                L[i,j,0]=(L[i,j,0]*a+l*(1-a)*.98)*k;L[i,j,1]=(L[i,j,1]*a+l*(1-a))*k;L[i,j,2]=(L[i,j,2]*a+l*(1-a)*1.05)*k
                continue
            if m==14: # painted sheet metal and plastic on a building site: a film of dust, runs below every edge, mud thrown up from the ground
                k=.06+.55*sm(fbm(x*.8+3,y*.8,z*.55,4),.34,.72)+.42*sm(noise(x*3.1+9,y*3.1,z*.21)*.6+noise(x*9.,y*9.,z*.5)*.4,.50,.80)+sm(1.35-z,0.,1.15)*(.22+.75*sm(noise(x*2.6,y*2.6,z*4.5)*.6+noise(x*9.,y*9.,z*9.)*.4,.30,.62));k=min(.95,k)*amount
                L[i,j,0]*=1-k*.50;L[i,j,1]*=1-k*.58;L[i,j,2]*=1-k*.70;continue
            if m==16: # the precast blocks of the sand bays: grey, each from its own pour, stained by rain and dirty at the foot; fresh concrete in full sun would look like snow
                k=int(math.floor(z/.8));al=x+y;t=(al+(k&1)*.8)/1.6;jn=int(math.floor(t));q=h3(jn,k,9)-.5;e=z/.8-k;e=min(e,1-e)*.8;d=t-jn;d=min(d,1-d)*1.6;w=.022;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px)
                lum=.73*(1+.26*q)*(1-.32*sm(fbm(x*1.3+5,y*1.3,z*.9,3),.42,.72))*(1-.26*sm(noise(x*4.1,y*4.1,z*.35),.55,.85))*(1-.24*sm(.55-z,0.,.5))*(1-.5*max(a,c));L[i,j,0]*=lum*1.01;L[i,j,1]*=lum;L[i,j,2]*=lum*.95;continue
            if (m==11 or m==12) and z<.32: # where things stand on the ground no light gets in: a dark seam, and the gravel beside it a little darker
                ii=int((y-fy0)/fs);jj=int((x-fx0)/fs)
                if 0<=ii<FH and 0<=jj<FW:
                    e=foot[ii,jj];h=max(z-GROUND,0.)
                    if h>.012: # the wall of a thing that stands there: even along its whole foot, whichever cells of the map the line happens to cross
                        for a_ in range(max(0,ii-5),min(FH,ii+6)):
                            for b_ in range(max(0,jj-5),min(FW,jj+6)):e=min(e,foot[a_,b_])
                        if e<.016:e=0.
                    k=(.50*math.exp(-e/max(.007,px*1.1))+.13*math.exp(-e/.045))*(1 if h<.012 else math.exp(-(h-.012)/.022));L[i,j,0]*=1-k;L[i,j,1]*=1-k;L[i,j,2]*=1-k
            if m==11 and z<.5: # and at the foot of the walls: less of the sky reaches the ground there, dust and leaves gather
                ii=int((y-wy0)/ws);jj=int((x-wx0)/ws)
                if 0<=ii<WH and 0<=jj<WW:
                    e=wall[ii,jj]
                    if e<9.:k=.36*math.exp(-e/max(.40,px*1.2))+.17*math.exp(-e/2.1);k*=.75+.5*noise(x*1.7,y*1.7,3.);L[i,j,0]*=1-k;L[i,j,1]*=1-k;L[i,j,2]*=1-k*.95
            if m==12: # the paw that holds the chisel is dusty, not mouldy: a thin film that lets the orange through
                dx=x+4.824;dy=y+57.73;dz=z-.999;e=math.sqrt(dx*dx+dy*dy+dz*dz)
                if e<1.35:
                    a=L[i,j,0]
                    if a>1e-5:
                        c=L[i,j,1]/a;d=L[i,j,2]/a;k=(c-.33)/.53;k=0. if k<0 else 1. if k>1 else k;q=(d-.19)/.44;q=0. if q<0 else 1. if q>1 else q;w=1-sm(e,1.05,1.35);l=(.25+.65*c+.10*d)*a*(1-.16*k*w);c=c-w*(max(c-.33,0.))*.62;d=d-w*(max(d-.19,0.))*.62;a=l/(.25+.65*c+.10*d);L[i,j,0]=a;L[i,j,1]=a*c;L[i,j,2]=a*d
                continue
            if m>=11: # stone dust that has settled round the carver: on the ground, on the pedestal, on paws and belly
                dx=x-tip[0];dy=y-tip[1];d=math.sqrt(dx*dx+dy*dy*1.2)
                if d>2.6 or z>2.1 or m==12:continue # the plush stays as it was photographed
                if m==11:
                    k=sm(d,2.6,.5)*(.45+.95*fbm(x*3.1,y*3.1,z*3.1,3))*(.45+.55*sm(z,1.05,.65))*sm(z,2.,1.05)+.5*sm(noise(x*23.,y*23.,z*23.),.80,.92)*sm(d,1.7,.4)*sm(z,1.7,.9);k=min(1.1,k)*amount;r*=1+.50*k;g*=1+.68*k;b*=1+1.02*k
                else:
                    e=math.sqrt(dx*dx+dy*dy+(z-tip[2])*(z-tip[2]));k=sm(e,1.05,.12)*(.35+.9*fbm(x*9.,y*9.,z*9.,2))+.35*sm(z,.55,.17)*sm(d,2.,.5)*noise(x*11.,y*11.,z*11.);k=min(.26,.30*k)*amount # pale sandstone in the same light as the plush: what its red returns tells how much light there is
                    l=L[i,j,0]/.46;r=(1-k)+k*.60*l/max(1e-6,L[i,j,0]);g=(1-k)+k*.50*l/max(1e-6,L[i,j,1]);b=(1-k)+k*.355*l/max(1e-6,L[i,j,2])
                L[i,j,0]*=r;L[i,j,1]*=g;L[i,j,2]*=b;continue
            if m<=4:
                if z<.05 or y<-44.:continue # paving, and freshly cut blocks lying on the site and on the raft
                s=S[m]*amount
                # which way the surface looks, from its neighbours in the picture; the nearer one of each pair, so that outlines do no harm
                nx=ny=0.;nz=0.
                if 0<i<H-1 and 0<j<W-1:
                    zl=Z[i,j-1];zr=Z[i,j+1];zu=Z[i-1,j];zd=Z[i+1,j];hx=(D-zl) if abs(D-zl)<abs(zr-D) else (zr-D);hy=(zu-D) if abs(zu-D)<abs(D-zd) else (D-zd)
                    # slopes along and up the picture; the normal in the camera's own axes, then in the world's
                    a=hx/px;c=hy/px;q=1+a*u+c*v;n0=a;n1=c;n2=-q;l=math.sqrt(n0*n0+n1*n1+n2*n2);n0/=l;n1/=l;n2/=l # towards the camera: what faces the sky has nz near 1
                    nx=n0*R[0,0]+n1*R[1,0]+n2*R[2,0];ny=n0*R[0,1]+n1*R[1,1]+n2*R[2,1];nz=n0*R[0,2]+n1*R[1,2]+n2*R[2,2]
                if z<.62 and nz>.72: # paving and steps: no splashes, no damp; only less sky at the foot of the walls, as on the ground round about
                    ii=int((y-wy0)/ws);jj=int((x-wx0)/ws);lum=1+.10*(2*fbm(x/2.3+17,y/2.3,1.,3)-1)
                    if 0<=ii<WH and 0<=jj<WW:
                        e=wall[ii,jj]
                        if e<9.:lum*=1-(.36*math.exp(-e/max(.40,px*1.2))+.17*math.exp(-e/2.1))*(.75+.5*noise(x*1.7,y*1.7,3.))
                    L[i,j,0]*=lum;L[i,j,1]*=lum;L[i,j,2]*=lum;continue
                steep=1-min(1.,abs(nz)*1.2)
                lum=1+.17*s*(2*fbm(x/6.5,y/6.5,z/8.,3)-1)*1.6+.09*s*(2*fbm(x/1.9+17,y/1.9,z/1.9,2)-1)*1.6
                hue=(2*fbm(x/4.3+51,y/4.3,z/5.5,2)-1)*1.7;r*=1+.045*s*hue;b*=1-.075*s*hue
                # rain runs down in streaks, black where it is slow, pale where it washes
                wh=sm(fbm(x/8.+90,y/8.,z/11.,2),.40,.60);a=noise(x*1.9,y*1.9,z*.13)*.62+noise(x*5.3+9,y*5.3,z*.33)*.38;st=sm(a,.54,.78)*steep*wh;lum*=1-.46*s*st;r*=1-.05*st*s;b*=1+.06*st*s
                st=sm(noise(x*2.7+40,y*2.7,z*.10+7),.68,.88)*steep*(1-wh*.6);lum*=1+.24*s*st;b*=1+.05*st*s
                # soot stays in the hollows, wind and rain clean what stands out
                c=Q[i,j];lum*=1-.30*s*max(c,0.)+.12*s*max(-c,0.)
                up=sm(nz,.35,.75)
                if up>0:
                    lum*=1-.24*s*up*(.4+noise(x*2.2,y*2.2,z*2.2));g*=1+.025*up*s;d=sm(noise(x*3.1+7,y*3.1,z*.6),.80,.90)*up*s;lum*=1+.55*d;b*=1+.12*d
                if m==1: # carved all over, but built of blocks all the same: the courses run straight through folds and lumps, as on the church itself. Fine joints, never quite even; each stone a little different; and the pores of the sandstone
                    lum*=1+.08*s*(2*fbm(x*.75+31,y*.75,z*.75,2)-1)
                    k=int(math.floor(z/.585));t=(.83*x+.56*y+h3(k,5,5)*1.3)/1.18;jn=int(math.floor(t));q=h3(jn,k,8)-.5;lum*=1+.20*s*q;b*=1-.06*s*(h3(jn+77,k,8)-.5)
                    e=z/.585-k;e=min(e,1-e)*.585;d=t-jn;d=min(d,1-d)*1.18;w=.008;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.62*s*max(a,.8*c)*(.30+1.1*noise(x*2.3+7,y*2.3,z*2.3))
                    if px<.06:
                        fi=min(1.,.030/px);lum*=1-.24*s*fi*sm(noise(x*17.,y*17.,z*17.),.62,.84)+.09*s*fi*(noise(x*31.+5,y*31.,z*31.)-.5)*2
                elif m==2:
                    # the courses of the stones it is built of: each a little different, a few of them new
                    k=int(math.floor(z/.46));al=x if abs(ny)>=abs(nx) else y;ax=0 if abs(ny)>=abs(nx) else 1;t=(al+h3(k,ax,5)*1.1)/1.05;jn=int(math.floor(t));q=h3(jn,k,ax)-.5;lum*=1+.17*s*q
                    if h3(jn+999,k,ax)>.955:lum*=1.20;b*=1.05
                    e=z/.46-k;e=min(e,1-e)*.46;d=t-jn;d=min(d,1-d)*1.05;w=.010;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.42*s*max(a,c)*(.4+noise(x*3.,y*3.,z*3.))
                elif steep>.25 and z>2.5:
                    # the younger walls: larger blocks, sawn square, with tight joints; no two quite the same colour
                    k=int(math.floor(z/.62));al=x if abs(ny)>=abs(nx) else y;ax=2 if abs(ny)>=abs(nx) else 3;t=(al+h3(k,ax,15)*1.3)/1.30;jn=int(math.floor(t));q=h3(jn,k,ax)-.5;lum*=1+.36*amount*q;b*=1-.12*amount*(h3(jn+77,k,ax)-.5);r*=1+.03*amount*(h3(jn+77,k,ax)-.5)
                    e=z/.62-k;e=min(e,1-e)*.62;d=t-jn;d=min(d,1-d)*1.30;w=.010;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.80*amount*max(a,c)*(.35+noise(x*3.,y*3.,z*3.))
                rr=math.sqrt(x*x+y*y)
                if m>=3 and up>.2 and 57.4<z<62.9 and rr<15.8: # the vault between the towers is a cone: rings of wedge-shaped stones; dirt washes together in gullies that run down the fall, moss grows where the towers keep it damp
                    k=int(math.floor((rr-7.)/.78));an=math.atan2(y,x)/6.2831853+.5;cn=math.floor(6.2831853*(7.+(k+.5)*.78)/1.25);t=an*cn+.5*(k&1)+.3*h3(k,3,31);jn=int(math.floor(t));lum*=1+.26*up*(h3(jn,k,29)-.5);b*=1-.055*up*(h3(jn+77,k,29)-.5)
                    e=(rr-7.)/.78-k;e=min(e,1-e)*.78;d=t-jn;d=min(d,1-d)*1.25;w=.022;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.60*up*max(a,c)*(.45+.8*noise(x*2.1,y*2.1,z*2.1))
                    lum*=1-.40*up*sm(noise(an*41.,rr*.30,5.)*.6+noise(an*117.+9,rr*.7,7.)*.4,.42,.68);lum*=1+.16*up*sm(noise(an*63.+30,rr*.26,2.),.72,.90)
                    q=sm(fbm(x*.8+12,y*.8,z*.8,3),.50,.68)*up*(.35+.65*sm(rr,10.5,14.2));r*=1-.13*q;g*=1+.05*q;b*=1-.24*q;lum*=1-.16*q
                elif m>=3 and 53.5<z<58.3 and 12.<rr<19.: # below its rim the walls carry on: what the rain brings down from the vault stains them, the moss creeps over the edge
                    an=math.atan2(y,x)/6.2831853+.5;k=sm(z,54.,58.);lum*=1-.34*k*sm(noise(an*41.,z*.12,5.)*.6+noise(an*117.+9,z*.3,7.)*.4,.42,.70);q=sm(fbm(x*.8+12,y*.8,z*.8,3),.50,.68)*sm(z,56.,58.)*.8;r*=1-.13*q;g*=1+.05*q;b*=1-.24*q;lum*=1-.16*q
                elif m>=3 and up>.2 and y>31.5 and 16.<z<40.5 and abs(x)<24.5: # the roof of the porch on the far side: great slabs of pale stone, joints wide with dirt, rain that runs down to the hem, lichen
                    k=int(math.floor(x/2.4));t=(y+h3(k,1,37)*1.6)/1.55;jn=int(math.floor(t));lum*=1+.28*up*(h3(jn,k,41)-.5);b*=1-.05*up*(h3(jn+77,k,41)-.5);e=x/2.4-k;e=min(e,1-e)*2.4;d=t-jn;d=min(d,1-d)*1.55;w=.045;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.46*up*max(a,c)*(.5+.7*noise(x*1.3,y*1.3,z*1.3))
                    lum*=1-.27*up*sm(noise(x*.62+31,y*.16,5.)*.6+noise(x*2.1,y*.34,7.)*.4,.50,.80);lum*=1+.11*up*sm(noise(x*1.1+7,y*.14,2.),.70,.90)
                    q=sm(fbm(x*.55+21,y*.55,z*.55,3),.55,.70)*up;r*=1+.02*q;g*=1-.02*q;b*=1-.20*q;lum*=1-.10*q
                elif m>=3 and up>.2 and z>6.: # stone roofs: slabs laid across the fall, each its own grey, joints that hold the dirt, long dark runs
                    k=int(math.floor(x/1.15));t=(y+(k&1)*.4)/.8;jn=int(math.floor(t));lum*=1+.30*up*(h3(jn,k,23)-.5);e=x/1.15-k;e=min(e,1-e)*1.15;d=t-jn;d=min(d,1-d)*.8;w=.016;a=max(0.,min(1.,(w+px*.55-e)/px))*min(1.,2*w/px);c=max(0.,min(1.,(w+px*.55-d)/px))*min(1.,2*w/px);lum*=1-.55*up*max(a,c);lum*=1-.26*up*sm(noise(x*.42+31,y*.42,5.)*.55+noise(x*1.9,y*1.9,7.)*.45,.50,.76)
                d=sm(1.7-z,0.,1.45)*s;lum*=1-d*(.24+.26*noise(x*1.3,y*1.3,z*2.));g*=1+.03*d;lum*=1-.34*math.exp(-max(z-.17,0.)/max(.20,px)) # splashes and damp above the ground, and a dark seam where the wall meets it
                lum=max(.42,min(1.45,lum));r*=lum;g*=lum;b*=lum
            elif m<=6:
                # the mast's sections are bolted together every three metres: each has its own age. Grease and dust below the joints, rust where the paint has chipped at a joint, and a thin run below it
                q=(z+.8*(x+y))/3.;k=int(math.floor(q));e=q-k;jt=1-sm(min(e,1-e)*3.,.05,.22);below=sm(e,.45,1.) # how close to the joint above
                lum=1+.34*(h3(k,3,1)-.5);fade=.05+.42*h3(k,7,2)*h3(k,9,4);a=noise(x*7.,y*7.,z*.45)*.6+noise(x*19.+4,y*19.,z*1.1)*.4;gr=sm(a,.50,.78)*(.35+.65*below)+.55*jt*noise(x*9.,y*9.,z*9.);gr=min(1.,gr);soft=min(1.,.030/px) # what is finer than a pixel fades to its mean
                lum*=1-.50*(gr*soft+.26*(1-soft));lum*=1+.10*(fbm(x*.8,y*.8,z*.8,2)-.5)
                a=fbm(x*6.1+30,y*6.1,z*3.4,3)+.20*jt+.05*below;rust=sm(a,.64,.76)*.9+.5*sm(noise(x*15.+3,y*15.,z*.7),.80,.93)*jt;rust=min(1.,rust)*soft+.03*(1-soft)
                if m==5: # enamel on rolled steel: each section a little different, thin dirty runs below a joint, rust only as chips at the joints and in hair-thin tears below them. Brown clouds would make planed wood of it
                    run=sm(noise(x*31.,y*31.,z*.62)*.62+noise(x*67.+4,y*67.,z*1.5)*.38,.56,.82)*min(1.,.016/px);lum=1+.15*(h3(k,3,1)-.5)-.16*run*(.25+.75*below)-.10*jt*noise(x*9.,y*9.,z*9.)
                    chip=sm(noise(x*41.,y*41.,z*33.)*.6+noise(x*17.,y*17.,z*14.+7)*.4,.70,.78)*jt*min(1.,.02/px);tear=sm(noise(x*44.+9,y*44.,k*3.7),.74,.88)*sm(e,.70,.99)*min(1.,.018/px);rust=min(1.,.9*chip+.55*tear);r*=lum;g*=lum;b*=lum*(1+.25*fade);r*=1-.46*rust;g*=1-.70*rust;b*=1-.45*rust
                else:r*=lum*(1-fade*.15);g*=lum*(1+fade*.9);b*=lum*(1+fade*.9);r*=1-.45*rust;g*=1-.22*rust;b*=1-.40*rust
            elif m==7: # what is pasted and sprayed on the hoarding
                c=(x-bx)*40.;k=(bz-z)*40.;ii=int(k);jj=int(c)
                if 0<=ii<board.shape[0]-1 and 0<=jj<board.shape[1]-1:
                    # as many of the poster's pixels as one pixel of the photograph covers
                    n=max(1,min(6,int(px*40.)));r=g=b=0.
                    for yy in range(n):
                        for xx in range(n):a_=min(board.shape[0]-1,ii+yy);c_=min(board.shape[1]-1,jj+xx);r+=board[a_,c_,0];g+=board[a_,c_,1];b+=board[a_,c_,2]
                    r/=n*n;g/=n*n;b/=n*n
                lum=1-.20*sm(fbm(x*.9,y,z*.5+4,3),.45,.75)-.22*sm(.55-z,0.,.5)*noise(x*2.,3.,z*3.);r*=lum;g*=lum*.995;b*=lum*.97
            elif m==8: # seams, a tie every half metre, and folds
                al=x if abs(R[2,1])>=abs(R[2,0]) else y;e=z/2.-math.floor(z/2.);e=min(e,1-e)*2.;d=al/3.-math.floor(al/3.);d=min(d,1-d)*3.;w=.05;a=max(0.,min(1.,(w+px*.5-e)/px));c=max(0.,min(1.,(w+px*.5-d)/px));lum=1-.30*max(a,c)+.30*(fbm(x*.7,y*.7,z*.25,2)-.5);t=al*2-math.floor(al*2)
                if a>.4 and abs(t-.5)<.05:lum*=1.5
                r*=lum;g*=lum;b*=lum
            elif m==9:lum=1+.34*(noise(x*.9,y*.9,z*.5)-.5);d=sm(noise(x*4.,y*4.,z*4.),.74,.86);lum*=1-.10*d;r*=lum*(1+.10*d);g*=lum;b*=lum*(1-.08*d)
            elif m==10:lum=1+.38*(noise(x*1.3,y*1.3,z*6.)-.5);d=sm(noise(x*2.6+8,y*2.6,z*6.),.72,.86);lum*=1+.30*d;r*=lum;g*=lum;b*=lum*(1+.10*d) # plaster trodden into the boards
            L[i,j,0]*=r;L[i,j,1]*=g;L[i,j,2]*=b
_B=None
def board():
    """what hangs on the hoarding: 40 pixels a metre, in shares of the light its white boards return"""
    global _B
    if _B is None:
        import os;f='./hoard.npy';_B=np.load(f) if os.path.exists(f) else np.ones((2,2,3),'f4')
    return _B
def wear(L,Dt,Dw,mat,c,amount=1.):
    """mat: the class of every pixel; only where photograph and light model agree about the distance"""
    Z=np.where(np.isfinite(Dt)&(Dt<900),Dt,900.).astype('f4');ok=np.abs(Z-Dw)<.012*Z+.35;M=np.where(ok&(Z<800),mat,0).astype('u1')
    # hollows: further away than their surroundings, half a metre around
    near=np.where((M>0)&(M<=4),Z,np.nan);w=np.isfinite(near).astype('f4');v=np.nan_to_num(near).astype('f4');Q=np.zeros_like(Z)
    med=float(np.nanmedian(near)) if w.sum()>50 else 0
    if med:
        s=float(np.clip(.55*c.f/med,1.2,60));k=max(1,int(s/4));q=(max(2,Z.shape[1]//k),max(2,Z.shape[0]//k));a=cv2.resize(v*w,q,interpolation=cv2.INTER_AREA);e=cv2.resize(w,q,interpolation=cv2.INTER_AREA);a=cv2.GaussianBlur(a,(0,0),s/k);e=cv2.GaussianBlur(e,(0,0),s/k);a=cv2.resize(a/np.maximum(e,1e-3),Z.shape[::-1],interpolation=cv2.INTER_LINEAR);Q=np.clip((v-a)/.45,-1,1)*w
    V=veil(Z,M,c);V=np.minimum(V,.94*np.maximum(L[...,:3],0)).astype('f4');L[...,:3]-=V # the haze between the camera and the wall does not weather with it
    B=board();_wear(L,Z,Q.astype('f4'),M,c.p.astype('f8'),c.R.astype('f8'),float(c.f),float(c.cx),float(c.cy),B.astype('f4'),-88.,2.2,float(amount),np.array([1e6,0.,0.] if os.path.exists('./dust.on') else [-4.824,-57.730,.999]),*feet(),*walls())
    L[...,:3]+=V
    # the glare of the sun in a window reaches a pixel or two beyond the pane the light model knows
    gl=mat==13
    if gl.any():
        y,x=np.nonzero(gl);a,b,d,e=max(0,y.min()-3),y.max()+4,max(0,x.min()-3),x.max()+4;q=L[a:b,d:e];l=.25*q[...,0]+.65*q[...,1]+.10*q[...,2];h=(cv2.dilate(gl[a:b,d:e].astype('u1'),np.ones((5,5),'u1'))>0)&(l>.7);q[h]*=(.20/l[h])[:,None]
    return M # the dust round the carver lies in the scene itself since dust.py
_A=None
def veil(Z,M,c):
    """the light that the haze adds on the way to the camera: the very formula of the scene (mats.haze_group), 1/5200 m thick at the ground, thinner higher up, shining towards the sun"""
    global _A
    if _A is None:
        import json;J=json.load(open('./web/out/scene.json'));_A=np.array(J['air'],'f4'),float(J['beta'])
    A,be=_A;n=len(A);V=np.zeros(Z.shape+(3,),'f4');K=np.asarray(c.R,'f8');u=(np.arange(Z.shape[1])+.5-c.cx)/c.f
    for a in range(0,len(Z),200): # in strips, to spare the memory
        z=Z[a:a+200];v=(c.cy-np.arange(a,a+len(z))-.5)/c.f;r=(u[None,:,None]*K[0]+v[:,None,None]*K[1]+K[2]).astype('f4');l=np.sqrt((r*r).sum(-1));t=(np.arctan2(r[...,1],r[...,0])/(2*np.pi)%1)*n-.5;i=np.floor(t).astype(int);w=(t-i)[...,None];q=A[i%n]*(1-w)+A[(i+1)%n]*w
        f=1-np.exp(-z*l*np.exp(-np.maximum(c.p[2]+r[...,2]*z,0)/420.)*be);V[a:a+200]=q*np.where(M[a:a+200]>0,f,0)[...,None]
    return V
CLEAR=.55
def clear(L,Dt,c,n):
    """the haze slider of the photographer: seen from the air, the shaded church a few hundred metres away gives less light than the air before it. Half of that veil goes, up to 500 m; none from 1100 m on, so the far city keeps its depth"""
    if n[:4] not in('ring','city','aeri') or not CLEAR:return
    d=np.where(np.isfinite(Dt),Dt,1e9).astype('f4');t=np.clip((d-500)/600,0,1);k=(CLEAR*(1-t*t*(3-2*t)))[...,None];V=veil(Dt,(d<1e8).astype('u1'),c);V=np.minimum(V,.9*np.maximum(L[...,:3],0)).astype('f4');L[...,:3]-=V*k
_W=None
def walls():
    """how far the ground round the church is from the nearest wall, column or thing that stands on it, metres (wallfoot.py)"""
    global _W
    if _W is None:
        f='./web/wallfoot.npz'
        if os.path.exists(f):z=np.load(f);_W=(z['d'].astype('f4')/20.,float(z['x0']),float(z['y0']),float(z['s']))
        else:_W=(np.full((2,2),99.,'f4'),1e6,1e6,1.)
    return _W
_F=None
def feet():
    """how far every bit of ground round the carver is from the nearest thing that stands on it: a map with a pixel every 4 mm, and where it begins"""
    global _F
    if _F is None:
        from scipy.ndimage import distance_transform_edt
        D='./web/';x0,y0,w,h,s=-9.,-62.5,11.,8.5,.004;m=np.zeros((int(h/s),int(w/s)),'u1')
        for n,mat,lim in(('stone',('toolbox','hammerp','trowelp','stonenew','timber'),GROUND+.034),('crew',('felt','rubber'),GROUND+.05)):
            z=np.load(D+'b_%s.npz'%n);V,T=z['V'],z['T'];q=np.isin(z['M'][T[:,0]],mat);E=V[T[q]];q=(E[...,2].min(1)<lim)&(E[...,0].min(1)>x0)&(E[...,0].max(1)<x0+w)&(E[...,1].min(1)>y0)&(E[...,1].max(1)<y0+h);E=E[q]
            for a in np.round((E[...,:2]-[x0,y0])/s*16).astype('i4'):cv2.fillConvexPoly(m,a,1,cv2.LINE_8,4);cv2.polylines(m,[a],True,1,1,cv2.LINE_8,4)
        _F=(distance_transform_edt(m==0).astype('f4')*s,x0,y0,s);print('things on the ground round the carver cover',round(float(m.sum())*s*s,2),'square metres')
    return _F
