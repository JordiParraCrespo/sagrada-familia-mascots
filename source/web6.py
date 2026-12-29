# the crew in world space at rest, every vertex tagged with the bone that moves it
import bpy,numpy as np,pickle,json,math
from mathutils import Matrix as X
import clawd
J=json.load(open('g_mas.json'));P=pickle.load(open('web/parts.pkl','rb'));r=np.random.default_rng(4);CAMS=[(-58.6,-34.4,80.3),(-8.4,-16.9,164.4),(-4.35,-62.7,1.28),(3,-194.3,1.62)]
G={'craneA':1,'craneB':2,'craneC':3};L=[];M=[];nn=0
for i,m in enumerate(J['mas']):
    m=dict(m);m['s']*=float(r.uniform(.96,1.04));m.setdefault('tilt',float(r.normal()*.015));m.setdefault('hr',float(r.normal()*.05));W=X.Translation(m['p'])@X.Rotation(m['yaw'],4,'Z')@X.Scale(m['s'],4)
    lod=0 if min(math.dist(m['p'],c) for c in CAMS)<24 else 1;nn+=lod==0;leg=arm=0;b0=4+8*i;bone=b0
    for t,A_ in clawd.pose(m):
        if t=='leg':leg+=1;bone=b0+leg
        elif t=='boot':pass
        elif t=='eye':bone=b0+5
        elif t=='arm':bone=b0+6+arm;arm+=1
        elif t=='P:chisel' and m['pose']=='chisel':bone=b0+7
        elif t[:2]=='P:':bone=b0 if m['prop'] in('block','beam','bagc','plan') else b0+6
        else:bone=b0
        if t not in P:print('missing',t);continue
        K=W@A_@(X.Scale(1/m['s'],4) if t[:2]=='P:' else X());K=np.array(K)
        for mt,V,T,C in P[t][lod]:L.append((mt,(V@K[:3,:3].T+K[:3,3]).astype('f4'),T,C,bone))
    q=m['pose'];rr,l,f0={'stand':(.15,-.2,.15),'hammer':(.80,.05,.45),'cheer':(1.05,1.05,0),'wave':(1.10,-.25,0),'carry':(1.28,1.28,0),'sit':(-.12,-.2,1.0),'wave_sit':(1.10,-.3,.2),'pull':(-.05,-.05,1.0),'reach':(.55,.55,0),'chisel':(.80,.34,.30)}[q];rr+=m.get('ar',0);l+=m.get('al',0);fr=m.get('fwd',f0);fl=m.get('fwl',.95 if q=='chisel' else .2 if q=='wave_sit' else fr)
    if m['prop']=='plan':rr,l,fr,fl=.12,.12,1.12,1.12
    M.append(dict(p=[round(x,3) for x in m['p']],yaw=round(m['yaw'],4),s=round(m['s'],5),pose=q,prop=m['prop'],g=G.get(m['g'],0),a=[round(x,4) for x in(rr,l,fr,fl)],lean=round(m.get('lean',0.),4),tilt=round(m['tilt'],4),step=round(m.get('step',0.),4)))
print(len(M),'mascots',nn,'near',sum(len(a[2]) for a in L),'tris',sum(len(a[1]) for a in L),'verts');pickle.dump((L,M,J['piv']),open('web/s_crew.pkl','wb'),protocol=4)
