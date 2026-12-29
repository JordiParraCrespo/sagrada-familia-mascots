# the whole scene in its first form, built inside the running scene server; rebuild.sh sends it there
import sys,time,importlib;t0=time.time()
sys.path.insert(0,'.')
import scene2;scene2.everything();print('scene',round(time.time()-t0,1))
import turf;turf.build();print('turf',round(time.time()-t0,1))
import views2;from views2 import *;split_trees()
import necks,supwin,wallwin,hookput,lawnput
necks.put();supwin.put();wallwin.put();hookput.put();lawnput.more();print('all in place',round(time.time()-t0,1))
