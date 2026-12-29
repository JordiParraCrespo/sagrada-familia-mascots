# the loading bar counts bytes: true sizes of the five shape files
import json,os
f='web/out/scene.json';s=open(f).read();m=json.loads(s);new={k:os.path.getsize('web/out/'+k) for k in m['files']};a='"files":'+json.dumps(m['files'],separators=(',',':'));assert s.count(a)==1,a[:80];s=s.replace(a,'"files":'+json.dumps(new,separators=(',',':')));assert json.loads(s)['files']==new;open(f,'w').write(s);print(new)
