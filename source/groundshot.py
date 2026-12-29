"""the ground round the basilica from straight above, without trees, houses, scaffolding and mascots, but with their shadows. Run through the server: groundshot.shot()"""
import bpy,time,json
import views2,crew
from views2 import *
BOX=(-170.,140.,-290.,240.);STEP=.2
FLAT={'sqground','mark','concrete','dirt','paving','soil','soilw','water','lily','petal'}
def names():
    for c in bpy.data.collections:
        if c.objects:print(c.name,len(c.objects),[o.name for o in list(c.objects)[:7]])
def shot(bands=2,spp=24,tag='g2',only=None,part=(0,1,0,1)):
    t=time.time();x0,x1,y0,y1=BOX;cx,cy=(x0+x1)/2,(y0+y1)/2;o=cam((cx,cy,260.),(cx,cy,0.),50);crew.lod(-1);trees(False) # figures without fur: only their shadows count here
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=True
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree':b.visible_shadow=True
    hid=[]
    for b in bpy.data.objects:
        if b.type in('MESH','CURVES','EMPTY','CURVE') and b.visible_camera and not (only or keep)(b):b.visible_camera=False;hid.append(b)
    c=o.data;c.type='ORTHO';c.ortho_scale=y1-y0;w,h=int((x1-x0)/STEP),int((y1-y0)/STEP);bands=max(bands,int(-(-w*h*(part[3]-part[2])*(part[1]-part[0])//.7e6)));settings(w,h,spp);sc=bpy.context.scene;sc.cycles.adaptive_threshold=.022;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=6;sc.cycles.texture_limit_render='1024';bpy.context.view_layer.use_pass_z=True
    im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';r=sc.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x=part[:2];L=[];over=40;keepd=r.use_persistent_data;r.use_persistent_data=True
    try:
        for i in range(bands):a=part[2]+(part[3]-part[2])*i/bands-(over/h if i else 0);b=part[2]+(part[3]-part[2])*(i+1)/bands+(over/h if i<bands-1 else 0);r.border_min_y,r.border_max_y=a,b;f=D+'bands/%s_ground.%d.exr'%(tag,i);r.filepath=f;bpy.ops.render.render(write_still=True);L.append([f,a,b])
        json.dump(dict(w=w,h=h,box=list(part),bands=L,over=over),open(D+'bands/%s_ground.json'%tag,'w'))
    finally:
        r.use_persistent_data=keepd;c.type='PERSP';im.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False
        for b in hid:b.visible_camera=True
    print('ground',round(time.time()-t,1),'s; hidden from the camera',len(hid))
def keep(b):
    n=b.name;p=n.split('|')
    if p[0]=='park' and len(p)==3:return p[2].split('.')[0] in FLAT
    return n.split('.')[0] in('city|asphalt','site|static|dirt','turf','daisy','litter','grass')
