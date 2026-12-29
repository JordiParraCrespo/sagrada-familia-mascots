# numbers shared by all steps: the towers, the level their scaffolds stand on, and which triangles were the old braces
import numpy as np,math
TOW=[]
for y,cut in((-18.6,52),(-6.6,68),(6.6,60),(18.6,44)):
    k=max(3,int(round((cut-34)/2.2))) if abs(y)>7 else int(round((cut-46)/2.2));TOW.append((y,cut+1.6-k*2.2))
def old(V,T,sel):
    """triangles of the sixteen old braces, among the ones selected"""
    P=np.asarray(V,float)[T];kill=np.zeros(len(T),bool)
    for y,zb in TOW:
        for sx in(-1,1):
            for sy in(-1,1):
                a=np.array([-73+sx*5.885,y+sy*5.885,zb-.1]);b=np.array([-73+sx*4.3,y+sy*4.3,zb-3.6]);d=b-a;L=np.linalg.norm(d);d/=L;t=(P-a)@d;r=np.linalg.norm(P-a-t[...,None]*d,axis=-1);kill|=((t>-.15)&(t<L+.15)&(r<.16)).all(1)
    return kill&sel
def new():
    import geo2,site2
    geo2.reset()
    for y,zb in TOW:site2.props(y,zb)
    (k,q),=geo2.BUF.items();return k,np.concatenate(q['V']),np.concatenate(q['T']),np.concatenate(q['U']),np.concatenate(q['C'])
def boxes():return [(np.array([-73-7.5,y-7.5,zb-6.2]),np.array([-73+7.5,y+7.5,zb+.5])) for y,zb in TOW]
if __name__=='__main__':
    print([(y,round(z,2)) for y,z in TOW]);k,V,T,U,C=new();print(k,len(V),len(T),V.min(0).round(2),V.max(0).round(2))
    Z=np.load('web/b_stone.npz');m=Z['M'][Z['T'][:,0]]=='steelK';print('old brace triangles in the light model',int(old(Z['V'],Z['T'],m).sum()))
