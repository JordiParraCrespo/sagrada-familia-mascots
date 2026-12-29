# the new shapes of the mascot, kept in one file for the renderer and for the page
import bpy,time,numpy as np;t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True)
import crew,newcrew;N=newcrew.make();O={'body':N['body'],'vest0':N['vest'][0],'vest1':N['vest'][1],'vest2':N['vest'][2]}
for k in('fz_body','fz_bodyv','fz_leg','fz_arm'):O[k+'_q']=N[k][0].astype('f4');O[k+'_r']=N[k][1].astype('f4')
import clawd;P=clawd.parts();O['body0']=newcrew.arr(P['body'])[0];O['hivis0']=newcrew.arr(P['hivis'])[0];np.savez('crew2.npz',**O);print({k:v.shape for k,v in O.items()},round(time.time()-t,1),'s')
