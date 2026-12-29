"""the panels of the plush are sewn together: a seam round the front panel and one round the back, where the edges are roundest. The cloth is drawn in along it and puckers,
the pile is shorter there and leans over the seam from either side.   python3 seams.py: fur_raw.npz (furout.py) -> seams.npz;   put(): into the renderer's scene (shared shapes, so every mascot has them)"""
import sys,numpy as np
D_='./'
A,W=.185,.105       # how deep the seam lies and how wide it is (the body is 8.8 wide, the pile .145 long)
CREASE,FAR=.105,.36 # the puckers beside it: how deep, and how far they run
def noise1(s,L,seed):
    r=np.random.default_rng(seed);n=max(4,int(round(L)));g=r.normal(size=n);x=(s*n)%n;i=np.floor(x).astype(int);f=x-i;f=f*f*(3-2*f);return g[i%n]*(1-f)+g[(i+1)%n]*f
def lines(V,N,T):
    """points of the two seams with their normal and their place along the seam (0..1)"""
    from scipy.sparse import coo_matrix
    n=len(V);e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.vstack([e,e[:,::-1]]);M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();M.data[:]=1;dg=np.asarray(M.sum(1)).ravel();S=N.astype('f8').copy()
    for _ in range(60):S=.4*S+.6*(M@S)/dg[:,None]
    S/=np.linalg.norm(S,axis=1,keepdims=True);out=[]
    for sg in(-1,1):
        h=sg*S[:,1]-.665;a,b=T[:,[0,1,2]].ravel(),T[:,[1,2,0]].ravel();k=(h[a]*h[b]<0)&(a<b);a,b=a[k],b[k];t=h[a]/(h[a]-h[b]);P=V[a]+(V[b]-V[a])*t[:,None];Q=S[a]+(S[b]-S[a])*t[:,None];th=np.arctan2(P[:,2]-3.97,P[:,0]);i=np.argsort(th);P,Q=P[i],Q[i]
        # draw the line smooth: a mean along it
        m=9;w=np.ones(2*m+1)/(2*m+1);pad=lambda X:np.vstack([X[-m:],X,X[:m]]);P=np.stack([np.convolve(pad(P)[:,c],w,'valid') for c in range(3)],1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L=l[-1]+np.linalg.norm(P[0]-P[-1]);print('seam',len(P),'points, length',L.round(1));out.append((P,Q,l/L,np.full(len(P),sg)))
    return [np.concatenate([q[i] for q in out]) for i in range(4)]
class Sewn:
    def __init__(s,V,N,T):
        from scipy.spatial import cKDTree
        s.P,_,s.u,s.g=lines(V,N,T);s.K=cKDTree(s.P);s.B=cKDTree(V);s.N=N
    def at(s,p):
        """for places on the skin: distance to the seam, direction to it along the skin, place along it, normal of the skin"""
        d,j=s.K.query(p,workers=4);_,i=s.B.query(p,workers=4);n=s.N[i].astype('f8');t=s.P[j]-p;t-=n*(t*n).sum(1,keepdims=True);l=np.linalg.norm(t,axis=1);return l,t/np.maximum(l,1e-6)[:,None],s.u[j]+s.g[j]*.25+.25,n
    def sink(s,d,u):
        """how far the skin is drawn in, and how steeply it falls towards the seam"""
        a=A*(1+.30*noise1(u,37,3)*.6);g=np.exp(-(d/W)**2);c=np.clip(noise1(u,84,5)*.75+noise1(u,151,6)*.45-.12,0,1.6)*CREASE;return a*g+c*np.exp(-d/FAR)*(1-np.exp(-(d/.03)**2)*.3),a*g*2*d/W**2+c*np.exp(-d/FAR)/FAR
    def skin(s,V):d,t,u,n=s.at(V);h,_=s.sink(d,u);return V-n*h[:,None]
    def pile(s,P):
        """threads (n,3 points,3): moved with the skin, turned with it, shorter at the seam"""
        p=P[:,0].astype('f8');d,t,u,n=s.at(p);h,q=s.sink(d,u);v=P.astype('f8')-p[:,None];up=(v*n[:,None]).sum(2);v=v+t[:,None]*(up*np.minimum(q,1.1)[:,None])[...,None];k=1-.74*np.exp(-(d/.095)**2);return ((p-n*h[:,None])[:,None]+v*k[:,None,None]).astype('f4')
def finer(V,T,size,more,rounds=7):
    """edges longer than size(their middle) are halved, again and again; no gaps arise, for a halved edge is halved on both sides. more(p): puts the new corners on the true surface"""
    V=np.asarray(V,'f8');T=np.asarray(T,'i8')
    for _ in range(rounds):
        e=np.sort(np.stack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1).reshape(-1,2),1);k=e[:,0]*len(V)+e[:,1];u,i,j=np.unique(k,return_index=True,return_inverse=True);E=e[i];mid=(V[E[:,0]]+V[E[:,1]])/2;cut=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)>size(mid)
        if not cut.any():break
        n=np.full(len(u),-1);n[cut]=np.arange(cut.sum())+len(V);V=np.vstack([V,more(mid[cut])]);m=n[j].reshape(-1,3);c=(m>=0).sum(1);out=[T[c==0]]
        q=c==3;a,b,d=T[q].T;x,y,z=m[q].T;out+=[np.stack(t,1) for t in((a,x,z),(x,b,y),(z,y,d),(x,y,z))]
        q=np.where(c==1)[0];r=np.argmax(m[q]>=0,1);a,b,d=(T[q,(r+w)%3] for w in range(3));x=m[q,r];out+=[np.stack(t,1) for t in((a,x,d),(x,b,d))]
        q=np.where(c==2)[0];r=(np.argmin(m[q]>=0,1)+1)%3;a,b,d=(T[q,(r+w)%3] for w in range(3));x,y=m[q,r],m[q,(r+1)%3];out+=[np.stack(t,1) for t in((x,b,y),(a,x,y),(a,y,d))]
        T=np.vstack(out)
    return V,T
def page(V,T,fine):
    """the page's body with its two seams: the grid grows finer beside them. fine: size of the faces in the furrow"""
    from scipy.spatial import cKDTree
    if not hasattr(page,'s'):z=np.load(D_+'fur_raw.npz');page.v,page.n=z['V'].astype('f8'),z['N'].astype('f8');page.k=cKDTree(page.v);page.s=Sewn(page.v,page.n,z['T'])
    def more(p):_,i=page.k.query(p);return p-page.n[i]*((p-page.v[i])*page.n[i]).sum(1,keepdims=True)
    def size(p):d=page.s.K.query(p)[0];return np.where(d<.17,fine,np.where(d<.40,fine*2.4,9.))
    o=len(T);V,T=finer(V,T,size,more);d,_,u,n=page.s.at(V);h,_=page.s.sink(d,u);V=V-n*h[:,None];f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);m=np.zeros_like(V)
    for a in range(3):np.add.at(m,T[:,a],f)
    print('seams in the page: faces',o,'->',len(T));return V,T,m/(np.linalg.norm(m,axis=1,keepdims=True)+1e-12)
def put(again=False):
    import bpy
    z=np.load(D_+'seams.npz');src=lambda n:next(o for o in bpy.data.objects if o.type=='EMPTY' and o.name.split('.')[0]==n and o.instance_collection)
    me=src('c_body').instance_collection.objects[0].data;assert len(me.vertices)==len(z['V']),(len(me.vertices),len(z['V']));me.vertices.foreach_set('co',z['V'].astype('f4').ravel());me.update();n=0
    for c in bpy.data.hair_curves:
        for k in('fuzz','fuzzv'):
            if len(c.points)==3*len(z['P_'+k]) and c.materials and c.materials[0].name.split('.')[0]=='fuzz':
                P=np.empty(len(c.points)*3,'f4');c.points.foreach_get('position',P);w=np.abs(P.reshape(-1,3)-z['R_'+k].reshape(-1,3)).max()
                if w>1e-3 and not again:print(c.name,'has other threads than the ones the seams were made for',w);continue
                c.points.foreach_set('position',z['P_'+k].ravel());c.update_tag();n+=1
    bpy.context.view_layer.update();print('seams sewn: threads of',n,'coats')
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');z=np.load(D_+'fur_raw.npz');V,N,T=z['V'].astype('f8'),z['N'].astype('f8'),z['T'];S=Sewn(V,N,T);W2=S.skin(V);o=dict(V=W2.astype('f4'));print('skin drawn in by at most',np.linalg.norm(W2-V,axis=1).max().round(3))
    for k in('fuzz','fuzzv'):P=z['P_'+k];o['P_'+k]=S.pile(P);o['R_'+k]=P;print(k,'moved',(np.linalg.norm(o['P_'+k]-P,axis=2).max(1)>.01).mean().round(3),'of the threads; bad',int((~np.isfinite(o['P_'+k])).sum()))
    np.savez(D_+'seams.npz',**o);q=S.P;print('front seam from',q[S.g<0].min(0).round(2),'to',q[S.g<0].max(0).round(2),'| at half height',[tuple(p.round(2)) for p in q[(np.abs(q[:,2]-3.97)<.04)][:4]])
