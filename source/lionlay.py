"""the lower lion, taken again with other tool marks (liontake.py): only its own stone changes in the photograph, not the paw, the chisel or the ground around it"""
import numpy as np,cv2,closelay
def put(L,Dt,pr,F,c,n):
    L2,D2,A=closelay.lay(L[...,:3],Dt,n,c,4,.9,'cl')
    if A is None:return 0
    on=(pr>=0)&(pr<len(F));m=on&F[np.where(on,pr,0)]&A&(np.abs(D2-Dt)<.012)
    m=cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((3,3),'u1')),np.ones((3,3),'u1')).astype('f4'),(0,0),.8)[...,None]
    L[...,:3]=L[...,:3]*(1-m)+L2[...,:3]*m;return int((m>.5).sum())
