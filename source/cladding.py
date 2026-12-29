"""the white glazed panels of the cross on a building site: fired one by one, so no two are quite the same white; a film of dust, thin runs below the joints, and scuffs where people walk on it.
soil(light, distances in the photograph, distances in the light model, face every pixel shows, camera) changes the light in place"""
import numpy as np,numba as nb,math
from patina import noise,fbm,sm
D_='./web/';_P=None
def panels():
    """for every face of the light model: how much brighter and how much bluer its panel is, how far it looks up, and whether it is glazed at all"""
    global _P
    if _P is None:
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc;out=[]
        for k,f in enumerate(('b_stone','b_crew')):
            z=np.load(D_+f+'.npz');T=z['T'];g=z['M'][T[:,0]]=='cr_glaze';q=np.zeros((len(T),4),'f4');t=T[g];V=z['V'].astype(float);u,i=np.unique(np.round(V[t.ravel()]/.002).astype(int),axis=0,return_inverse=True);i=i.reshape(-1,3);n=len(u)
            c=cc(coo_matrix((np.ones(2*len(i)),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),shape=(n,n)),directed=False)[1][i[:,0]].astype(int)
            c=n+c;at=[[] for _ in range(n)] # every panel is a flat pyramid: the four faces that meet in one tip, all round it
            for j,w in enumerate(i):
                for x in w:at[x].append(j)
            for x,js in enumerate(at):
                if len(js)==4:
                    ring=np.concatenate([[y for y in i[j] if y!=x] for j in js])
                    if len(ring)==8 and np.all(np.unique(ring,return_counts=True)[1]==2):c[js]=x
            c=np.unique(c,return_inverse=True)[1].ravel();r=np.random.default_rng(77+k);a=r.normal(size=(c.max()+1,2)).clip(-2.2,2.2);odd=r.random(c.max()+1)<.05 # a few come from another firing
            e=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12;q[g,0]=.036*a[c,0]-.075*odd[c];q[g,1]=.018*a[c,1]-.030*odd[c];q[g,2]=e[:,2];q[g,3]=1;out.append(q);print(f,'glazed panels',c.max()+1,'faces',int(g.sum()))
        _P=np.vstack(out+[np.zeros((1,4),'f4')])
    return _P
@nb.njit(parallel=True,fastmath=True,cache=True)
def _soil(L,Z,G,p,R,f,cx,cy,amount):
    H,W=Z.shape
    for i in nb.prange(H):
        for j in range(W):
            if G[i,j,3]<.5:continue
            D=Z[i,j];u=(j+.5-cx)/f;v=(cy-i-.5)/f;px=D/f
            x=p[0]+D*(R[0,0]*u+R[1,0]*v+R[2,0]);y=p[1]+D*(R[0,1]*u+R[1,1]*v+R[2,1]);z=p[2]+D*(R[0,2]*u+R[1,2]*v+R[2,2]);nz=G[i,j,2]
            film=sm(fbm(x*.55+7,y*.55,z*.38,4),.36,.70);soft=min(1.,.045/px);run=sm(noise(x*6.1+3,y*6.1,z*.50)*.62+noise(x*15.,y*15.,z*1.2)*.38,.50,.76);run=run*soft+.22*(1-soft)
            k=.030+.075*film+.17*run*(.35+.65*film)*(1.-sm(nz,.3,.8))
            up=sm(nz,.45,.85)
            if up>0:k+=up*(.03+.07*sm(fbm(x*1.7+31,y*1.7,z,3),.36,.78)+.05*sm(noise(x*9.,y*9.,2.),.62,.92)*soft)
            if nz<-.35:k*=.45
            k*=amount;t=1+G[i,j,0]*amount;L[i,j,0]*=t*(1-.90*k);L[i,j,1]*=t*(1-.95*k);L[i,j,2]*=t*(1+G[i,j,1]*amount)*(1-1.04*k) # grey dust of the building site: the cross is new, and rust or lichen would look like gilding on it
def soil(L,Dt,Dw,pr,c,amount=1.5):
    P=panels();G=P[np.where((pr>=0)&(pr<len(P)-1),pr,len(P)-1)]
    if G[...,3].sum()<200:return 0
    Z=np.where(np.isfinite(Dt)&(Dt<900),Dt,900.).astype('f4');G[...,3]*=(np.abs(Z-Dw)<.012*Z+.35)&(Z<800)
    _soil(L,Z,G.astype('f4'),c.p.astype('f8'),c.R.astype('f8'),float(c.f),float(c.cx),float(c.cy),float(amount));return int(G[...,3].sum())
