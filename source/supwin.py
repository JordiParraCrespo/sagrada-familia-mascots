# exchanges the hanging braces for real supports in the renderer's scene, and renders the windows where they show
from views2 import *
import json,pickle,geo2,site2,supports
def put():
    c=bpy.data.collections['site'];O,_=pickle.load(open(D+'g_site.pkl','rb'));gone=0
    for o in [o for o in c.objects if o.name.startswith('site|static|steelK') or o.name.startswith('supports')]:bpy.data.objects.remove(o)
    for (g_,m_,s_),b in O.items():
        if g_!='static' or m_!='steelK':continue
        V,T,U,C,oc=b[0],b[1],b[2],b[3],b[4];k=supports.old(V,T,np.ones(len(T),bool));gone+=int(k.sum());U=np.asarray(U).reshape(len(T),3,2)[~k].reshape(-1,2);link(mk('site|static|steelK',V,T[~k],U,C,m_,s_,oc,32),col=c)
    k,V,T,U,C=supports.new();link(mk('supports',V,T,U,C,k[1],k[2]),col=c);print('old brace triangles taken out',gone,'supports',len(T))
def window(n):
    q=PL[n];w,h=q['w'],q['h'];x0,y0,x1,y1=json.load(open(D+'sups.json'))[n]['box'];print(n,'window',round(x1-x0),'x',round(y1-y0));plate(n,tag='u',box=(x0/w,x1/w,1-y1/h,1-y0/h))
