"""new footing for the five mascots on the great cross; every foot at the height of the tiles under it"""
import numpy as np,json,math,os
D_='./'
OLD={k:m for k,m in enumerate(json.load(open(D_+'keepNap/scene.json'))['crew']) if 6<=k<=10}
# place along the arm, and the way they face: across the arm, so that they fit between the ropes; the one on the end of the arm faces the middle
NEW={6:([2.86,.0,162.02],.03),7:([-2.74,.0,162.02],.05),8:([.0,-2.74,162.02],-math.pi/2+.05),9:([6.13,.0,162.93],-math.pi/2+.06),10:([.0,2.78,162.02],-math.pi/2-.04)}
LEG={k:[0.]*4 for k in NEW} # how much higher each of the four feet stands than the lowest
if os.path.exists(D_+'seat.json'):
    for k,(z,l) in json.load(open(D_+'seat.json')).items():NEW[int(k)][0][2]=z;LEG[int(k)]=l
def root(p,yaw,s):c,n=math.cos(yaw),math.sin(yaw);R=np.eye(4);R[:3,:3]=np.array([[c,-n,0],[n,c,0],[0,0,1]])*s;R[:3,3]=p;return R
def delta(k):m=OLD[k];return root(*NEW[k],m['s'])@np.linalg.inv(root(m['p'],m['yaw'],m['s']))
