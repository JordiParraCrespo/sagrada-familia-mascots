"""the toys of a photograph taken again at k times its size (same camera, only the parts of the picture where they are), so that their coat is made of threads and tufts and not of what a noise filter makes of them.
take(name, boxes in shares of the picture (x0,x1,y0,y1 from below), k, samples, filter, tag) -> bands/TAG_NAME.json, one file per box"""
import bpy,os,time,json,plate2,views2,views,pdefs
from plate2 import *
from views2 import *
def only(ids):
    """threads for these toys alone; the others stand there in the felt's far look"""
    import math
    from mathutils import Vector
    C=json.load(open(D+'web/out/scene.json'))['crew'];P=[(Vector(C[i]['p']),C[i].get('s',1)) for i in ids];n=k=0
    for o in bpy.data.objects:
        if o.get('fz') and not o.hide_render:
            p=o.matrix_world.translation
            if min((p-q).length/s for q,s in P)>14:o.hide_render=True;k+=1
            else:n+=1
    print('threads kept',n,'left out',k,flush=True)
def ready(n,k,spp,flt,thr,least,ids=None):
    q=PL[n];cam(q['p'],q['t'],q['lens'],None,q.get('focus'),0,q.get('sy',0));bpy.context.scene.camera.data.clip_start=q.get('near') or .05;park=n[:4] in('hero','raft','lawn');trees(not q.get('clean'))
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=not (park and any(b.name=='b%s_%d_%d'%(z,*c) for z in 'NMF' for c in views.SH['hero']))
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree' and b.location.y<-195.5:b.visible_shadow=not park
    sc=bpy.context.scene;w,h=int(round(q['w']*k)),int(round(q['h']*k));settings(w,h,spp);c=sc.cycles;c.use_denoising=flt;c.denoising_prefilter='NONE';c.adaptive_threshold=thr;c.transparent_max_bounces=1024 if q.get('clean') else 160;bpy.context.view_layer.use_pass_z=True
    furry(least*k)
    if ids:only(ids)
    sc.render.use_simplify=True;sc.render.simplify_subdivision_render=6;c.texture_limit_render='2048' if n[:3]=='mas' or n[:4]=='hero' else '1024'
    im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='ZIP';r=sc.render;r.use_border=True;r.use_crop_to_border=True;return w,h
def take(n,boxes,k=2.5,spp=48,flt=True,tag='cu',thr=.02,least=22,most=1.3e6,ids=None):
    t=time.time();PL[n]=dict(pdefs.PL[n]);w,h=ready(n,k,spp,flt,thr,least,ids);sc=bpy.context.scene;r=sc.render;keep=r.use_persistent_data;r.use_persistent_data=True;O=[]
    try:
        for i,(x0,x1,y0,y1) in enumerate(boxes):
            m=max(1,int(-(-w*h*(x1-x0)*(y1-y0)//most)))
            for j in range(m):
                a=y0+(y1-y0)*j/m-(24/h if j else 0);b=y0+(y1-y0)*(j+1)/m+(24/h if j<m-1 else 0);r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,a,b;f=D+'bands/%s_%s.%d.%d.exr'%(tag,n,i,j);r.filepath=f;s=time.time();O.append([f,x0,x1,a,b]);have=os.path.exists(f) and os.path.getsize(f)>1e5 and os.path.exists(f+'.ok') and json.load(open(f+'.ok'))==[w,h,x0,x1,a,b,spp]
                if have:print('part',i,j,'is there already',flush=True);continue
                bpy.ops.render.render(write_still=True);json.dump([w,h,x0,x1,a,b,spp],open(f+'.ok','w'));print('part',i,j,round(time.time()-s,1),'s',rss(),flush=True)
        json.dump(dict(w=w,h=h,k=k,parts=O),open(D+'bands/%s_%s.json'%(tag,n),'w'))
    finally:
        r.use_persistent_data=keep;r.use_border=False;sc.render.image_settings.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False
    print('closeup',n,tag,'parts',len(O),round(time.time()-t,1),'s',rss(),flush=True)
