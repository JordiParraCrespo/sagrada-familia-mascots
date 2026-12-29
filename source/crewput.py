# the same moves in the renderer's scene
import bpy,json,math,numpy as np
from mathutils import Matrix
D_='./'
def root(p,a,s=1.):c,n=math.cos(a),math.sin(a);R=np.eye(4);R[:3,:3]=np.array([[c,-n,0],[n,c,0],[0,0,1]])*s;R[:3,3]=p;return R
def put():
    C=json.load(open(D_+'keepSeat/m_scene.json'))['crew'];N={int(k):v for k,v in json.load(open(D_+'crewnew.json')).items()};P=np.array([c['p'] for c in C])+[0,0,.72];S=np.array([c['s'] for c in C]);D={k:root(v[:3],v[3])@np.linalg.inv(root(C[k]['p'],C[k]['yaw'])) for k,v in N.items()};n={};worst=0;odd=[];un=[]
    for o in bpy.data.objects:
        if o.type!='EMPTY' and o.name[:3]!='fz_' and o.name[:2]!='c_':continue
        if o.name[:2]!='c_' and o.name[:3]!='fz_':continue
        if 'm1' not in o:
            m=np.array(o.matrix_world);t=m[:3,3]
            if abs(t).sum()<1e-6:continue # the prototypes
            d=np.linalg.norm(P-t,axis=1);i=np.argsort(d);k=int(i[0]);sc=np.linalg.norm(m[:3,0])
            if abs(sc-1)>.05: # not a tool: its size tells whose it is
                e=np.abs(S-sc);c=[q for q in i[:4] if e[q]<2e-5 and d[q]<2.4]
                if c:k=int(c[0])
                else:un.append((o.name,round(float(d[k]),2),round(float(sc),5),round(float(S[k]),5)))
            elif d[i[1]]<d[i[0]]*1.25 and (k in D or int(i[1]) in D):odd.append((o.name,k,int(i[1]),round(float(d[i[0]]),2),round(float(d[i[1]]),2)))
            if d[k]>2.4:un.append((o.name,'far',round(float(d[k]),2)));continue
            o['m1']=m.ravel().tolist();o['who1']=k
        k=int(o['who1'])
        if k not in D:o.matrix_world=Matrix(np.array(o['m1'][:]).reshape(4,4).tolist());continue
        assert o.parent is None;o.matrix_world=Matrix((D[k]@np.array(o['m1'][:]).reshape(4,4)).tolist());n[k]=n.get(k,0)+1
    bpy.context.view_layer.update();print('moved',len(n),'mascots,',sum(n.values()),'parts; fewest',min(n.values()),'most',max(n.values()));print('not sure',odd[:12],len(odd));print('unknown',un[:8],len(un))
