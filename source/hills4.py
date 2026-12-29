"""the wooded hills behind the city with ravines and spurs: the large shapes stay where they are (photographs already taken show them), the mesh becomes five times finer.  python3 hills4.py [look] -> hillsfine.npz"""
import numpy as np,pickle,sys
from scipy.ndimage import map_coordinates,gaussian_filter
from land import vn,fbm
F=5
def ridged(x,y,o,seed):return sum((1-np.abs(2*vn(x*2**k+19*k,y*2**k+37*k,seed+k)-1))**2*.5**k for k in range(o))/sum(.5**k for k in range(o))
def build():
    V=np.load('hillsnow2.npz')['V'].astype('f8');R,_=pickle.load(open('web/r_city.old.pkl','rb'));T=[b[2] for b in R['static'] if b[0]=='hills'][0];OV,OT=[],[];o=0
    for a in(0,3640):
        G=V[a:a+3640].reshape(140,26,3);G=np.stack([gaussian_filter(G[...,k],(.0,.0)) if k<2 else gaussian_filter(G[...,2],(.45,.45)) for k in range(3)],-1);n,m=139*F+1,25*F+1;I,J=np.meshgrid(np.linspace(0,139,n),np.linspace(0,25,m),indexing='ij');P=np.stack([map_coordinates(G[...,k],[I,J],order=3,mode='nearest') for k in range(3)],-1)
        x,y,z=P[...,0],P[...,1],P[...,2].copy()
        # which way is up the slope: ravines run down it, so the pattern is drawn out along that way
        gx,gy=np.gradient(gaussian_filter(z,F*1.2));ax,bx=np.gradient(x);ay,by=np.gradient(y);det=ax*by-bx*ay+1e-9;sx,sy=(gx*by-gy*ay)/det,(-gx*bx+gy*ax)/det;l=np.hypot(sx,sy)+1e-6;sx,sy=gaussian_filter(sx/l,F*2),gaussian_filter(sy/l,F*2);l=np.hypot(sx,sy)+1e-6;sx/=l;sy/=l
        wx,wy=60*(fbm(x/260,y/260,3,71)-.5),60*(fbm(x/260+9,y/260+4,3,72)-.5);X,Y=x+wx,y+wy
        def lay(la,lb,seed): # the noise, 'lb' long down the slope and 'la' wide across it, blended over eight fixed directions
            q=np.zeros_like(x);w=np.zeros_like(x);th=np.arctan2(sy,sx)
            for k in range(8):
                t=k*np.pi/8;c,s=np.cos(t),np.sin(t);e=np.maximum(np.cos(2*(th-t)),0)**6;u,v=(X*c+Y*s)/lb,(-X*s+Y*c)/la;q+=e*ridged(u+50,v+50,2,seed+7*k);w+=e
            return q/np.maximum(w,1e-6)
        h=np.clip((z-20)/160,0,1);h=h*h*(3-2*h);d=-34*(lay(300,1300,101)-.45)-15*(lay(120,520,201)-.45)+6*(fbm(x/75,y/75,3,301)-.5);top=np.clip((z-gaussian_filter(z,F*3))/40,0,1);d*=h*(1-.35*top)
        for tx,ty in((5596.,1879.),(5291.,2690.)):d*=np.clip((np.hypot(x-tx,y-ty)-130)/300,0,1) # firm ground for the church and the mast on the ridge
        P[...,2]=z+d
        K=np.arange(n*m).reshape(n,m);A,B,C,D=K[:-1,:-1],K[1:,:-1],K[1:,1:],K[:-1,1:];t=np.concatenate([np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,D],-1).reshape(-1,3)]);p=P.reshape(-1,3);nz=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])[:,2]
        if np.median(nz)<0:t=t[:,::-1]
        OV.append(p);OT.append(t+o);o+=len(p);print('ridge',a,'moved by',np.percentile(np.abs(P[...,2]-z),[50,95,100]).round(1),'m')
    q=(T>=7280).all(1);c=V[T].reshape(-1,3,3);ar=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1);q&=ar>1;u,i=np.unique(T[q],return_inverse=True);OV.append(V[u]);OT.append(i.reshape(-1,3)+o)
    return np.vstack(OV).astype('f4'),np.vstack(OT).astype('i4')
if __name__=='__main__':
    V,T=build();np.savez('hillsfine.npz',V=V,T=T);print('corners',len(V),'faces',len(T),'height up to',V[:,2].max().round(1))
    if 'look' in sys.argv:
        from rays import *
        from pdefs import PL
        import cv2
        V0=np.load('hillsnow2.npz')['V'].astype('f4');R,_=pickle.load(open('web/r_city.old.pkl','rb'));T0=[b[2] for b in R['static'] if b[0]=='hills'][0];s=np.array([.70,-.63,.33]);s/=np.linalg.norm(s)
        for nm,box in(('ring6',(0,380,1000,640)),('aerial',(1300,380,2400,640))):
            out=[]
            for v,t in((V0,T0),(V,T)):
                c=Cam(**PL[nm]);S=scene([(v,t)])[0];Z,pr=depth(S,c,prim=True);x0,y0,x1,y1=box;Z,pr=Z[y0:y1,x0:x1],pr[y0:y1,x0:x1];d=c.rays()[y0:y1,x0:x1];N=np.zeros_like(v);n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);[np.add.at(N,t[:,k],n) for k in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;N*=np.sign(N[:,2:]+1e-9)
                hit=np.isfinite(Z);P=(c.p+d*np.where(hit,Z,1)[...,None]).astype('f4');q=t[pr.clip(0)];w=1/np.maximum(np.linalg.norm(v[q]-P[...,None,:],axis=-1),1.);w/=w.sum(-1,keepdims=True);M=(N[q]*w[...,None]).sum(-2);M/=np.linalg.norm(M,axis=-1)[...,None]+1e-9
                sh=S.run((P+M*6+np.array([0,0,3],'f4')).reshape(-1,3).astype('f4'),np.tile(s[None].astype('f4'),(P.shape[0]*P.shape[1],1)),query='OCCLUDED').reshape(hit.shape)!=0 if False else S.run((P+M*6+np.array([0,0,3],'f4')).reshape(-1,3).astype('f4'),np.tile(s[None].astype('f4'),(P.shape[0]*P.shape[1],1)),output=1)['primID'].reshape(hit.shape)>=0
                L=.28+(M@s).clip(0,1)*1.3*~sh;f=np.exp(-Z/9000)[...,None];col=np.array([.28,.36,.30])*L[...,None]*f+(1-f)*np.array([.78,.74,.68]);im=np.where(hit[...,None],col,np.array([.88,.84,.78]));out.append(im)
            cv2.imwrite('web/hl_%s.jpg'%nm,(np.vstack(out).clip(0,1)*255).astype('u1'),[1,93])
