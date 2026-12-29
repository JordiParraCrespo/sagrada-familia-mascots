"""street life for the page (web/out/folk.json) and for the fitting step (web/b_folk.npz).  python3 folkweb.py"""
open('/proc/self/oom_score_adj','w').write('1000')
import json,numpy as np,folk
from web7 import chunks,dump,srgb
V,T,C,N=folk.web();m=json.load(open('web/out/scene.json'));sun=np.array(m['sun'],float);sun/=np.linalg.norm(sun)
# sunlight: one answer for everything that stands on one spot
from heal import webscene
S=webscene(700);g=np.unique(np.round(V[:,:2]*1.),axis=0);k=np.round(V[:,:2]).astype(int);u,i=np.unique(k,axis=0,return_inverse=True);i=i.ravel();o=np.c_[u.astype(float),np.full(len(u),1.3)]+sun*.4;h=S.run(o.astype('f4'),np.tile(sun[None].astype('f4'),(len(o),1)),output=1);s=(h['primID']<0).astype(float)[i];print('in the sun %.2f'%s.mean())
up=np.clip(V[:,2]/1.2,0,1);ao=.42+.40*up;q=np.c_[(srgb(np.clip(C,0,1))*255).round(),(np.round(ao*31).astype(int)<<3)|np.round(s*7).astype(int)].astype('u1');q[:,2]&=254
n=dump('folk.json',chunks(V.astype('f8'),T,q));np.savez('web/b_folk.npz',V=V.astype('f4'),T=T.astype('i4'));import os;m['strollers']=int(os.path.exists('strollers.on'));m['files']['folk.json']=n if not isinstance(n,dict) else 0
open('web/out/scene.json','w').write('{\n'+',\n'.join('"%s":%s'%(a,json.dumps(b,separators=(',',':'),ensure_ascii=False)) for a,b in m.items())+'\n}\n');print('street life',len(T),'faces, file %.2f MB'%(n/1e6))
