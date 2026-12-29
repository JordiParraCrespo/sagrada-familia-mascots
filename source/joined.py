# the bands of a photograph joined into one, blended where they overlap: python3 joined.py tag out name …   → out_name.exr
import sys,json,numpy as np,OpenEXR,os,rows
os.chdir('.')
def join(tag,n):
    J=json.load(open('bands/%s_%s.json'%(tag,n)));w,h=J['w'],J['h'];C=None
    for i,(f,a,b) in enumerate(J['bands']):
        F=OpenEXR.File(f,separate_channels=False);r={}
        for p in F.parts:
            for k,c in p.channels.items():r[k.replace('ViewLayer.','')]=c.pixels
        c=np.asarray(r['Combined'],'f4');z=np.asarray(r.get('Depth.Z',r.get('Depth')),'f4').reshape(c.shape[:2]);hh,ww=z.shape
        if C is None:C=np.zeros((h,w,4),'f4');Z=np.full((h,w),1e10,'f4');W=np.zeros((h,w),'f4')
        x0=rows.cut(J['box'][0],w);y1=h-rows.cut(b,h);assert hh==rows.cut(b,h)-rows.cut(a,h) and x0+ww<=w,(f,hh,ww);m=np.ones(hh,'f4');o=2*J['over']
        if i<len(J['bands'])-1:m[:o]*=np.linspace(.02,1,o)
        if i>0:m[-o:]*=np.linspace(1,.02,o)
        s=(slice(y1,y1+hh),slice(x0,x0+ww));C[s]+=c*m[:,None,None];q=W[s]<m[:,None];Z[s]=np.where(q,z,Z[s]);W[s]+=m[:,None]
    C/=np.maximum(W,1e-6)[...,None];e=np.where((W==0).any(1))[0];g=np.where((W>0).all(1))[0]
    for y in e:q=g[np.abs(g-y).argmin()];m=W[y]==0;C[y][m]=C[q][m];Z[y][m]=Z[q][m];W[y][m]=1e-9 # a row lost to rounding takes its neighbour's pixels
    assert len(e)<4;return C,Z,W
if __name__=='__main__':
    tag,out=sys.argv[1:3]
    for n in sys.argv[3:]:
        C,Z,W=join(tag,n)
        if tag=='g2' and os.path.exists('bands/fix_%s.json'%n): # a small part taken again (plate2.plate with a box and the tag fix), laid in with soft edges
            J=json.load(open('bands/fix_%s.json'%n));f,a,b=J['bands'][0];h,w=Z.shape;assert (w,h)==(J['w'],J['h']) and len(J['bands'])==1;r={k.replace('ViewLayer.',''):c.pixels for p in OpenEXR.File(f,separate_channels=False).parts for k,c in p.channels.items()};c=np.asarray(r['Combined'],'f4');z=np.asarray(r.get('Depth.Z',r.get('Depth')),'f4').reshape(c.shape[:2]);hh,ww=z.shape;x0=rows.cut(J['box'][0],w);y0=h-rows.cut(b,h);u=lambda k:np.clip((np.minimum(np.arange(k),np.arange(k)[::-1])+.5)/12,0,1);m=np.minimum(u(hh)[:,None],u(ww)[None]);s=(slice(y0,y0+hh),slice(x0,x0+ww));d=np.abs(C[s][m<.5][:,:3]-c[m<.5][:,:3]).mean();C[s]=C[s]*(1-m[...,None])+c*m[...,None];Z[s]=np.where(m>.5,z,Z[s]);print('part laid in',n,(x0,y0,ww,hh),'difference at its edge %.4f'%d)
        f='%s_%s.exr'%(out,n);OpenEXR.File([OpenEXR.Part({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'Combined':C,'Depth.Z':Z},name='ViewLayer')] if 0 else {'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'Combined.R':C[...,0].copy(),'Combined.G':C[...,1].copy(),'Combined.B':C[...,2].copy(),'Combined.A':C[...,3].copy(),'Depth.Z':Z.copy()}).write(f);print(f,C.shape,'empty',int((W==0).sum()))
