"""of what is the light in the shade made up, where people walk? least squares: light = a * open sky + b * full sun"""
open('/proc/self/oom_score_adj','w').write('1000')
import json,numpy as np,cv2,walklane
R=walklane.rounds();L,Z,(x0,x1,y0,y1),st=walklane.heights();h,w=Z.shape;S=json.load(open('web/out/scene.json'));SH=np.array(S['sh']);sE=np.array(S['sunE']);del S;up=SH[0]+SH[2]+2*SH[6];print('open sky',up.round(3),'sun',sE.round(3))
Y=np.array([.2126,.7152,.0722]);A=np.stack([up,sE],1)
for q in R:
    P=np.concatenate(q['lanes']);j=np.floor((P[:,0]-x0)/st).astype(int);i=np.floor((P[:,1]-y0)/st).astype(int);ok=(j>=3)&(j<w-3)&(i>=3)&(i<h-3);i,j=i[ok],j[ok]
    if len(i)<40:continue
    v=np.mean([L[i+a,j+b] for a in(-2,0,2) for b in(-2,0,2)],0);g=v@Y;d=g<up@Y*1.1+.03;v=v[d]
    if len(v)<20:continue
    m=v.mean(0);x=np.linalg.lstsq(A,m,rcond=None)[0];print(q['name'].ljust(6),len(v),'mean',m.round(3),'sky %.2f sun %.3f'%tuple(x),'| total light p10 50 90',np.percentile(v@Y,[10,50,90]).round(3))
