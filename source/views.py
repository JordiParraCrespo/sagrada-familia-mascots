# the photographs: camera, light and format of every shot
from scene2 import *;import crew,mats
SH={'hero':[(-20,-266),(113,-266),(113,-133),(246,-266),(246,-133),(246,-399),(113,-399)],'facade':[],'beam':[],'crown':[],'mason':[],'aerial':[]}
V2={
 'hero':dict(w=1920,h=2880,p=(3,-194.3,1.62),t=(-2.6,-20,1.62),lens=22.6,sy=.318,exp=.72),
 'beam':dict(w=2700,h=1800,p=(-58.6,-34.4,80.3),t=(-61.6,-22,79.45),lens=28,exp=.45),
 'facade':dict(w=2700,h=1800,p=(21,-88,13),t=(-1.5,-30,31),lens=26,exp=.55),
 'crown':dict(w=2400,h=2400,p=(-8.4,-16.9,164.4),t=(.45,-.5,160.9),lens=28,exp=.5),
 'mason':dict(w=2700,h=1800,p=(-4.35,-62.7,1.28),t=(-4.05,-57.5,1.10),lens=37,fstop=2.2,focus=5.1,exp=.55),
 'aerial':dict(w=2700,h=1800,p=(-150,-190,112),t=(-14,0,80),lens=22,exp=.45),
}
def prep(n,k=1.,s=16,crop=None,**o):
    q=dict(V2[n]);q.update(o);w,h=int(q.pop('w')*k),int(q.pop('h')*k);e=q.pop('exp');cam(**q);f=crew.lod(q.get('fur',45))
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=not any(b.name=='b%s_%d_%d'%(z,*c) for z in 'NMF' for c in SH[n])
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree' and b.location.y<-195.5:b.visible_shadow=n!='hero'
    settings(w,h,s,crop=crop);bpy.context.scene.view_settings.exposure=e;print(n,w,h,'fur',f)
def shot(n,out=None,**k):prep(n,**k);shoot(D+(out or 'd_%s.jpg'%n))

def final(n,s=52,k=.889,out=None,**o):
    """linear image for grading"""
    prep(n,k=k,s=s,**o);bpy.context.scene.cycles.adaptive_threshold=.012;shoot(D+'f_%s.exr'%(out or n),True)
