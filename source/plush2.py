# the mascot, second edition: tufted plush, sewn panels, a vest that hangs like cloth, a helmet that rests on the pile (units: 1 = 1/8 of its width)
import bpy,numpy as np,math
from mathutils import Matrix as X,Vector
from scipy.spatial import cKDTree
import clawd
from clawd import rbox,f3,n3,boxuv
from mats import *
SEAM=(.62,.045)
def seam(V,N,h=(4,2.3,2.6),r=.42,c=(0,0,4.)):
    """distance along the surface from the two seams that join the front and the back panel to the band between them; and the side of it"""
    a=np.arccos(np.clip(np.abs(N[:,1])/np.maximum(np.linalg.norm(N,axis=1),1e-9),0,1));P=np.abs(V-np.array(c));edge=P[:,1]>h[1]-r*1.02;d=(a-math.radians(66))*r;far=np.where(edge,d,np.where(P[:,1]<=h[1]-r,(h[1]-P[:,1]),-9.));return far
def body(me0):
    """pulls the cloth in where the panels are sewn together"""
    h=(4,2.3,2.6);c=np.array([0,0,4.]);V,T,Nn=rbox(h,.42,72,puff=.10);V=V+Nn*((f3(V*.55)-.45)*.16)[:,None];V=V+c;d=seam(V,Nn,h);pk=.55+.45*np.sin(V[:,0]*5.1+1.3*np.sin(V[:,2]*4.3))*np.sin(V[:,2]*5.7+V[:,0]*1.9)
    V=V-Nn*(.135*np.exp(-(d/.10)**2)+.045*pk*np.exp(-(d/.34)**2))[:,None];return V,T,Nn
def tufts(V,T,n,L=.098,seed=1,space=.080,under=None,rad=.0043,seams=False,pull=.40):
    """plush pile: fibres lean together in tufts, tufts lie the way the cloth was brushed"""
    r=np.random.default_rng(seed);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];N_=np.cross(b-a,c-a);ar=np.linalg.norm(N_,axis=1);N_/=ar[:,None]+1e-12
    def pick(n,r):k=r.choice(len(T),n,p=ar/ar.sum());u=r.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];return k,a[k]+(b[k]-a[k])*u[:,:1]+(c[k]-a[k])*u[:,1:]
    k,p=pick(n,r)
    if under is not None:
        from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
        S=rs.EmbreeScene();TriangleMesh(S,under[0].astype('f4'),under[1].astype('i4'));z=S.run((p-N_[k]*.02).astype('f4'),N_[k].astype('f4'),query='DISTANCE');o_=z>.9;p,k=p[o_],k[o_]
    n=len(p);G=.45
    def lean(p,N,r,s):
        fld=np.stack([f3(p*.9+o,3)-.44 for o in(0,31.7,77.1)],1)*3.2;cl=np.stack([n3(p*4.+o)-.5 for o in(5,41,83)],1)*1.3;d=N*1.15+fld*.42+cl*.45+r.normal(size=(len(p),3))*s+np.array([0,0,-G]);d/=np.linalg.norm(d,axis=1,keepdims=True);dn=(d*N).sum(1,keepdims=True);d=d+N*np.maximum(.35-dn,0);return d/np.linalg.norm(d,axis=1,keepdims=True)
    m=int(ar.sum()/2/(space**2*.87));kc,pc=pick(int(m*2.2),r) # evenly spread middles of the tufts
    tr=cKDTree(pc);keep=np.ones(len(pc),bool)
    for i,q in enumerate(tr.query_ball_point(pc,space*.80)):
        if keep[i]:
            for j in q:
                if j>i:keep[j]=False
    pc,kc=pc[keep],kc[keep];dc=lean(pc,N_[kc],r,.40);Lc=L*r.uniform(.75,1.2,(len(pc),1));d=lean(p,N_[k],r,.26);l=L*r.uniform(.60,1.12,(n,1));dist,i=cKDTree(pc).query(p,workers=4);mt=.45+1.1*np.clip((f3(p*1.6+51.,3)-.28)/.32,0,1);w=(pull*mt[:,None]*r.uniform(.4,1.3,(n,1))).clip(0,.85)*np.clip(1.25-dist[:,None]/(space*1.1),.2,1)
    if seams:
        s=seam(p,N_[k]);g=np.exp(-(s/.070)**2)[:,None];l=l*(1-.66*g);w=w*(1-g)
    root=p-N_[k]*l*.15;tip=p+d*l;mid=p+(d*.5+N_[k]*.15)*l;tc=pc[i]+dc[i]*Lc[i];tip=tip+(tc-tip)*w;mid=mid+(pc[i]+(dc[i]*.5+N_[kc][i]*.12)*Lc[i]-mid)*w*.45
    return np.stack([root,mid,tip],1),np.tile([1.,.9,.35],n)*rad
def curves(name,q,rad,mat):
    hc=bpy.data.hair_curves.new(name);n=len(q);hc.add_curves([3]*n);hc.attributes['position'].data.foreach_set('vector',q.astype('f4').ravel());at=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',rad.astype('f4'));hc.materials.append(M(mat));return hc
def arr(me):
    V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);T=np.zeros(len(me.polygons)*3,'i4');me.polygons.foreach_get('vertices',T);return V.reshape(-1,3).astype('f8'),T.reshape(-1,3)
