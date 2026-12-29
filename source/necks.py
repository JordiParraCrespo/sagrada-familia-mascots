# the eight necks as objects of their own, and small windows around them for photographs that exist already
from views2 import *
import geo2,church2,json
TW=[(x,-30,H) for x,H in((-18.6,98.4),(-6.6,107),(6.6,107),(18.6,98.4))]+[(x,30,H+5) for x,H in((-18.6,98.4),(-6.6,107),(6.6,107),(18.6,98.4))]
B=['mR','mR','mR','mR','mY','mO','mY','mO']
def put():
    c=bpy.data.collections['church']
    for o in [o for o in c.objects if o.name.startswith('neck')]:bpy.data.objects.remove(o)
    for i,((x,y,H),b) in enumerate(zip(TW,B)):
        geo2.reset()
        with geo2.uvmode('cyl',x,y,4.6):church2.neck(x,y,H-25,b)
        (k,q),=geo2.BUF.items();link(mk('neck%d'%i,np.concatenate(q['V']),np.concatenate(q['T']),np.concatenate(q['U']),np.concatenate(q['C']),k[1],k[2]),col=c)
    print('necks',len([o for o in c.objects if o.name.startswith('neck')]))
def window(n):
    q=PL[n];w,h=q['w'],q['h'];L=json.load(open(D+'necks.json'))[n];m=[max(7,2.2*r[4]) for r in L];x0=min(r[1]-a for r,a in zip(L,m));x1=max(r[1]+a for r,a in zip(L,m));y0=min(r[2]-a for r,a in zip(L,m));y1=max(r[2]+a for r,a in zip(L,m));x0,y0=max(0,x0),max(0,y0);x1,y1=min(w,x1),min(h,y1);print(n,'window',round(x1-x0),'x',round(y1-y0));plate(n,tag='k',box=(x0/w,x1/w,1-y1/h,1-y0/h))
