# exchanges the wall bays in the renderer's scene, and renders the parts of the photographs where they show
from views2 import *
import pickle,cores
def block(V):
    """the masonry block of the unfinished front and its slab end where the nave ends, and stand behind the glass of the front"""
    V=np.array(V,'f4');x,y,z=V.T;n=lambda a,b:np.abs(a-b)<.004;m=n(np.abs(y),22.5)&(n(z,0)|n(z,23.6));V[m&n(x,-62.4),0]=-66.0;V[m&n(x,-77.6),0]=-76.6;m=n(np.abs(y),23)&(n(z,23.65)|n(z,24.55));V[m&n(x,-61.8),0]=-65.95
    return V,int((np.abs(V[:,0]-x)>1e-3).sum()) if False else int(((V[:,0]==np.float32(-66.0))|(V[:,0]==np.float32(-76.6))|(V[:,0]==np.float32(-65.95))).sum())
def arrays(o):
    me=o.data;n,f=len(me.vertices),len(me.polygons);v=np.empty(n*3,'f4');me.vertices.foreach_get('co',v);t=np.empty(f*3,'i4');me.loops.foreach_get('vertex_index',t);u=np.empty(f*6,'f4');me.uv_layers[0].data.foreach_get('uv',u);A=[]
    for a in('tint','occ'):c=np.empty(n*4,'f4');me.attributes[a].data.foreach_get('color',c);A.append(c.reshape(-1,4)[:,:3])
    s=np.empty(f,bool);me.polygons.foreach_get('use_smooth',s);return v.reshape(-1,3),t.reshape(-1,3),u.reshape(f,3,2),A[0],A[1],int(s[0])
def put():
    N,keep=pickle.load(open(D+'g_walls.pkl','rb'));gone=0
    for tag,c in(('church',bpy.data.collections['church']),('site',bpy.data.collections['site'])):
        for o in list(c.objects):
            if o.name.startswith('wall|'):bpy.data.objects.remove(o);continue
            p=o.name.split('|')
            if len(p)<3 or p[0]!=tag:continue
            m=p[2].split('.')[0]
            if tag=='site' and m in('stonemid','concrete'):
                v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);w,k=block(v.reshape(-1,3))
                if k:o.data.vertices.foreach_set('co',w.ravel());o.data.update();print(o.name,'corners at the new end',k)
            g=keep.get((tag,p[1],m,1))
            if g is None or len(g)!=len(o.data.polygons):continue
            V,T,U,C,oc,s=arrays(o)
            if s!=1:continue
            nm,mat=o.name,o.data.materials[0];gone+=int((~g).sum());me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);T=T[g]
            if len(T):u,i=np.unique(T,return_inverse=True);link(mk(nm,V[u],i.reshape(-1,3),U[g].reshape(-1,2),C[u],mat,1,oc[u]),col=c)
    c=bpy.data.collections['church']
    for (m,s),(V,T,U,C,oc) in N.items():link(mk('wall|%s|%d'%(m,s),V,T,U,C,m,s,oc,32),col=c)
    for o in list(c.objects):
        if o.name.startswith('shaft'):bpy.data.objects.remove(o) # these are among the new parts now
    print('old wall faces taken out',gone,'new',sum(len(q[1]) for q in N.values()))
def windows(n):
    q=PL[n];w,h=q['w'],q['h']
    for i,(x0,y0,x1,y1) in enumerate(json.load(open(D+'wallw.json'))[n]['boxes']):
        if n in('facade','hero') and i<2:continue # taken already
        t=time.time();plate(n,tag='w%d'%i,box=(x0/w,x1/w,1-y1/h,1-y0/h));print(n,'part',i,round(x1-x0),'x',round(y1-y0),'of',w,'x',h,round(time.time()-t,1),'s')
