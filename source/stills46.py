"""the six stills with the corrected stone rule, first to a folder of their own (the page is being photographed)"""
import grade2,sys,time
t=time.time()
for n in sys.argv[1:]:
    im=grade2.grade(n,save=False);im.save('./web/st46/photo-%s.jpg'%n,quality=93,subsampling=0,optimize=True);print('STILL',n,im.size,round(time.time()-t),'s',flush=True)
print('STILLS DONE',flush=True)
