"""run inside the scene server: the lower lion and its plinth once more in every photograph of the carver, with the grooves of lionfur.py"""
import importlib,sys,os,json,numpy as np;D_='./';os.chdir(D_)
import plate2,closeup,dust,lionfur;importlib.reload(closeup);importlib.reload(lionfur);importlib.reload(dust);dust.put(True)
from rays import Cam
from pdefs import PL
def box(n,at=((-5.64,-4.14),(-58.12,-56.95),(.68,1.72))):
    c=Cam(**PL[n]);P=np.array([[x,y,z] for x in at[0] for y in at[1] for z in at[2]]);v=(P-c.p)@c.R.T;x=c.cx+c.f*v[:,0]/v[:,2];y=c.cy-c.f*v[:,1]/v[:,2];return max(0,x.min()/c.w),min(1,x.max()/c.w),max(0,1-y.max()/c.h),min(1,1-y.min()/c.h)
def go(L):
    for n in L:
        if os.path.exists('bands/cl_%s.json'%n):print('have',n);continue
        closeup.take(n,[box(n)],1,32 if n=='masonX' else 40,True,'cl')
