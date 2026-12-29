# the hills with their ravines (hills4.py) in the renderer's scene, in place of the coarse ones
import bpy,numpy as np,mats
z=np.load('./hillsfine.npz');o=bpy.data.objects['city|hills'];a=o.data;m=a.materials[0];b=mats.mk('hillsfine',z['V'],z['T'],None,None,m,1,None,80);o.data=b
if a.users==0:bpy.data.meshes.remove(a)
print('fine hills in place:',len(z['T']),'faces')
