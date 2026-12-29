"""what people hang on their house fronts: shop names, painted shutters, front doors, machines for cool air, washing, plants, blinds over the rail, cables, downpipes, letting signs.
The fronts are read from the generator of the houses itself (same random numbers), so that every piece sits where it belongs.  fronts(name,seed) ; dress(...) ; facelife.put() / facelife.gone() in the scene"""
import math,sys,numpy as np
sys.path.insert(0,'.')
from rooflife import Kit,hx,CLOTH,POT
D_='./'
def fronts(name,seed,det=2):
    """every house front of a block: its place, its windows, shops, sign boards, balconies"""
    import city2;L=[];cur=[None];A0,F0,Y0=city2.Acc,city2.facade,city2.yard
    class Rec(A0):
        def __init__(s):0
        def quad(s,m,a,b,c,d,col=(1,1,1)):
            if cur[0] is not None:cur[0]['q'].append((m,np.array([a,b,c,d],float),np.array(col,float)*np.ones(3)))
        def box(s,m,c,sz,yaw=0.,col=(1,1,1)):
            if cur[0] is not None:cur[0]['b'].append((m,np.array(c,float),sz,np.array(col,float)*np.ones(3)))
        def flush(s):0
    def fac(A,p,q,z0,fl,fh,st,col,r,det,rear=False,shop=True):
        p=np.array(p,float);q=np.array(q,float);w=np.linalg.norm(q-p);u=(q-p)/w;F=dict(p=p,u=u,n=np.array([u[1],-u[0]]),w=w,z0=z0,fl=fl,fh=fh,st=str(st),col=np.array(col,float),rear=rear,shop=shop,q=[],b=[]);cur[0]=F
        H=F0(A,p,q,z0,fl,fh,st,col,r,det,rear,shop);cur[0]=None;F['H']=H;L.append(F);return H
    try:city2.Acc,city2.facade,city2.yard=Rec,fac,(lambda *a:None);city2.block(name,seed,det)
    finally:city2.Acc,city2.facade,city2.yard=A0,F0,Y0
    for F in L:
        s=lambda P:(P[...,:2]-F['p'])@F['u'];d=lambda P:(P[...,:2]-F['p'])@F['n'];z0=F['z0'];F.update(win=[],shut=[],glass=[],sign=[],awn=[],band=[],blind=[])
        for m,P,c in F['q']:
            S,Dd,Z=s(P),d(P),P[:,2];e=(S.min(),S.max(),Z.min(),Z.max())
            if m=='win' and abs(Dd.mean()+.30)<.02:F['win'].append(e)
            elif m=='win' and abs(Dd.mean()+.40)<.02 and F['shop']:F['glass'].append(e)
            elif m=='win' and F['st'] in 'BR' and Dd.mean()>.9:F['glazed']=True
            elif m=='shutter' and abs(Dd.mean()+.12)<.01 and e[2]<z0+.1:F['shut'].append(e)
            elif m=='shutter' and Dd.mean()<0:F['blind'].append(e)
            elif m=='awning':F['awn'].append(e)
        for m,c,sz,col in F['b']:
            if m=='plastic' and abs(sz[2]-.75)<1e-6 and abs(sz[1]-.12)<1e-6:x=s(c);F['sign'].append((x-sz[0]/2,x+sz[0]/2,c[2]))
            if m=='cornice' and abs(sz[2]-.22)<1e-6 and sz[1] in(1.35,1.1):F['band'].append((c[2]+.02,sz[1],sz[0]))
        F['rails']=any(m=='iron' for m,*_ in F['b']);del F['q'],F['b']
    return L
class Tex:
    """pieces that carry a picture: corners and where they lie in it"""
    def __init__(s):s.P={k:[] for k in('signs','tags','doors','shops')};s.U={k:[] for k in s.P}
    def put(s,k,a,b,c,d,box,flip=False):x0,y0,x1,y1=box;s.P[k].append((a,b,c,d));s.U[k].append(((x1,y0),(x0,y0),(x0,y1),(x1,y1)) if flip else ((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
SH=lambda i:((i%4)/4+.0008,1-(i//4+1)*352/2048+.0008,(i%4+1)/4-.0008,1-(i//4)*352/2048-.0008)
FIT=[0,1,2,3,4,5,6,7,8,19,15,10,3,12,5,15,17,13,17,19,9,5,6,8,19,1,6,6,5,17,16,13,14,16,13,8,2,5,18,3,0,15] # which window goes with which name
SG=lambda i:((i%3)*682/2048+.0008,1-((i//3+1)*126-1)/2048,((i%3)*682+681)/2048,1-((i//3)*126+1)/2048);BD=lambda i:((i*256+3)/2048,1-(1790+251)/2048,(i*256+253)/2048,1-(1790+3)/2048);TG=lambda i:((i%4)/4+.002,1-(i//4+1)/4+.004,(i%4+1)/4-.002,1-(i//4)/4-.004);SC=lambda i:(i/8+.002,.004,(i+1)/8-.002,.246);DR=lambda i:(i/4+.002,.004,(i+1)/4-.002,.996)
def dress(F,g,K,X,deck,cross):
    R,U=g.random,g.uniform;p,u,n=F['p'],F['u'],F['n'];yaw=math.atan2(u[1],u[0]);P=lambda s,z,d=0.:(p[0]+u[0]*s+n[0]*d,p[1]+u[1]*s+n[1]*d,z);st,rear,z0,fh,w=F['st'],F['rear'],F['z0'],F['fh'],F['w'];one=(1,1,1);pick=lambda L:L[int(R()*len(L))];col=F['col'];zt=z0+3.55
    box=lambda m,s,z,d,sz,c:K.box(m,P(s,z,d),sz,yaw,c)
    def machine(s,z,d,up=None): # the part of a cooling machine that hangs outside: fan behind its grille, brackets, a pipe
        c=np.array([.70,.69,.64])*U(.72,1.08);W=U(.76,.88);h=U(.52,.62);box('plastic',s,z,d,(W,.29,h),c);t=np.arange(12)*math.pi/6;r=.205;e=[P(s-W*.13+r*math.cos(a),z+r*math.sin(a),d+.149) for a in t]
        for i in(1,3,5,7,9):K.quad('iron',e[0],e[i],e[i+1],e[(i+2)%12],one)
        for q in(-.3,.3):box('iron',s+q*W/.8,z-h/2-.02,d-.02,(.04,.34,.04),one)
        if up:box('plastic',s+W/2+.05,(z+up)/2,.05,(.055,.055,abs(up-z)),(.74,.73,.69))
    def cloth(s0,s1,ztop,d,hang,sw=0.):
        x=s0
        while x<s1-.25:
            ww=min(U(.28,1.05),s1-x);h=hang*U(.55,1.)
            if R()<.8:k=pick(CLOTH)*U(.8,1.);e=U(-.04,.04);K.quad('awning',P(x,ztop-h,d+e+sw),P(x+ww,ztop-h*U(.9,1.),d+U(-.04,.04)+sw),P(x+ww,ztop,d),P(x,ztop,d),k)
            x+=ww+U(.03,.25)
    def pot(s,z,d,big=1.):h=U(.18,.30)*big;box('rooff',s,z+h/2,d,(U(.2,.32)*big,.22*big,h),POT*U(.75,1.2));K.leaves(P(s,z+h+U(.05,.22)*big,d+.04),U(.16,.36)*big,10,g)
    busy=lambda s,z:any(a-.2<s<b+.2 and c-.2<z<e+.2 for a,b,c,e in F['awn'])
    for a0,a1,s0,s1 in F['win']:
        x=(a0+a1)/2;ww=a1-a0;j=int((s0-z0)//fh)
        if st=='A':
            zf=s0-.12;bw=ww+.95;q=R()
            if q<.13:machine(a1+.875,s1-U(.25,.55),.19,s1+.1)
            elif q<.19:machine(x+(bw/2-.52)*(1 if R()<.5 else -1),zf+.40,.36)
            if R()<.24: # pots on the floor of the balcony or on its rail
                for _ in range(int(g.integers(1,5))):
                    if R()<.6:pot(x+U(-.5,.5)*(bw-.4),zf+.10,U(.50,.66))
                    else:pot(x+U(-.5,.5)*(bw-.4),zf+.86,.90,.85)
            r=R()
            if r<.10 and not busy(x,s1): # a slatted blind that hangs out over the rail
                c=hx(('4E6B3F','6E5236','8A7A55','3F5B44')[int(R()*4)])*U(.8,1.1);K.quad('shutter',P(a0-.04,zf+1.16,.80),P(a1+.04,zf+1.16,.80),P(a1+.04,s1,.07),P(a0-.04,s1,.07),c);K.quad('shutter',P(a0-.04,zf+U(.35,.8),.85),P(a1+.04,zf+U(.35,.8),.85),P(a1+.04,zf+1.17,.81),P(a0-.04,zf+1.17,.81),c)
            elif r<.17:cloth(x-bw/2+.1,x+bw/2-.1,zf+1.12,.83,.85)
            elif r<.195:e=P(x-.42,zf+.35,.845),P(x+.42,zf+.35,.845),P(x+.42,zf+1.02,.845),P(x-.42,zf+1.02,.845);X.put('signs',*e,BD(5 if R()<.55 else 6))
        elif st=='C':
            if R()<.16:machine(x+U(-.5,.5)*(ww-1.),s0-.44,.20,s0-.05)
        elif not F['band']: # rear walls without balconies: machines and washing lines under the windows
            q=R()
            if q<.26:machine(x+U(-.3,.3)*ww,s0-.46,.20,s0)
            elif q<.62 and s0>z0+3:
                for d in(.32,.50):K.quad('iron',P(a0-.35,s0-.17,d),P(a1+.35,s0-.17,d),P(a1+.35,s0-.155,d),P(a0-.35,s0-.155,d),one)
                for e in(a0-.35,a1+.35):box('iron',e,s0-.17,.28,(.03,.55,.03),one)
                cloth(a0-.3,a1+.3,s0-.17,.50 if R()<.6 else .32,.95)
    for zf,dep,bwid in F['band']:
        k0=(w-bwid)/2;x=k0+U(.4,2.)
        while x<w-k0-1.:
            q=R();rail=F['rails'] and not F.get('glazed')
            if q<.15:machine(x+.5,zf+.42,.24)
            elif q<.24 and not busy(x+.5,zf+2.2) and not F.get('glazed'):machine(x+.5,zf+2.32,.20)
            elif q<.42 and not F.get('glazed'):
                for _ in range(int(g.integers(1,5))):pot(x+U(0,1.6),zf+.10 if rail or R()<.4 else zf+1.0,dep-U(.18,.34),U(.9,1.35))
            elif q<(.58 if rear else .50) and not F.get('glazed'):cloth(x,min(x+U(1.2,2.8),w-k0),zf+(1.12 if rail else 1.02),dep+.0,.95)
            elif q<.62 and rail and R()<.25:e=P(x,zf+.32,dep-.015),P(x+.95,zf+.32,dep-.015),P(x+.95,zf+.98,dep-.015),P(x,zf+.98,dep-.015);X.put('signs',*e,BD(5 if R()<.55 else 6))
            x+=U(1.6,3.6)
    # downpipe and cables
    pc=col*U(.55,1.) if R()<.6 else np.array([.42,.42,.41]);box('plastic',.17 if R()<.5 else w-.17,(z0+(4.1 if F['shop'] else .2)+F['H']-.6)/2,.08,(.10,.10,F['H']-.6-z0-(4.1 if F['shop'] else .2)),pc)
    def cable(z,d,thick=.026):
        x=.0;Z=z
        while x<w-.3:
            L=min(U(2.2,3.6),w-x);sg=U(.02,.09);Q=[(x+L*t,Z-sg*4*t*(1-t)) for t in(0,.5,1.)]
            for a,b in zip(Q[:-1],Q[1:]):K.quad('iron',P(a[0],a[1],d),P(b[0],b[1],d),P(b[0],b[1]+thick,d),P(a[0],a[1]+thick,d),one)
            x+=L
    if F['shop'] and not rear:
        z1=z0+fh+.6
        for k in range(int(g.integers(1,4))):cable(z1-.34-.06*k-U(0,.03),.05+.012*k)
        if st!='B' and R()<.7:cable(z0+int(g.integers(2,F['fl']))*fh+.6-.30,.05)
        if R()<.6:x=U(.4,w-.4);box('iron',x,(z1+min(F['H']-1,z1+fh*g.integers(1,5)))/2,.03,(.03,.03,min(F['H']-1,z1+fh*3)-z1),one)
    elif rear:
        for k in range(int(g.integers(0,3))):x=U(.5,w-.5);box('plastic',x,(z0+3.6+F['H'])/2,.07,(.09,.09,max(1.,F['H']-z0-4.2)),np.array([.55,.54,.50])*U(.6,1.2))
    if rear or not F['shop']:return
    # the street floor
    full=[(a,b) for a,b,_,_ in F['glass']]+[(a,b) for a,b,_,_ in F['shut']];dr=[(a,b) for a,b,_,_ in F['glass'] if not any(c<b and e>a and f<zt for c,e,f,h in F['awn'])] or [(a,b) for a,b,_,_ in F['glass']];dd=dr[int(R()*len(dr))] if dr and b_(dr) else None
    if dd: # the way into the house: a stone frame, a door of two wings, bells beside it
        a=dd[0];t=np.minimum(col*1.08,1.) if R()<.6 else hx('B8AE9C');i=int(R()*4);wd=1.36
        for x0,x1,q0,q1 in((a-.02,a+.30,z0,zt),(a+.30+wd,a+.60+wd,z0,zt),(a+.30,a+.30+wd,z0+2.82,zt)):K.quad('wall',P(x0,q0,.05),P(x1,q0,.05),P(x1,q1,.05),P(x0,q1,.05),t)
        for x0,q in((a+.30,1),(a+.30+wd,-1)):K.quad('wall',P(x0,z0,.05 if q>0 else -.22),P(x0,z0,-.22 if q>0 else .05),P(x0,z0+2.82,-.22 if q>0 else .05),P(x0,z0+2.82,.05 if q>0 else -.22),t*.9)
        x1=a+.60+wd;K.quad('wall',P(x1,z0,.05),P(x1,z0,-.40),P(x1,zt,-.40),P(x1,zt,.05),t*.9);K.quad('wall',P(a+.30,z0+2.82,-.22),P(a+.30+wd,z0+2.82,-.22),P(a+.30+wd,z0+2.82,.05),P(a+.30,z0+2.82,.05),t*.8)
        X.put('doors',P(a+.30,z0+.02,-.20),P(a+.30+wd,z0+.02,-.20),P(a+.30+wd,z0+2.82,-.20),P(a+.30,z0+2.82,-.20),DR(i));box('plastic',a+.45+wd,z0+1.45,.06,(.13,.03,.24),(.55,.53,.48));box('cornice',a+.30+wd/2,z0+.06,.10,(wd+.5,.40,.12),t)
    for a,b,z in F['sign']:
        gl=any(abs(a-q)<.05 for q,*_ in F['glass'])
        if dd and abs(a-dd[0])<.5:a=dd[0]+2.02
        if b-a<1.0:continue
        i=deck.pop() if deck else int(R()*42)
        if gl:X.put('shops',P(a+.02,z0+.03,-.36),P(b-.02,z0+.03,-.36),P(b-.02,zt-.78,-.36),P(a+.02,zt-.78,-.36),SH(FIT[i] if R()<.9 else int(R()*20)))
        if b-a>1.4 and R()<.92:
            X.put('signs',P(a+.01,z-.372,-.034),P(b-.01,z-.372,-.034),P(b-.01,z+.372,-.034),P(a+.01,z+.372,-.034),SG(i))
            if i==0:cross.append((P(b+.33,z+.75,.78),yaw)) # the green cross of the chemist
            elif R()<.34: # a sign that stands out from the wall
                k={2:0,3:1,12:2,37:3,17:4,8:7}.get(i,(0,1,2,3)[int(R()*4)] if i in(1,28,36) else None)
                if k is not None:
                    s=b+.30;e=[(.18,z+.42),(.84,z+.42),(.84,z+1.08),(.18,z+1.08)]
                    for o,fl in((-.05,False),(.05,True)):q=[P(s+o,y,d) for d,y in e];X.put('signs',*(q if not fl else (q[1],q[0],q[3],q[2])),BD(k))
                    for q in((e[0],e[1]),(e[1],e[2]),(e[2],e[3])):(d0,y0),(d1,y1)=q;K.quad('iron',P(s-.05,y0,d0),P(s+.05,y0,d0),P(s+.05,y1,d1),P(s-.05,y1,d1),one)
    for a,b,_,_ in F['shut']:
        if R()<.72:
            L=min(b-a-.1,U(2.6,3.9));h=L*.5;s=a+.05+R()*(b-a-.1-L);z=z0+U(.12,.7);X.put('tags',P(s,z,-.112),P(s+L,z,-.112),P(s+L,z+h,-.112),P(s,z+h,-.112),TG(int(R()*12)))
        for _ in range(int(g.integers(0,4))):L=U(.5,1.);s=U(a,b-L);z=z0+U(.5,1.7);X.put('tags',P(s,z,-.108),P(s+L,z,-.108),P(s+L,z+L,-.108),P(s,z+L,-.108),SC(int(R()*8)))
    ns=max(1,int(round(w/4.6)));ps=w/ns
    for k in range(ns+1): # piers: scribbles, posters, the grey boxes of the power company
        s=min(max(k*ps,.36),w-.36);q=R()
        if q<.30:L=U(.4,.62);z=z0+U(.7,1.6);X.put('tags',P(s-L/2,z,.012),P(s+L/2,z,.012),P(s+L/2,z+L,.012),P(s-L/2,z+L,.012),SC(int(R()*8)))
        elif q<.44:box('plastic',s,z0+U(1.,1.5),.07,(.42,.16,.62),np.array([.42,.43,.42])*U(.7,1.2))
        elif q<.56:
            for m_ in range(int(g.integers(1,4))):a=s+U(-.3,-.05);z=z0+U(.9,1.7);h=U(.35,.55);K.quad('awning',P(a,z,.014+.002*m_),P(a+h*.7,z,.014+.002*m_),P(a+h*.7,z+h,.014+.002*m_),P(a,z+h,.014+.002*m_),pick([hx('E9E4D6'),hx('D8C33A'),hx('B8433A'),hx('7FA3C4'),hx('E7E7E2')])*U(.7,1.))
def b_(x):return len(x)>0
def block(name,seed):
    L=fronts(name,seed);g=np.random.default_rng(9100+seed);K=Kit();X=Tex();cross=[];deck=[]
    for F in L:
        if len(deck)<6:deck=[int(i) for i in g.permutation(42)]+deck
        dress(F,g,K,X,deck,cross)
    return L,K,X,cross
def gone():
    import bpy;n=0
    for o in [o for o in bpy.data.objects if o.name.startswith('facex|')]:
        me=o.data;bpy.data.objects.remove(o)
        if not me.users:bpy.data.meshes.remove(me)
        n+=1
    return n
def put(names=range(7)):
    import bpy,mats
    from mats import mk,reg
    print('removed',gone())
    def pic(g,f):
        u=g.n('ShaderNodeUVMap').outputs[0];t=g.n('ShaderNodeTexImage',{0:u},extension='CLIP');im=bpy.data.images.load(D_+'facetex/%s.png'%f,check_existing=True);im.reload();t.image=im;return t
    for m in [m for m in bpy.data.materials if m.name in('facesigns','facedoors','faceshops','facetags','facecross') and not m.users]:bpy.data.materials.remove(m)
    if 1:
        @reg('facesigns')
        def _(g,n):g.set(Base_Color=pic(g,'signs').outputs[0],Roughness=.42)
        @reg('facedoors')
        def _(g,n):g.set(Base_Color=pic(g,'doors').outputs[0],Roughness=.36)
        @reg('faceshops')
        def _(g,n):
            P=g.pos();g.set(Base_Color=pic(g,'shops').outputs[0],Roughness=.045,Normal=g.bump(g.mul(g.noise(P,1.1,2),.010),1.,1.));g.b.inputs['Specular IOR Level'].default_value=.75
        @reg('facetags')
        def _(g,n):
            t=pic(g,'tags');g.set(Base_Color=t.outputs[0],Roughness=.45);tr=g.n('ShaderNodeBsdfTransparent').outputs[0];mats.surf(g,g.n('ShaderNodeMixShader',{0:t.outputs[1],1:tr,2:g.b.outputs[0]}).outputs[0])
        @reg('facecross')
        def _(g,n):g.set(Base_Color=(.01,.20,.05,1),Roughness=.4,Emission_Color=(.02,1.,.22,1),Emission_Strength=1.1)
    tot=0
    for i in names:
        c=bpy.data.collections.get('_src_blkN%d'%i)
        if not c:print('no block',i);continue
        L,K,X,cross=block('blkN%d'%i,100+i);M=[]
        for m,(Q,C) in K.q.items():
            P=np.array(Q,'f8');k=len(P);e1=np.linalg.norm(P[:,1]-P[:,0],axis=1);e2=np.linalg.norm(P[:,3]-P[:,0],axis=1);z=0*e1;uv=np.stack([np.stack([z,z],1),np.stack([e1,z],1),np.stack([e1,e2],1),np.stack([z,e2],1)],1);uv+=np.random.default_rng(3).random((k,1,2))*(0 if m=='shutter' else 5);M.append((m,P,uv,np.array(C,'f8')))
        for m in X.P:
            if X.P[m]:M.append(('face'+m,np.array(X.P[m],'f8'),np.array(X.U[m],'f8'),np.ones((len(X.P[m]),3))))
        if cross:
            Q=Kit()
            for q,y in cross:Q.box('x',q,(.14,1.,.32),y,(1,1,1));Q.box('x',q,(.145,.32,1.),y,(1,1,1))
            P=np.array(Q.q['x'][0],'f8');M.append(('facecross',P,np.zeros((len(P),4,2)),np.ones((len(P),3))))
        t=0
        for m,P,uv,C in M:
            k=len(P);T=(np.arange(k)[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3);o=mk('facex|blkN%d|%s'%(i,m),P.reshape(-1,3),T,uv[:,[0,1,2,0,2,3]].reshape(-1,2),np.repeat(C,4,0),m,0,None,40)
            if not isinstance(o,bpy.types.Object):o=bpy.data.objects.new('facex|blkN%d|%s'%(i,m),o)
            for l in list(o.users_collection):l.objects.unlink(o)
            c.objects.link(o);t+=len(T)
        tot+=t;print('blkN%d'%i,'fronts',len(L),'signs',len(X.P['signs']),'paint',len(X.P['tags']),'doors',len(X.P['doors']),'chemists',len(cross),'triangles',t,flush=True)
    print('fronts dressed:',tot,'triangles')
if __name__=='__main__':
    for i in range(7):
        L,K,X,c=block('blkN%d'%i,100+i);print('blkN%d'%i,len(L),{k:len(v) for k,v in X.P.items()},'crosses',len(c),{m:len(q[0]) for m,q in K.q.items()})
