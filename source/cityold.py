# the city as before, written elsewhere, to compare with the file in use
import sys,importlib.util,time
which=sys.argv[1];t=time.time()
sp=importlib.util.spec_from_file_location('city2','city2.before_yards.py' if which=='old' else 'city2.py');m=importlib.util.module_from_spec(sp);sys.modules['city2']=m;sp.loader.exec_module(m)
import geo2,church2,pickle;geo2.reset(31);m.city();church2.INST.clear();church2.save('t_city_%s.pkl'%which,occ=False)
if which=='new':pickle.dump(m.YARD,open('yardtrees.pkl','wb'))
print(which,round(time.time()-t,1),'s')
