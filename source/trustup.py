"""Moves the trust that every photograph carries in its transparency into the upper half of the range (0..255 -> 128..255).
Browsers may multiply colour by transparency on the way to the graphics card (a 2D canvas always does, and phones shrink the photographs in one): with a trust of 8 of 255 only
eight steps of colour were left, and every outline on a phone turned black, red and green. In the upper half at most one bit is lost. The shader turns it back (trust() in shaders.js).
The colours stay the very same bytes; only the chunk with the transparency is replaced.   python3 trustup.py [folder] [names…]"""
import os,sys,io,json,struct,hashlib,time,numpy as np
from PIL import Image
from multiprocessing import Pool
D=sys.argv[1] if len(sys.argv)>1 else 'web/out';LIST=os.path.join(D,'..','trustup_%s.json'%os.path.basename(os.path.normpath(D)))
md=lambda b:hashlib.md5(b).hexdigest()
def chunks(b):
    assert b[:4]==b'RIFF' and b[8:12]==b'WEBP';i,o=12,[]
    while i+8<=len(b):n=struct.unpack('<I',b[i+4:i+8])[0];o.append((b[i:i+4],b[i+8:i+8+n]));i+=8+n+(n&1)
    return o
def glue(c):b=b'WEBP'+b''.join(k+struct.pack('<I',len(v))+v+(b'\0' if len(v)&1 else b'') for k,v in c);return b'RIFF'+struct.pack('<I',len(b))+b
def one(a):
    n,seen=a;f=os.path.join(D,'p-%s.webp'%n);b=open(f,'rb').read()
    if md(b)==seen:return n,seen,0,0
    im=Image.open(io.BytesIO(b))
    if im.mode!='RGBA':return n,md(b),0,0
    A=np.asarray(im)
    if A[...,3].min()>=128: # moved already, in a run that was cut short: twice would be wrong
        if A[...,3].min()<255:print('was moved before:',n)
        return n,md(b),0,0
    t=A[...,3].astype(int);u=(128+np.round(t*127/255)).astype('u1');c=chunks(b);assert [k for k,_ in c]==[b'VP8X',b'ALPH',b'VP8 '],(n,[k for k,_ in c])
    q=io.BytesIO();Image.fromarray(np.dstack([np.zeros(u.shape+(3,),'u1'),u])).save(q,'WEBP',quality=1,alpha_quality=100,method=6);al=[v for k,v in chunks(q.getvalue()) if k==b'ALPH'][0]
    r=glue([(k,al if k==b'ALPH' else v) for k,v in c]);B=np.asarray(Image.open(io.BytesIO(r)));assert (B[...,3]==u).all() and (B[...,:3]==A[...,:3]).all(),n
    g=f+'.new';open(g,'wb').write(r);os.replace(g,f);return n,md(r),len(b),len(r)
if __name__=='__main__':
    t0=time.time();S=json.load(open(LIST)) if os.path.exists(LIST) else {};N=sys.argv[2:] or sorted(f[2:-5] for f in os.listdir(D) if f.startswith('p-') and f.endswith('.webp'))
    with Pool(int(os.environ.get('PROCS','4'))) as p:R=p.map(one,[(n,S.get(n)) for n in N],chunksize=1)
    S.update({n:h for n,h,_,_ in R});json.dump(S,open(LIST,'w'));d=[r for r in R if r[2]];print('trust moved up in',len(d),'of',len(N),'photographs, bytes',sum(r[2] for r in d),'->',sum(r[3] for r in d),round(time.time()-t0,1),'s')
