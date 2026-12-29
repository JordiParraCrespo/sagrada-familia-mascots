"""the ground at the mason's feet from straight above, 3 mm a pixel, without what stands on it but with its shadows: floornear.shot() -> bands/fl_near.*.exr"""
import bpy,time,json
from views2 import *
from floorbox import BOX
STEP=.003
def shot(bands=2,spp=40,tag='fl',over=30):
    t=time.time();x0,x1,y0,y1=BOX;cx,cy=(x0+x1)/2,(y0+y1)/2;o=cam((cx,cy,.285),(cx,cy,-1),50);crew.lod(-1);trees(False) # figures without fur: only their shadows count here, and their fur did not fit into the memory
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=True
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree' and b.location.y<-195.5:b.visible_shadow=True
    c=o.data;c.type='ORTHO';w,h=int(round((x1-x0)/STEP)),int(round((y1-y0)/STEP));bands=max(bands,int(-(-w*h//.7e6)));c.ortho_scale=x1-x0;settings(w,h,spp);sc=bpy.context.scene;sc.cycles.adaptive_threshold=.02;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=6;sc.cycles.texture_limit_render='2048';bpy.context.view_layer.use_pass_z=True
    im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';r=sc.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x=0,1;L=[];keepd=r.use_persistent_data;r.use_persistent_data=True
    keep=sc.cycles.offscreen_dicing_scale;sc.cycles.offscreen_dicing_scale=24.
    try:
        for i in range(bands):a=i/bands-(over/h if i else 0);b=(i+1)/bands+(over/h if i<bands-1 else 0);r.border_min_y,r.border_max_y=a,b;f=D+'bands/%s_near.%d.exr'%(tag,i);r.filepath=f;bpy.ops.render.render(write_still=True);L.append([f,a,b])
        json.dump(dict(w=w,h=h,box=[0,1,0,1],bands=L,over=over),open(D+'bands/%s_near.json'%tag,'w'))
    finally:r.use_persistent_data=keepd;c.type='PERSP';sc.cycles.offscreen_dicing_scale=keep;im.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False;r.use_border=False
    print('floornear',w,h,round(time.time()-t,1),'s',[round(v,3) for v in o.matrix_world.to_euler()])
