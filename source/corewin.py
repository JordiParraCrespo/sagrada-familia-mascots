# sets the cores back in the renderer's scene, adds the shafts, and renders the windows of the photographs where this shows
from views2 import *
import geo2,cores
def put():
    c=bpy.data.collections['church'];n=0
    for o in list(c.objects):
        if o.name.startswith('shaft'):bpy.data.objects.remove(o)
        elif o.name.startswith('church|static|stonenew'):
            v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=cores.core(v)
            if k.any():o.data.vertices.foreach_set('co',cores.moved(v,k).astype('f4').ravel());o.data.update();n+=int((k>0).sum())
    for i,(k,q) in enumerate(cores.shafts().items()):link(mk('shaft%d'%i,np.concatenate(q['V']),np.concatenate(q['T']),np.concatenate(q['U']),np.concatenate(q['C']),k[1],k[2]),col=c)
    print('corners moved',n,'shafts',len(cores.spots()))
def window(n):
    q=PL[n];w,h=q['w'],q['h'];x0,y0,x1,y1=json.load(open(D+'coresw.json'))[n]['box'];print(n,'window',round(x1-x0),'x',round(y1-y0));plate(n,tag='w',box=(x0/w,x1/w,1-y1/h,1-y0/h))
