"""a photograph taken before its size in the list was raised is used at the size it has.  Import it after pdefs, wherever finished photographs are read (not where they are taken)."""
import os,struct
from pdefs import PL
def size(f):
    with open(f,'rb') as h:b=h.read(6000)
    i=b.find(b'dataWindow\0box2i\0');a=struct.unpack('<4i',b[i+21:i+37]);return a[2]-a[0]+1,a[3]-a[1]+1
for n,q in PL.items():
    f='p_%s.exr'%n
    if os.path.exists(f) and q.get('w') and size(f)!=(q['w'],q['h']):q['w'],q['h']=size(f)
