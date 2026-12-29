"""the end walls of the site cabins that face the square: ribbed sheet with rain streaks, a window with its shutter half down, the air conditioner with its pipe, a downpipe.  cabinend.put() in the scene"""
import math,numpy as np
D='./'
ENDS=((40.4,-52,.15,-.35,0,.92),(40.4,-52,2.8,.42,1,.42),(-80,-46,.15,.35,0,.55),(-80,-46,2.8,-.40,1,.30),(-77.2,-46,.15,.30,1,.75)) # x, y, foot, where the window is, air conditioner, how far the shutter is down
def build(fine=True):
    from clutter import Kit,hx
    K=Kit(fine);PALE=hx('C9C5B6');RUST=hx('6E4A32');SOOT=hx('6A6458')
    for i,(x,y,z,w,ac,down) in enumerate(ENDS):
        g=np.random.default_rng(910+i);P=lambda u,d,h:np.array([x+u,y-3.-d,z+h]);nu,nv=97,33;U=np.linspace(-1.12,1.12,nu);H=np.linspace(.17,2.49,nv);G=np.zeros((nu,nv,3));C=np.zeros((nu,nv,3));s0=g.uniform(-1.1,1.1,9);sw=g.uniform(.012,.05,9);sl=g.uniform(.3,1.6,9);sa=g.uniform(.15,.5,9);q=g.uniform(0,7,6)
        for a,u in enumerate(U if fine else ()):
            f=(u/.187)%1;rib=np.clip(min(f,1-f)/.09-1.2,0,1)
            for b,h in enumerate(H):
                G[a,b]=P(u,.004+.022*rib,h);t=2.5-h;d=min(.8,.10+.40*math.exp(-(h-.15)/.22)+float((sa*np.exp(-((u-s0)/sw)**2)*np.exp(-t/sl)).sum())+.10*math.sin(u*1.7+q[0])*math.sin(h*2.1+q[1]));r=.35*math.exp(-(h-.15)/.10)*(.5+.5*math.sin(u*9+q[2]))
                C[a,b]=(PALE*(1-d)+SOOT*d)*(1-r)+RUST*r
        if fine:K.sheet('plastic',G,C)
        W,Hh,h0=.95,1.02,1.50;K.box('win' if fine else 'plastic',P(w,.045,h0),(W,.02,Hh),0.,(.2,.6,0) if fine else (.05,.06,.07))
        for u,h,a,b in((w-W/2,h0,.055,Hh+.055),(w+W/2,h0,.055,Hh+.055),(w,h0-Hh/2,W,.055),(w,h0,.04,Hh)):K.box('plastic',P(u,.055,h),(a,.05,b),0.,(.60,.59,.55))
        K.box('plastic',P(w,.09,h0+Hh/2+.09),(W+.14,.15,.19),0.,(.57,.555,.51));K.box('galv',P(w,.08,h0-Hh/2-.045),(W+.16,.13,.02),0.,(1,1,1))
        n=int(Hh*down/.045);S=np.zeros((2,n*4+1,3));M=np.zeros((2,n*4+1,3))
        for k in range(n*4+1):
            for e,u in enumerate((w+W/2-.03,w-W/2+.03)):S[e,k]=P(u,.068+.007*math.sin((k%4)/4*math.pi),h0+Hh/2-k*.045/4);M[e,k]=np.array([.47,.46,.43])*(.72 if k%4==0 else 1.)
        if fine:K.sheet('plastic',S,M)
        else:K.box('plastic',P(w,.071,h0+Hh/2-n*.0225),(W-.06,.012,n*.045),0.,(.44,.43,.40))
        if ac:
            u,h=(-.60 if w>0 else .62),1.80;K.box('plastic',P(u,.24,h),(.80,.29,.56),0.,(.55,.54,.50));a=np.arange(28)*2*math.pi/28;ring=lambda r,d:np.array([P(u-.12+r*math.cos(t),d,h+r*math.sin(t)) for t in a]);K.add('plastic',ring(.225,.389),[(0,j,j+1) for j in range(1,27)],(.035,.035,.04))
            for r in(.06,.12,.18,.225) if fine else ():K.tube('plastic',ring(r,.394),.004,4,(.42,.41,.38),True)
            for t in(0,1,2,3) if fine else ():K.tube('plastic',[P(u-.12-.22*math.cos(t*math.pi/4),.396,h-.22*math.sin(t*math.pi/4)),P(u-.12+.22*math.cos(t*math.pi/4),.396,h+.22*math.sin(t*math.pi/4))],.004,4,(.42,.41,.38))
            for e in(-.3,.3):K.box('galv',P(u+e,.20,h-.30),(.035,.38,.035),0.,(1,1,1));K.box('galv',P(u+e,.03,h-.42),(.035,.03,.28),0.,(1,1,1))
            K.tube('plastic',[P(u+.40,.12,h-.10),P(u+.50,.09,h-.12),P(u+.54,.05,h),P(u+.54,.045,2.49)],.022,8 if fine else 4,(.62,.61,.57))
            if fine:K.tube('cable',[P(u+.40,.12,h-.18),P(u+.47,.10,h-.34),P(u+.44,.05,h-.62),P(u+.44,.04,.3)],.009,6,(1,1,1))
        s=1 if w<0 else -1;K.tube('plastic',[P(-s*1.06,.07,2.50),P(-s*1.06,.06,.05)],.036,10 if fine else 5,(.50,.49,.46));[K.box('galv',P(-s*1.06,.05,h),(.10,.06,.02),0.,(1,1,1)) for h in(.5,1.4,2.3)]
    return [(m,np.vstack(d[0]),np.vstack(d[1]),np.vstack(d[2])) for m,d in K.q.items()]
def put():
    import bpy
    from mats import mk,link
    from clutter import uvs
    for o in [o for o in bpy.data.objects if o.name.startswith('site|cabinend|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    n={}
    for m,v,t,c in build():link(mk('site|cabinend|'+m,v.astype('f4'),t.astype('i4'),uvs(v,t),c.clip(0,1.7).astype('f4'),m,1 if m in('plastic','galv','cable') else 0,None,35),col=bpy.data.collections['site']);n[m]=len(t)
    print('end walls of the cabins, faces:',n)
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000')
    for m,v,t,c in build()+[('page: '+m,v,t,c) for m,v,t,c in build(False)]:
        a=v[t];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);l=np.linalg.norm(n,axis=1);print(m,len(t),v.min(0).round(2),v.max(0).round(2),'colour',c.min().round(2),c.max().round(2),'empty faces',int((l<1e-10).sum()),'towards the square %.2f'%((n[:,1]<0)*l).sum().__truediv__(l.sum()))
