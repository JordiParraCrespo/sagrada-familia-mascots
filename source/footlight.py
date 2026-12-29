"""light and obstacles for people on foot: the ground from straight above, seen from 2.35 m, so that no tree or awning is in the way: how much light falls on it (without its own colour) and how high everything stands.
Run through the server: footlight.shot() -> bands/fs_foot.0.exr.  footlight.read() gives the maps (python3 footlight.py shows them)"""
import json,time
D_='./';BOX=(-160.,140.,-290.,110.);STEP=.2;EYE=2.35
def shot(spp=20,tag='fs'):
    import bpy,views2,crew
    from views2 import cam,settings,trees,D
    t=time.time();x0,x1,y0,y1=BOX;cx,cy=(x0+x1)/2,(y0+y1)/2;o=cam((cx,cy,EYE),(cx,cy,0.),50);crew.lod(3000);trees(False);C=bpy.data.collections
    for b in C['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=True
    for b in C['park'].objects:
        if b.name[:4]=='tree':b.visible_shadow=True
    c=o.data;c.type='ORTHO';c.ortho_scale=max(x1-x0,y1-y0);c.clip_start=.001;w,h=int(round((x1-x0)/STEP)),int(round((y1-y0)/STEP));settings(w,h,spp);sc=bpy.context.scene;sc.cycles.use_denoising=False;sc.cycles.adaptive_threshold=.03;sc.cycles.transparent_max_bounces=160;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=4;sc.cycles.texture_limit_render='512'
    v=bpy.context.view_layer;P=('use_pass_z','use_pass_diffuse_direct','use_pass_diffuse_indirect','use_pass_diffuse_color');im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='ZIP';r=sc.render;r.use_border=False;r.use_crop_to_border=False
    try:
        for p in P:setattr(v,p,True)
        f=D+'bands/%s_foot.0.exr'%tag;r.filepath=f;bpy.ops.render.render(write_still=True);json.dump(dict(w=w,h=h,box=BOX,step=STEP,eye=EYE,file=f),open(D+'bands/%s_foot.json'%tag,'w'))
    finally:
        for p in P:setattr(v,p,False)
        c.type='PERSP';c.clip_start=.05;im.media_type='IMAGE';sc.cycles.use_denoising=True
    print('foot',w,h,round(time.time()-t,1),'s',flush=True)
def read(tag='fs',colour=False):
    """light on the ground r g b, height, its colour if asked for; rows from y0 upwards, columns from x0"""
    import numpy as np,os
    J=json.load(open(D_+'bands/%s_foot.json'%tag));K={};n=D_+'bands/%s_foot.npz'%tag
    if not colour and os.path.exists(n) and os.path.getmtime(n)>os.path.getmtime(J['file']):q=np.load(n);return q['L'].astype('f4'),q['Z'].astype('f4'),None,J
    import OpenEXR
    for p in OpenEXR.File(J['file'],separate_channels=False).parts:
        for k,c in p.channels.items():
            q='z' if 'Depth' in k else 'd' if 'Diffuse Direct' in k or 'DiffDir' in k else 'i' if 'Diffuse Indirect' in k or 'DiffInd' in k else 'a' if 'Diffuse Color' in k or 'DiffCol' in k else k
            if q in 'di':L=c.pixels[...,:3];K['L']=K['L']+L if 'L' in K else L.astype('f4')
            elif q=='z':K['z']=(c.pixels[...,0] if c.pixels.ndim==3 else c.pixels).astype('f4')
            elif colour and q=='a':K['a']=c.pixels[...,:3].astype('f4')
    return K['L'][::-1],J['eye']-K['z'][::-1],K['a'][::-1] if colour else None,J
def keep(tag='fs'):
    """a small copy, quickly read"""
    import numpy as np,resource
    L,Z,_,J=read(tag);np.savez(D_+'bands/%s_foot.npz'%tag,L=L.astype('f2'),Z=Z.astype('f2'));print('kept',L.shape,'light',round(float(L.mean()),4),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
if __name__=='__main__':
    open('/proc/self/oom_score_adj','w').write('1000');keep()
