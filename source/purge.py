# throws unused meshes, fur, materials and pictures out of memory
import ctypes,gc
def rss():return int([l for l in open('/proc/self/status') if l.startswith('VmRSS')][0].split()[1])/1e6
a=rss();n=0
for _ in range(4):
    U=[m for m in bpy.data.meshes if m.users==0]+[m for m in bpy.data.hair_curves if m.users==0]+[m for m in bpy.data.materials if m.users==0]+[m for m in bpy.data.images if m.users==0];n+=len(U)
    if U:bpy.data.batch_remove(U)
import sys
for k in list(sys.modules):
    m=sys.modules[k]
    if k in('geo2','church2','site2','city2','nativ','islandput','figput','landput','wallwin','supwin') and hasattr(m,'BUF'):m.BUF.clear()
gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0);print('unused pieces out',n,'memory',round(a,2),'->',round(rss(),2),'GB')
