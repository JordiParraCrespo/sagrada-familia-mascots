"""where the parked and passing cars of the near blocks stand: runs the city's builder without making any surface -> cars4at.pkl {variant:[(kind,colour,x,y,angle)]}"""
open('/proc/self/oom_score_adj','w').write('1000')
import pickle,math,numpy as np,types,time
import geo2,city2
t=time.time();no=lambda *a,**k:None
for n in dir(geo2):
    f=getattr(geo2,n)
    if isinstance(f,types.FunctionType) and f.__module__=='geo2' and getattr(city2,n,None) is f and n not in('fbm','noise','rng','reset'):setattr(city2,n,no);print(n,end=' ')
print();city2.Acc=city2.NoAcc;L={};cur=[]
def car(kind,col,o,yaw,A2):cur.append((kind,[tuple(c) for c in city2.CARC].index(tuple(col)),float(o[0]),float(o[1]),float(yaw)))
city2.car=car
if hasattr(city2,'yard'):city2.yard=no
for i in range(7):cur.clear();city2.block('blkN%d'%i,100+i,2);L[i]=list(cur)
pickle.dump(L,open('cars4at.pkl','wb'));print({i:len(v) for i,v in L.items()},L[0][:3],round(time.time()-t,1),'s')
