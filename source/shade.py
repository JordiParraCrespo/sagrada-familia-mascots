"""trial of the development step that opens the shade (edge-aware): python3 shade.py TAG view [strength] [out.jpg]"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter,zoom,gaussian_filter
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def develop(A,k=.38,top=-2.7,cap=1.15,eps=.5,rad=1/22.,clar=1.08):
    R=lin(A.astype('f4')/255.);L=R@np.array([.2126,.7152,.0722],'f4');l=np.log2(L+.0012);H,W=l.shape;q=8;h,w=H//q,W//q
    s=l[:h*q,:w*q].reshape(h,q,w,q).mean((1,3));r=int(2*max(2,round(H*rad/q))+1);m=lambda x:uniform_filter(uniform_filter(x,r,mode='nearest'),max(3,r//2),mode='nearest')
    mu=m(s);va=np.maximum(m(s*s)-mu*mu,0);a=va/(va+eps);b=mu*(1-a);a=m(a);b=m(b);up=lambda x:np.asarray(Image.fromarray(x.astype('f4')).resize((W,H),Image.BICUBIC));B=up(a)*l+up(b)
    d=np.clip(top-B,0,9);g=np.minimum(k*d,cap)*ss(-9.2,-7.2,B);out=2**(g+(clar-1)*(l-B)*np.minimum(d,1.));R=R*out[...,None]
    Y=R@np.array([.2126,.7152,.0722],'f4');R=Y[...,None]+(R-Y[...,None])*1.;return (srgb(R).clip(0,1)*255+.5).astype('u1'),g
def lift(D,k=.28,top=-2.7,cap=1.05,eps=2.,rad=1/16.,clar=.60):
    """the same for a finished picture in fractions of white, with the setting that the page uses (DEVELOP_FRAG)"""
    D=np.asarray(D,'f4').clip(0,1);A=develop.__wrapped__(D,k,top,cap,eps,rad,clar);return A
def _f(D,k,top,cap,eps,rad,clar):
    R=lin(D);L=R@np.array([.2126,.7152,.0722],'f4');l=np.log2(L+.0012);H,W=l.shape;q=8;h,w=H//q,W//q;s=l[:h*q,:w*q].reshape(h,q,w,q).mean((1,3));r=int(2*max(2,round(H*rad/q))+1);m=lambda x:uniform_filter(uniform_filter(x,r,mode='nearest'),max(3,r//2),mode='nearest')
    mu=m(s);va=np.maximum(m(s*s)-mu*mu,0);a=va/(va+eps);b=mu*(1-a);a=m(a);b=m(b);up=lambda x:np.asarray(Image.fromarray(x.astype('f4')).resize((W,H),Image.BICUBIC));B=up(a)*l+up(b)
    d=np.clip(top-B,0,9);g=np.minimum(k*d,cap)*ss(-9.2,-7.2,B);h=ss(-1.6,-.4,B);R=R*(2**(g+(l-B)*(clar*np.minimum(d,1.)+clar*h)-.28*h))[...,None];Y=R@np.array([.2126,.7152,.0722],'f4');R=Y[...,None]+(R-Y[...,None])*1.;return srgb(R).clip(0,1).astype('f4')
develop.__wrapped__=_f
def page(D,cool=.88):
    """exactly the page's development step (DIM_FRAG, EVEN_FRAG and DEVELOP_FRAG in shaders.js), for a finished picture in fractions of white"""
    import cv2;D=np.asarray(D,'f4').clip(0,1);H,W=D.shape[:2];h,w=H//8,W//8;Y=np.array([.2126,.7152,.0722],'f4');l=(np.log2((D**2.2)@Y+.0012)+5).astype('f4');sm=lambda m:cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA);g=lambda m:cv2.GaussianBlur(m,(0,0),3.52*h/100,borderType=cv2.BORDER_REPLICATE);up=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
    mu=g(sm(l));va=np.maximum(g(sm(l*l))-mu*mu,0);a=va/(va+2);b=mu*(1-a);B=up(g(a))*l+up(g(b));d=np.clip(2.3-B,0,9);k=np.minimum(.29*d,1.7)*ss(-5.2,-3.8,B);t=ss(3.4,4.6,B);r=l-B
    G=2**(((k+.60*np.minimum(d,1)*r/(1+np.maximum(r,0)))*(1-ss(-1,4.5,l))+r*.60*t-.28*t)*.4545);M=D.max(-1);m=D.min(-1);q=ss(.55,.90,(M-m)/np.maximum(M,.02))*(D[...,0]>=D[...,2])
    A=D.copy();R=1.9*H/1600;own=D/np.maximum(D.sum(-1,keepdims=True),.02);P=cv2.copyMakeBorder(D,16,16,16,16,cv2.BORDER_REPLICATE)
    for i in range(12):
        x,y=int(round(np.cos(i*2.4)*R*(i+1)**.5)),int(round(np.sin(i*2.4)*R*(i+1)**.5));e=P[16+y:16+y+H,16+x:16+x+W];f=e/np.maximum(e.sum(-1,keepdims=True),.02)-own;A+=e*(2**(-160*(f*f).sum(-1)))[...,None]
    mA=A.max(-1);sat=(mA-A.min(-1))/np.maximum(mA,.02);hue=(A[...,1]-A[...,2])/np.maximum(A[...,0]-A[...,2],.02);sky=np.maximum(1-ss(.50,.62,sat),ss(.36,.46,hue)*(1-ss(.66,.82,sat)))*(1-ss(.72,.86,hue))*ss(0,.07,(A[...,0]-A[...,1])/np.maximum(mA,.02))*ss(0,1,d)
    c=D*G[...,None];u=(c@np.array([.299,.587,.114],'f4'))[...,None];c=c+(u-c)*(.9*q*(1-1/np.maximum(G,1)))[...,None];c=c+(u*np.array([.965,1,1.065],'f4')-c)*((.42+.22*ss(.3,.6,sat))*cool*sky*(.30+.70*ss(.07,.24,u[...,0])))[...,None];c=c+(D-c)*(ss(4.55,4.95,B)*m**9)[...,None]
    return ((np.maximum(c,0)**2.2+np.array([.0010,.0011,.0013],'f4'))**.4545).astype('f4')
if __name__=='__main__':
    t,v=sys.argv[1:3];k=float(sys.argv[3]) if len(sys.argv)>3 else .38;A=np.asarray(Image.open('look2/%s_%s.jpg'%(t,v)).convert('RGB'));O,g=develop(A,k);print(v,'gain in stops: mean %.2f, most %.2f'%(g.mean(),g.max()))
    S=Image.new('RGB',(1610,int(800*A.shape[0]/A.shape[1])));S.paste(Image.fromarray(A).resize((800,S.height),Image.LANCZOS),(0,0));S.paste(Image.fromarray(O).resize((800,S.height),Image.LANCZOS),(810,0));S.save(sys.argv[4] if len(sys.argv)>4 else 'web/cb.jpg',quality=93)
