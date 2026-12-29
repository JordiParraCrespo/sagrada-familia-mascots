# loads scanned (CC0) models as single instanceable meshes
import bpy,numpy as np
from mathutils import Matrix as X
from mats import *
P_=A+'mod/'
def joined(name,pick,out=None,center=True,scale=1.,rot=None,flat=None):
    """append objects from a model file, bake modifiers and transforms, join to one mesh with its origin on the ground"""
    out=out or name;f=P_+f'{name}/{name}.blend'
    with bpy.data.libraries.load(f,link=False) as (a,b):b.objects=[o for o in a.objects if pick(o)]
    O=[o for o in b.objects if o and o.type=='MESH'];sc=bpy.context.scene.collection
    for o in b.objects:
        if o:sc.objects.link(o)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();Ms=[]
    for o in O:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world);Ms.append(me)
    for o in b.objects:
        if o:bpy.data.objects.remove(o)
    if len(Ms)==1:me=Ms[0]
    else:
        T=[bpy.data.objects.new('j',m) for m in Ms]
        for t in T:sc.objects.link(t);t.select_set(True)
        for t in T:
            n0=t.data.uv_layers.active
            if n0:n0.name='UVMap'
        bpy.context.view_layer.objects.active=T[0]
        with bpy.context.temp_override(active_object=T[0],selected_editable_objects=T,selected_objects=T):bpy.ops.object.join()
        me=T[0].data;bpy.data.objects.remove(T[0])
    if rot is not None:me.transform(rot)
    V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);lo,hi=V.min(0),V.max(0)
    if center:me.transform(X.Translation((-(lo[0]+hi[0])/2 if center!='z' else 0,-(lo[1]+hi[1])/2 if center!='z' else 0,-lo[2])))
    if scale!=1:me.transform(X.Scale(scale,4))
    me.name=out
    for m in me.materials:hazeify(m)
    return me
