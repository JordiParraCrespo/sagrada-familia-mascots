"""what feet, shade and summer have done to the lawn and the path round the pond, seen from above: a picture (.1 m a pixel) that the materials 'soil' and 'dirt' read
red: grass worn down to the earth (on the path: grass that has crept in); green: fallen leaves; blue: how dry the grass is (on the path: how damp and trodden)"""
import json,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
D='./';X0,Y0,SX,SY,ST=-83.,-200.,126.,130.,.1;W,H=int(SX/ST),int(SY/ST)
def edge(k=1.,n=880):
    a=np.linspace(0,2*np.pi,n+1)[:-1];w=1+.05*np.sin(a*3+.6)+.035*np.sin(a*7+2.)+.02*np.sin(a*13);e=.62;return np.stack([-8+np.sign(np.cos(a))*np.abs(np.cos(a))**e*35*k*w,-140+np.sign(np.sin(a))*np.abs(np.sin(a))**e*46*k*w],-1)
def px(p):p=np.asarray(p,float);return np.stack([(p[...,0]-X0)/ST-.5,(p[...,1]-Y0)/ST-.5],-1)
def poly(p):im=Image.new('L',(W,H),0);ImageDraw.Draw(im).polygon([tuple(q) for q in px(p)],fill=255);return np.asarray(im)>127 # row 0 = south edge (y=Y0)
def main():
    r=np.random.default_rng(12);N=lambda s:(lambda n:n/n.std())(gf(r.normal(size=(H,W)),s,mode='reflect'));n3,n8,n25,n70=N(2.2),N(7),N(24),N(70);nn=n3*.35+n8*.6+n25*.5
    pin,pout=poly(edge(1.10)),poly(edge(1.19));path=pout&~pin;pond=poly(edge(.99));sq=edge(1.19);A_=np.arctan2(sq[:,1]+133,sq[:,0]+20);t_=np.minimum(61.5/np.maximum(np.abs(np.cos(A_)),1e-6),61.5/np.maximum(np.abs(np.sin(A_)),1e-6));PV=sq+(np.stack([-20+np.cos(A_)*t_,-133+np.sin(A_)*t_],1)-sq)*5/7.;inside=poly(PV);lawn=~path&~pond;dp=edt(~path)*ST;din=edt(path)*ST # metres to the path; from inside to its edge
    things=json.load(open(D+'park_things.json'));T=[t for t in things if t[0][:4] in('tree','jaca')];yy,xx=np.mgrid[0:H,0:W];xx=X0+(xx+.5)*ST;yy=Y0+(yy+.5)*ST
    # along the path the grass is trodden away, more on the inside of bends and where people cut a corner
    k=np.exp(-(dp/(.42+.30*np.clip(n70+.4,0,2)+.10*np.clip(n8,-2,2)).clip(.12))**1.6);bare=k*(.75+.35*np.clip(nn,-1,1))
    ways=[] # short cuts: from the pavement to the path, from the path to the water, between the trees
    E=edge(1.145);R_=edge(1.0);cx,cy=-20.,-133.;hb=58.5
    for i in(40,118,205,262,330,402,470,548,610,690,745,820):
        a=E[i%len(E)];b=PV[(i+int(r.integers(-16,16)))%len(E)];ways.append((a,b,.42 if r.random()<.5 else .30,r.uniform(.55,1.)))
    for i in(70,160,300,380,520,585,655,790):ways.append((E[i],R_[(i+int(r.integers(-14,14)))%len(E)]*1.,.34,r.uniform(.5,.9)))
    for a,b,w,s in ways:
        t=np.linspace(0,1,70)[:,None];d=(b-a);q=np.array([-d[1],d[0]]);p=a+d*t+q*(r.normal(0,.10)*np.sin(t*np.pi)+r.normal(0,.035)*np.sin(t*2*np.pi)+r.normal(0,.02)*np.sin(t*5*np.pi));im=Image.new('L',(W,H),0);ImageDraw.Draw(im).line([tuple(v) for v in px(p)],fill=255,width=1);e=edt(np.asarray(im)<128)*ST;bare=np.maximum(bare,s*np.exp(-(e/(w*(1+.28*np.clip(n25,-1.5,1.5))))**2)*(.62+.45*np.clip(nn+.3,-1,1)))
    # below the crowns: thin grass, earth and leaves, thickest round the trunk; the leaves lie further out on the lee side
    shade=np.zeros((H,W));leaf=np.zeros((H,W))
    for q in T:
        x,y=q[1:3];rad=2.3*r.uniform(.8,1.25);e=np.hypot(xx-x,yy-y);shade=np.maximum(shade,np.exp(-(e/rad)**2.4)*r.uniform(.55,.95));e2=np.hypot(xx-x-.8,yy-y-.5);leaf=np.maximum(leaf,np.exp(-(e2/(rad*1.75))**2)*r.uniform(.45,1.))
    bare=np.maximum(bare,shade*(.62+.55*np.clip(nn,-1.2,1.)));spots=np.clip((n25*.8+n8*.45-1.75)/.5,0,1)*.75;bare=np.maximum(bare,spots);ew=np.exp(-(edt(inside)*ST/.40)**1.5);bare=np.maximum(bare,ew*(.55+.4*np.clip(nn,-1,1)))
    leaf*=np.clip(.55+.5*n3+.35*n8,0,1.3);dry=np.clip(.46+.20*n70+.13*n25+.07*n8,0,1);dry=np.clip(dry+.25*np.clip(bare*2-.3,0,1)-.18*np.exp(-((edt(~pond)*ST)/2.2)**2),0,1)
    # clover and greener tufts, where dogs have been
    for _ in range(170):
        x,y=r.uniform(X0+3,X0+SX-3),r.uniform(Y0+3,Y0+SY-3);s=r.uniform(.12,.42);g=np.hypot(xx[int((y-Y0)/ST)-14:int((y-Y0)/ST)+14,int((x-X0)/ST)-14:int((x-X0)/ST)+14]-x,yy[int((y-Y0)/ST)-14:int((y-Y0)/ST)+14,int((x-X0)/ST)-14:int((x-X0)/ST)+14]-y);v=dry[int((y-Y0)/ST)-14:int((y-Y0)/ST)+14,int((x-X0)/ST)-14:int((x-X0)/ST)+14];v-=.38*np.exp(-(g/s)**2)
    # the path itself: grass creeps in at its edges, leaves gather there, the middle is trodden hard, hollows stay damp
    creep=np.clip((.40+.28*n8+.22*n25-din)/.16,0,1);pl=np.exp(-(din/.55)**2)*np.clip(.35+.6*n8+.3*n3,0,1);damp=np.clip((n25*.7+n70*.5+n8*.25-1.05)/.6,0,1)
    A=np.zeros((H,W,3));A[lawn]=np.stack([bare,leaf,dry],-1)[lawn];A[path]=np.stack([creep,pl,damp],-1)[path];A[pond]=(0,0,.4);Image.fromarray((A[::-1].clip(0,1)*255).round().astype('u1')).save(D+'parkmask.png');print('park ground',W,H,'bare',round(float((A[lawn][:,0]>.5).mean()),3),'leaves',round(float((A[lawn][:,1]>.4).mean()),3),'dry',A[lawn][:,2].mean().round(2))
if __name__=='__main__':open('/proc/self/oom_score_adj','w').write('1000');main()
