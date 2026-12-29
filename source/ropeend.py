"""the loose end of the tow rope hangs from the last paw into the pond instead of standing in the air.  bend(corners) -> new corners, which; put() in the scene"""
import numpy as np
P0=np.array([12.95,-166.57,.31]);P1=np.array([14.2,-165.6,.34]);E=np.array([13.36,-166.23,-.18])
def bend(V):
    V=np.asarray(V,'f8');d=P1[:2]-P0[:2];L=np.linalg.norm(d);d/=L;s=np.array([-d[1],d[0]]);q=V[:,:2]-P0[:2];t=q@d/L;side=q@s;up=V[:,2]-(P0[2]+(P1[2]-P0[2])*t);on=(t>.12)&(t<1.06)&(np.abs(side)<.10)&(np.abs(up)<.10)
    if not on.any():return V,on
    u=t[on].clip(0,1);h=np.linalg.norm(E[:2]-P0[:2]);x=h*u;z=P0[2]+(E[2]-P0[2])*u**1.15;g=(E[2]-P0[2])*1.15*u**.15/h;n=np.stack([-g,np.ones_like(g)],1);n/=np.linalg.norm(n,axis=1,keepdims=True);O=V.copy();a=x+n[:,0]*up[on];O[on,:2]=P0[:2]+a[:,None]*d+side[on][:,None]*s;O[on,2]=z+n[:,1]*up[on];return O,on
def put():
    import bpy
    k=0
    for o in bpy.data.collections['site'].objects:
        if o.type!='MESH' or 'rope' not in o.name:continue
        me=o.data;V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);W,on=bend(V)
        if on.any():me.vertices.foreach_set('co',W.astype('f4').ravel());me.update();k+=int(on.sum())
    print('end of the tow rope: corners moved',k)
