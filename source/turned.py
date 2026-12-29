"""workers who face the wall they are building: turn.json says who, and by how much (radians). Switched on by the file turn.on.
python3 turned.py  chooses them (nobody who is seen from close by in a photograph that is not taken again)"""
import json,math,os,numpy as np
D_='./'
def on():return os.path.exists(D_+'turn.on') and os.path.exists(D_+'turn.json')
def table():return {int(k):float(v) for k,v in json.load(open(D_+'turn.json')).items()} if on() else {}
def crew():
    if not hasattr(crew,'a'):crew.a=json.load(open(D_+'web/out/scene.json'))['crew']
    return crew.a
def turn(V,who,vec=False,back=False):
    """places (or directions) that belong to the mascots `who`, turned about the upright axis of each"""
    T=table();V=np.asarray(V).copy()
    for k,a in T.items():
        q=np.where(who==k)[0]
        if not len(q):continue
        a=-a if back else a;c,s=math.cos(a),math.sin(a);R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]);p=np.zeros(3) if vec else np.array(crew()[k]['p'],'f8')*[1,1,0];V[q]=((V[q].astype('f8')-p)@R.T+p).astype(V.dtype)
    return V
def yaws(C):
    """directions for scene.json, always counted from those the scene was built with"""
    f=D_+'keepM/yaw0.json'
    if not os.path.exists(f):json.dump([c['yaw'] for c in C],open(f,'w'))
    y=json.load(open(f));T=table()
    for i,c in enumerate(C):c['yaw']=round((y[i]+T.get(i,0.)+math.pi)%(2*math.pi)-math.pi,4) if i in T else y[i]
def put():
    """the same in the renderer's scene"""
    import bpy
    from mathutils import Matrix as X
    T=table();n={}
    for o in bpy.data.objects:
        if 'who1' not in o or int(o['who1']) not in T or o.name[:2] not in('c_','fz'):continue
        k=int(o['who1'])
        if 't0' not in o:o['t0']=[v for r in o.matrix_world for v in r]
        p=crew()[k]['p'];M=X.Translation((p[0],p[1],0))@X.Rotation(T[k],4,'Z')@X.Translation((-p[0],-p[1],0));o.matrix_world=M@X(np.array(o['t0'][:]).reshape(4,4).tolist());n[k]=n.get(k,0)+1
    bpy.context.view_layer.update();print('facing the wall',len(n),'of',len(T),'parts each',min(n.values(),default=0),'to',max(n.values(),default=0))
if __name__=='__main__':
    import sys;open('/proc/self/oom_score_adj','w').write('1000')
    C=crew();z=np.load(D_+'web/b_crew.npz');from rays import scene,Cam,depth;from pdefs import PL;s=np.load(D_+'web/b_stone.npz');S,_,_=scene([(s['V'],s['T']),(z['V'],z['T'])]);n0=len(s['T']);w=np.where(z['B'][z['T'][:,0]]>3,(z['B'][z['T'][:,0]]-4)//8,-1);big=np.zeros(len(C));wh=['']*len(C)
    for n in('mason','masR','masL','masR2','masL2','beam','beamL','beamR','crown','crown3','crown5','crown7','raftL','raftR'):
        k=dict(PL[n]);k['w'],k['h']=k['w']//3,k['h']//3;c=Cam(**k);Dw,pr=depth(S,c,prim=True);j=pr-n0;m=(j>=0)&(j<len(w));b=np.bincount(np.maximum(w[j[m]],0),minlength=len(C))*9.
        for i in range(len(C)):
            if b[i]>big[i]:big[i]=b[i];wh[i]=n
    r=np.random.default_rng(4);T={};no=[]
    for i,c in enumerate(C):
        if i<19 or not 2.5<c['p'][2]<75 or c['prop'] not in('hammer','chisel','trowel','roller','sledge','wrench','level') and not(c['prop']=='' and c['pose']=='stand'):continue
        u,g=r.random(),r.normal()
        if big[i]>9000:no.append((i,int(big[i]),wh[i]));continue
        if u<.66:T[i]=round(math.pi+max(-.3,min(.3,g*.16)),4)
    json.dump(T,open(D_+'turn.json','w'));print(len(T),'turn to the wall',sorted(T));print('left alone, seen from close by',no)
