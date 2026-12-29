"""the protective strip on the great cross ends on top of the arm: its last piece used to hang stiffly over the rim, like a torn flap. Shortens it in the page's model (web/next/stone1.json) and in the copy that the photographs are developed with (web/b_stone.npz)"""
import os;open('/proc/self/oom_score_adj','w').write('900')
import json,base64,numpy as np,pagegeo
END=6.285 # the rim lies at 6.31
f='web/next/stone1.json';L=open(f).read().split('\n');done=0
for j,l in enumerate(L):
    if not l.startswith('{') or '"v"' not in l:continue
    r=json.loads(l.rstrip(','))
    if r.get('k') or not(r['lo'][0]<6.42<r['lo'][0]+r['s'][0] and r['lo'][2]<162.9<r['lo'][2]+r['s'][2] and r['lo'][1]<0<r['lo'][1]+r['s'][1]):continue
    p,c,t=pagegeo.unpack(r);w=np.where((np.abs(p[:,0]-6.42)<.02)&(np.abs(p[:,1])<.55)&(np.abs(p[:,2]-162.9)<.03))[0]
    if not len(w):continue
    n=r['n'];v=np.frombuffer(base64.b64decode(r['v']),'u1').copy();dw=lambda o:np.cumsum(v[o:o+n].astype(np.uint16)+(v[o+n:o+2*n].astype(np.uint16)<<8)).astype(np.uint16);P=np.stack([dw(2*n*a) for a in range(3)],1)
    P[w,0]=np.round((END-r['lo'][0])/r['s'][0]*65535).astype(np.uint16);P[w,2]=np.round((162.9735-r['lo'][2])/r['s'][2]*65535).astype(np.uint16)
    for a in range(3):q=np.diff(np.r_[0,P[:,a].astype(int)]).astype(np.uint16);v[2*n*a:2*n*a+n]=(q&255).astype('u1');v[2*n*a+n:2*n*a+2*n]=(q>>8).astype('u1')
    r['v']=base64.b64encode(v.tobytes()).decode();q,d,u=pagegeo.unpack(r);o=np.ones(n,bool);o[w]=False;assert np.allclose(q[o],p[o],atol=1e-9) and (d==c).all() and (u==t).all();print('piece',j-1,'corners moved',len(w),q[w].round(3).tolist());L[j]=json.dumps(r,separators=(',',':'))+(',' if l.endswith(',') else '');done+=len(w)
assert done;open(f+'.neu','w').write('\n'.join(L));os.replace(f+'.neu',f)
z=dict(np.load('web/b_stone.npz'));V=z['V'].copy();w=np.where((z['M']=='cr_runner')&(np.abs(V[:,0]-6.42)<.02)&(np.abs(V[:,2]-162.9)<.03))[0];print('in the copy for developing',len(w),V[w].round(3).tolist());V[w,0]=END;V[w,2]=162.9735;z['V']=V;np.savez('web/b_stone.neu.npz',**z);print({k:(v.shape,v.dtype.str) for k,v in z.items()})
