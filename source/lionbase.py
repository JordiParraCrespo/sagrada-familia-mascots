"""the piece of rough stone that a carver leaves standing under and behind an unfinished head, so that it does not balance on its beard: split faces with the marks of a toothed chisel"""
import numpy as np
C0=np.array([-4.905,-57.415,1.13]);COL=(.60,.51,.36)
def noise(p,k,seed):
    """smooth value noise 0..1, k metres to a cell"""
    q=np.asarray(p,'f8')/k+100;i=np.floor(q).astype(np.int64);f=q-i;f=f*f*(3-2*f);s=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                j=i+[a,b,c];h=np.modf(np.abs(np.sin(j[...,0]*127.1+j[...,1]*311.7+j[...,2]*74.7+seed*53.3)*43758.5453))[0];s=s+h*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return s
def planes():
    P=[((0,0,-1),(0,0,.872)),((0,-1,.16),(0,-57.585,.95)),((1,.10,.30),(-4.55,-57.4,.93)),((-1,.06,.22),(-5.27,-57.4,.93)),((.04,1,.52),(-4.9,-57.165,.93)),((0,-.1,1),(-4.9,-57.4,1.43))]
    P+=[((.8,.75,.25),(-4.60,-57.23,1.0)),((-.85,.7,.35),(-5.21,-57.23,1.0)),((.9,-.62,.18),(-4.575,-57.545,1.0)),((-.75,-.8,.10),(-5.235,-57.545,1.0)),((.7,.1,.8),(-4.62,-57.4,1.27)),((-.65,.15,.8),(-5.19,-57.4,1.24)),((.25,.85,.75),(-4.8,-57.27,1.2)),((.5,-.3,.35),(-4.585,-57.5,1.12))]
    n=np.array([a for a,_ in P],float);n/=np.linalg.norm(n,axis=1,keepdims=True);d=((np.array([b for _,b in P])-C0)*n).sum(1);assert (d>0).all(),d;return n,d
def build(m=96,rough=1.):
    """m by m squares on each of six sides"""
    e=np.tan(np.linspace(-1,1,m+1)*np.pi/4);a,b=np.meshgrid(e,e,indexing='ij');o=np.ones_like(a);D=[];T=[];k=0
    for ax in range(3):
        for s in(-1,1):
            v=np.stack([o*s,a,b],-1);v=np.roll(v,ax,-1).reshape(-1,3);I=np.arange((m+1)**2).reshape(m+1,m+1)+k;q,w,x,y=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:];t=np.concatenate([np.stack([q,w,x],-1).reshape(-1,3),np.stack([q,x,y],-1).reshape(-1,3)]);D.append(v);T.append(t if s>0 else t[:,::-1]);k+=len(v)
    D=np.vstack(D);D/=np.linalg.norm(D,axis=1,keepdims=True);T=np.vstack(T);u,fi,iv=np.unique(np.round(D*1e6).astype(np.int64),axis=0,return_index=True,return_inverse=True);D=D[fi];T=iv.ravel()[T]
    n,d=planes();c=D@n.T;r=np.where(c>1e-6,d/np.maximum(c,1e-6),1e9);j=r.argmin(1);P=C0+D*r.min(1)[:,None];N=n[j]
    # split surfaces are not flat; the toothed chisel ran over them in its own direction on each
    h=(noise(P,.17,1)-.5)*.045+(noise(P,.055,2)-.5)*.016+(noise(P,.02,3)-.5)*.006*rough
    g=np.random.default_rng(6).normal(size=(len(n),3));g-=(g*n).sum(1,keepdims=True)*n;g/=np.linalg.norm(g,axis=1,keepdims=True);t=np.cross(n,g);s=(P*t[j]).sum(1)+.012*(noise(P,.09,4)-.5);along=noise(P,.06,5);tooth=np.abs(np.modf(s/.017)[0])*2-1;h=h-rough*.0042*(1-tooth**2)*(along>.36)
    low=P[:,2]<.905;P=P+N*np.where(low&(N[:,2]<-.5),0,h)[:,None];P[:,2]=np.maximum(P[:,2],.872);return P,T
def web(m=14):
    from web7 import vn
    V,T=build(m,0.);N=vn(V,T);f=(N*(V-C0)).sum(1);N*=np.sign(f)[:,None];return V,T,np.tile(np.array(COL)*(.92),(len(V),1)),N,np.zeros(len(V)),np.array(['stonenew']*len(V))
def put():
    from views2 import link,mk
    import bpy
    from mats import reg,lin
    @reg('rawmarble')
    def _(g,n):
        P=g.pos();n1=g.noise(P,3.2,5);n2=g.noise(P,38.,5,.65);c=g.mix(g.rng(n1,.35,.68),(.66,.575,.42,1),(.53,.44,.30,1));c=g.mix(g.rng(g.noise(g.vm('MULTIPLY',P,(9.,9.,2.2)),1.,5),.56,.74,0,.45),c,(.40,.30,.18,1));c=g.mix(g.rng(n2,.35,.72,0,.35),c,(.74,.67,.53,1));g.set(Base_Color=c,Roughness=.88,Normal=g.bump(g.add(g.mul(n2,.004),g.mul(g.noise(P,140.,3),.0012)),1.,1.))
    for o in [o for o in bpy.data.objects if o.name.startswith('site|lionbase|')]:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    V,T=build();link(mk('site|lionbase|rawmarble',V.astype('f4'),T.astype('i4'),None,None,'rawmarble',0,None,35),col=bpy.data.collections['site']);print('rough stone under the lion',len(T),V.min(0).round(3),V.max(0).round(3))
if __name__=='__main__':
    import json;V,T=build();print(len(V),len(T),V.min(0).round(3),V.max(0).round(3));m=json.load(open('web/out/scene.json'));tip=np.array(m['chisel']);print('chisel at',tip,'nearest corner of the stone %.3f m'%np.linalg.norm(V-tip,axis=1).min());v,t=web()[:2];print('page',len(t));n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);print('facing outwards %.3f'%((n*(V[T].mean(1)-C0)).sum(1)>0).mean())
