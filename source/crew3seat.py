"""where the snacks sit on the paws, in the body's own units: turn about the thing's own upright axis, then a step.  The thing's pile-deep seat makes it look held"""
import math,numpy as np
#      centre as made        step               turn in degrees
SEAT={'mug':((4.56,-2.26),(.12,.28,-.24),0.),'apple':((4.55,-2.26),(.09,.24,-.25),0.),'bread':((4.55,-2.26),(.30,.12,-.28),32.7),'radio':((4.53,-.56),(.42,.20,-.40),0.)}
def seat(k):
    (x,y),(a,b,c),t=SEAT[k];t=math.radians(t);C,S=math.cos(t),math.sin(t);H=np.eye(4);H[:2,:2]=[[C,-S],[S,C]];p=np.array([x,y]);H[:2,3]=p-H[:2,:2]@p+[a,b];H[2,3]=c;return H
