# before anything is uploaded: no personal details, no leftovers, nothing missing
import os,re,json,hashlib,sys
from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else 'out';bad=[];F=sorted(os.path.relpath(os.path.join(r,f),D) for r,_,fs in os.walk(D) for f in fs if f[0]!='.')
words=['/tmp/','/home/','/root/','localhost','127.0.0.1','password','token','secret','bearer']
for f in F:
    p=os.path.join(D,f)
    if os.path.islink(p):bad.append((f,'link'))
    b=open(p,'rb').read();low=b.lower()
    if f.endswith(('.js','.html','.css','.json','.txt','.svg')):
        t=b.decode('utf8')
        for w in words:
            for m in re.finditer(re.escape(w),t,re.I):
                a=t[max(0,m.start()-30):m.end()+30]
                if re.fullmatch(r'[A-Za-z0-9+/=]+',a):continue # inside a table of numbers
                bad.append((f,w,a.replace('\n',' ')))
        if f.endswith('.json'):json.loads(t)
    else:
        for w in words:
            if len(w)>7 and w.encode() in low:bad.append((f,w))
        i=Image.open(p);e=[k for k in i.info if k in('exif','xmp','icc_profile','comment','XML:com.adobe.xmp','Software','Author')];
        if e:bad.append((f,'extra data',e))
        i.verify()
s=json.load(open(os.path.join(D,'scene.json')));need=[s.get('pre','p-')+'%s.webp'%k for k in s['plates']]+['photo-%s.jpg'%k if not str(k).endswith('.jpg') else k for k in s['stills']]+list(s['files'])
print(len(F),'files',round(sum(os.path.getsize(os.path.join(D,f)) for f in F)/1e6,1),'MB; missing',[n for n in need if n not in F],'; unused',[f for f in F if f not in need and f not in('index.html','app.js','shaders.js','scene.json','style.css')]);print('findings',bad[:20])
