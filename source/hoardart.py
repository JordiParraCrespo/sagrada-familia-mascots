"""what is pasted, printed and sprayed on the white boards round the site: 40 pixels a metre, seen from the street (x grows to the right). Values are shares of the light the bare board returns. All names are invented."""
import numpy as np,random,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=40;S=3;X0,X1,H=-88.,47.5,2.2;W=int((X1-X0)*P);h=int(H*P);rnd=random.Random(11)
im=Image.new('RGB',(W*S,h*S),(250,250,248));d=ImageDraw.Draw(im)
import glob
F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)];B=[f for f in F if 'Bold' in f and 'Sans' in f and 'Mono' not in f and 'Oblique' not in f and 'Italic' not in f] or F
def font(px):return ImageFont.truetype(sorted(B)[0],max(6,int(px*S)))
def X(x):return (x-X0)*P*S
def Z(z):return (H-z)*P*S
def text(x,z,t,px,col,anchor='lm'):d.text((X(x),Z(z)),t,font=font(px),fill=col,anchor=anchor)
def box(x0,z0,x1,z1,col,**k):d.rectangle([X(x0),Z(z1),X(x1),Z(z0)],fill=col,**k)
# panels a little different in age, a seam every two and a half metres
for i in range(int((X1-X0)/2.5)+1):
    v=rnd.randint(228,253);box(X0+i*2.5,0,X0+i*2.5+2.5,H,(v,v,v-rnd.randint(0,6)));d.line([X(X0+i*2.5),0,X(X0+i*2.5),h*S],fill=(150,150,148),width=S)
# a printed banner: the drawing of the finished towers, in blue, with the crew's motto
def tower(x,z0,w,t,col):
    pts=[(x-w/2,z0),(x-w*.42,z0+t*.55),(x-w*.16,z0+t*.93),(x,z0+t),(x+w*.16,z0+t*.93),(x+w*.42,z0+t*.55),(x+w/2,z0)];d.polygon([(X(a),Z(b)) for a,b in pts],fill=col)
def banner(x,w,ground,ink):
    box(x,.18,x+w,2.02,ground)
    for k in range(9):
        q=(k-4)/4.;tower(x+1.45+q*1.05,.32,.26,1.45*(1-.52*abs(q))+.05,ink)
    text(x+3.1,1.42,'OBRES EN CURS',15,ink);text(x+3.1,.98,'Temple en construcció',9.5,ink);text(x+3.1,.62,'Gràcies per la paciència',9.5,ink)
for x,c in((-76,((232,236,240),(28,58,104))),(-41,((236,200,76),(60,38,20))),(-11.5,((232,236,240),(28,58,104))),(17,((214,84,52),(250,240,224)))):banner(x,7.4,*c)
# warning boards in a row, as every site has
def warn(x):
    box(x,.95,x+.62,1.85,(250,250,250),outline=(90,90,90),width=S)
    for k,(c,sh) in enumerate((((198,34,30),'o'),((24,84,168),'o'),((244,196,20),'t'))):
        cx,cz=x+.31,1.68-k*.27
        if sh=='o':d.ellipse([X(cx-.11),Z(cz+.11),X(cx+.11),Z(cz-.11)],fill=c)
        else:d.polygon([(X(cx-.12),Z(cz-.1)),(X(cx+.12),Z(cz-.1)),(X(cx),Z(cz+.12))],fill=c)
for x in(-81,-63.5,-47.5,-28,-20,-2.2,10.2,27.5,39):warn(x)
# posters in blocks, some torn, some pasted over
PAL=[((226,64,46),(250,238,214)),((24,40,92),(244,190,54)),((250,214,60),(30,30,34)),((40,132,116),(248,244,232)),((236,120,150),(40,22,60)),((240,240,234),(196,40,44)),((20,20,24),(244,96,48)),((92,60,150),(246,214,84)),((58,150,206),(250,250,250))]
WORD=['FESTA','CONCERT','TEATRE','MERCAT','DANSA','CIRC','JAZZ','CINEMA','FIRA','ESTIU','NIT','MÚSICA']
def poster(x,z,w,t,i):
    g,k=PAL[i%len(PAL)];box(x,z,x+w,z+t,g);q=rnd.randint(0,3)
    if q==0:d.ellipse([X(x+w*.2),Z(z+t*.72),X(x+w*.8),Z(z+t*.72-w*.6)],fill=k)
    elif q==1:
        for j in range(5):d.line([X(x+w*(.1+.2*j)),Z(z+t*.25),X(x+w*(.0+.2*j)),Z(z+t*.7)],fill=k,width=int(1.6*S))
    elif q==2:d.polygon([(X(x+w*.15),Z(z+t*.25)),(X(x+w*.85),Z(z+t*.25)),(X(x+w*.5),Z(z+t*.72))],fill=k)
    else:
        for j in range(3):d.rectangle([X(x+w*(.15+.26*j)),Z(z+t*(.45+.09*j)),X(x+w*(.33+.26*j)),Z(z+t*.25)],fill=k)
    text(x+w/2,z+t*.86,rnd.choice(WORD),w*P*.17,k,'mm');text(x+w/2,z+t*.12,'%d · %d'%(rnd.randint(1,30),rnd.randint(1,12)),w*P*.13,k,'mm')
def block(x,n,same=False):
    i=rnd.randint(0,8);w=rnd.choice([.5,.62,.7]);t=w*1.42
    for c in range(n):
        for r in range(2 if t<.95 else 1):
            if rnd.random()<.07:continue
            j=rnd.uniform(-.012,.012);st=rnd.getstate() if same else None;poster(x+c*(w+.02),.32+r*(t+.02)+j,w,t,i if same else rnd.randint(0,8))
for x,n,s in((-87,5,0),(-68,6,1),(-60,8,0),(-33,6,1),(-25.5,7,0),(1.2,6,0),(6.2,4,1),(12.5,5,0),(30,8,1),(36,3,0),(41.2,6,0)):block(x,n,s)
# sprayed names and scrawls over it all
def tag(x,z,s,col,wd):
    pts=[];a=0
    for k in range(rnd.randint(9,15)):pts.append((X(x+k*s*.14+rnd.uniform(-.05,.05)*s),Z(z+rnd.uniform(-.30,.30)*s)))
    q=[]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        for t in np.linspace(0,1,9):q.append((((a[0]+b[0])/2)*(1-t)**2+2*b[0]*t*(1-t)+((b[0]+c[0])/2)*t*t,((a[1]+b[1])/2)*(1-t)**2+2*b[1]*t*(1-t)+((b[1]+c[1])/2)*t*t))
    d.line(q,fill=col,width=int(wd*S),joint='curve')
for k in range(30):tag(rnd.uniform(X0+1,X1-3),rnd.uniform(.5,1.6),rnd.uniform(.5,1.3),rnd.choice([(26,26,30),(26,26,30),(30,60,150),(170,30,40),(210,212,216),(24,110,70)]),rnd.uniform(1.,2.6))
im=im.resize((W,h),Image.LANCZOS);a=np.asarray(im).astype('f4')/255;lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
g=np.random.default_rng(5);n=np.asarray(Image.fromarray((g.random((h//10+2,W//8+2))*255).astype('u1')).resize((W,h),Image.BICUBIC)).astype('f4')/255
lin=lin*(.90+.14*n)[...,None]
# colours fade in the sun: a little of the board shows through
lin=lin*.86+.10;lin/=np.percentile(lin,90);np.save('hoard.npy',lin.astype('f4'));o=(np.clip(lin,0,1)**(1/2.2)*255).astype('u1');w3=W//3;R=[o[:,i*w3:(i+1)*w3] for i in range(3)];Image.fromarray(np.vstack([np.vstack([r,np.zeros((6,)+r.shape[1:],'u1')]) for r in R])).save('web/r9.jpg',quality=93);print(lin.shape,float(lin.min()),float(lin.max()))
