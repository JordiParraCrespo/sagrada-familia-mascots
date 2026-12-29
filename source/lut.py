# samples Blender's own view transform into a dense table, so every image and the page share one tone curve
import bpy,numpy as np,cv2,os
n=65;lo,hi=-12.,7.;g=np.r_[0,2.**np.linspace(lo,hi,n-1)];R,G,B=np.meshgrid(g,g,g,indexing='ij');q=np.stack([R,G,B],-1).reshape(-1,3);w=n*8;h=int(np.ceil(len(q)/w));a=np.zeros((h*w,4),'f4');a[:len(q),:3]=q;a[:,3]=1
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGB'
im=bpy.data.images.new('l',w,h,float_buffer=True,alpha=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(a.reshape(h,w,4).ravel());im.save_render(os.path.abspath('lut.png'),scene=sc)
p=cv2.imread('lut.png',-1)[::-1,:,::-1].reshape(-1,3)[:len(q)].astype('f4')/65535;L=p.reshape(n,n,n,3);np.savez('lut.npz',L=L,lo=lo,hi=hi);i=[k for k in range(1,n,6)];print([(round(float(g[k]),4),L[k,k,k].round(3).tolist()) for k in i])
