# the far landmarks, the hill by the sea, the plain and the harbour in the renderer's scene (can be run again)
import bpy,numpy as np,math,pickle,sys,os
import importlib,mats,landmat;importlib.reload(landmat)
from mats import mk,link,ilink,M,REG
from mathutils import Matrix as X
D='./'
def put():
    c=bpy.data.collections['city'];Z=np.load(D+'land.npz')
    for o in list(c.objects):
        if o.name.startswith('land|'):bpy.data.objects.remove(o)
    for n in list(bpy.data.materials.keys()):
        if n in('ltint','lglass','lagbar','lsand','lrock','lpine','lgrass','lplain') and not bpy.data.materials[n].users:bpy.data.materials.remove(bpy.data.materials[n])
    for i,k in enumerate(Z['M']):
        m,sm=str(k).split('|');V,T,C=Z['V%d'%i],Z['T%d'%i],Z['C%d'%i];link(mk('land|%s|%s'%(m,sm),V,T,V[T.ravel(),:2],C,m,int(sm),None,40),col=c)
    h=bpy.data.objects['city|hills'].data;n=len(h.vertices);V=np.empty(n*3,'f4');h.vertices.foreach_get('co',V);V=V.reshape(-1,3);V[7280:8820]=(-900,4800,-60);o0=float(h.get('ridge',1.));V[3640:7280,2]=(V[3640:7280,2]+6)*(.6/o0)-6;h['ridge']=.6;h.vertices.foreach_set('co',V.ravel());h.update()
    keep,out,new=pickle.load(open(D+'landblocks.pkl','rb'));gone=0;P={(round(x,2),round(y,2)) for _,_,x,y,_ in out}
    for o in list(c.objects):
        if o.name.startswith('bF_') and (round(o.matrix_world.translation.x,2),round(o.matrix_world.translation.y,2)) in P:bpy.data.objects.remove(o);gone+=1
        elif o.name.startswith('newF_'):bpy.data.objects.remove(o)
    for(k,v,x,y,t) in new:o=bpy.data.objects.new('newF_%d_%d'%(x,y),None);o.instance_type='COLLECTION';o.instance_collection=bpy.data.collections['_src_blk%s%d'%(k,v)];o.empty_display_size=.01;c.objects.link(o);o.matrix_world=X.Translation((x,y,0))@X.Rotation(t*math.pi/2,4,'Z')
    print('landmarks in; blocks out',gone,'of',len(out),'new',len(new))
