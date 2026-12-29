"""people who walk, for the page -> web/out/people.json (the figures with their joints, the steps, the rounds, who walks where) and web/out/feet.webp (where the sun reaches the ground: they carry its light and cast their shadows into it).
python3 walkers.py [check]"""
open('/proc/self/oom_score_adj','w').write('1000')
import sys,os,math,json,base64,resource,numpy as np,cv2,gait,walklane,walkfig,folk
b64=lambda a:base64.b64encode(a.tobytes()).decode();mb=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024
def pack(F):
    J=F['J'];O=[]
    for L in F['lods']:
        V=L['V'];lo=V.min(0);s=np.maximum(V.max(0)-lo,1e-6);code=L['limb']+8*L['cloth'];q=np.round((V-lo)/s*65535).astype('<u2');g=lambda c:np.clip(c,0,1)**(1/2.2)
        O.append(dict(lo=lo.round(4).tolist(),s=s.round(4).tolist(),n=len(V),t=len(L['T']),v=b64(np.c_[q,code].astype('<u2')),q=b64(np.round(np.c_[L['N'],np.zeros(len(V))]*127).astype('i1')),c=b64(np.round(np.c_[g(L['C']),L['ao']].clip(0,1)*255).astype('u1')),w=b64(np.round(np.c_[L['W'],np.zeros(len(V))].clip(0,1)*255).astype('u1')),i=b64(L['T'].astype('<u2'))))
    j=[];l=[[np.linalg.norm(np.subtract(J[a][s],J[b][s])[1:]) for a,b in(('hip','kn'),('kn','an'))] for s in(0,1)];g=(sum(l[0])+sum(l[1]))/2/(gait.L1+gait.L2)
    for s in(0,1):j+=[*J['hip'][s][1:],*J['kn'][s][1:],*J['an'][s][1:],*l[s],*F['rest'][s][:3],J['hip'][s][0]] # 12 numbers for a leg …
    for s in(0,1):j+=[*J['sh'][s][1:],*J['el'][s][1:],np.linalg.norm(np.subtract(J['el'][s],J['sh'][s])[1:]),*F['rest'][s][3:],1. if F['strap']==s else 0.] # … and 8 for an arm: this one holds the strap of a bag
    x=[*[J['sh'][s][0] for s in(0,1)],*[J['el'][s][0] for s in(0,1)],*[J['wr'][s][0] for s in(0,1)],*[np.linalg.norm(np.subtract(J['wr'][s],J['el'][s])[1:]) for s in(0,1)]]
    return dict(k=round(F['k'],4),g=round(float(g),4),child=int(F['child']),tall=round(float(F['lods'][0]['V'][:,2].max()),3),j=np.round(j,4).tolist(),x=np.round(x,4).tolist(),lods=O)
def groups(r,length,n,slow=True):
    """places along a round for n people, alone, in twos and with a child, nobody within a step of the next: share of the round, lane, child"""
    O=[];tries=0;taken=[]
    while len(O)<n and tries<4000:
        tries+=1;s=r.uniform(0,length);k=r.random();L=[(0.,int(r.integers(2)),0)] if k<.50 else [(0.,0,0),(r.normal()*.22,1,0)] if k<.80 else [(0.,0,0),(r.normal()*.15,1,1)] if k<.88 and slow else [(0.,0,0),(.1+r.normal()*.2,1,0),(1.45+r.random()*.4,int(r.integers(2)),0)]
        if any(min(abs(s-t),length-abs(s-t))<3.4 for t in taken):continue
        taken.append(s);O+=[(((s+d)%length)/length,l,c) for d,l,c in L]
    return O
def people(R,figs,seed=21):
    """round, lane, where at the time 0 (share of the round), figure, colour of shirt and trousers, size"""
    r=np.random.default_rng(seed);O=[];big=[i for i,f in enumerate(figs) if not f['child']];small=[i for i,f in enumerate(figs) if f['child']];last=[]
    for m,q in enumerate(R):
        near=math.hypot(q['c'][0]+8,q['c'][1]+30)<215;n=dict(pond=26,park=30,court=30,portal=9).get(q['name'],25 if near else 15)
        if q['name']=='queue': # one behind the other, now and then two abreast
            s=0.
            while s<q['len'][0]-1.2:
                f=int(r.choice([b for b in big if b not in last[-5:]]));last.append(f);O.append([m,0,round(s/q['len'][0],4),f,int(r.integers(len(folk.CL))),int(r.integers(len(folk.TR))),round(float(r.uniform(.95,1.04)),3)]);s+=float(r.uniform(.75,1.6))
            continue
        ways=[(0,1)] if len(q['lanes'])==2 else [(1,0),(2,3)]
        for w in ways:
            for s,l,c in groups(r,q['len'][w[0]],n,q['v'][w[0]]<1.12):
                f=int(r.choice(small if c else [b for b in big if b not in last[-5:]]));last.append(f);O.append([m,w[l],round(s,4),f,int(r.integers(len(folk.CL))),int(r.integers(len(folk.TR))),round(float(r.uniform(.95,1.04)),3)])
    return O
def spread(v,ok,k):
    """the mean of the places that are ok within k points, everywhere"""
    m=ok.astype('f4');a=cv2.blur(np.where(ok,v,0).astype('f4'),(k,k));b=cv2.blur(m,(k,k));return np.where(b>.004,a/np.maximum(b,1e-4),np.nan)
COURT=('court','portal','queue')
def light(R):
    """what the sky gives at each point of a lane, how high the ground is there, and the picture of the sunlit places"""
    H=walklane.heights()
    for q in R:q['z']=.165 if q['name'] in('pond','park') else .205 if q['name'] in COURT else .13;q['sky']=[np.full(len(l),(.085 if q['name'] in('pond','park') else .034)/.25) for l in q['lanes']] # light in the shade, as a share of .25: measured, see lightmix.py
    if not H:print('no picture of the ground yet: light and heights are guesses');cv2.imwrite('web/out/feet.webp',np.zeros((2,2,3),'u1'));return [0,0,0,0]
    L,Z,(x0,x1,y0,y1),st=H;h,w=Z.shape;S=json.load(open('web/out/scene.json'));SH=np.array(S['sh']);sE=np.array(S['sunE']);su=np.array(S['sun']);del S;Y=np.array([.2126,.7152,.0722]);full=float((SH[0]+SH[2]+2*SH[6])@Y);sun=float(sE@Y*su[2])
    G=(L@Y.astype('f4')).astype('f4');box=cv2.getStructuringElement(cv2.MORPH_RECT,(13,13));inside=cv2.dilate(cv2.morphologyEx((G<.004).astype('u1'),cv2.MORPH_OPEN,box),np.ones((3,3),'u1'))>0;ground=(Z>-.02)&(Z<.36)&~inside;yy,xx=np.mgrid[0:h,0:w].astype('f4');park=(np.abs(xx*st+x0+20)<60)&(np.abs(yy*st+y0+133)<60);wet=cv2.morphologyEx((park&(np.abs(Z-.06)<.02)).astype('u1'),cv2.MORPH_OPEN,box)>0;ground&=~((Z<.01)&park);del xx,yy,park;print('light on the ground, percent of all places',dict(zip((2,10,25,50,75,90,98),np.percentile(G[ground],[2,10,25,50,75,90,98]).round(3).tolist())),'open sky',round(full,3),'sun on flat ground',round(sun,3))
    dark=ground&(G<full*1.1+.03);base=spread(G,dark,15);b=spread(G,dark,75);base=np.where(np.isfinite(base),base,np.where(np.isfinite(b),b,full*.75));M=np.clip((G-base*1.03)/(sun*.93),0,1);M=np.clip((M-.10)/.80,0,1);f=spread(M,ground,5);M=np.where(ground,M,np.nan_to_num(f)) # whoever stands there would hide the ground
    M=cv2.medianBlur((M*255).round().astype('u1'),3);cv2.imwrite('web/out/feet.webp',np.dstack([np.zeros_like(M),np.where(wet,0,M),M])[::-1],[cv2.IMWRITE_WEBP_QUALITY,75]);print('sunlit',round(float((M[ground]>128).mean()),3),'of the ground; feet.webp',M.shape,os.path.getsize('web/out/feet.webp')//1000,'kB')
    del G,dark,b,f
    for q in R:
        zs=[]
        for k,l in enumerate(q['lanes']):
            j=np.floor((l[:,0]-x0)/st).astype(int);i=np.floor((l[:,1]-y0)/st).astype(int);ok=(j>=0)&(j<w)&(i>=0)&(i<h);i,j=i.clip(0,h-1),j.clip(0,w-1);v=np.clip(base[i,j]/.25,.05,1.);q['sky'][k]=np.where(ok,v,q['sky'][k]);z=Z[i,j][ok&ground[i,j]];zs+=z.tolist()
        if len(zs)>50 and q['name'] not in COURT:q['z']=round(float(np.median(zs)),3);print(q['name'],'ground at',q['z'],'from %.2f to %.2f'%tuple(np.percentile(zs,[3,97])),'sky',np.percentile(np.concatenate(q['sky']),[5,50,95]).round(2).tolist())
    return [x0,y0,round(w*st,2),round(h*st,2)]
def build():
    U=[w for w in walkfig.usable() if w['near']];figs=[pack(walkfig.figure(w)) for w in U];print(len(figs),'figures',[(f['lods'][0]['t'],f['lods'][1]['t'],f['lods'][2]['t']) for f in figs][:4],mb(),'MB');return figs
if __name__=='__main__':
    R=walklane.rounds();r=np.random.default_rng(4)
    for q in R:q['len']=[float(np.linalg.norm(np.diff(np.vstack([l,l[:1]]),axis=0),axis=1).sum()) for l in q['lanes']];q['v']=[.16]*2 if q['name']=='queue' else [round(float(r.uniform(.84,1.0)),3)]*2 if q['name'] in('pond','portal') else [round(float(r.uniform(.95,1.15)),3)]*2 if q['name'] in('park','court') else [v for v in(round(float(r.uniform(1.0,1.38)),3),round(float(r.uniform(1.0,1.38)),3)) for _ in(0,1)]
    figs=[dict(child=w['k']=='child') for w in walkfig.usable() if w['near']] if 'check' in sys.argv else build();W=people(R,figs);box=light(R);print(len(W),'people on',len(R),'rounds;',sum(1 for w in W if R[w[0]]['name'] in('pond','park')),'of them round the pond and its park',mb(),'MB')
    if 'check' in sys.argv:sys.exit()
    J=dict(feet=box,steps=np.round(gait.table(32).reshape(-1,3),4).tolist(),styles=[[q['S'],q['hip'],q['bob']] for q in gait.STYLE],figures=figs,tops=np.round(folk.CL,3).tolist(),legs=np.round(folk.TR,3).tolist(),people=W,
        rounds=[dict(c=[round(float(v),1) for v in q['c']],n=len(q['lanes'][0]),dir=q['dir'],v=q['v'],z=q['z'],lanes=[b64(np.round((l-q['c'])*200).astype('<i2')) for l in q['lanes']],sky=[b64(np.round(s[::4].clip(0,1)*255).astype('u1')) for s in q['sky']]) for q in R])
    json.dump(J,open('web/out/people.json','w'),separators=(',',':'));import gzip;print('people.json',os.path.getsize('web/out/people.json')//1000,'kB, packed',len(gzip.compress(open('web/out/people.json','rb').read()))//1000,'kB',mb(),'MB')
