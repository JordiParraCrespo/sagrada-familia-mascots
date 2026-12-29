# the real lawn in the renderer's scene: the near bank exactly as in the home photographs, and more of it on the ground beyond, where only thin tufts stood
from views2 import *
import turf,importlib;importlib.reload(turf);from turf import *;from turf import _mesh,_reg
def noise(x,y,s,seed): # smooth noise, 0…1
    g=np.random.default_rng(seed).random((64,64));u,v=x/s+20,y/s+90;i,j=np.floor(u).astype(int),np.floor(v).astype(int);a,b=u-i,v-j;a,b=a*a*(3-2*a),b*b*(3-2*b);q=lambda i,j:g[i%64,j%64];return (q(i,j)*(1-a)+q(i+1,j)*a)*(1-b)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*b
def ring(x,y): # how far out from the pond, 1 = its edge
    dx,dy=(x+8)/35,(y+140)/46;e=.62;a=np.arctan2(np.sign(dy)*np.abs(dy)**(1/e),np.sign(dx)*np.abs(dx)**(1/e));w=1+.05*np.sin(a*3+.6)+.035*np.sin(a*7+2.)+.02*np.sin(a*13);c,s=np.abs(np.cos(a))**e,np.abs(np.sin(a))**e;return np.where(c>s,np.abs(dx)/np.maximum(c,1e-9),np.abs(dy)/np.maximum(s,1e-9))/w
def more(zones=((13,41.5,-183.75,-150),(-42,-11,-183.75,-158)),sz=.24):
    c=bpy.data.collections['turf']
    bpy.data.batch_remove([o for o in c.objects if o.name.startswith('far|')])
    r=np.random.default_rng(78);hgt=turf.soil_height();A=[bpy.data.collections['_src_turfA%d'%i] for i in range(10)];B=[bpy.data.collections['_src_turfB%d'%i] for i in range(6)];n=0
    for x0,x1,y0,y1 in zones:
        gx,gy=np.meshgrid(np.arange(x0,x1,sz),np.arange(y0,y1,sz));P=np.c_[gx.ravel(),gy.ravel()]+r.uniform(-.5,.5,(gx.size,2))*sz;k=ring(*P.T);z=hgt(P);q=.022*(noise(*P.T,1.3,3)-.5)+.012*(noise(*P.T,.45,4)-.5) # ragged along the path
        ok=(z>.02)&(k>1.004)&((k<1.10+q-.004)|(k>1.19+q+.006))&(P[:,0]<41.2)&(P[:,0]>-81)
        for (px,py),pz in zip(P[ok],z[ok]):
            s=B[r.integers(6)] if r.random()<.5 else A[r.integers(10)];o=bpy.data.objects.new('far|turf',None);o.instance_type='COLLECTION';o.instance_collection=s;o.empty_display_size=.01;o.matrix_world=X.Translation((px,py,pz-.004))@X.Rotation(r.uniform(0,2*pi),4,'Z')@X.Diagonal((1.,1.,r.uniform(.8,1.5),1.));c.objects.link(o);n+=1
    print('turf beyond',n)
def put():
    c=bpy.data.collections['park']
    old=[o for o in c.objects if o.name.startswith('more|')]
    bpy.data.batch_remove(old);turf.build();more()
