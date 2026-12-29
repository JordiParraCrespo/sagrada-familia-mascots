# colour + depth renders for the live page and the stills (cameras in pdefs.py)
from scene2 import *;import crew,mats,importlib,pdefs,views
importlib.reload(pdefs);from pdefs import PL
def split_trees():
    """the big leaves of street and courtyard trees get their own material, which can be made invisible to the camera"""
    if bpy.data.materials.get('leaft'):return
    m=M('leafc').copy();m.name='leaft';t=m.node_tree;out=[x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.inputs[0].links][0];src=out.inputs[0].links[0].from_socket
    lp=t.nodes.new('ShaderNodeLightPath');v=t.nodes.new('ShaderNodeValue');v.name='HIDE';v.outputs[0].default_value=0;mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';t.links.new(lp.outputs['Is Camera Ray'],mu.inputs[0]);t.links.new(v.outputs[0],mu.inputs[1]);tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');t.links.new(mu.outputs[0],mx.inputs[0]);t.links.new(src,mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0]);m.cycles.emission_sampling='NONE';n=0
    for me in bpy.data.meshes:
        k=[i for i,q in enumerate(me.materials) if q and q.name=='leafc']
        if not k or me.name[:3]!='blk' and me.name[:4]!='city':continue
        N=len(me.polygons);a=np.zeros(N,'f4');mi=np.zeros(N,'i4');me.polygons.foreach_get('area',a);me.polygons.foreach_get('material_index',mi);big=(mi==k[0])&(a>.08)
        if big.any():me.materials.append(m);mi[big]=len(me.materials)-1;me.polygons.foreach_set('material_index',mi);me.update();n+=int(big.sum())
    print('tree leaves split off',n)
def trees(show):
    split_trees();bpy.data.materials['leaft'].node_tree.nodes['HIDE'].outputs[0].default_value=0. if show else 1.
    n=0
    for o in bpy.data.collections['park'].objects:
        if o.name[:4] in('tree','jaca','shru','fern'):o.visible_camera=show;n+=1
    print('trees',n,'shown' if show else 'hidden');assert n>500
def plate(n,k=1.,spp=None,tag='p',box=None,tb=None):
    t=time.time();q=PL[n];cam(q['p'],q['t'],q['lens'],q.get('fstop'),q.get('focus'),0,q.get('sy',0));bpy.context.scene.camera.data.clip_start=q.get('near') or .05;crew.lod(45);park=n[:4] in('hero','raft','lawn');trees(not q.get('clean'))
    for b in bpy.data.collections['city'].objects:
        if b.name[:1]=='b':b.visible_shadow=not (park and any(b.name=='b%s_%d_%d'%(z,*c) for z in 'NMF' for c in views.SH['hero']))
    for b in bpy.data.collections['park'].objects:
        if b.name[:4]=='tree' and b.location.y<-195.5:b.visible_shadow=not park
    s=spp or q.get('spp',42);sc=bpy.context.scene;settings(int(q['w']*k),int(q['h']*k),s);sc.cycles.adaptive_threshold=.014 if q.get('final') else .022;sc.cycles.transparent_max_bounces=tb or (48 if q.get("clean") else 32);bpy.context.view_layer.use_pass_z=True
    if s==1:sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    if box:r=sc.render;r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box # only a part, at its place in the full picture
    im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';sc.render.filepath=D+'%s_%s.exr'%(tag,n);bpy.ops.render.render(write_still=True);im.media_type='IMAGE';bpy.context.view_layer.use_pass_z=False;print('plate',n,round(time.time()-t,1),'s')
