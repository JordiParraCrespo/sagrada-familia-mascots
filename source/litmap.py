"""how bright the streets are from straight above -> lit.npy (half a metre to a pixel, 1024 m, row 0 in the north … as y grows): 1 in the sun, 0 in the shade.  From the strips of citytop"""
open('/proc/self/oom_score_adj','w').write('1000')
import json,numpy as np,OpenEXR,rows,cv2
J=json.load(open('bands/ct_citytop.json'));w,h=J['w'],J['h'];L=np.zeros((h,w),'f4');Z=np.zeros((h,w),'f4')
for f,a,b in J['bands']:
    r={}
    for p in OpenEXR.File(f,separate_channels=False).parts:
        for k,c in p.channels.items():r[k.replace('ViewLayer.','')]=c.pixels
    c=np.asarray(r['Combined'],'f4');y1=h-rows.cut(b,h);L[y1:y1+c.shape[0]]=c[...,:3].mean(2);Z[y1:y1+c.shape[0]]=np.asarray(r.get('Depth.Z',r.get('Depth')),'f4').reshape(c.shape[:2])
z=300-Z;P,X0=133.,-20.;y,x=np.mgrid[0:h,0:w].astype('f4');x=(x+.5)*.5-512;y=512-(y+.5)*.5;off=lambda q,o:np.abs(q-o-(np.floor((q-o)/P)+.5)*P);road=((off(x,X0)<4.6)|(off(y,0.)<4.6))&(z<.4);v=L[road];print('road pixels',v.size,'brightness',np.percentile(v,[1,10,30,50,70,80,85,90,95,99]).round(4))
hst,e=np.histogram(np.log10(v.clip(1e-4)),bins=24,range=(-3,1));print([(round(10**float(a),3),int(n)) for a,n in zip(e,hst) if n>0])
np.save('litroad.npy',np.where(road,L,-1)[::-1].astype('f2'))
