"""makes web/up, the folder that goes online, out of web/out: the photographs get new names (u- instead of p-), so that the page online keeps its old ones until its code changes over.
python3 mkup.py"""
import os,shutil,json
os.chdir('./web');A,B='out','up';os.makedirs(B,exist_ok=True);want=set()
for f in sorted(os.listdir(A)):
    g='u-'+f[2:] if f.startswith('p-') and f.endswith('.webp') else f;want.add(g);a,b=A+'/'+f,B+'/'+g
    if f=='scene.json':
        L=open(a).read().split('\n');assert L[0]=='{';L.insert(1,'"pre":"u-",');t='\n'.join(L);json.loads(t);open(b,'w').write(t);continue
    if os.path.exists(b) and os.stat(a).st_size==os.stat(b).st_size and open(a,'rb').read()==open(b,'rb').read():continue
    shutil.copyfile(a,b)
for f in sorted(os.listdir(B)):
    if f not in want:raise SystemExit('not mine to take away: '+f)
print(len(want),'files, %.1f MB'%(sum(os.path.getsize(B+'/'+f) for f in want)/1e6))
