"""sedge and iris of the pond's bank from eight sides at two heights, for the page's sheet of plants (transparent background): web/imp/b_s0-7.exr, b_t0-7.exr, web/imp/bank.json.  The renderer in a process of its own; the scene server must be off"""
import bpy,sys,math,json,os;sys.path.insert(0,'.')
from scene2 import *
import numpy as np
from numpy.random import default_rng
from mathutils import Matrix,Vector
from bank import sedge,iris
import turf
bpy.ops.wm.read_factory_settings(use_empty=True);world();turf._reg();r=default_rng(31)
T=[turf._mesh('bank_sedge0',*sedge(r,86,.52),'turf'),turf._mesh('bank_iris0',*iris(r,17,.66),'turf')];I=[];O=[]
for k,me in enumerate(T):
    V=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);r_=float(np.percentile(np.hypot(V[:,0],V[:,1]),99.7));h=float(V[:,2].max());D=max(2*r_,h)*1.04;I.append(dict(r=round(r_,3),h=round(h,3),D=round(D,3)));o=ilink(me,X(),None,'i%d'%k);o.scale=(10/D,)*3;O.append(o)
print(I,flush=True);json.dump(I,open('web/imp/bank.json','w'));sc=bpy.context.scene
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;cd.type='ORTHO';cd.clip_end=2000;D_=os.path.abspath('web/imp')+'/'
def go(el,px,s,tag):
    settings(px*2,px,s,adapt=.02);sc.cycles.use_denoising=True;sc.render.film_transparent=True;Z=1.32 if el>.5 else 1.;cd.ortho_scale=20.*Z;im=sc.render.image_settings
    for a in range(8):
        ph=a*math.pi/4;d=Vector((math.cos(ph)*math.cos(el),math.sin(ph)*math.cos(el),math.sin(el)));rt=Vector((-math.sin(ph),math.cos(ph),0));up=d.cross(rt)
        for k,o in enumerate(O):o.location=rt*(-5+10*k)*Z+Vector((0,0,-5*(I[k]['h']/I[k]['D']) if el>.5 else -5+.1))
        co.matrix_world=Matrix.Translation(d*45)@Matrix((rt,up,d)).transposed().to_4x4();im.file_format='OPEN_EXR';im.color_mode='RGBA';im.color_depth='16';sc.render.filepath=D_+'%s%d.exr'%(tag,a);bpy.ops.render.render(write_still=True)
    print(tag,'done',flush=True)
go(math.radians(6),512,48,'b_s');go(math.radians(48),176,48,'b_t');print('done')
