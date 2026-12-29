"""photographs in overlapping bands, so that film and denoiser stay small; joined.py puts them together"""
import bpy,time,os,json
import views2,crew,views
from views2 import *
import importlib,late;importlib.reload(late);late.run()
def rss():return [round(int(l.split()[1])/1e6,2) for l in open('/proc/self/status') if l.startswith(('VmRSS','VmHWM'))]
def furry(least=22):
    """fur for the mascots that this picture shows at least so many pixels tall; the others show the felt's far look (all of them at once would need more memory than there is)"""
    from bpy_extras.object_utils import world_to_camera_view as see
    from mathutils import Vector
    bpy.context.view_layer.update();sc=bpy.context.scene;c=sc.camera;w,h=sc.render.resolution_x,sc.render.resolution_y;M=c.matrix_world
    f=(see(sc,c,M@Vector((1,0,-10))).x-see(sc,c,M@Vector((0,0,-10))).x)*10*w;n=k=0
    def big(o):
        v=see(sc,c,o.matrix_world.translation)
        if v.z<.3:return False
        a,b=2.*f/(v.z*w),2.*f/(v.z*h);return -a<v.x<1+a and -b<v.y<1+b and f*1.8/v.z>=least
    for o in bpy.data.objects:
        if o.get('fz'):y=big(o);o.hide_render=not y;n+=y
        elif o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in('felt','felta','feltl'):
            i=int(not big(o));k+=i
            if o.pass_index!=i:o.pass_index=i
    import farfelt;farfelt.limit(f*1.8/least);print('focal length',round(f),'px, parts with fur',n,', plain beyond',round(f*1.8/least),'m',flush=True)
def plate(n,tag='g2',bands=2,spp=None,box=None,k=1.,dof=False,over=40):
    t=time.time();q=PL[n];cam(q['p'],q['t'],q['lens'],q.get('fstop') if dof else None,q.get('focus'),0,q.get('sy',0));bpy.context.scene.camera.data.clip_start=q.get('near') or .05;park=n[:4] in('hero','raft','lawn');trees(not q.get('clean'))
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=not (park and any(b.name=='b%s_%d_%d'%(z,*c) for z in 'NMF' for c in views.SH['hero']))
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree' and b.location.y<-195.5:b.visible_shadow=not park
    s=spp or q.get('spp',42);sc=bpy.context.scene;w,h=int(q['w']*k),int(q['h']*k);settings(w,h,s);furry(36 if n[:3]=='mas' else 60 if n[:5]=='raftT' else 30 if n[:5]=='crown' and w>3100 else 22);sc.cycles.denoising_prefilter='NONE';sc.cycles.adaptive_threshold=.014 if q.get('final') else .022;sc.cycles.transparent_max_bounces=1024 if q.get('clean') else 160;bpy.context.view_layer.use_pass_z=True
    near=n[:3]=='mas';sc.render.use_simplify=True;sc.render.simplify_subdivision_render=6;sc.cycles.texture_limit_render='2048' if near or n[:4]=='hero' else '1024'
    im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';r=sc.render;r.use_border=True;r.use_crop_to_border=True
    x0,x1,y0,y1=box or (0,1,0,1);r.border_min_x,r.border_max_x=x0,x1;L=[]
    bands=max(bands,int(-(-w*h*(y1-y0)*(x1-x0)//(.7e6 if n[:3]=='mas' else .9e6)))) # larger strips did not fit into the memory
    keep=r.use_persistent_data;r.use_persistent_data=keep or bands>1 # the strips of one photograph share the setting-up of the scene
    for i in range(bands):
        a=y0+(y1-y0)*i/bands-(over/h if i else 0);b=y0+(y1-y0)*(i+1)/bands+(over/h if i<bands-1 else 0);r.border_min_y,r.border_max_y=a,b;f=D+'bands/%s_%s.%d.exr'%(tag,n,i);r.filepath=f;bpy.ops.render.render(write_still=True);L.append([f,a,b])
    json.dump(dict(w=w,h=h,box=[x0,x1,y0,y1],bands=L,over=over),open(D+'bands/%s_%s.json'%(tag,n),'w'));r.use_persistent_data=keep;im.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False;print('plate',n,round(time.time()-t,1),'s memory',rss(),flush=True)

def parts(n,boxes,tag='fx',dof=False,spp=None,over=40):
    """several small parts of one photograph, one after another, from the same setting-up of the scene; layfix.py lays them in"""
    global plate
    t=time.time();sc=bpy.context.scene;r=sc.render;keep=r.use_persistent_data;r.use_persistent_data=len(boxes)>1;O=[]
    try:
        for i,b in enumerate(boxes):
            if i==0:plate(n,tag=tag+'%d'%i,bands=1,box=tuple(b),dof=dof,spp=spp)
            else:again(n,tag+'%d'%i,tuple(b),over)
            O.append(json.load(open(D+'bands/%s%d_%s.json'%(tag,i,n))));print('part',i,round(time.time()-t,1),'s',rss(),flush=True)
        json.dump(dict(w=O[0]['w'],h=O[0]['h'],over=over,parts=[dict(box=o['box'],bands=o['bands']) for o in O]),open(D+'bands/%s_%s.json'%(tag,n),'w'))
    finally:r.use_persistent_data=keep
def again(n,tag,box,over=40):
    """the same view as just before, another part of it"""
    sc=bpy.context.scene;r=sc.render;w,h=r.resolution_x,r.resolution_y;im=r.image_settings;bpy.context.view_layer.use_pass_z=True;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';r.use_border=True;r.use_crop_to_border=True
    x0,x1,y0,y1=box;r.border_min_x,r.border_max_x=x0,x1;L=[];bands=max(1,int(-(-w*h*(y1-y0)*(x1-x0)//.9e6)))
    for i in range(bands):
        a=y0+(y1-y0)*i/bands-(over/h if i else 0);b=y0+(y1-y0)*(i+1)/bands+(over/h if i<bands-1 else 0);r.border_min_y,r.border_max_y=a,b;f=D+'bands/%s_%s.%d.exr'%(tag,n,i);r.filepath=f;bpy.ops.render.render(write_still=True);L.append([f,a,b])
    json.dump(dict(w=w,h=h,box=[x0,x1,y0,y1],bands=L,over=over),open(D+'bands/%s_%s.json'%(tag,n),'w'));im.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False
