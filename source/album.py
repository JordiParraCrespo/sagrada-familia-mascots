"""pictures of the page from its test frames: python3 album.py TAG  (home views taken at 1280x800 ratio 2, others at 2560x1600; the phone at 390x844 ratio 3)"""
import sys,os;from PIL import Image
T=sys.argv[1];O='../pictures/';W='web/'
N={'opening-view':'plaza','above-the-park':'city_-30_0.7_90','city-against-the-sun':'city_-96_0.9_-30','city-towards-the-sea':'city_180','crown-from-behind':'crown_180','crown-towards-the-sea':'crown_90','facade-from-the-side':'facade_-50','lunch-on-the-beam':'beam_50','mason':'mason','mason-from-the-side':'mason_34','park-from-the-side':'plaza_38','mason-on-a-phone':'mason_30'}
for n,v in N.items():
    f=W+'f_%s_%s.png'%(T+('p' if 'phone' in n else ''),v)
    if not os.path.exists(f):print('missing',f);continue
    im=Image.open(f).convert('RGB');im.save(O+n+'.jpg',quality=93,subsampling=0,optimize=True);print(n,im.size,os.path.getsize(O+n+'.jpg')//1024,'KB')
