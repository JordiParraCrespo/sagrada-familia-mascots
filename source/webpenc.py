"""WebP with every knob of the encoder (libwebp 1.3.2 by way of ctypes): encode(rgba uint8, quality=…, sns_strength=…, filter_strength=…, …) -> bytes"""
import ctypes as C,numpy as np
_l=C.CDLL('libwebp.so.7');V=0x020f
class Config(C.Structure):_fields_=[(n,C.c_float if n in('quality','target_PSNR') else C.c_int) for n in 'lossless quality method image_hint target_size target_PSNR segments sns_strength filter_strength filter_sharpness filter_type autofilter alpha_compression alpha_filtering alpha_quality pass_ show_compressed preprocessing partitions partition_limit emulate_jpeg_size thread_level low_memory near_lossless exact use_delta_palette use_sharp_yuv qmin qmax'.split()]
class Picture(C.Structure):_fields_=[('use_argb',C.c_int),('colorspace',C.c_int),('width',C.c_int),('height',C.c_int),('y',C.c_void_p),('u',C.c_void_p),('v',C.c_void_p),('y_stride',C.c_int),('uv_stride',C.c_int),('a',C.c_void_p),('a_stride',C.c_int),('pad1',C.c_uint32*2),('argb',C.c_void_p),('argb_stride',C.c_int),('pad2',C.c_uint32*3),('writer',C.c_void_p),('custom_ptr',C.c_void_p),('extra_info_type',C.c_int),('extra_info',C.c_void_p),('stats',C.c_void_p),('error_code',C.c_int),('progress_hook',C.c_void_p),('user_data',C.c_void_p),('pad3',C.c_uint32*3),('pad4',C.c_void_p),('pad5',C.c_void_p),('pad6',C.c_uint32*8),('memory_',C.c_void_p),('memory_argb_',C.c_void_p),('pad7',C.c_void_p*2)]
class Writer(C.Structure):_fields_=[('mem',C.c_void_p),('size',C.c_size_t),('max_size',C.c_size_t),('pad',C.c_uint32*1)]
def encode(a,quality=86,**k):
    a=np.ascontiguousarray(a);h,w=a.shape[:2];c=Config();p=Picture();o=Writer()
    if not _l.WebPConfigInitInternal(C.byref(c),0,C.c_float(quality),V) or not _l.WebPPictureInitInternal(C.byref(p),V):raise RuntimeError('another version of libwebp')
    for n,v in dict(dict(method=5,alpha_quality=88,exact=1),**k).items():setattr(c,n,v)
    if not _l.WebPValidateConfig(C.byref(c)):raise ValueError('settings')
    p.width,p.height,p.use_argb=w,h,int(bool(c.use_sharp_yuv or c.lossless));f=_l.WebPPictureImportRGBA if a.shape[2]==4 else _l.WebPPictureImportRGB
    if not f(C.byref(p),a.ctypes.data_as(C.c_void_p),w*a.shape[2]):raise MemoryError
    _l.WebPMemoryWriterInit(C.byref(o));p.writer=C.cast(_l.WebPMemoryWrite,C.c_void_p).value;p.custom_ptr=C.addressof(o);r=_l.WebPEncode(C.byref(c),C.byref(p));b=C.string_at(o.mem,o.size) if r else None
    _l.WebPPictureFree(C.byref(p));_l.WebPMemoryWriterClear(C.byref(o))
    if b is None:raise RuntimeError('encoder error %d'%p.error_code)
    return b
def save(f,a,quality=88,alpha_quality=88,**k):
    """a picture to a file, with the settings that keep faint texture in the shade and colour edges sharp"""
    b=encode(np.asarray(a,'u1'),quality,**dict(dict(sns_strength=100,filter_strength=0,use_sharp_yuv=1,method=6,alpha_quality=alpha_quality),**k));open(f,'wb').write(b);return len(b)
