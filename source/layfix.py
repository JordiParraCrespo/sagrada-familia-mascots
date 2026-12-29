"""small parts taken again (plate2.plate with a box), laid with soft edges into a joined photograph: python3 layfix.py tag prefix NAME ...   (prefix p or gd).  Done parts are marked in bands/laid.txt"""
open('/proc/self/oom_score_adj','w').write('1000')
import sys,json,os,shutil,numpy as np,OpenEXR
def chan(f):return {k.replace('ViewLayer.',''):c.pixels for p in OpenEXR.File(f,separate_channels=False).parts for k,c in p.channels.items()}
tag,pre=sys.argv[1:3];os.makedirs('keepJ/plates',exist_ok=True);L='bands/laid.txt';done=open(L).read().split() if os.path.exists(L) else []
for n in sys.argv[3:]:
    f='%s_%s.exr'%(pre,n);j='bands/%s_%s.json'%(tag,n);key='%s_%s_%s'%(tag,pre,n)
    if key in done:print('already in',key);continue
    J=json.load(open(j));r=chan(f);C=np.dstack([r['Combined.'+c] for c in 'RGBA']) if 'Combined.R' in r else np.asarray(r['Combined']);C=C.astype('f4').copy();Z=np.asarray(r['Depth.Z'],'f4').copy();h,w=Z.shape;assert (w,h)==(J['w'],J['h']),(w,h,J['w'],J['h'])
    if not os.path.exists('keepJ/plates/'+f):shutil.copy2(f,'keepJ/plates/'+f)
    for U in J.get('parts') or [J]:
        S=np.zeros((h,w),'f4');K=np.zeros((h,w,4),'f4');D=np.full((h,w),1e10,'f4')
        for i,(g,a,b) in enumerate(U['bands']): # the strips of the part
            q=chan(g);c=np.asarray(q['Combined'],'f4');z=np.asarray(q.get('Depth.Z',q.get('Depth')),'f4').reshape(c.shape[:2]);hh,ww=z.shape;x0=__import__('rows').cut(U['box'][0],w);y0=h-__import__('rows').cut(b,h);u=lambda k,e0=1,e1=1:np.clip(np.minimum((np.arange(k)+.5)/12 if e0 else 9,(np.arange(k)[::-1]+.5)/12 if e1 else 9),0,1)
            m=np.minimum(u(hh,y0>0,y0+hh<h)[:,None],u(ww,x0>0,x0+ww<w)[None]).astype('f4');s=(slice(y0,y0+hh),slice(x0,x0+ww));D[s]=np.where(m>S[s],z,D[s]);t=np.maximum(S[s]+m,1e-6);new=np.maximum(S[s],m);K[s]=(K[s]*S[s][...,None]+c*m[...,None])/t[...,None];S[s]=new
        rim=(S>0)&(S<.5);d=float(np.abs(C[rim][:,:3]-K[rim][:,:3]).mean()) if rim.any() else 0;b=float(C[rim][:,:3].mean()) if rim.any() else 1
        C=C*(1-S[...,None])+K*S[...,None];Z=np.where(S>.5,D,Z);print(f,'part',[round(v,3) for v in U['box']],'laid in; at its rim it differs by %.1f%%'%(100*d/max(b,1e-6)))
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{**{'Combined.'+c:C[...,i].copy() for i,c in enumerate('RGBA')},'Depth.Z':Z.copy()}).write('tmpfix_'+f);os.replace('tmpfix_'+f,f);open(L,'a').write(key+'\n')
