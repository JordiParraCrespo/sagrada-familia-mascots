"""where the pond lies still: along the bank and between the lily pads.  A small map (64 x 64) in web/out/scene.json, "still": [x0, y0, x1, y1, base64]"""
open('/proc/self/oom_score_adj','w').write('1000')
import json,base64,numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
N=64;K=8
def main():
    z=np.load('web/b_stone.npz');M=z['M'];V=z['V'][:,:2];T=z['T'];m=M[T[:,0]];from tint import unpack;pond=next(r for r in json.load(open('web/out/far.json')) if r.get('k')=='pond');_,Q,_,F=unpack(pond);P=Q[F][...,:2]
    x0,y0=P.reshape(-1,2).min(0)-2;x1,y1=P.reshape(-1,2).max(0)+2;n=N*K;import cv2
    g=lambda F:cv2.fillPoly(np.zeros((n,n),'u1'),[np.round((q-[x0,y0])/[x1-x0,y1-y0]*n).astype(np.int32) for q in F],1)
    water=g(P);px=np.array([(y1-y0)/n,(x1-x0)/n]);d=distance_transform_edt(np.pad(water,1),sampling=px)[1:-1,1:-1];shore=np.exp(-d/1.5)
    L=T[np.isin(m,['lily','petal'])];pads=g(V[L]) if len(L) else water*0;c=gaussian_filter(pads.astype('f4'),1.0/px)
    s=np.maximum(shore*.85,np.minimum(1,c*2.6)*.8);s=s.reshape(N,K,N,K).mean((1,3));b=(s*255).round().astype('u1') # rows from the south, as the texture wants them
    f='web/out/scene.json';J=json.load(open(f));J['still']=[round(float(v),2) for v in(x0,y0,x1,y1)]+[base64.b64encode(b.tobytes()).decode()]
    open(f,'w').write('{\n'+',\n'.join('"%s":%s'%(k,json.dumps(v,separators=(',',':'),ensure_ascii=False)) for k,v in J.items())+'\n}\n')
    np.save('calmmap.npy',b);print('still water: map',(round(float(x0)),round(float(y0)),round(float(x1)),round(float(y1))),'pads',len(L),'mean',round(float(b.mean()),1),'of the water',round(float((d>0).mean()),2))
main()
