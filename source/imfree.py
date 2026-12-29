# frees the copies of pictures that the scene has as tile files anyway
import ctypes,gc
def rss():return round(int([l for l in open('/proc/self/status') if l.startswith('VmRSS')][0].split()[1])/1e6,2)
a=rss();L=[i for i in bpy.data.images if i.has_data];n=0;keep=[]
for i in L:
    if i.is_dirty or i.source=='GENERATED' or i.packed_file or not i.filepath:keep.append((i.name,i.is_dirty,i.source,i.size[:]));continue
    i.buffers_free();n+=1
gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0);print('picture copies freed',n,'kept',len(keep),keep[:4],'memory',a,'->',rss(),'GB')
