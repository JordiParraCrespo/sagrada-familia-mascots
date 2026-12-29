"""single cars from the city's own builder, as things to be set down many times.  cars3.protos() -> [[mesh,mesh,…],…]; cars3.arrays() the same as plain numbers.  With the marker file cars.on: the shapes of cars4.py"""
import numpy as np,os,pickle
D_='./'
KIND=[('hatch',0),('hatch',2),('hatch',3),('hatch',6),('hatch',9),('hatch',1),('sedan',2),('sedan',1),('sedan',7),('sedan',5),('suv',2),('suv',0),('suv',3),('suv',8),('van',0),('van',5),('taxi',0),('taxi',0),('taxi',0)]
NEW=['small','estate','suvs','hatch','suvs','small','sedan','estate','sedan','estate','suv','suv','suvs','suv','van','vanl','taxi','taxi','taxi'] # which of the new shapes stands for each of them
def new():return os.path.exists(D_+'cars.on')
def arrays():
    if new():
        P=pickle.load(open(D_+'cars4.pkl','rb'));return [{(m,s,j):(V,T,np.zeros((len(T)*3,2),'f4'),C) for j,(m,V,T,C,s) in enumerate(P[(k,c if k!='taxi' else 0)])} for k,(_,c) in zip(NEW,KIND)]
    import geo2,city2
    out=[]
    for i,(k,c) in enumerate(KIND):
        geo2.reset(70+i);geo2.GROUP[0]='c';A=city2.Acc();city2.car(k,city2.CARC[c],(0,0,0),0.,A);A.flush()
        out.append({(m,s):tuple(np.concatenate(b[q]) for q in 'VTUC') for (g,m,s),b in geo2.BUF.items()})
    return out
def protos():
    if new():import cars4put;return [[cars4put.mesh(k,c if k!='taxi' else 0)] for k,(_,c) in zip(NEW,KIND)]
    from mats import mk
    return [[mk('folk_car%d_%s%d'%(i,m,s),V,T,U,C,m,s,None,35) for (m,s),(V,T,U,C) in p.items()] for i,p in enumerate(arrays())]
if __name__=='__main__':
    for i,p in enumerate(arrays()):print(KIND[i],{k:len(v[1]) for k,v in p.items()},np.concatenate([v[0] for v in p.values()]).min(0).round(2),np.concatenate([v[0] for v in p.values()]).max(0).round(2))
