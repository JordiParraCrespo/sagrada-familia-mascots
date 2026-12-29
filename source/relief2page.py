"""the pieces from relief.py into the page's stone2.json and into web/b_stone.npz. Reads the state before from keepG2/relief_*, so it can run again"""
import os,shutil;os.nice(5);open('/proc/self/oom_score_adj','w').write('1000')
import pickle,json,numpy as np
from web7 import chunks,dump,srgb,vn
from tint import light
for a,b in(('web/out/stone2.json','keepG2/relief_stone2.json'),('web/b_stone.npz','keepG2/relief_b_stone.npz')):
    if not os.path.exists(b):shutil.copy2(a,b)
O=pickle.load(open('web/relief.pkl','rb'));Vs,Ts,Cs,Ns,As,Ss=[],[],[],[],[],[];o=0;man=json.load(open('web/out/scene.json'));SUN=np.array(man['sun'])
for a in O:
    V,T,L=a['V'],a['T'],a['rad'];N=vn(V,T);e=a['eye']-V;N*=np.sign((N*e).sum(1))[:,None];ao=np.full(len(V),.45);shade=light(N,ao,np.zeros(len(V)));sunny=light(N,ao,np.ones(len(V)));lum=lambda x:x@np.array([.25,.65,.1]);v=(lum(L)>lum(shade)*.5)&(N@SUN>.08);al=np.clip(L/np.where(v[:,None],sunny,shade),.02,.8)
    Vs.append(V);Ts.append(T+o);Cs.append(al);Ns.append(N);As.append(ao);Ss.append(v.astype(float));o+=len(V)
V,T,C,N,A,S=np.vstack(Vs),np.vstack(Ts),np.vstack(Cs),np.vstack(Ns),np.concatenate(As),np.concatenate(Ss);rgba=np.c_[(srgb(C)*255).round(),(np.round(A*31).astype(int)<<3)|np.round(S*7).astype(int)].astype('u1');rgba[:,2]&=254
R=[json.loads(l.rstrip(',')) for l in open('keepG2/relief_stone2.json').read().split('\n')[1:-2]];new=chunks(V,T,rgba);man['files']['stone2.json']=dump('stone2.json',R+new)
z=dict(np.load('keepG2/relief_b_stone.npz'));n0=len(z['V']);j=lambda k,b:np.concatenate([z[k],np.asarray(b).astype(z[k].dtype)]);z.update(V=j('V',V),C=j('C',C),N=j('N',N),ao=j('ao',A),vis=j('vis',S),B=j('B',np.zeros(len(V))),M=j('M',np.array(['carved']*len(V))),T=np.vstack([z['T'],(T+n0).astype(z['T'].dtype)]));np.savez('web/b_stone.npz',**z)
open('web/out/scene.json','w').write('{\n'+',\n'.join('"%s":%s'%(k,json.dumps(v,separators=(',',':'),ensure_ascii=False)) for k,v in man.items())+'\n}\n');print('added',len(T),'faces in',len(new),'pieces; stone2.json',round(man['files']['stone2.json']/1e6,2),'MB')
