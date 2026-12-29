"""the wader with the white helmet (crew 146) wears a lime vest like the others: orange cloth on orange plush cannot be told from the plush.  dye(): in a photograph, before it is developed; model(): the page's light model (once, marks itself in keepS/)"""
import numpy as np,cv2,os,json,base64
D='./';WHO=146;ORANGE=np.array([.871,.127,.010],'f4');LIME=np.array([.485,.644,.010],'f4')
def faces():
    if not hasattr(faces,'a'):z=np.load(D+'web/b_crew.npz');t=z['T'];w=(z['B']-4)//8;v=(w==WHO)&(z['B']>3)&(z['M']=='hiviso');faces.a=v[t].all(1)
    return faces.a
def shows(c,least=14):
    import json
    p=np.array([json.load(open(D+'web/out/scene.json'))['crew'][WHO]['p']],'f8')+[0,0,.8];x,y,z=[float(np.asarray(a).ravel()[0]) for a in c.proj(p)[:3]] if len(c.proj(p))>2 else (*[float(np.asarray(a).ravel()[0]) for a in c.proj(p)[:2]],1.);d=float(np.linalg.norm(p[0]-c.p));f=c.f*1.8/d
    r=c.rays()[int(np.clip(y,0,c.h-1)),int(np.clip(x,0,c.w-1))] if np.isfinite(x+y) else None
    return z>0 and -f<x<c.w+f and -f<y<c.h+f and f>least and r is not None and float(r@(p[0]-c.p))>0
def dye(L,pr,ns):
    """L: scene light, changed in place. ns: how many faces belong to the stone model (the crew's come after them)"""
    q=pr-ns;fa=faces();m=(pr>=ns)&(q<len(fa))&fa[np.clip(q,0,len(fa)-1)]
    if not m.any():return 0
    y,x=np.nonzero(m);a,b,u,v=max(0,y.min()-6),y.max()+7,max(0,x.min()-6),x.max()+7;P=L[a:b,u:v,:3];M=cv2.dilate(m[a:b,u:v].astype('u1'),np.ones((3,3),'u1')).astype('f4');M=cv2.GaussianBlur(M,(0,0),.6)
    R,G,B=P[...,0],P[...,1],P[...,2];cloth=np.clip((R/np.maximum(G,1e-5)-2.1)/.9,0,1) # the silver bands and glints keep their colour
    E=R/ORANGE[0];gloss=np.maximum(G-ORANGE[1]*E*.95,0);n=np.stack([LIME[0]*E+.4*gloss,LIME[1]*E*.92+gloss,np.maximum(B,.02*E)],-1);k=(M*cloth)[...,None];L[a:b,u:v,:3]=P*(1-k)+n.astype('f4')*k;return int((k>.5).sum())
def model():
    """the vertices of that vest in crew.json and b_crew.npz"""
    f=D+'web/out/crew.json';z=dict(np.load(D+'web/b_crew.npz'));w=(z['B']-4)//8;v=(w==WHO)&(z['B']>3)&(z['M']=='hiviso');C=z['C'][v];cl=(C[:,0]>2.1*C[:,1]);print('corners',int(v.sum()),'cloth',int(cl.sum()));return v,cl
if __name__=='__main__':
    import sys;sys.path.insert(0,D)
    from heal import Cam,PL
    out=[]
    for n in PL:
        if os.path.exists(D+'web/out/p-%s.webp'%n):
            c=Cam(**PL[n])
            try:
                if shows(c):out.append(n)
            except Exception as e:print(n,type(e).__name__,e)
    print(' '.join(out));model()
