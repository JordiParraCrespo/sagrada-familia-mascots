"""the hammer on the ground beside the mason lies on the gravel, not with its handle in the earth"""
import bpy
LIFT=.024
def put():
    n=0
    for o in bpy.data.objects:
        if o.name.startswith('hammerp') and o.type=='EMPTY' and .1<o.matrix_world.translation.z<.3 and 'lift' not in o:o.location.z+=LIFT;o['lift']=1;n+=1
    bpy.context.view_layer.update();print('hammers lifted',n)
