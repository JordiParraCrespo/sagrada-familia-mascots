# the core under the great cross ends 30 cm lower, so that its corners no longer come through the tiles
import numpy as np
def is_(V):return (np.abs(np.abs(V[:,0])-1.344)<.004)&(np.abs(np.abs(V[:,1])-1.344)<.004)&(np.abs(V[:,2]-157)<.004)
def put():
    import bpy
    m=bpy.data.objects['church|static|ceramic'].data;V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3);q=is_(V);V[q,2]=156.7;m.vertices.foreach_set('co',V.ravel());m.update();print('neck corners lowered',int(q.sum()))
def page():
    import json,sys
    from web7 import chunks,dump
    from tint import unpack
    z=dict(np.load('web/b_stone.npz'));q=is_(z['V'])&(z['M']=='ceramic');z['V'][q,2]=156.7;print('still part',int(q.sum()));np.savez('web/b_stone.npz',**z)
    for f in('stone1','stone2'):
        R=[json.loads(l.rstrip(',')) for l in open('web/out/%s.json'%f).read().split('\n')[1:-2]];n=0;O=[]
        for r in R:
            u=unpack(r);q=is_(u[1])
            if q.any():n+=int(q.sum());u[1][q,2]=156.7;O+=chunks(u[1],u[3],u[2].astype('u1'))
            else:O.append(r)
        if n:print(f,n,len(R),'->',len(O),round(dump(f+'.json',O)/1e6,2),'MB')
if __name__=='__main__':page()
