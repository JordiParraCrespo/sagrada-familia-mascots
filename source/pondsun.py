"""sunlight on the plants round the pond as its photographs show it: there the houses behind the viewer and the trees at the southern edge cast no shadow (plate2.py). Adds man.lit to scene.json (one byte per tree of the park; equal to man.shade elsewhere)"""
import os;open('/proc/self/oom_score_adj','w').write('1000')
import json,base64,numpy as np,sys
F='web/out/scene.json';J=json.load(open(F));T=np.array(J['trees'],float);SZ=np.array(J['treeSize']);s=np.frombuffer(base64.b64decode(J['shade']),'u1')[:len(T)].copy();sun=np.array(J['sun'],float);sun/=np.linalg.norm(sun)
k=T[:,0].astype(int);h=SZ[k,1]*T[:,4];r=SZ[k,0]*T[:,4]/2;P=T[:,1:4]+np.c_[0*h,0*h,h*.6]
near=(T[:,2]<-128)&(np.abs(T[:,1]-2.5)<75);big=(k<4)&(T[:,2]>-195.5)&(np.abs(T[:,1]-2.5)<140)&(T[:,2]<-60) # crowns that give shade in these photographs
C=T[big][:,1:4]+np.c_[0*h[big],0*h[big],h[big]*.66];A=np.c_[r[big],r[big],h[big]*.34]*.85;out=s.copy();rng=np.random.default_rng(3)
for i in np.where(near)[0]:
    t=np.ones(12)
    for j in range(12):
        d=rng.normal(size=3);d/=np.linalg.norm(d);p=P[i]+d*[r[i]*.7,r[i]*.7,h[i]*.25];o=(p-C)/A;v=sun/A;a=(v*v).sum(1);b=(o*v).sum(1);c=(o*o).sum(1)-1;D=b*b-a*c;hit=(D>0)&(-b+np.sqrt(np.maximum(D,0))>0);self_=np.linalg.norm(T[big][:,1:3]-T[i,1:3],axis=1)<.05;L=np.where(hit&~self_,2*np.sqrt(np.maximum(D,0))/a*1.,0) # metres of crown on the way
        t[j]=np.exp(-.28*L.sum())
    out[i]=max(s[i],int(round(255*t.mean())))
print('sun from',sun.round(2),'plants and trees near the pond',int(near.sum()),'brighter than before',int((out.astype(int)>s.astype(int)+20).sum()),'mean',s[near].mean().round(0),'->',out[near].mean().round(0));z=near&(k>=4);print('shrubs and ferns',int(z.sum()),'mean',s[z].mean().round(0),'->',out[z].mean().round(0),'still dark',int((out[z]<60).sum()))
if 'dry' not in sys.argv:J['lit']=base64.b64encode(out.tobytes()).decode();open(F,'w').write('{\n'+',\n'.join('"%s":%s'%(a,json.dumps(b,separators=(',',':'),ensure_ascii=False)) for a,b in J.items())+'\n}\n');print('written')
