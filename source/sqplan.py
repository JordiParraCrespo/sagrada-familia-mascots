"""the square behind the church, Plaça de la Sagrada Família, seen from above: pavement with cut corners, sand paths between lawns with low hedges, a round place with a fountain, a playground, bowling lanes.
Writes sq_ground.png (what the ground is made of, as a colour picture), sq_rough.png and sq_plan.npz (where hedges, benches, lamps, cars stand).  Local metres, centre = (-20,133)"""
import os;os.nice(5);open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,cv2,math,time
t0=time.time();N=3072;S=62.0;px=2*S/N;r=np.random.default_rng(77)
y,x=np.meshgrid((np.arange(N)+.5)*px-S,(np.arange(N)+.5)*px-S,indexing='ij');x=x.astype('f4');y=y.astype('f4')   # row 0 = south (-y)
def smooth(k,seed,p=0): # slow noise 0..1
    g=np.random.default_rng(seed).random((max(2,int(2*S/k)+3),)*2).astype('f4');return np.clip((cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)-.5)*1.3+.5,0,1)
def fbm(k,seed,o=4):
    a=np.zeros((N,N),'f4');w=0
    for i in range(o):a+=smooth(k/2**i,seed+i)*.55**i;w+=.55**i
    return a/w
def octa(s,c):return np.maximum(np.maximum(abs(x),abs(y))-s,(abs(x)+abs(y)-(2*s-c))/math.sqrt(2)) # <0 inside a square with cut corners
T=np.load('sq_trees.npy')[:,:2]-[-20,133];k=[];[k.append(t) for t in T if all(np.hypot(*(t-q))>.5 for q in k)];T=np.array(k);print('trees',len(T))
wob=(fbm(16,3,2)-.5)*1.6                                                                        # no path is drawn with a ruler
C=np.array([1.5,2.5]);R=np.hypot(x-C[0],y-C[1])+wob*.35;W1,W2=61.5,55.6                      # the round place; it lies where hardly a tree stands
def line(p,q,w):p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.hypot(*d);d/=L;s=(x-p[0])*d[0]+(y-p[1])*d[1];e=(x-p[0])*-d[1]+(y-p[1])*d[0];return np.maximum(abs(e+wob)-w/2,np.maximum(-s,s-L))
P=np.minimum.reduce([line((-47,-47),C,3.6),line((48,-46),C,3.6),line((46,48),C,3.6),line((-47,47),C,3.6),line((0,-57),(C[0],C[1]-8),3.0),line((57,2),(C[0]+8,C[1]),3.0),line((-57,3),(C[0]-8,C[1]),3.0),line((2,57),(C[0],C[1]+8),3.0),abs(R-27.5)-1.5,R-12.5])
play=np.hypot(x-40.5,(y+17)*1.)+wob*.2-8.2;play2=np.hypot(x-34.5,y+8.0)-4.6;court=np.maximum(abs(x+37.5)-9.5,abs(y+15.5)-4.4)
P=np.minimum(P,np.minimum(np.minimum(play,play2)-1.6,court-1.4));out=octa(W1,18.5);gard=octa(W2,17.2);inner=gard+1.6 # a strip of sand just inside the pavement
for t in T:P=np.where(np.hypot(x-t[0],y-t[1])<1.15,np.maximum(P,.45),P)                             # a ring of earth stays round every trunk
lawn=np.maximum(inner+wob*.3,-P);e=cv2.GaussianBlur((lawn<0).astype('f4'),(0,0),.12/px)
# what each piece looks like, as linear albedo
L=lambda h:np.array([(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)],'f4')
n1,n2,n3=fbm(9,20),fbm(2.2,30),fbm(.45,40,3);g=np.random.default_rng(5).random((N,N)).astype('f4');g=cv2.GaussianBlur(g,(0,0),.7);g=(g-g.mean())/g.std()
def mix(a,b,t):return a+(b-a)*t[...,None]
sand=mix(L('BFA27A'),L('A98A63'),np.clip(n1*1.4-.2,0,1));sand=mix(sand,L('D0B892'),np.clip((n2-.5)*2,0,1)*.5)*(1+.07*g+.16*(n3-.5))[...,None]
grass=mix(L('55632E'),L('6C7239'),np.clip(n1*1.5-.25,0,1));grass=mix(grass,L('8C8449'),np.clip((n2-.56)*3.2,0,1)*.75);grass=mix(grass,L('3E4B22'),np.clip((.42-n2)*3,0,1)*.6)*(1+.13*g+.45*(n3-.5))[...,None]
wear=np.clip(1-np.abs(P)/1.3,0,1)*np.clip((n2-.35)*2.5,0,1);grass=mix(grass,sand[...,:]*.92,np.clip(wear*1.15,0,1)*.8) if 0 else grass+(sand*.92-grass)*(np.clip(wear*1.15,0,1)*.8)[...,None]
for t in T:q=np.exp(-((np.hypot(x-t[0],y-t[1])/1.5)**2))*.75;grass+=(L('6B5640')*(.8+.4*n3[...,None])-grass)*q[...,None]
# pavement: the city's small tiles in fields, joints every 20 cm too fine to be seen, some fields darker, chewing gum and water stains
tile=np.floor(x/1.2)*13.1+np.floor(y/1.2)*7.7;tv=np.modf(np.abs(np.sin(tile)*4371.7))[0].astype('f4');pave=mix(L('A7A29A'),L('8F8A83'),np.clip(n1*1.3-.15,0,1))*(1+.10*(tv-.5)+.05*g+.14*(n3-.5))[...,None];j=(np.minimum(np.abs(np.mod(x,1.2)),np.abs(np.mod(y,1.2)))<.035);pave=np.where(j[...,None],pave*.80,pave)
gr=np.random.default_rng(8);st=np.zeros((N,N),'f4')
for _ in range(900):a,b=gr.uniform(-S,S,2);q=int((b+S)/px),int((a+S)/px);cv2.circle(st,(q[1],q[0]),int(gr.uniform(1,3.2)),float(gr.uniform(.2,.6)),-1)
for _ in range(120):a,b=gr.uniform(-S,S,2);cv2.ellipse(st,((float((a+S)/px),float((b+S)/px)),(float(gr.uniform(10,42)),float(gr.uniform(6,20))),float(gr.uniform(0,180))),float(gr.uniform(.08,.25)),-1)
pave*=(1-.55*cv2.GaussianBlur(st,(0,0),1.))[...,None]
A=np.where((gard>0)[...,None],pave,sand);A=A+(grass-A)*(e*(gard<0))[...,None]
# the round place: two rings of darker and lighter stone round the fountain; granite edging along lawns
ang=np.arctan2(y-C[1],x-C[0]);rp=np.hypot(x-C[0],y-C[1]);ringp=(rp<11.4)&(rp>5.6);k_=np.floor(rp/1.0)*31+np.floor((ang+math.pi)*np.maximum(np.floor(rp),1)/1.4)*17;v=np.modf(np.abs(np.sin(k_)*917.3))[0].astype('f4');stone=np.where(((np.floor(rp)%3)==0)[...,None],L('8A8178'),L('B3A998'))*(.86+.28*v+.08*(n3-.5)+.05*g)[...,None];A=np.where(ringp[...,None],stone,A)
edge=np.clip(1-np.abs(lawn-.0)/.09,0,1)*(gard<-.3);A=A+(L('9A948A')-A)*(edge*.85)[...,None]
# rubber floors, worn sand under the swings, the bowling lanes with their wooden boards
for q,c in((play,L('B4683F')),(play2,L('4E7C86'))):m=cv2.GaussianBlur((q<0).astype('f4'),(0,0),.04/px);A=A+(c*(.9+.2*n2[...,None]+.06*g[...,None])-A)*m[...,None]
for a,b,c,q in((37.,-20.5,2.0,L('D8B35A')),(43.6,-14.2,1.5,L('D8B35A')),(42.4,-21.4,1.1,L('7E9A5A'))):A=np.where((np.hypot(x-a,y-b)<c)[...,None],q*(.92+.16*n2[...,None]),A)
m=court<0;A=np.where(m[...,None],sand*1.10,A);bd=(abs(court)<.10)|(m&(abs(y+15.5)<.07));A=np.where(bd[...,None],L('6E5236')*(.8+.4*n3[...,None]),A)
# kerbstones at the pavement's outer edge, a darker gutter of tiles at the inner one; beds of flowers round the place
A=np.where(((out>-.32)&(out<=0))[...,None],L('A5A29C')*(.9+.2*n3[...,None]),A);A=np.where((abs(gard)<.14)[...,None],L('8D8880')*(.9+.2*n3[...,None]),A)
fl=(rp>13.6)&(rp<16.2)&(np.abs(np.sin(ang*4+.0))<.80)&(P>.45);h=np.random.default_rng(3).random((N//6+1,N//6+1));h=np.kron(h,np.ones((6,6)))[:N,:N];cols=np.array([L('A5302E'),L('C99A2C'),L('C9C2B8'),L('8E4C7A'),L('43602E'),L('4F6B33')]);A=np.where(fl[...,None],cols[(h*6).astype(int)]*(.7+.6*n3[...,None]),A)
A=np.clip(A,.004,.8);srgb=np.where(A<=.0031308,A*12.92,1.055*A**(1/2.4)-.055);cv2.imwrite('sq_ground.png',(srgb[::-1,:,::-1]*255+.5).astype('u1'));print('map',A.shape,'%.3f m a dot'%px,'lawn %.2f sand and stone %.2f'%((e*(gard<0)).mean()/(gard<0).mean(),1-(e*(gard<0)).mean()/(gard<0).mean()),round(time.time()-t0,1),'s')
# hedges: along the lawns' borders towards the four diagonal paths and the ring, with gaps
con,_=cv2.findContours((lawn<-.75).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);H=[]
for c in con:
    c=c[:,0].astype(float)*px-S
    if len(c)*px<12:continue
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];q=np.arange(0,d[-1],.5);c=np.stack([np.interp(q,d,c[:,i]) for i in(0,1)],1);on=np.ones(len(c),bool);pr=np.interp(np.arange(len(c)),np.arange(len(c)//40+2)*40,r.random(len(c)//40+2));on&=pr>.30
    dd=np.hypot(c[:,None,0]-T[None,:,0],c[:,None,1]-T[None,:,1]).min(1);on&=dd>1.3;rr=np.hypot(c[:,0]-C[0],c[:,1]-C[1]);on&=(rr>17.5)
    i=0
    while i<len(c):
        if on[i]:
            j=i
            while j<len(c) and on[j]:j+=1
            if j-i>7:H.append(c[i:j])
            i=j
        else:i+=1
print('hedges',len(H),'metres %.0f'%sum(len(h)*.5 for h in H))
np.savez('sq_plan.npz',C=C,T=T,hedge=np.concatenate(H),part=np.repeat(np.arange(len(H)),[len(h) for h in H]))
im=(srgb[::-1,:,::-1]*255+.5).astype('u1').copy();q=lambda p:(int((p[0]+S)/px),N-1-int((p[1]+S)/px))
for h in H:cv2.polylines(im,[np.array([q(p) for p in h])],False,(30,60,30),int(.7/px))
for t in T:cv2.circle(im,q(t),int(.35/px),(20,20,20),-1);cv2.circle(im,q(t),int(4/px),(60,90,60),2)
cv2.imwrite('web/v_t5.jpg',cv2.resize(im,(1400,1400),interpolation=cv2.INTER_AREA))
