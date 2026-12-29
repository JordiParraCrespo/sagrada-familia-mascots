"""the plants of the plaza from the opening place: the wide portrait goes down to the bank at the viewer's feet (homeC), and has a sharp picture on either side (homeL, homeR); the panorama gets the new numbers.  After bankweb.py.  python3 treehome.py"""
open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,os,numpy as np
import treecut as tc
from treecut import *
from joined import join
import cv2
def calm(C,Z):
    """without the noise filter a few pixels are far too bright: none is more than three times what lies round it"""
    m=cv2.medianBlur(C[...,:3].copy(),3);C=C.copy();C[...,:3]=np.minimum(C[...,:3],m*3+.02*C[...,3:]);return C,Z
def main():
    p=np.array(PL['heroW']['p'],'f8');S=json.load(open('web/seen.json'));D=np.hypot(tc.R[:,0]-p[0],tc.R[:,1]-p[1]);seen=sorted(set(S['seen']),key=lambda i:D[i]);S['seen']=seen;json.dump(S,open('web/seen.json','w'));tc.seen=seen;say('plants in the portrait',len(seen),'nearest',[round(float(D[i]),1) for i in seen[:6]])
    # the middle: old rows above, new ones below, one soft step between
    if all(os.path.exists('bands/tw_%s.json'%v) for v in('heroW','homeD')): # taken leaf by leaf, without the noise filter
        C,Z=calm(*join('tw','heroW')[:2]);H,W=Z.shape;C1,Z1=load('t_heroWW.exr');C1=cv2.resize(np.asarray(C1,'f4'),(W,H),interpolation=cv2.INTER_LINEAR);Z1=cv2.resize(np.asarray(Z1,'f4'),(W,H),interpolation=cv2.INTER_NEAREST);low='homeD';N,NZ=calm(*join('tw',low)[:2])
    else:C,Z=load('t_heroWH.exr');C1,Z1=load('t_heroWW.exr');H,W=Z.shape;low='homeC';N,NZ,_=join('tl',low)
    c=Cam(**{**PL['heroW'],'w':W,'h':H});n=Cam(**PL[low]);off=int(round(c.cy-n.cy));assert abs(c.cy-n.cy-off)<.02 and abs(c.f-n.f)<.5 and W==N.shape[1],(c.cy-n.cy,c.f,n.f)
    top=max(0,int(round(c.cy-1.185*c.f)));end=off+N.shape[0];T=end-top;out=np.zeros((T,W,4),'f4');oz=np.full((T,W),1e10,'f4');y=np.arange(T)+top;k=np.clip((y-(c.cy+.105*c.f))/(.04*c.f),0,1).astype('f4') # 0: the old picture
    a=y<H;b=(y>=off)&(y<end);A=np.zeros_like(out);A[a]=C[y[a]];B=np.zeros_like(out);B[b]=N[y[b]-off];out=A*(1-k[:,None,None])+B*k[:,None,None];za=np.full((T,W),1e10,'f4');za[a]=Z[y[a]];zb=np.full((T,W),1e10,'f4');zb[b]=NZ[y[b]-off];oz=np.where(k[:,None]<.5,za,zb)
    band=(k>.05)&(k<.95);say('in the overlap old and new differ by',float(np.abs(A[band]-B[band])[...,:3].mean()/max(1e-6,A[band][...,:3].mean())))
    c1=np.zeros_like(out);z1=np.full((T,W),1e10,'f4');c1[a]=C1[y[a]];z1[a]=Z1[y[a]];z1[k>0]=1e10;c1[k>0]=out[k>0]
    cc=Cam(**{**PL['heroW'],'w':W,'h':H});cc.cy=c.cy-top;cc.h=T;d=cc.rays().astype('f8');wd=dict(x=[-W/2/c.f,W/2/c.f],y=[(cc.cy-T)/c.f,cc.cy/c.f],f=[float(v) for v in c.R[2][:2]]);json.dump(wd,open('web/wide.json','w'))
    del C,C1,N,A,B,Z,Z1,NZ,za,zb;tc.finish('middle',out,oz,c1,z1,d,p,True,'trees-wide');del out,oz,c1,z1,d
    sides=[]
    for n_,f in(('homeL','trees-home-left'),('homeR','trees-home-right')):
        t_='tw' if os.path.exists('bands/tw_%s.json'%n_) else 'tl'
        if not os.path.exists('bands/%s_%s.json'%(t_,n_)):continue
        C,Z=join(t_,n_)[:2]
        if t_=='tw':C,Z=calm(C,Z)
        c=Cam(**{**PL[n_],'w':Z.shape[1],'h':Z.shape[0]});tc.finish(n_,C,Z,C,Z,c.rays().astype('f8'),p,True,f);sides.append(dict(file=f,x=[round(-c.w/2/c.f,6),round(c.w/2/c.f,6)],y=[round((c.cy-c.h)/c.f,6),round(c.cy/c.f,6)],f=[round(float(v),6) for v in c.R[2][:2]]))
    tc.go('pano')
    m=json.load(open('web/out/scene.json'));S=json.load(open('web/seen.json'));m['cutout'].update(seen=seen,wide=wd,sides=sides,lat=S['lat']);open('web/out/scene.json','w').write('{\n'+',\n'.join('"%s":%s'%(k_,json.dumps(v_,separators=(',',':'),ensure_ascii=False)) for k_,v_ in m.items())+'\n}\n');say('sides',[v['file'] for v in sides],'keys',list(m['cutout']))
main()
