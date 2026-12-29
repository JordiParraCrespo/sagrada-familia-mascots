# turns the textures of the scene into tile files that are loaded piece by piece
import bpy,os,time,ctypes,gc
def rss():return round(int([l for l in open('/proc/self/status') if l.startswith('VmRSS')][0].split()[1])/1e6,2)
d='./txcache/';os.makedirs(d,exist_ok=True);bpy.context.preferences.filepaths.texture_cache_directory=d;sc=bpy.context.scene;sc.render.use_texture_cache=True;sc.render.use_auto_generate_texture_cache=False;sc.cycles.debug_use_compact_bvh=True;t=time.time();a=rss()
try:print('textures in tiles',bpy.ops.render.generate_texture_cache())
except Exception as e:print('textures stay whole',e)
F=[os.path.getsize(os.path.join(r,f)) for r,_,q in os.walk(d) for f in q];print('tile files',len(F),'%.2f GB'%(sum(F)/1e9),round(time.time()-t,1),'s, memory',a,'->',rss())
