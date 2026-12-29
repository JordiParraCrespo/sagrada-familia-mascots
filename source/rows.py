"""where the strips of a photograph belong, by the renderer's own rounding (borders are 32-bit numbers, cut down to whole rows and columns)"""
import json,numpy as np
F=np.float32
def cut(q,n):return int(F(F(q)*F(n)))
def true(J): # top row, height of every strip
    h=J['h'];return [(h-cut(b,h),cut(b,h)-cut(a,h)) for f,a,b in J['bands']]
def was(J): # where joined.py used to put them
    h=J['h'];o=[]
    for (f,a,b),(t,hh) in zip(J['bands'],true(J)):y=int(round((1-b)*h));o.append(min(max(y,0),h-hh))
    return o
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('bands/g2_*.json')+glob.glob('bands/gc_*.json')+glob.glob('bands/gd_*.json')+glob.glob('bands/tw_*.json')+glob.glob('bands/tl_*.json')+glob.glob('bands/ct_*.json')):
        J=json.load(open(f))
        if 'bands' not in J:continue
        t=[a for a,_ in true(J)];w=was(J);d=[b-a for a,b in zip(t,w)]
        if any(d):print(f[6:-5],J['w'],J['h'],'strips off by',d)
