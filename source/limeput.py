"""the wader with the white helmet (146) gets a lime vest in the scene too (limevest.py does it for the photographs taken before)"""
import bpy
def put(k=146):
    n=0;src=bpy.data.collections['g2_hivis_0'].objects[0].data.materials
    for o in bpy.data.objects:
        if o.type!='EMPTY' or o.name.split('.')[0]!='c_hiviso' or int(o.get('who1',-1))!=k or not o.instance_collection or o.instance_collection.name[:4]=='lime':continue
        q=bpy.data.collections.new('lime_%d'%k)
        for s in o.instance_collection.objects:
            t=s.copy();t.data=s.data.copy();q.objects.link(t)
            for i in range(len(t.data.materials)):
                if i<len(src):t.data.materials[i]=src[i]
        o.instance_collection=q;n+=1
    print('lime vests',n)
