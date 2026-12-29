"""the toys taken again close up (closeup.py), laid into a photograph on the fly: into the one they were taken for, and into every other one from the same place, whatever it was framed like.
lay(L,D,name,cam) -> picture, distances, where close-ups lie (or None)"""
import json,os,glob,numpy as np,cv2,OpenEXR
from pdefs import PL
from rays import Cam
D_='./';TAG=os.environ.get('CLOSE','cu')
def twins(n,TAG=TAG):
    """photographs from the same place that have close-ups, the sharpest first"""
    p=np.array(PL[n]['p'],float);O=[]
    for f in glob.glob(D_+'bands/%s_*.json'%TAG):
        m=os.path.basename(f)[len(TAG)+1:-5]
        if m not in PL or np.abs(np.array(PL[m]['p'],float)-p).max()>1e-3:continue
        J=json.load(open(f))
        if J['parts']:O.append((0 if m==n else 1,-Cam(**PL[m]).f*J['k'],m,J))
    return [(m,J) for _,_,m,J in sorted(O,key=lambda o:o[:2])]
def limit(c,b,ids=(137,139,151)):
    """how far away the nearest of these toys begins that stand in this part of the picture"""
    o=[]
    for i,t in enumerate(json.load(open(D_+'web/out/scene.json'))['crew']):
        if i not in ids:continue
        s=t.get('s',1);v=c.R@(np.array(t['p'],float)+[0,0,4*s]-c.p)
        if v[2]<.5:continue
        x,y,r=c.cx+c.f*v[0]/v[2],c.cy-c.f*v[1]/v[2],5*s*c.f/v[2]
        if b[0]-r<x<b[2]+r and b[1]-r<y<b[3]+r:o.append(v[2]-5.2*s)
    return min(o) if o else 1e9
def lay(L,D,n,c,rim=12,least=1.15,TAG=TAG):
    """rim: over so many pixels a close-up passes into the photograph; least: it has to be so much finer than the photograph to be of use"""
    if TAG=='none':return L,D,None
    A=None
    for m,J in twins(n,TAG):
        q=Cam(**PL[m]);k=J['k'];s=q.f*k/c.f
        if s<least:continue
        K=np.array([[c.f,0,c.cx],[0,-c.f,c.cy],[0,0,1.]]);M=np.array([[q.f*k,0,q.cx*k],[0,-q.f*k,q.cy*k],[0,0,1.]]);W,H_=J['w'],J['h'];T=q.R@c.R.T # from a direction as this camera has it to the other one's axes
        N=max(1,int(round(s))) if abs(s-round(s))<.02 else max(2,int(np.ceil(s))) # so many samples across a pixel
        if A is None:A=np.zeros(D.shape,'f4');L=L.copy();D=D.copy();new=np.zeros(L.shape,'f4');Z=np.zeros(D.shape,'f4')
        for f,x0,x1,a,b in J['parts']:
            r={y.replace('ViewLayer.',''):h.pixels for p in OpenEXR.File(f if os.path.exists(f) else D_+'bands/'+os.path.basename(f),separate_channels=False).parts for y,h in p.channels.items()};P=np.asarray(r['Combined'],'f4');E=np.asarray(r.get('Depth.Z',r.get('Depth')),'f4').reshape(P.shape[:2]);h,w=E.shape
            from rows import cut
            X0=cut(x0,W);Y0=H_-cut(b,H_) # upper left corner of the part in its own big picture
            e=np.array([[X0,Y0],[X0+w,Y0],[X0+w,Y0+h],[X0,Y0+h]],float);u=np.c_[(e[:,0]-M[0,2])/M[0,0],(e[:,1]-M[1,2])/M[1,1],np.ones(4)]@T;u=u[u[:,2]>.05]
            if len(u)<4:continue
            x=c.cx+c.f*u[:,0]/u[:,2];y=c.cy-c.f*u[:,1]/u[:,2];i0,i1,j0,j1=max(0,int(np.floor(x.min()))),min(c.w,int(np.ceil(x.max()))),max(0,int(np.floor(y.min()))),min(c.h,int(np.ceil(y.max())))
            if i1-i0<4 or j1-j0<4:continue
            gx=(i0+(np.arange((i1-i0)*N)+.5)/N-c.cx)/c.f;gy=-(j0+(np.arange((j1-j0)*N)+.5)/N-c.cy)/c.f;d=np.stack(np.broadcast_arrays(gx[None],gy[:,None],1.),-1)@T.T;U=(M[0,2]+M[0,0]*d[...,0]/d[...,2]-X0-.5).astype('f4');V=(M[1,2]+M[1,1]*d[...,1]/d[...,2]-Y0-.5).astype('f4');z=d[...,2].astype('f4')
            B=cv2.remap(P[...,:3],U,V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);G=cv2.remap(E,U,V,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);G=np.where(G<1e9,G/np.maximum(z,1e-6),G) # along this camera's axis
            q0=np.minimum(np.minimum(U+.5,w-.5-U),np.minimum(V+.5,h-.5-V))/s # pixels of the photograph to the edge of the part
            sh=(j1-j0,N,i1-i0,N);B=B.reshape(sh+(3,)).mean((1,3));o=N//2;G=G.reshape(sh)[:,o,:,o];q0=q0.reshape(sh).min((1,3))
            # no soft rim where the part ends at the edge of the picture itself
            R=np.full(q0.shape,1e3,'f4');gx=np.arange(i0,i1)+.5;gy=np.arange(j0,j1)+.5;edge=[]
            q1=np.where(q0<=0,0,np.clip(q0/rim,0,1)) if rim else (q0>0)*1.
            lim=lambda v,a0,b0:np.minimum(v-a0,b0-v)
            if X0<=1 or X0+w>=W-1 or Y0<=1 or Y0+h>=H_-1: # that side does not count
                t=[]
                dU=U.reshape(sh).mean((1,3));dV=V.reshape(sh).mean((1,3))
                if X0>1:t.append((dU+.5)/s)
                if X0+w<W-1:t.append((w-.5-dU)/s)
                if Y0>1:t.append((dV+.5)/s)
                if Y0+h<H_-1:t.append((h-.5-dV)/s)
                q1=np.where(q0<=0,0,np.clip((np.min(t,0) if t else np.full(q0.shape,1e3))/rim,0,1))
            v=(slice(j0,j1),slice(i0,i1));q1=q1.astype('f4')
            if n[:3]=='mas' and TAG=='cu': # taken for the bystanders: the carver in front of them stands there without his long coat, and keeps the one of the photograph
                g=limit(c,(i0,j0,i1,j1));f_=((G>g)&(D[v]>g)).astype('u1');f_=cv2.erode(cv2.morphologyEx(f_,cv2.MORPH_OPEN,np.ones((5,5),'u1')),np.ones((7,7),'u1'),borderValue=1).astype('f4');q1=q1*cv2.GaussianBlur(f_,(0,0),1.)
            t=np.maximum(A[v]+q1,1e-6);keep=A[v];new[v]=(new[v]*keep[...,None]+B*q1[...,None])/t[...,None];Z[v]=np.where(q1>keep,G,Z[v]);A[v]=np.maximum(keep,q1)
            print(n,'close-up of',m,'x%.2f'%s,'%d..%d %d..%d'%(i0,i1,j0,j1),'brightness against the photograph %.3f'%(float(B[q1>.99].mean()/max(L[v][...,:3][q1>.99].mean(),1e-6)) if (q1>.99).any() else 0),flush=True)
        break # one set of them is enough
    if A is None or not A.any():return L,D,None
    L[...,:3]=L[...,:3]*(1-A[...,None])+new[...,:3]*A[...,None];D=np.where(A>.5,Z,D);return L,D,A>.5
