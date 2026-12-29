"""how people walk: where the ankle is (metres in front of the hip, metres above the ground) and how the foot tilts, over one full cycle that begins as the heel touches down; the standing foot moves back exactly as fast as the body moves on, so nobody slides"""
import numpy as np,math
L1,L2=.444,.446;AH=.088                      # hip to knee, knee to ankle, height of the ankle
HEEL,BALL=(-.055,-.088),(.125,-.070)         # from the ankle: where the foot rolls over the heel and over the ball
STYLE=[dict(S=1.32,duty=.61,a=.325,up=.36,down=-1.02,lift=.210,clear=.112,hip=.958,bob=.019),   # brisk: length of a double step, share of it on the ground, reach in front, tilt of the foot
       dict(S=1.08,duty=.645,a=.275,up=.28,down=-.86,lift=.182,clear=.104,hip=.965,bob=.0125)]   # strolling
def R(a,p):c,s=np.cos(a),np.sin(a);return np.stack([c*p[0]-s*p[1],s*p[0]+c*p[1]],-1)          # a>0: toes up
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def pchip(x,y,q,d0,d1):
    """through all points without overshooting"""
    x,y=np.array(x,float),np.array(y,float);h=np.diff(x);s=np.diff(y)/h;d=np.zeros(len(x));d[0],d[-1]=d0,d1
    for i in range(1,len(x)-1):d[i]=0 if s[i-1]*s[i]<=0 else (h[i-1]+h[i])*3/((2*h[i]+h[i-1])/s[i-1]+(h[i]+2*h[i-1])/s[i])
    i=np.clip(np.searchsorted(x,q,'right')-1,0,len(h)-1);t=(q-x[i])/h[i];return (2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h[i]*d[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h[i]*d[i+1]
def foot(f,k):
    """f: share of the cycle, 0…1 -> ankle in front of the hip, its height, tilt"""
    q=STYLE[k];f=np.asarray(f,float)%1;S,D=q['S'],q['duty']
    def stand(f):
        tilt=np.where(f<.075,q['up']*(1-ease(f/.075)),q['down']*np.clip((f-.34)/(D-.34),0,1)**1.7)
        heel=R(tilt,HEEL);ball=R(tilt,BALL);y=np.where(f<.075,q['a']+HEEL[0]-heel[...,0],q['a']+BALL[0]-ball[...,0]);z=np.where(f<.075,-heel[...,1],AH+BALL[1]-ball[...,1]);return y-S*f,z,tilt
    y,z,t=stand(np.minimum(f,D));e=1e-3;y0,z0,t0=[v.item() for v in stand(np.array(D))];y9,z9,t9=[v.item() for v in stand(np.array(D-e))];y1,z1,t1=[v.item() for v in stand(np.array(0.))];y2,z2,t2=[v.item() for v in stand(np.array(e))]
    s=f>D;w=1-D;P=lambda *u:[D+w*x for x in u]
    ys=pchip(P(0,.5,.93,1),[y0,y0*.30+(y1+.02)*.70-.02,y1+.022,y1],f,(y0-y9)/e,(y2-y1)/e);zs=pchip(P(0,.20,.62,.85,1),[z0,q['lift'],q['clear'],q['clear']-.001,z1],f,min((z0-z9)/e,1.4),0);ts=pchip(P(0,.12,.62,.88,1),[t0,t0*1.02,-.02,q['up']*.96,t1],f,0,0)
    return np.where(s,ys,y),np.where(s,zs,z),np.where(s,ts,t)
def hip(f,k):q=STYLE[k];return q['hip']-q['bob']*np.cos(4*math.pi*(np.asarray(f)-.055))
def knee(y,z,h,l1=L1,l2=L2):
    """thigh and shin against the plumb line (forward: more than 0)"""
    d=np.sqrt(y*y+(h-z)**2);m=np.minimum(d,(l1+l2)*.9985);b=np.arctan2(y,h-z);c=np.arccos(np.clip((l1*l1+m*m-l2*l2)/(2*l1*m),-1,1));a=b+c;ky,kz=l1*np.sin(a),h-l1*np.cos(a);return a,np.arctan2(y-ky,kz-z),d
def table(n=32):
    """for the page: for both ways of walking, ankle forward, height, tilt at n equal steps of the cycle"""
    f=np.arange(n)/n;return np.stack([np.stack(foot(f,k),-1) for k in(0,1)])
if __name__=='__main__':
    for k in(0,1):
        f=np.arange(200)/200;y,z,t=foot(f,k);h=hip(f,k);a,b,d=knee(y,z,h);fl=np.degrees(a-b);print('style',k,'longest reach %.3f of %.3f'%(d.max(),L1+L2),'at',f[d.argmax()],'knee bends',{x:int(round(float(np.interp(x,f,fl)))) for x in(0,.1,.2,.3,.4,.5,.6,.7,.8,.9)},'thigh',{x:int(round(float(np.degrees(np.interp(x,f,a))))) for x in(0,.15,.3,.45,.6,.75,.9)})
        print('   ankle y',y[::20].round(2).tolist(),'\n   ankle z',z[::20].round(3).tolist(),'\n   tilt',np.degrees(t[::20]).round().tolist())
        print('   largest step of the ankle between two of 200 samples',np.abs(np.diff(np.r_[y,y[0]])).max().round(4),np.abs(np.diff(np.r_[z,z[0]])).max().round(4),'normal',round(STYLE[k]['S']/200,4))
