"""fifth round of corrections, after the second outside review: helmets with crisp ribs, a hard brim and stickers; paint on steel that chips, streaks and rusts the way it does
outside (from a scanned plate); nets that hide what is behind them; the bronze doors readable in their porch; a rolled beam with fillets, plates, bolts and stencilled marks;
sleeves and pins where the sections of the crane masts meet.  put() in the renderer's scene"""
import math,os,json,numpy as np
D_='./';pi=math.pi
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
# ------------------------------------------------------------------ the helmet
def hat(n=432,m=136,raise_=0.,e=.026):
    """the shell of the page's helmet, drawn finer: the same dome and brim, but ribs with edges, a gutter above the brim, a rolled lip"""
    from scipy.interpolate import RectBivariateSpline
    h=np.load(D_+'hat_new.npy').astype('f8').reshape(-1,3);N,M_=220,70;o=h[:N*M_].reshape(N,M_,3);i=h[N*M_:].reshape(N,M_,3);thick=np.linalg.norm(o-i,axis=2).mean()
    a=np.arange(-6,N+6);w=np.concatenate([o[-6:],o,o[:6]]);t=np.arange(M_);u=np.linspace(0,1,4001);w_=1+1.6*np.abs(np.sin(2*pi*u))**3;cu=np.concatenate([[0],np.cumsum((w_[1:]+w_[:-1])/2)]);A=np.interp(np.arange(n)/n,cu/cu[-1],u)*N # denser where the ribs run across the ring
    # denser towards the brim, where the shape turns quickly
    T=np.concatenate([np.linspace(0,14,int(m*.40),endpoint=False),np.linspace(14,M_-1,m-int(m*.40))]);G=np.stack([RectBivariateSpline(a,t,w[...,k],kx=3,ky=3,s=0)(A,T) for k in range(3)],-1)
    def nrm(G):
        du=np.roll(G,-1,0)-np.roll(G,1,0);dv=np.gradient(G,axis=1);q=np.cross(du,dv);q/=np.linalg.norm(q,axis=2,keepdims=True)+1e-9;return q*np.sign((q*(G-[0,0,.6])).sum(2,keepdims=True)+1e-9)
    # the old ribs are soft swellings: smooth the shell across them and set new ones
    x,y,z=G[...,0],G[...,1],G[...,2];zz=ss(.62,1.05,z);S=G.copy()
    from scipy.ndimage import gaussian_filter1d
    R=np.linalg.norm(G-[0,0,.2],axis=2);d=(G-[0,0,.2])/R[...,None];Rs=gaussian_filter1d(R,n*.034,axis=0,mode='wrap');Rs=gaussian_filter1d(Rs,2.0,axis=1,mode='nearest');k=zz[...,None];S=[0,0,.2]+d*(R+(Rs-R)*zz)[...,None];Nn=nrm(S);x=S[...,0];z=S[...,2]
    rib=lambda c,w,h:h/(1+np.exp((np.abs(np.abs(x)-c)-w)/e));end=ss(.70,1.02,z) # ribs rise out of the shell above the brim
    H=(rib(0.,.40,.115)+rib(1.10,.135,.075)+rib(1.72,.10,.055)*ss(1.15,1.4,z))*end;H-=.020*np.exp(-((np.abs(x)-.40-.05)/.030)**2)*end # a fine groove along the middle rib
    S=S+Nn*H[...,None]
    # slots for air, three on either side, high up
    x,y,z=S[...,0],S[...,1],S[...,2]
    for c in(-.55,0.,.55):S-=Nn*(.060*ss(1.25,.75,np.sqrt(((y-c)/.17)**8+((z-1.92)/.055)**8)**.25)*(np.abs(x)>1.25))[...,None]
    # the brim: a lip that is rolled downwards, and a gutter where it meets the shell
    r=np.hypot(S[...,0],S[...,1]);Tn=np.broadcast_to(T/(M_-1),r.shape);S[...,2]-=.045*np.exp(-((Tn-.150)/.016)**2);S[...,2]+=.022*np.exp(-((Tn-.045)/.012)**2)
    Nn=nrm(S);q=4;iu=np.arange(0,n,q);iv=np.unique(np.r_[np.arange(0,m,q),m-1]);inn=(S-Nn*thick*.75)[iu][:,iv];nu,nv=len(iu),len(iv);V=np.vstack([S.reshape(-1,3),inn.reshape(-1,3)]);V[:,2]+=raise_ # the inside is hardly ever seen: a quarter of the points each way
    def grid(n,m,o,turn):
        I=np.arange(n*m).reshape(n,m)+o;J=np.vstack([I,I[:1]]);a,b,c,d=J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:];F=np.vstack([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);return F[:,::-1] if turn else F
    k=n*m;R=[] # the rim: from the fine edge to the coarse one
    for i in range(n):
        a,b=i*m,((i+1)%n)*m;g=k+(i//q)*nv;R.append((a,g,b))
        if (i+1)%q==0:R.append((b,g,k+((i//q+1)%nu)*nv))
    F=np.vstack([grid(n,m,0,False),grid(nu,nv,k,True),np.array(R)]);return V,F
def stickers():
    """emblem for the front; sixteen numbers; a name on tape: three small pictures with a transparent ground"""
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    B='/usr/share/fonts/truetype/';f=lambda n,s:ImageFont.truetype(B+n,s);r=np.random.default_rng(3)
    def worn(im,seed,scr=16,k=1.): # a sticker that has been knocked about: rubbed through at the rim, a few scratches, one torn corner; the rest is whole
        from scipy.ndimage import gaussian_filter as gf
        q=np.random.default_rng(seed);A=np.asarray(im).astype(float);h,w=A.shape[:2];nz=lambda s:(lambda n:n/n.std())(gf(q.normal(size=(h,w)),s));al=A[...,3]/255;f,m,g=nz(1.6),nz(7.),nz(46.);ed=gf(al,7.);al*=~((ed<.80)&(m*.8+f*.4+g*.5>.95));al*=(m*.7+g*1.35+f*.25<3.05)
        L=Image.new('L',(w,h),0);d=ImageDraw.Draw(L)
        for _ in range(scr):
            x,y=q.uniform(0,w),q.uniform(0,h);a=q.normal(.5,.5);l=q.uniform(.05,.28)*min(w,h)*2;p=[(x+l*t*math.cos(a+.25*t),y+l*t*math.sin(a+.25*t)) for t in np.linspace(0,1,9)];d.line(p,fill=int(q.uniform(120,255)),width=int(q.integers(1,4)))
        al*=1-np.asarray(L)/255.*(f>-.35);A[...,3]=al*255;A[...,:3]*=(1-.045*np.clip(g,-1,2.2)-.02*np.clip(m,-1,2))[...,None];return Image.fromarray(A.clip(0,255).astype('u1'))
    S=1024;im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((12,12,S-12,S-12),fill=(240,238,230,255));d.ellipse((40,40,S-40,S-40),outline=(24,62,116,255),width=26);d.ellipse((168,168,S-168,S-168),outline=(24,62,116,255),width=8)
    for x,h,w in((300,300,44),(396,420,52),(512,560,64),(628,420,52),(724,300,44)): # five spires
        y0=720;d.polygon([(x-w,y0),(x-w*.72,y0-h*.62),(x,y0-h),(x+w*.72,y0-h*.62),(x+w,y0)],fill=(24,62,116,255));d.rectangle((x-5,y0-h-34,x+5,y0-h),fill=(24,62,116,255));d.rectangle((x-17,y0-h-24,x+17,y0-h-14),fill=(24,62,116,255))
        for k in range(3):d.ellipse((x-7,y0-h*(.22+.17*k)-12,x+7,y0-h*(.22+.17*k)+12),fill=(240,238,230,255))
    d.rectangle((236,720,788,752),fill=(24,62,116,255))
    def round_(txt,R,a0,a1,size):
        F=f('dejavu/DejaVuSans-Bold.ttf',size);n=len(txt)
        for i,c in enumerate(txt):
            a=math.radians(a0+(a1-a0)*i/(n-1));g=Image.new('RGBA',(160,160),(0,0,0,0));ImageDraw.Draw(g).text((80,80),c,font=F,fill=(24,62,116,255),anchor='mm');g=g.rotate(-math.degrees(a),resample=Image.BICUBIC);im.alpha_composite(g,(int(S/2+R*math.sin(a)-80),int(S/2-R*math.cos(a)-80)))
    round_('TALLER DE PEDRA',404,-78,78,78)
    F=f('dejavu/DejaVuSans-Bold.ttf',74);d.text((S/2,868),'BARCELONA',font=f('dejavu/DejaVuSans-Bold.ttf',62),fill=(24,62,116,255),anchor='mm');worn(im,1).save(D_+'hat_logo.png')
    C=256;im=Image.new('RGBA',(4*C,4*C),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(16):
        x,y=(i%4)*C,(i//4)*C;d.rounded_rectangle((x+14,y+44,x+C-14,y+C-44),18,fill=(236,234,226,255) if i%3 else (247,214,60,255));d.text((x+C/2,y+C/2+2),'%02d'%[7,12,23,31,4,18,42,56,9,27,35,61,15,48,3,72][i],font=f('dejavu/DejaVuSans-Bold.ttf',118),fill=(22,22,24,255),anchor='mm')
    worn(im,2).save(D_+'hat_num.png')
    W,H=1024,256;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);q=[(18,38),(1000,22),(1006,222),(24,236)];d.polygon(q,fill=(226,212,168,255))
    x=120
    for c in 'CLAUDE':g=Image.new('RGBA',(200,220),(0,0,0,0));ImageDraw.Draw(g).text((100,110),c,font=f('freefont/FreeSansBoldOblique.ttf',168),fill=(26,28,40,235),anchor='mm');g=g.rotate(r.uniform(-7,7),resample=Image.BICUBIC);im.alpha_composite(g,(int(x-40),int(18+r.uniform(-8,8))));x+=136
    worn(im,3).save(D_+'hat_name.png')
def _hatm(col,wide):
    def f(g,n):
        import bpy
        from mats import lin
        P=g.n('ShaderNodeTexCoord').outputs['Object'];s=g.sep(P);ri=g.n('ShaderNodeObjectInfo').outputs['Random'];Q=g.vm('ADD',P,g.n('ShaderNodeCombineXYZ',{0:g.mul(ri,31.),1:g.mul(ri,17.)}).outputs[0]);n1=g.noise(Q,.8,5);n2=g.noise(Q,7.,8,.72);nz=g.sep(g.nrm())[2];ny=g.sep(g.n('ShaderNodeTexCoord').outputs['Normal'])[1]
        c=g.mix(g.rng(n1,.35,.7,0.,.40),lin(col),g.mix(1.,lin(col),(.80,.74,.68),'MULTIPLY'))
        def pic(name,u,v,on,colr,h): # a sticker: its own colour, a hair's breadth thick
            t=g.n('ShaderNodeTexImage',{0:g.n('ShaderNodeCombineXYZ',{0:u,1:v}).outputs[0]},extension='CLIP',interpolation='Cubic');t.image=bpy.data.images.load(D_+name,check_existing=True);a=g.mul(t.outputs[1],on);c_=g.mix(a,colr,t.outputs[0]);return c_,g.m('MAXIMUM',h,a),a
        fr=g.m('LESS_THAN',ny,-.15);bk=g.m('GREATER_THAN',ny,.15);h=0.
        c,h,a1=pic('hat_logo.png',g.add(g.mul(s[0],1/.70),.5),g.add(g.mul(g.add(s[2],-1.12),1/.70),.5),fr,c,h)
        k=g.m('FLOOR',g.mul(ri,15.99));cu=g.m('MODULO',k,4.);cv=g.m('FLOOR',g.mul(k,.25));u=g.add(g.mul(g.add(s[0],-.76),1/.46),.5);v=g.add(g.mul(g.add(s[2],-.86),1/.46),.5);inn=g.mul(g.mul(g.m('GREATER_THAN',u,.01),g.m('LESS_THAN',u,.99)),g.mul(g.m('GREATER_THAN',v,.01),g.m('LESS_THAN',v,.99)))
        c,h,a2=pic('hat_num.png',g.mul(g.add(u,cu),.25),g.mul(g.add(v,cv),.25),g.mul(fr,inn),c,h)
        c,h,a3=pic('hat_name.png',g.add(g.mul(s[0],-1/1.7),.5),g.add(g.mul(g.add(s[2],-.78),1/.42),.5),bk,c,h)
        # stone dust: a film on top, more of it in the grooves; wiped off where hands take hold; the rest is clean, hard plastic
        d=g.mul(g.rng(nz,.55,1.),g.rng(g.add(n1,g.mul(n2,.5)),.66,1.0,.02,.46));spat=g.rng(g.noise(Q,21.,3,.62),.70,.735,0.,.85);c=g.mix(d,c,lin('C6B79D'));c=g.mix(g.mul(spat,g.rng(n1,.42,.62)),c,lin('CFC4AE'));scr=None
        for k_,(a,b,l) in enumerate(((.5,.2,1.),(-.7,.6,1.3),(1.5,-.3,.9))):
            r=g.n('ShaderNodeVectorRotate',{'Vector':Q,'Rotation':(a,b,.9*k_)},rotation_type='EULER_XYZ').outputs[0];s_=g.rng(g.n('ShaderNodeTexNoise',{'Vector':g.vm('MULTIPLY',r,(l,58.,42.)),'Scale':1.,'Detail':1.}).outputs[0],.735,.760);scr=s_ if scr is None else g.m('MAXIMUM',scr,s_)
        scr=g.mul(scr,g.rng(n1,.40,.60));c=g.mix(g.mul(scr,.45),c,lin('F3EBDD'))
        ro=g.add(g.rng(n2,.3,.7,.13,.24),g.add(g.mul(d,.75),g.mul(g.m('MAXIMUM',g.m('MAXIMUM',a1,a2),a3),.10)));ro=g.add(ro,g.mul(spat,.4))
        g.set(Base_Color=c,Roughness=ro,Normal=g.bump(g.add(g.add(g.mul(n2,.0012),g.mul(scr,-.005)),g.add(g.mul(h,.010),g.mul(spat,.006))),1.,.8),Subsurface_Weight=.03,Subsurface_Scale=.06);g.b.inputs['Specular IOR Level'].default_value=.62
    return f
# ------------------------------------------------------------------ paint on steel
def _paint(g,col,rust=.34,under=None,sc=1.25,fade=.16):
    """paint seen for years by sun and rain: the spots and runs of rust come from a scanned plate, laid so that they run downwards wherever the steel stands upright"""
    from mats import lin
    P=g.pos();s=g.sep(P);nz=g.sep(g.nrm())[2];H=g.add(g.mul(s[0],.83),g.mul(s[1],.56));V=g.add(s[2],g.mul(g.add(g.mul(s[0],-.56),g.mul(s[1],.83)),.31));uv=g.n('ShaderNodeCombineXYZ',{0:H,1:V,2:0.}).outputs[0]
    t=g.img('rusty_metal_02','diff',uv,sc);q=g.sep(t);m=g.rng(g.m('DIVIDE',q[2],g.add(q[0],.004)),.82,.22);big=g.rng(g.add(g.noise(P,.42,5,.62),g.mul(g.noise(P,2.3,3),.18)),.55,.76);where=g.add(.05,g.mul(big,.95));mk=g.mul(g.rng(g.mul(m,where),.10,.46),rust*2.);mk=g.m('MINIMUM',mk,1.)
    n1=g.noise(P,.7,5);c=g.mix(g.rng(n1,.32,.70),lin(col),g.mix(1.,lin(col),(1-fade,1-fade*1.2,1-fade*1.3),'MULTIPLY'));c=g.mix(g.rng(n1,.72,.35,0.,fade*1.6),c,g.mix(.5,c,(.75,.72,.66)))
    if under:c=g.mix(.62,c,g.texc(under[0],uv,under[1],.8))
    # soot and grease that the rain has drawn down in lines
    st_=g.noise(g.vm('MULTIPLY',P,(17.,17.,.7)),1.,4,.6);c=g.mix(g.mul(g.rng(st_,.50,.72),g.rng(g.noise(P,.9,3),.35,.65,.10,.45)),c,g.mix(1.,c,(.42,.37,.32),'MULTIPLY'))
    hal=g.mul(g.rng(g.mul(g.rng(g.m('DIVIDE',q[2],g.add(q[0],.004)),.98,.60),where),.05,.50),.55);c=g.mix(hal,c,g.mix(1.,c,(.80,.58,.40),'MULTIPLY'));c=g.mix(mk,c,g.mix(1.,t,(.62,.50,.46),'MULTIPLY'))
    # knocked edges: bare, darkened steel shows at the corners
    ge=g.nrm();bv=g.n('ShaderNodeBevel',{'Radius':.010},samples=3).outputs[0];ed=g.rng(g.m('SUBTRACT',1.,g.n('ShaderNodeVectorMath',{0:bv,1:ge},operation='DOT_PRODUCT').outputs['Value']),.010,.09);ch=g.mul(ed,g.rng(g.noise(P,23.,4,.65),.50,.60));c=g.mix(g.mul(ch,.85),c,g.mix(g.noise(P,40.,2),(.10,.075,.058),(.24,.21,.185)))
    du=g.mul(g.rng(nz,.5,1.),g.rng(g.noise(P,2.4,6,.66),.30,.70,.12,.62));c=g.mix(du,c,lin('B4A388'));c=g.mix(1.,c,g.attr('tint').outputs[0],'MULTIPLY')
    rr=g.add(g.rng(g.noise(P,3.,5),.3,.7,.30,.46),g.m('MAXIMUM',g.mul(mk,.45),g.mul(du,.45)));g.set(Base_Color=c,Roughness=g.m('MINIMUM',rr,.95),Metallic=0.,Normal=g.bump(g.add(g.add(g.mul(mk,.0011),g.mul(ch,-.0016)),g.mul(g.noise(P,55.,3),.00035)),1.,1.));g.b.inputs['Specular IOR Level'].default_value=.45
def materials():
    from mats import reg,lin,surf
    for k,c in dict(haty='EDA806',hato='DE4A12',hatw='ECEAE2',hatb='1C5CA8',hatg='3B7D3A').items():reg(k)(_hatm(c,1))
    @reg('steelY','steelR','steelB','steelW','steelK','steelBl')
    def _(g,n):
        if n=='steelK':P=g.pos();n1=g.noise(P,9.,6,.66);nz=g.sep(g.nrm())[2];c=g.mix(g.rng(n1,.35,.68),(.030,.030,.031),(.105,.100,.095));c=g.mix(g.rng(n1,.66,.74,0.,.7),c,lin('6B4128'));c=g.mix(g.mul(g.rng(nz,.4,1.),.40),c,lin('A59680'));g.set(Base_Color=c,Metallic=.55,Roughness=g.rng(n1,.3,.7,.34,.62),Normal=g.bump(n1,.0006));return
        _paint(g,*dict(steelY=('DD9A10',.30),steelR=('9E211B',.26),steelB=('7E3A29',.42,('rust_coarse_01','7A3B2A'),1.1,.12),steelW=('D8D4CA',.24),steelBl=('1E4E82',.30))[n])
    @reg('net')
    def _(g,n):
        # shade cloth, close enough woven to hide the wall: faded, dusty towards the hems, seams where two widths are laced together; the sun shines into its folds
        P=g.pos();z=g.sep(P)[2];n1=g.noise(P,.5,5);n2=g.noise(g.vm('MULTIPLY',P,(1.,1.,.35)),2.6,5);f=g.m('FRACT',g.m('DIVIDE',g.m('SUBTRACT',z,.17),2.2));hem=g.rng(g.m('ABSOLUTE',g.m('SUBTRACT',f,.5)),.476,.484);H=g.add(g.sep(P)[0],g.mul(g.sep(P)[1],1.));sm=g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('DIVIDE',g.add(H,.4),2.5)),.5));seam=g.rng(sm,.026,.019)
        c=g.mix(n1,lin('8DB59B'),lin('5C9076'));c=g.mix(g.rng(n2,.45,.75,0,.45),c,lin('9FA38C'));c=g.mix(g.mul(g.rng(f,.40,0.),.42),c,lin('9C9A80'));c=g.mix(g.mul(hem,.62),c,lin('274638'));c=g.mix(g.mul(seam,.34),c,lin('2E5041'))
        ri=g.n('ShaderNodeNewGeometry').outputs['Random Per Island'];w=g.sep(g.n('ShaderNodeTexWhiteNoise',{'W':g.mul(ri,517.)},noise_dimensions='1D').outputs['Color']);c=g.mix(g.rng(w[0],.35,1.,0,.70),c,g.mix(1.,c,g.mix(w[1],(1.45,1.40,1.30),(.62,.66,.64)),'MULTIPLY'));c=g.mix(g.mul(g.m('GREATER_THAN',w[2],.86),.8),c,lin('8FA3AC'))
        # the weave: bands of thicker thread, and lines where it has been stretched
        wv=g.rng(g.m('PINGPONG',z,.055),.010,.018,.86,1.);wh=g.rng(g.m('PINGPONG',H,.055),.010,.018,.90,1.);fo=g.noise(g.vm('MULTIPLY',P,(2.6,2.6,.30)),1.,4,.6);pull=g.noise(g.vm('MULTIPLY',P,(7.5,7.5,.9)),1.,4,.62);k=g.mul(g.mul(wv,wh),g.mul(g.rng(fo,.36,.62,.90,1.06),g.rng(pull,.30,.70,.93,1.05)));c=g.n('ShaderNodeVectorMath',{0:c,'Scale':k},operation='SCALE').outputs[0]
        b=g.bump(g.add(g.mul(fo,.018),g.mul(pull,.007)),1.,.8);d=g.n('ShaderNodeBsdfDiffuse',{0:c,'Normal':b}).outputs[0];t=g.n('ShaderNodeBsdfTranslucent',{0:c,'Normal':b}).outputs[0];a=g.n('ShaderNodeMixShader',{0:.36,1:d,2:t}).outputs[0];surf(g,g.n('ShaderNodeMixShader',{0:.985,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:a}).outputs[0])
    @reg('bronze')
    def _(g,n): # the doors: ivy cast in bronze and painted, leaf by leaf greener or browner; light enough to be read in the shade of the porch
        P=g.pos();nz=g.n('ShaderNodeTexNoise',{'Vector':P,'Scale':7.,'Detail':2.}).outputs['Color'];q=g.vm('ADD',P,g.vm('MULTIPLY',nz,(.13,.13,.13)));vo=g.n('ShaderNodeTexVoronoi',{'Vector':q,'Scale':8.5},feature='F1');d=vo.outputs['Distance'];r,r2,_b=g.sep(vo.outputs['Color']);c=g.mix(g.rng(r,.30,.80),lin('70865A'),lin('94794E'));c=g.mix(g.mul(g.rng(r2,.75,.95),.6),c,lin('9C5C40'))
        c=g.mix(g.rng(d,.34,.62),c,(.026,.028,.022));c=g.mix(g.mul(g.rng(g.noise(P,26.,3),.55,.75),.45),c,lin('C2A273'));h=g.add(g.mul(g.rng(d,.0,.62),-1.),g.mul(g.noise(P,40.,3),.12));g.set(Base_Color=c,Metallic=.18,Roughness=g.rng(g.noise(P,14.,3),.3,.7,.36,.62),Normal=g.bump(h,.035))
    import mats
    old={k:getattr(mats.REG[k],'first',mats.REG[k]) for k in('soil','dirt','water')}
    def park(g): # the wear map of the park (parkmask.py), and a flag for being on it
        P=g.pos();s=g.sep(P);u=g.n('ShaderNodeCombineXYZ',{0:g.mul(g.add(s[0],83.),1/126.),1:g.mul(g.add(s[1],200.),1/130.)}).outputs[0];import bpy
        t=g.n('ShaderNodeTexImage',{0:u},extension='CLIP',interpolation='Cubic');t.image=bpy.data.images.load(D_+'parkmask.png',check_existing=True);t.image.colorspace_settings.name='Non-Color';return g.n('ShaderNodeSeparateColor',{0:t.outputs[0]}).outputs,g.m('GREATER_THAN',t.outputs[1],.5)
    def had(g):return g.b.inputs['Base Color'].links[0].from_socket
    @reg('soil')
    def soil(g,n):
        old['soil'](g,n);c=had(g);v=g.uv();P=g.pos();M_,on=park(g);n1=g.noise(P,1.7,6,.66);n2=g.noise(P,6.5,5,.66);dry=g.add(M_[2],g.mul(g.m('SUBTRACT',n1,.5),.55))
        q=g.mix(g.rng(dry,.12,.92),g.mix(1.,c,(.66,1.10,.55),'MULTIPLY'),g.mix(1.,c,(2.05,1.62,1.75),'MULTIPLY'));q=g.mix(g.rng(n2,.56,.78,0.,.5),q,g.mix(1.,q,(.55,.62,.50),'MULTIPLY'))
        b=g.rng(g.add(M_[0],g.mul(g.m('SUBTRACT',n2,.5),.75)),.34,.72);e=g.mix(g.rng(n1,.35,.68),g.texc('park_dirt',v,'8F7A5B',1.2),g.texc('park_dirt',v,'6C5A43',.8));e=g.mix(g.mul(M_[1],.45),e,lin('4E3F2E'));q=g.mix(g.mul(b,.93),q,e)
        l=g.mul(g.rng(g.noise(P,11.,4,.7),.50,.62),g.rng(M_[1],.12,.85));q=g.mix(g.mul(l,.80),q,g.mix(g.noise(P,17.,3),lin('6B4A28'),lin('A17B45')));g.set(Base_Color=g.mix(on,c,q))
    soil.first=old['soil']
    @reg('dirt')
    def dirt(g,n):
        old['dirt'](g,n);c=had(g);v=g.uv();P=g.pos();M_,on=park(g);n1=g.noise(P,2.1,6,.66);n2=g.noise(P,8.,4,.66);q=g.mix(g.rng(n1,.30,.72),g.mix(1.,c,(.80,.79,.77),'MULTIPLY'),g.mix(1.,c,(1.16,1.15,1.12),'MULTIPLY'));q=g.mix(g.mul(M_[2],.62),q,g.mix(1.,q,(.46,.43,.38),'MULTIPLY'))
        q=g.mix(g.mul(g.rng(g.add(M_[1],g.mul(g.m('SUBTRACT',n2,.5),.9)),.40,.80),.65),q,g.mix(n2,lin('5E4529'),lin('94733F')));k=g.rng(g.add(M_[0],g.mul(g.m('SUBTRACT',n2,.5),.9)),.38,.66);q=g.mix(g.mul(k,.9),q,g.texc('leafy_grass',v,'5F6E35',1.));g.set(Base_Color=g.mix(on,c,q))
    dirt.first=old['dirt']
    @reg('water')
    def water(g,n): # a little more of the murk shows when one looks straight down
        old['water'](g,n);c=had(g);P=g.pos();g.set(Base_Color=g.mix(1.,c,g.mix(g.rng(g.noise(P,.12,5,.62),.40,.66),(1.25,1.22,1.25),(1.60,1.60,1.42)),'MULTIPLY'))
    water.first=old['water']
    @reg('sten')
    def _(g,n): # letters sprayed through a stencil, chalk marks: a picture with holes
        import bpy
        t=g.n('ShaderNodeTexImage',{0:g.uv()},extension='CLIP',interpolation='Cubic');t.image=bpy.data.images.load(D_+'beam_mark.png',check_existing=True);d=g.n('ShaderNodeBsdfDiffuse',{0:t.outputs[0]}).outputs[0];surf(g,g.n('ShaderNodeMixShader',{0:t.outputs[1],1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:d}).outputs[0])
def marks():
    from PIL import Image,ImageDraw,ImageFont
    from scipy.ndimage import gaussian_filter as gf
    B='/usr/share/fonts/truetype/';W,H=4096,256;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);F=ImageFont.truetype(B+'liberation/LiberationMono-Bold.ttf',118)
    d.text((60,70),'HEB 400',font=F,fill=235);d.text((760,70),'S355J2+M',font=F,fill=235);d.text((2350,70),'B-07  17,40 m',font=F,fill=235);d.line((1700,40,1780,210),fill=200,width=9);d.line((1780,40,1700,210),fill=200,width=9);d.line((3700,20,3706,236),fill=190,width=7);F2=ImageFont.truetype(B+'freefont/FreeSansBoldOblique.ttf',130);d.text((3760,60),'N7',font=F2,fill=190)
    a=np.asarray(im)/255.;q=np.random.default_rng(8);br=np.ones(W);
    for x in range(0,W,1):pass
    n=gf(q.normal(size=(H,W)),1.4);n/=n.std();g=gf(q.normal(size=(H,W)),22);g/=g.std();a=gf(a,1.3)*(n+g*.8<1.35)*(.80+.12*np.clip(g,-1,1));C=np.zeros((H,W,4),'u1');C[...,:3]=(226,221,208);C[...,3]=(a.clip(0,1)*255).astype('u1');Image.fromarray(C).save(D_+'beam_mark.png')
# ------------------------------------------------------------------ the beam in the air
class Geo:
    def __init__(s):s.q={}
    def add(s,m,V,T,U=None):
        d=s.q.setdefault(m,[[],[],[],0]);V=np.asarray(V,float);T=np.asarray(T,int);d[0].append(V);d[1].append(T+d[3]);d[2].append(np.zeros((len(T)*3,2)) if U is None else np.asarray(U,float));d[3]+=len(V)
    def prism(s,m,P,a,b): # outline P (n,3), pushed from a to b
        P=np.asarray(P,float);n=len(P);V=np.vstack([P+a,P+b]);T=[]
        for k in range(n):l=(k+1)%n;T+=[(k,l,l+n),(k,l+n,k+n)]
        return V,T
    def box(s,m,c,h,b=.003):
        c=np.asarray(c,float);h=np.asarray(h,float)/2;r=[(-1,-1),(1,-1),(1,1),(-1,1)];e=min(b,h.min()*.6);L=[np.array([(x*(h[0]-i),y*(h[1]-i),z) for x,y in r]) for i,z in((e,-h[2]),(0,-h[2]+e),(0,h[2]-e),(e,h[2]))];V=np.vstack(L)+c;T=[(0,2,1),(0,3,2),(12,13,14),(12,14,15)]
        for i in range(3):
            for k in range(4):l=(k+1)%4;T+=[(i*4+k,i*4+l,i*4+4+l),(i*4+k,i*4+4+l,i*4+4+k)]
        s.add(m,V,T)
    def rod(s,m,p,ax,prof,n):
        ax=np.asarray(ax,float);u=np.cross(ax,[.3,.4,.86]);u/=np.linalg.norm(u);v=np.cross(ax,u);a=np.arange(n)*2*pi/n;V=np.vstack([p+ax*h+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)*r for r,h in prof]);T=[]
        for i in range(len(prof)-1):
            for k in range(n):l=(k+1)%n;T+=[(i*n+k,i*n+l,(i+1)*n+l),(i*n+k,(i+1)*n+l,(i+1)*n+k)]
        o=(len(prof)-1)*n;T+=[(0,k+1,k) for k in range(1,n-1)]+[(o,o+k,o+k+1) for k in range(1,n-1)];s.add(m,V,T)
def _cap(q):
    """triangles that fill the outline of the section (three rectangles and the fillets: a fan would leave it)"""
    from scipy.spatial import Delaunay
    D=Delaunay(q);c=q[D.simplices].mean(1);a,b=q,np.roll(q,-1,0);y,z=c[:,None,0],c[:,None,1];up=(a[:,1]>z)!=(b[:,1]>z);x=a[:,0]+(z-a[:,1])*(b[:,0]-a[:,0])/np.where(b[:,1]==a[:,1],1e-9,b[:,1]-a[:,1]);return D.simplices[(up&(y<x)).sum(1)%2==1]
def beamput(bc,BL=17.4):
    G=Geo();bc=np.asarray(bc,float);hw,hh,tf,tw,rf=.17,.20,.024,.0135,.027
    def arc(cx,cz,a0,a1,k=7):return [(cx+rf*math.cos(a),cz+rf*math.sin(a)) for a in np.linspace(a0,a1,k)]
    e=.003;q=[(-hw+e,hh),(hw-e,hh),(hw,hh-e),(hw,hh-tf+e),(hw-e,hh-tf)]+arc(tw+rf,hh-tf-rf,pi/2,pi)+arc(tw+rf,-hh+tf+rf,pi,1.5*pi)+[(hw-e,-hh+tf),(hw,-hh+tf-e),(hw,-hh+e),(hw-e,-hh),(-hw+e,-hh),(-hw,-hh+e),(-hw,-hh+tf-e),(-hw+e,-hh+tf)]+arc(-tw-rf,-hh+tf+rf,-pi/2,0)+arc(-tw-rf,hh-tf-rf,0,pi/2)+[(-hw+e,hh-tf),(-hw,hh-tf+e),(-hw,hh-e)]
    q=np.array(q);n=len(q);xs=np.linspace(-BL/2,BL/2,30);V=np.vstack([np.c_[np.full(n,x),q] for x in xs])+bc;T=[]
    for i in range(len(xs)-1):
        for k in range(n):l=(k+1)%n;T+=[(i*n+k,i*n+l,(i+1)*n+l),(i*n+k,(i+1)*n+l,(i+1)*n+k)]
    c=_cap(q);o=(len(xs)-1)*n;T+=[tuple(t) for t in c]+[tuple(o+t[::-1]) for t in c];T=np.array(T);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);ctr=V[T].mean(1)
    k=(np.abs(ctr[:,2]-bc[2]-hh)<1e-4);T=T if f[k][:,2].sum()>0 else T[:,::-1];G.add('steelB',V,T)
    r=np.random.default_rng(5);y=np.array([0,1.,0])
    for s in(-1,1):
        x0=s*(BL/2-.36);G.box('steelB',bc+[x0,tw+.007,0],(.40,.014,.27));G.box('steelB',bc+[x0,-tw-.007,0],(.40,.014,.27)) # a plate on either side of the web, waiting for the column's
        for i in range(3):
            for z in(-.08,.08):
                p=bc+[x0+s*(.11*(i-1)-.02),0,z]
                if i==2 or (s>0 and i==1 and z>0): # holes that are still empty
                    for w in(-1,1):G.rod('hole5',p+y*w*(tw+.0140),y*w,[(.0135,0),(.0135,.0012)],18)
                    continue
                w=1 if r.random()<.5 else -1;o=tw+.014;a=r.uniform(0,pi);G.rod('galv',p-y*w*o,-y*w,[(.0225,0),(.0225,.004)],20);G.rod('galv',p-y*w*(o+.004),-y*w,[(.0195,0),(.0200,.003),(.0195,.0135),(.0165,.0145)],6);G.rod('galv',p+y*w*o,y*w,[(.0225,0),(.0225,.004)],20);G.rod('galv',p+y*w*(o+.004),y*w,[(.0195,0),(.0200,.003),(.0195,.0175),(.0165,.0190)],6);G.rod('galv',p+y*w*(o+.020),y*w,[(.0112,0),(.0112,.017),(.0095,.019)],14)
        for x in(s*(BL/2-.012),): # end plate, welded on, with four holes
            G.box('steelB',bc+[x+s*.022,0,0],(.020,.36,.46))
            for yy in(-.11,.11):
                for z in(-.15,.15):G.rod('hole5',bc+[x+s*.0321,yy,z],np.array([s*1.,0,0]),[(.0135,0),(.0135,.0012)],18)
        for x in(s*(BL/2-.60),s*2.9): # stiffeners between the flanges
            for w in(-1,1):G.box('steelB',bc+[x,w*(tw+.071),0],(.012,.142,2*(hh-tf)-.001))
    # beads of weld along the plates
    for s in(-1,1):
        for w in(-1,1):
            for z in(-.1365,.1365):G.rod('steelB',bc+[s*(BL/2-.36)-.2,w*(tw+.002),z],np.array([1.,0,0]),[(.006,0),(.006,.40)],8)
    import bpy
    from mats import mk,link
    for m,(v,t,u,_) in G.q.items():link(mk('site|beam5|'+m,np.vstack(v).astype('f4'),np.vstack(t).astype('i4'),None,None,'hole' if m=='hole5' else m,1 if m!='galv' else 0,None,28),col=bpy.data.collections['site'])
    # what is written on the web, on both sides
    L=5.2;h=L*256/4096;P=[]
    for w,x in((-1,-1.9),(1,1.2)):o=bc+[x,w*(tw+.0009),0.];P.append([o+[-w*-L/2 if 0 else (-L/2 if w<0 else L/2),0,-h/2],o+[(L/2 if w<0 else -L/2),0,-h/2],o+[(L/2 if w<0 else -L/2),0,h/2],o+[(-L/2 if w<0 else L/2),0,h/2]])
    V=np.array(P).reshape(-1,3);T=[(0,1,2),(0,2,3),(4,5,6),(4,6,7)];U=np.array([(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]*2,float);link(mk('site|beam5|sten',V.astype('f4'),np.array(T,'i4'),U,None,'sten',0,None,30),col=bpy.data.collections['site'])
    return {m:sum(len(t) for t in d[1]) for m,d in G.q.items()}
def masts():
    """where the sections of a crane mast meet: fishplates round each corner post with two pins, every 5.6 m; ties of the ladder"""
    G=Geo();out=[]
    for x,y,h,a,m in((30.,-38.,190.,2.3,'steelY'),(-94.,-34.,104.,2.3,'steelR'),(-44.,40.,92.,2.3,'steelY')):
        for z in np.arange(6.6,h-1.5,5.76):
            for sx in(-1,1):
                for sy in(-1,1):
                    c=np.array([x+sx*a/2,y+sy*a/2,z]);G.box(m,c,(.150,.150,.46),.006);G.box(m,c+[0,0,0],(.185,.185,.030),.004)
                    for dz in(-.13,.13):
                        for ax in((1.,0,0),(0,1.,0)):
                            ax=np.array(ax);
                            for w in(-1,1):G.rod('steelK',c+[0,0,dz]+ax*w*.074,ax*w,[(.030,0),(.030,.020),(.024,.026)],10)
    return G
def put(bc=None):
    import bpy,sys
    from mats import M,mk,link,REG
    from wallwin import arrays
    stickers();marks()
    names=('haty','hato','hatw','hatb','hatg','steelY','steelR','steelB','steelW','steelK','steelBl','net','bronze','soil','dirt','water');old={k:[m for m in bpy.data.materials if m.name.split('.')[0]==k] for k in names};materials();n={}
    for k,L in old.items():
        if not L:continue
        for m in L:m.name='gone5_'+k
        new=M(k)
        for me in bpy.data.meshes:
            for i,m in enumerate(me.materials):
                if m in L:me.materials[i]=new;n[k]=n.get(k,0)+1
        for cu in getattr(bpy.data,'hair_curves',[]):
            for i,m in enumerate(cu.materials):
                if m in L:cu.materials[i]=new
        for m in L:
            if m.users==0:bpy.data.materials.remove(m)
    print('materials',n)
    # helmets
    import newcrew
    V,T=hat(raise_=newcrew.RAISE);k=0
    for me in list(bpy.data.meshes):
        if me.name.split('.')[0] in('c_haty','c_hato','c_hatw','c_hatb','c_hatg') and me.users:
            mt=me.materials[0];q=mk('h5_'+me.name.split('.')[0][2:],V.astype('f4'),T.astype('i4'),None,None,mt,1,None,34)
            for o in [o for o in bpy.data.objects if o.type=='MESH' and o.data==me]:o.data=q
            k+=1
    print('helmets drawn anew',k,len(T),'faces each')
    col=bpy.data.collections['site']
    for o in [o for o in bpy.data.objects if o.name.startswith(('site|beam5|','site|mast5|'))]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    # the beam: the plain section with its bolts goes
    gone={};bb=None
    for o in list(col.objects):
        if o.type!='MESH' or not o.name.startswith('site|craneB|') or not o.data.materials:continue
        mt=o.data.materials[0].name.split('.')[0]
        if mt not in('steelB','steelK'):continue
        V,T,U,C,oc,s=arrays(o);A=V[T]
        if mt=='steelB':kill=np.ones(len(T),bool);bb=(V.min(0)+V.max(0))/2;BL=float(V[:,0].max()-V[:,0].min())
        else:continue
        gone[o.name]=int(kill.sum());me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    if bb is not None:
        for o in list(col.objects): # the black dots that were its bolts
            if o.type!='MESH' or not o.name.startswith('site|craneB|steelK'):continue
            V,T,U,C,oc,s=arrays(o);A=V[T];kill=((np.abs(A[...,1]-bb[1])<.045)&(np.abs(A[...,2]-bb[2])<.13)).all(1)
            if not kill.any():continue
            gone[o.name]=int(kill.sum());nm,mt=o.name,o.data.materials[0];me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);Q=T[~kill];w,j=np.unique(Q,return_inverse=True);link(mk(nm,V[w],j.reshape(-1,3),U[~kill].reshape(-1,2),C[w],mt,s,oc[w]),col=col)
        bpy.context.scene['beam5']=[float(v) for v in bb]+[BL]
    b5=bpy.context.scene.get('beam5')
    if b5:print('beam',gone,'at',[round(v,2) for v in b5],beamput(b5[:3],b5[3]))
    G=masts()
    for m,(v,t,u,_) in G.q.items():link(mk('site|mast5|'+m,np.vstack(v).astype('f4'),np.vstack(t).astype('i4'),None,None,m,0,None,30),col=col)
    print('mast joints',{m:sum(len(t) for t in d[1]) for m,d in G.q.items()})
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');V,T=hat();print('helmet',V.shape,T.shape,V.min(0).round(2),V.max(0).round(2));np.savez('hat5.npz',V=V,T=T);stickers();marks();G=masts();print({m:sum(len(t) for t in d[1]) for m,d in G.q.items()})
