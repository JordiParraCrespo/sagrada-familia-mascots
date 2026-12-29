"""fits all photographs to the light shape, four at a time: python3 healall.py [names]"""
import sys,os,json,time;t0=time.time()
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
os.environ['OMP_NUM_THREADS']='1'
import cv2;cv2.setNumThreads(1)
from heal import *
names=sys.argv[1:] or sorted(f[2:-5] for f in os.listdir('web/out') if f.startswith('p-') and f.endswith('.webp'))
S=webscene()
def one(n):
    try:return n,heal(n,S)
    except BaseException as e:return n,repr(e)
if __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ.get('PROCS',3)),mp_context=get_context('fork')) as p:R=list(p.map(one,names))
    f='web/near.json';N=json.load(open(f));bad=[]
    for n,r in R:
        if isinstance(r,dict):N[n]=r
        else:bad.append((n,r))
    json.dump(N,open(f,'w'));print('done',len(R)-len(bad),'failed',bad,round(time.time()-t0,1))
