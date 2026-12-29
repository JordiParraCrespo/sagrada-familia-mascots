# what fills the middle of an Eixample block, one storey up: the tiled terraces of the first-floor flats, garage and workshop roofs,
# skylights, machines, washing, and here and there a garden or a pool. Its own random numbers, so that nothing else in a block changes
import math,numpy as np
import city2
from city2 import hx,WALL,PARTY,BRICK,AWN
G,Z=37.5,3.6
TERR=[hx(c)/.73 for c in('A2553A','B06A4A','9C5A42','B5764F','C08A66','B79A80','A89F92','BDB2A0')]
FLAT=[hx(c)/.73 for c in('B9B6AF','CFCBC1','8E8B86','6A6865','A9A296','7D8672','8F5A46','C2BDB2')]
SHEET=[hx(c)/.6 for c in('8F8D86','A7A49B','BDBBB3','7C7A74','8A6A54','6F7D74','9C9A95')]
CLOTH=[hx(c) for c in('F1EEE6','E9E6DD','5C7FA8','B8433A','D9C27A','2F3E55','EDEBE4','8FA9C4')]
def yard(A,seed,det):
    """returns the garden trees as (x, y, height)"""
    q=np.random.default_rng(70000+seed);R=q.random;U=q.uniform;T=[];big=det>1;pick=lambda L:L[int(R()*len(L))]
    white=[hx(c) for c in('E9E4D8','E2D9C6','D8C7A6','EFEBE2','C9AE88','DCCDB2')]
    def flat(m,x0,y0,x1,y1,z,c):A.quad(m,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),c)
    def slab(m,x0,y0,x1,y1,z0,z1,c):A.box(m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),0,c)
    def wall(x0,y0,x1,y1,z,h,c,th=.18):
        L=abs(x1-x0)+abs(y1-y0)
        if L<.4:return
        ax=abs(x1-x0)>abs(y1-y0);A.box('wall',((x0+x1)/2,(y0+y1)/2,z+h/2),(L+th if ax else th,th if ax else L+th,h),0,c)
        if big:A.box('cornice',((x0+x1)/2,(y0+y1)/2,z+h+.03),(L+th+.08 if ax else th+.12,th+.12 if ax else L+th+.08,.06),0,(.72,.58,.47) if R()<.35 else np.minimum(c*1.05,1))
    def leaves(x,y,z,s,n):
        if big:city2.clump(A,(x,y,z),min(s,.55),n,q)
    def skylight(cx,cy,z,L,W,ax,c=(.55,1.,0)):
        """glazed ridge over a shop floor"""
        a=np.array([L/2,0.] if ax else [0.,L/2]);n=np.array([0.,W/2] if ax else [-W/2,0.]);p=np.array([cx,cy]);slab('wall',cx-(L if ax else W)/2-.1,cy-(W if ax else L)/2-.1,cx+(L if ax else W)/2+.1,cy+(W if ax else L)/2+.1,z,z+.45,np.array([.8,.78,.73]));z=z+.46;r=W*.30
        for s in(-1,1):
            e=[(*(p-a*s+n*s),z),(*(p+a*s+n*s),z),(*(p+a*s),z+r),(*(p-a*s),z+r)];A.quad('win',*e[::-1],c)
            if big:
                for t in np.linspace(-1,1,max(3,int(L/1.1)+1)):o=p+a*t*s;u=a/(L/2)*.035*s;A.quad('plastic',*[(*(o+n*s-u),z+.02),(*(o-u),z+r+.02),(*(o+u),z+r+.02),(*(o+n*s+u),z+.02)],(.78,.78,.75))
        for s in(-1,1):b=p+a*s;A.quad('win',(*(b-n*s),z),(*(b+n*s),z),(*b,z+r),(*b,z+r),c)
    def machine(x,y,z,k=1.):
        w,d,h=1.05*k,.55*k,.95*k
        if R()<.5:w,d=d,w
        A.box('plastic',(x,y,z+h/2+.1),(w,d,h),0,np.array([.72,.71,.68])*(.8+.3*R()))
        if big:A.box('dark',(x,y,z+h/2+.12),(w*.72 if w>d else w+.02,d+.02 if w>d else d*.72,h*.66),0)
    def terrace(x0,y0,x1,y1,k,z):
        c=pick(TERR)*(.8+.35*R());w=pick(white)*(.85+.25*R());h=U(1.6,2.5);W,H=x1-x0,y1-y0
        if z>Z+.02:slab('wall',x0,y0,x1,y1,Z-.2,z-.01,w)
        flat('rooff',x0,y0,x1,y1,z+.012,c)
        for s,(a,b,e,f) in enumerate(((x0,y0,x1,y0),(x1,y0,x1,y1),(x0,y1,x1,y1),(x0,y0,x0,y1))):
            if s!=k and not(s==(k+1)%4 and R()<.5):wall(a+.1*(s==3)-.1*(s==1),b+.1*(s==0)-.1*(s==2),e+.1*(s==3)-.1*(s==1),f+.1*(s==0)-.1*(s==2),z,h if s!=(k+2)%4 else h*U(.55,1.),w)
        P=lambda m=.8:(U(x0+m,x1-m),U(y0+m,y1-m))
        if R()<.34: # awning or pergola on posts, near the house
            aw,ad=min(W-1.2,U(3,5)),min(H-1.2,U(2.4,3.6));x,y=((x0+x1)/2+U(-.5,.5),(y0+y1)/2);y=y0+ad/2+.3 if k==0 else y1-ad/2-.3 if k==2 else y;x=x1-aw/2-.3 if k==1 else x0+aw/2+.3 if k==3 else x;c2=pick(AWN) if R()<.6 else np.array([.78,.76,.70]);A.box('awning',(x,y,z+2.45),(aw,ad,.05),0,c2)
            if big:
                for sx in(-1,1):
                    for sy in(-1,1):A.box('iron',(x+sx*(aw/2-.08),y+sy*(ad/2-.08),z+1.22),(.06,.06,2.45),0)
        if R()<.28:x,y=P(1.4);s=(U(1.5,2.6),U(1.4,2.2),U(2.,2.4));A.box('wall',(x,y,z+s[2]/2),s,0,w*.95);A.box('sheet' if R()<.5 else 'rooff',(x,y,z+s[2]+.05),(s[0]+.25,s[1]+.25,.1),0,pick(SHEET) if R()<.5 else pick(TERR))
        if R()<.30 and min(W,H)>5:x,y=P(2.);skylight(x,y,z,U(2.,3.4),U(1.3,2.),R()<.5)
        if R()<.07 and min(W,H)>7:x,y=(x0+x1)/2,(y0+y1)/2;a,b=min(W-3,6.5)/2,min(H-3,3.6)/2;slab('concrete',x-a-.5,y-b-.5,x+a+.5,y+b+.5,z,z+.10,(1.25,1.2,1.1));flat('carp',x-a,y-b,x+a,y+b,z+.115,(.07,.36,.42));return
        if not big:return
        for _ in range(int(U(3,10))): # pots and hedges along the walls
            s=int(R()*4);t=R();x,y=((x0+.55+(W-1.1)*t,y0+.5),(x1-.5,y0+.55+(H-1.1)*t),(x0+.55+(W-1.1)*t,y1-.5),(x0+.5,y0+.55+(H-1.1)*t))[s];g=U(.3,.6);A.box('rooff',(x,y,z+g/2),(g,g,g),0,(1.25,.7,.48) if R()<.7 else (1.1,1.08,1.));leaves(x,y,z+g+.35,U(.35,.55),int(U(16,34)))
        if R()<.30:
            s=int(R()*4);L=(W if s%2==0 else H)-1.2
            for t in np.arange(0,L,.55):x,y=((x0+.6+t,y0+.45),(x1-.45,y0+.6+t),(x0+.6+t,y1-.45),(x0+.45,y0+.6+t))[s];leaves(x,y,z+.65,.55,18)
        if R()<.45:
            x,y=P(1.6);A.box('plastic',(x,y,z+.72),(.95,.95,.05),0,(.80,.79,.75));A.box('plastic',(x,y,z+.36),(.1,.1,.7),0,(.5,.5,.48))
            for a in range(4):A.box('plastic',(x+math.cos(a*math.pi/2)*.85,y+math.sin(a*math.pi/2)*.85,z+.42),(.45,.45,.06),0,(.80,.79,.75));A.box('plastic',(x+math.cos(a*math.pi/2)*1.05,y+math.sin(a*math.pi/2)*1.05,z+.62),(.45 if a%2 else .06,.06 if a%2 else .45,.45),0,(.80,.79,.75))
            if R()<.6:
                c2=pick(AWN) if R()<.5 else np.array([.85,.82,.74]);r=1.45;V=[(x+r*math.cos(a*math.pi/4),y+r*math.sin(a*math.pi/4),z+2.25) for a in range(8)]
                for a in range(8):A.quad('awning',V[a],V[(a+1)%8],(x,y,z+2.75),(x,y,z+2.75),c2*(.9+.1*(a%2)))
                A.box('iron',(x,y,z+1.3),(.05,.05,2.6),0)
        if R()<.42 and max(W,H)>5: # washing on the line
            x,y=P(1.5);ax=W>H;L=min(max(W,H)-2,U(3,5))/2;x=(x0+x1)/2 if ax else x;y=y if ax else (y0+y1)/2;d=lambda t:(x+t,y) if ax else (x,y+t)
            for s in(-1,1):A.box('iron',(*d(L*s),z+1.),(.05,.05,2.),0)
            t=-L+.2
            while t<L-.5:
                w_=U(.35,1.2);hh=U(.5,1.1)
                if R()<.8:a,b=d(t),d(min(t+w_,L));A.quad('awning',(*a,z+1.9-hh),(*b,z+1.9-hh),(*b,z+1.9),(*a,z+1.9),pick(CLOTH))
                t+=w_+.08
        for _ in range(int(U(0,3.2))):machine(*P(.6),z)
    def felt(x0,y0,x1,y1,h):
        """flat workshop roof with parapet, skylights, machines and ducts"""
        c=pick(FLAT)*(.8+.35*R());w=pick(white)*(.8+.25*R());z=Z+h;W,H=x1-x0,y1-y0;slab('wall',x0+.05,y0+.05,x1-.05,y1-.05,Z-.2,z,w);flat('rooff',x0,y0,x1,y1,z+.012,c)
        if big or min(W,H)>7:
            for a,b,e,f in((x0,y0,x1,y0),(x1,y0,x1,y1),(x0,y1,x1,y1),(x0,y0,x0,y1)):mx,my=(x0+x1)/2,(y0+y1)/2;i=.12;wall(a+(i if a<mx else -i),b+(i if b<my else -i),e+(i if e<mx else -i),f+(i if f<my else -i),z,U(.25,.6),w)
        ax=W>H;L,S=max(W,H),min(W,H);cx,cy=(x0+x1)/2,(y0+y1)/2;o=S*U(-.18,.18);m=R();at=lambda t,s:(cx+t,cy+s) if ax else (cx+s,cy+t)
        if big and R()<.6: # patches of newer felt and stains
            for _ in range(int(U(1,4))):a,b=U(1.5,L*.45),U(1.,S*.5);x,y=at(U(-L/2+a/2+.5,L/2-a/2-.5),U(-S/2+b/2+.4,S/2-b/2-.4));a,b=(a,b) if ax else (b,a);flat('rooff',x-a/2,y-b/2,x+a/2,y+b/2,z+.022+.004*R(),c*U(.72,1.18))
        if m<.45 and S>4: # a row of domes
            n=max(2,int(L/U(2.8,4.2)));r=U(.5,.8)
            for t in(np.arange(n)+.5)/n*(L-2)-(L-2)/2:
                x,y=at(t,o);slab('plastic',x-r,y-r,x+r,y+r,z,z+.3,(.72,.71,.67))
                if big:e=z+.31;V=[(x-r,y-r,e),(x+r,y-r,e),(x+r,y+r,e),(x-r,y+r,e)];[A.quad('win',V[a],V[(a+1)%4],(x,y,e+r*.45),(x,y,e+r*.45),(.75,.75,0)) for a in range(4)]
        elif m<.72 and S>4.5:skylight(*at(U(-.1,.1)*L,o),z,L*U(.35,.75),min(S*.45,U(1.6,2.8)),ax)
        for _ in range(int(U(0,5) if big else U(0,2.5))):x,y=at(U(-L/2+1,L/2-1),-math.copysign(U(.2,.36)*S,o));machine(x,y,z,U(1.,1.9))
        if R()<.45 and L>8: # duct
            a=U(3,L*.55);t=U(-L/2+1+a/2,L/2-1-a/2);s=-math.copysign(U(.12,.38)*S,o);x,y=at(t,s);A.box('galvp',(x,y,z+.55),(a,.55,.5) if ax else (.55,a,.5),0)
            if big:x,y=at(t+a/2,s);A.box('galvp',(x,y,z+.9),(.6,.6,1.6),0)
        if big:
            for _ in range(int(U(1,5))):x,y=at(U(-L/2+.6,L/2-.6),U(-S/2+.6,S/2-.6));A.box('galvp',(x,y,z+.45),(.16,.16,.9),0);A.box('galvp',(x,y,z+.95),(.3,.3,.1),0)
    def hall(x0,y0,x1,y1,h):
        """garage or workshop under corrugated gables"""
        W,H=x1-x0,y1-y0;ax=W>H if R()<.8 else W<=H;L,S=(W,H) if ax else (H,W);nb=max(1,int(round(S/U(6.5,11.5))));bw=S/nb;r=bw*U(.13,.24);c=pick(SHEET)*(.75+.4*R());w=pick(white)*(.75+.3*R()) if R()<.7 else BRICK[int(R()*4)]/.86;z=Z+h;slab('wall',x0+.12,y0+.12,x1-.12,y1-.12,Z-.2,z,w);cx,cy=(x0+x1)/2,(y0+y1)/2
        at=(lambda t,s,z_:(cx+t,cy+s,z_)) if ax else (lambda t,s,z_:(cx-s,cy+t,z_));l=L/2;strip=R()<.72;gap=U(3.2,5.5);sc=np.array([1.25,1.3,1.22])*U(.8,1.05)
        for b in range(nb):
            s0,s1=-S/2+b*bw,-S/2+(b+1)*bw;m=(s0+s1)/2
            for a_,b_,za,zb in((s0,m,z,z+r),(m,s1,z+r,z)):
                n=max(1,int(L/3.1)) if big else 1;e=np.linspace(-l,l,n+1)
                for i in range(n):k=U(.9,1.1) if big else 1.;A.quad('sheet',at(e[i],a_,za),at(e[i+1],a_,za),at(e[i+1],b_,zb),at(e[i],b_,zb),c*k) # single sheets have aged differently
                if strip:
                    for t in np.arange(-l+gap*.6,l-1.2,gap):f=.12;p_=lambda f:(a_+(b_-a_)*f,za+(zb-za)*f+.035);A.quad('sheet',at(t,*p_(f)),at(t+1.05,*p_(f)),at(t+1.05,*p_(1-f)),at(t,*p_(1-f)),sc)
            for t,o in((-l,1),(l,-1)):V=[at(t,s1,z),at(t,s0,z),at(t,m,z+r)];V=V if o>0 else [V[1],V[0],V[2]];A.quad('wall',V[0],V[1],V[2],V[2],w)
            x,y,_=at(0,m,0);A.box('sheet',(x,y,z+r+.03),(L+.1,.42,.07) if ax else (.42,L+.1,.07),0,c*1.12)
            if big:
                for _ in range(int(U(0,2.6))):x,y,_=at(U(-l+1,l-1),m,0);A.box('galvp',(x,y,z+r+.35),(.55,.55,.6),0);A.box('galvp',(x,y,z+r+.72),(.8,.8,.12),0)
        for a,b,e,f in((x0,y0,x1,y0),(x1,y0,x1,y1),(x0,y1,x1,y1),(x0,y0,x0,y1)):
            if R()<.55:wall(a,b,e,f,z-.3,U(.5,1.1)+.3,w)
    def garden(x0,y0,x1,y1,tall=True):
        W,H=x1-x0,y1-y0;w=pick(white)*(.85+.2*R());flat('soil' if R()<.75 else 'concrete',x0,y0,x1,y1,Z+.10,(1,1,1));wall(x0,y0,x1,y0,Z,1.5,w);wall(x0,y1,x1,y1,Z,1.5,w);wall(x0,y0,x0,y1,Z,1.5,w);wall(x1,y0,x1,y1,Z,1.5,w)
        if W>7 and H>7: # paths
            px,py=U(.3,.7)*W+x0,U(.3,.7)*H+y0;flat('concrete',px-.8,y0+.2,px+.8,y1-.2,Z+.13,(1.15,1.02,.84));flat('concrete',x0+.2,py-.8,x1-.2,py+.8,Z+.134,(1.15,1.02,.84))
            if W*H>300:a=U(2.2,3.6);A.quad('concrete',(px-a,py-a,Z+.138),(px+a,py-a,Z+.138),(px+a,py+a,Z+.138),(px-a,py+a,Z+.138),(1.15,1.02,.84))
        for _ in range(int(min(14,W*H/U(34,60)))):
            x,y=U(x0+1.2,x1-1.2),U(y0+1.2,y1-1.2)
            if all((x-a)**2+(y-b)**2>9 for a,b,_ in T):T.append((x,y,U(4.5,9.5)))
        if big:
            for _ in range(int(W*H/9)):leaves(U(x0+.6,x1-.6),U(y0+.6,y1-.6),Z+.5,U(.35,.55),int(U(12,24)))
            for t in np.arange(x0+.5,x1-.4,.6):leaves(t,y0+.55,Z+.8,.55,16);leaves(t,y1-.55,Z+.8,.55,16)
    D=[U(8.5,14.5) for _ in range(4)];ring=[]
    for k in range(4):
        lo,hi=(-G,G) if k%2==0 else (-G+D[0],G-D[2]);c=[lo]
        while c[-1]<hi-5:c.append(c[-1]+U(6.,12.))
        c=np.array(c);c=lo+(c-lo)*(hi-lo)/(c[-1]-lo)
        for a,b in zip(c[:-1],c[1:]):
            d=D[k]*(1. if R()<.7 else U(.72,1.));e=D[k]
            ring.append((k,)+((a,-G,b,-G+e),(G-e,a,G,b),(a,G-e,b,G),(-G,a,-G+e,b))[k])
    for k,x0,y0,x1,y1 in ring:
        t=R()
        if t<.62:terrace(x0,y0,x1,y1,k,Z+(0 if R()<.6 else U(.15,.7)))
        elif t<.80:felt(x0,y0,x1,y1,U(.25,1.1))
        elif t<.90:hall(x0,y0,x1,y1,U(.2,.8))
        else:garden(x0,y0,x1,y1)
    cells=[]
    def split(x0,y0,x1,y1,n=0):
        w,h=x1-x0,y1-y0
        if max(w,h)<14 or w*h<150 or (w*h<360 and R()<.45) or n>5:cells.append((x0,y0,x1,y1));return
        f=U(.34,.66)
        if w>h*U(.8,1.25):split(x0,y0,x0+w*f,y1,n+1);split(x0+w*f,y0,x1,y1,n+1)
        else:split(x0,y0,x1,y0+h*f,n+1);split(x0,y0+h*f,x1,y1,n+1)
    C=(-G+D[3],-G+D[0],G-D[1],G-D[2]);m=R()
    if m<.24: # one large garden between two rows of roofs
        f=U(.2,.34);w=C[2]-C[0];split(C[0],C[1],C[0]+w*f,C[3]);garden(C[0]+w*f,C[1],C[2],C[3])
    else:split(*C)
    for x0,y0,x1,y1 in cells:
        t=R();h=U(.4,2.6)
        if t<.42:hall(x0,y0,x1,y1,h)
        elif t<.82:felt(x0,y0,x1,y1,h)
        elif t<.91:garden(x0,y0,x1,y1)
        else:terrace(x0,y0,x1,y1,int(R()*4),Z+U(0,1.))
    return T
