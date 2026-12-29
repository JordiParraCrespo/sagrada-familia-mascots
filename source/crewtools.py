# gives every tool to the paw that really holds it, then moves the crew to its places
import bpy,json,numpy as np,importlib,crewput
from collections import Counter
C=json.load(open(crewput.D_+'keepSeat/m_scene.json'))['crew'];P=np.array([c['p'] for c in C])+[0,0,.72];Q=Counter();bad=[]
for o in bpy.data.objects:
    if o.name.startswith('c_P:') and 'who1' in o:
        w=o.name[4:].split('.')[0];k=int(o['who1']);h=C[k]['prop'];ok=(w==h) or (h=='chisel' and w=='hammer');Q[(w,h)]+=1
        if not ok:
            t=np.array(o['m1'][:]).reshape(4,4)[:3,3];d=np.linalg.norm(P-t,axis=1);c=[int(q) for q in np.argsort(d)[:5] if d[q]<2.4 and (C[int(q)]['prop']==w or (C[int(q)]['prop']=='chisel' and w=='hammer'))];bad.append((o.name,k,h,c,[round(float(d[q]),2) for q in c]))
            if len(c)>=1:o['who1']=c[0]
print(dict(Q));print('wrong hands:',bad)
crewput.put()
