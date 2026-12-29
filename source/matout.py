# writes down where every part of every mascot stands in the scene
import pickle,numpy as np
O={}
for o in bpy.data.objects:
    if o.type=='EMPTY' and o.name[:2]=='c_' and 'who1' in o:O.setdefault(int(o['who1']),[]).append((o.name.split('.')[0],np.array(o.matrix_world),np.array(o['g2'][:]).reshape(4,4) if 'g2' in o else None))
pickle.dump(O,open('./crewmat.pkl','wb'));print(len(O),'mascots',sum(len(v) for v in O.values()),'parts')
