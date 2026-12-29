# things the crew hold; built in metres (a bit larger than life so that they suit big paws)
import bpy,numpy as np,math,geo2
from mathutils import Matrix as X
from mats import *
from geo2 import pi,rz,ry,rx
import assets
BPF='./bp.png'
@reg('blueprint')
def _(g,n):
    v=g.uv();x=g.n('ShaderNodeTexImage',{0:v});x.image=bpy.data.images.load(BPF,check_existing=True);P=g.n('ShaderNodeTexCoord').outputs['Object'];c=g.mix(g.rng(g.noise(P,2.5,5),.5,.75,0,.3),x.outputs[0],lin('8FA3BA'))
    tr=g.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0];g.set(Base_Color=c,Roughness=.8);surf(g,g.n('ShaderNodeMixShader',{0:.25,1:g.b.outputs[0],2:tr}).outputs[0])
@reg('enamel')
def _(g,n):
    C=g.attr('tint').outputs[0];P=g.n('ShaderNodeTexCoord').outputs['Object'];ch=g.rng(g.noise(P,16.,4,.7),.70,.73);g.set(Base_Color=g.mix(ch,C,(.02,.018,.018)),Roughness=.16,Coat_Weight=.5,Coat_Roughness=.03)
@reg('coffee')
def _(g,n):g.set(Base_Color=(.028,.012,.005,1),Roughness=.03)
@reg('crust')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];n1=g.noise(P,14.,6);g.set(Base_Color=g.mix(g.rng(n1,.35,.65),lin('A9682C'),lin('DDA45C')),Roughness=.6,Normal=g.bump(g.noise(P,42.,5),.006),Subsurface_Weight=.15,Subsurface_Scale=.01)
@reg('crumb')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];g.set(Base_Color=g.mix(g.noise(P,30.,4),lin('E9D6AE'),lin('F6ECD2')),Roughness=.9,Normal=g.bump(g.noise(P,60.,4),.008))
@reg('ham')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];g.set(Base_Color=g.mix(g.rng(g.noise(P,25.,4),.4,.6),lin('9E2F2A'),lin('D98A7C')),Roughness=.35,Subsurface_Weight=.2,Subsurface_Scale=.01)
@reg('appler')
def _(g,n):P=g.n('ShaderNodeTexCoord').outputs['Object'];g.set(Base_Color=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(18,18,3)),1.,4),.35,.7),lin('A3131A'),lin('D9932E')),Roughness=.22,Coat_Weight=.3)
def blueprint_png():
    """real elevation drawing of this very model: rays from the front, edges where depth jumps"""
    import pickle,os
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    if os.path.exists(BPF):return
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    O,_=pickle.load(open('./g_church.pkl','rb'));S=rs.EmbreeScene();[TriangleMesh(S,b[0].astype('f4'),b[1].astype('i4')) for b in O.values()]
    W,H=1500,1180;k=.158;xx,zz=np.meshgrid((np.arange(W)-W/2)*k-10,(H-60-np.arange(H))*k,indexing='xy');P=np.stack([xx.ravel(),np.full(xx.size,-140.),zz.ravel()],1).astype('f4');d=np.tile(np.array([[0,1,0]],'f4'),(len(P),1));D=S.run(P,d,query='DISTANCE').reshape(H,W);D=np.minimum(D,400.)
    gx=np.abs(np.diff(D,axis=1,prepend=D[:,:1]));gy=np.abs(np.diff(D,axis=0,prepend=D[:1]));e=np.clip((np.maximum(gx,gy)-.22)*1.3,0,1)**.8;L=Image.fromarray((np.clip(e,0,1)*255).astype('u1'))
    bg=np.array([24,66,122]);a=np.asarray(L)[...,None]/255.;im=Image.fromarray((bg*(1-a*.86)+np.array([232,240,250])*a*.86).astype('u1'));dr=ImageDraw.Draw(im);w=(226,236,248);dr.rectangle((18,18,W-19,H-19),outline=w,width=3);dr.rectangle((W-420,H-130,W-19,H-19),outline=w,width=2)
    f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
    dr.text((W-405,H-118),'SAGRADA FAMÍLIA',font=f(30),fill=w);dr.text((W-405,H-78),'Façana del Naixement · E 1:200',font=f(20),fill=w);dr.text((W-405,H-48),'Full 07',font=f(18),fill=w)
    for z in range(0,175,25):y=H-60-z/k;dr.line((40,y,75,y),fill=w,width=2);dr.text((82,y-10),'+%d'%z,font=f(16),fill=w)
    im.save(BPF)
def grab():
    """collect the current geometry buffers into one mesh with several materials"""
    from scene2 import merged
    O={k:(np.concatenate(b['V']),np.concatenate(b['T']),np.concatenate(b['U']),np.concatenate(b['C'])) for k,b in geo2.BUF.items()};me=merged('prop',O,list(O));me.set_sharp_from_angle(angle=math.radians(35));return me
def build():
    blueprint_png();g=geo2;P={}
    def go(name,f):
        g.reset(5);f();P[name]=[(grab(),X.Scale({'mug':1.5,'radio':1.6,'bread':1.45,'apple':1.6,'wrench':1.3,'chisel':1.7}.get(name,1.),4))]
    def mug():
        a=(.93,.92,.88);b=(.05,.12,.32)
        with g.tint(*a):g.lathe('enamel',[(0,0),(.050,0),(.056,.006),(.058,.03),(.060,.118),(.0565,.118),(.054,.03),(0,.012)],40,(0,0,0))
        with g.tint(*b):g.lathe('enamel',[(.0596,.116),(.0625,.120),(.0600,.1245),(.0562,.120),(.0596,.116)],40,(0,0,0))
        g.lathe('coffee',[(.0555,.098),(0,.098)],40,(0,0,0));t=np.linspace(-1.35,1.35,14);c=np.stack([.056+.040*np.cos(t)*1.05,0*t,.064+.036*np.sin(t)],1);g.tubes('enamel',c[:-1],c[1:],.0065,10,col=a)
    go('mug',mug)
    def bread():
        n=40;m=24;t=np.linspace(0,1,n);a=np.linspace(0,2*pi,m,endpoint=False)
        for sg in(1,-1):
            r=.036*np.sqrt(np.clip(1-(2*t-1)**6,0,1))+.0005;x=(t-.5)*.30;G=np.stack([np.repeat(x[None],m,0),np.cos(a)[:,None]*r*1.05,np.maximum(np.sin(a)[:,None],-.12)*r*sg*.95+sg*.011+.004*np.sin(x*70)[None]*(np.sin(a)[:,None]>.6)],-1);g.grid('crust' ,G,True,flip=sg<0,sm=2)
        n2=46;t=np.linspace(-.138,.138,n2);w=.043+.006*np.sin(t*130)+.004*np.sin(t*57);z=.004*np.sin(t*90)
        for k,(mt,o) in enumerate((('crumb',.007),('ham',.0),('crumb',-.007))):
            ww=w if mt=='ham' else .037;g.grid(mt,np.stack([np.stack([t,-ww*np.ones(n2),z*(mt=='ham')+o],1),np.stack([t,ww*np.ones(n2),-z*(mt=='ham')+o],1)],1),sm=2)
    go('bread',bread)
    def apple():
        n=26;t=np.linspace(0,pi,n);r=.043*np.sin(t)**.85*(1+.10*np.cos(t));z=-.042*np.cos(t)*(1-.35*np.exp(-(np.sin(t)/.35)**2));g.lathe('appler',np.stack([r,z],1),30,(0,0,.036));g.tubes('timber',[(0,0,.058)],[(.006,.002,.092)],.0022,6)
    go('apple',apple)
    def radio():
        g.cboxes('plastic',[(0,0,.07)],(.062,.036,.135),.007,col=(.018,.018,.02));g.tubes('plastic',[(-.018,0,.13)],[(-.018,0,.285)],.0065,10,col=(.012,.012,.013));g.tubes('plastic',[(.014,0,.135)],[(.014,0,.152)],.008,10,col=(.5,.09,.02));g.boxes('plastic',[(0,-.0185,.108)],(.04,.002,.026),col=(.20,.26,.20));g.boxes('plastic',[(0,-.0185,.05+.009*k) for k in range(5)],(.042,.002,.003),col=(.05,.05,.05))
    go('radio',radio)
    def wrench():
        g.cboxes('galv',[(0,0,.06)],(.030,.009,.36),.003);t=np.linspace(.6,2*pi-.6,22)
        for z,s in((.27,1.),(-.14,.8)):
            c=np.stack([.034*s*np.sin(t),0*t,z-.034*s*np.cos(t)*np.sign(z)],1);g.struts('galv',c[:-1],c[1:]+(c[1:]-c[:-1])*.2,.026*s,.012)
    go('wrench',wrench)
    def level():
        g.cboxes('steelY',[(0,0,0)],(1.05,.028,.066),.004,col=(1.1,1.05,1.));g.boxes('plastic',[(x,0,0) for x in(-.527,.527)],(.012,.032,.070),col=(.02,.02,.02))
        for x in(0,-.36,.36):g.tubes('plastic',[(x-.028,0,.004)],[(x+.028,0,.004)],.0175,12,col=(.55,.85,.10));g.boxes('plastic',[(x+q,0,.004) for q in(-.012,.012)],(.0025,.037,.037),col=(.02,.02,.02))
    go('level',level);P['roller']=P['level']
    def plan():
        n,m=64,30;s=np.linspace(-.5,.5,n);t=np.linspace(-.5,.5,m);S,T=np.meshgrid(s,t,indexing='ij');w=1.90;h=1.18;c=np.clip(np.abs(2*S)-.80,0,1);y=.045*np.sin(S*9+T*2)+.03*np.sin(S*17-T*6)-.9*c**1.6;z=T*h*(1-.02*np.cos(S*6))-.035*(1-(2*S)**2);G=np.stack([S*w*(1-.25*c),y,z],-1);uv=np.stack([S+.5,T+.5],-1);g.grid('blueprint',G,uv=uv,sm=2)
    go('plan',plan)
    def chisel():
        a=np.array([.84,.22,-.50]);a/=np.linalg.norm(a);g.tubes('galv',[-a*.10],[a*.16],.0115,8);g.tubes('steelBl',[-a*.105],[a*.02],.0125,8);g.tubes('steelK',[-a*.125],[-a*.10],.0165,10)
        q=a*.16;v=np.cross(a,[0,0,1.]);v/=np.linalg.norm(v);w=np.cross(a,v);V=[q+v*x*.0115+w*y*.0115 for x in(-1,1) for y in(-1,1)]+[q+a*.055+v*x*.016+w*y*.0012 for x in(-1,1) for y in(-1,1)];g.add('galv',V,[(0,1,5),(0,5,4),(2,6,7),(2,7,3),(1,3,7),(1,7,5),(0,4,6),(0,6,2),(4,5,7),(4,7,6)])
    go('chisel',chisel)
    def block():g.cboxes('stonenew',[(0,0,.20)],(1.62,.66,.40),.018,rough=.003);g.cboxes('sheet',[(0,0,0)],(.1,.1,.001),.0)
    g.reset(5);g.cboxes('stonenew',[(0,0,.205)],(1.66,.68,.40),.018,rough=.003);P['block']=[(grab(),X())]
    g.reset(5);g.cboxes('woodnew',[(0,0,.09),(.05,.21,.09),(-.08,.10,.255)],(3.1,.19,.16),.006,rough=.002,var=.15);P['beam']=[(grab(),X())]
    # scanned tools
    H=assets.joined('cross_pein_hammer',lambda o:1,'p_hammer',scale=2.5);S=assets.joined('sledgehammer_01',lambda o:1,'p_sledge',scale=1.32);Tr=assets.joined('trowel_01',lambda o:1,'p_trowel',scale=2.3);C=assets.joined('cement_bag',lambda o:1,'p_bag',scale=1.45)
    P['hammer']=[(H,X.Translation((0,0,-.21)))];P['sledge']=[(S,X.Rotation(-.42,4,'X')@X.Translation((0,0,-.52)))];P['trowel']=[(Tr,X.Translation((.02,-.28,-.03)))];P['bagc']=[(C,X.Rotation(pi/2,4,'Z')),(C,X.Translation((.03,.01,.25))@X.Rotation(pi/2+.12,4,'Z'))]
    return P
