# keeps the dirt on the stone in 8 bits instead of floats, to save memory
import ctypes,gc,numpy as np,os,time
def rss():return int([l for l in open('/proc/self/status') if l.startswith('VmRSS')][0].split()[1])/1e6
t=time.time();a=rss();n=0;w=0.
for me in bpy.data.meshes:
    at=me.attributes.get('occ')
    if not at or at.data_type!='FLOAT_COLOR':continue
    v=np.empty(len(at.data)*4,'f4');at.data.foreach_get('color',v);me.attributes.remove(at);b=me.attributes.new('occ','BYTE_COLOR','POINT');b.data.foreach_set('color',v.clip(0,1));q=np.empty_like(v);b.data.foreach_get('color',q);w=max(w,float(np.abs(q-v.clip(0,1)).max()));me.update();n+=len(v)//4
import mats
f=mats.HD+'sky_nosun_half.exr'
for nd in bpy.context.scene.world.node_tree.nodes:
    if nd.type=='TEX_ENVIRONMENT' and nd.image and nd.image.name.startswith('sky_nosun.hdr'):nd.image=bpy.data.images.load(f,check_existing=True);nd.image.colorspace_settings.name='Linear Rec.709' if 'Linear Rec.709' in [q.name for q in type(nd.image.colorspace_settings).bl_rna.properties['name'].enum_items] else nd.image.colorspace_settings.name;print('sky now',nd.image.name,nd.image.size[:],nd.image.colorspace_settings.name)
gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0);print('dirt of',n/1e6,'M corners in 8 bits, worst change',round(w,4),'memory',round(a,2),'->',round(rss(),2),'GB',round(time.time()-t,1),'s')
