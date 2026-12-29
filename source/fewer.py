"""fewer workers on the scaffolds: idle ones and one-to-a-bay ones go home, the rest stand in twos and threes round their work. Switched on by the file fewer.on.
who(): numbers of those who have gone; put(): takes them out of the renderer's scene; out(B): corners that belong to them, by bone (page)"""
import os,numpy as np
D_='./'
GONE=[19,21,24,26,27,30,31,32,37,38,39,40,41,42,43,45,46,49, 60,63,64, 73,74,76,78, 81, 83,85,87,88,89,90,91, 96,97, 98,101, 104,105, 107,110, 112, 113,114,117,118,119,123,126,127,128, 130, 54,58, 67,69,70]
def on():return os.path.exists(D_+'fewer.on')
def who():return GONE if on() else []
def out(B):B=np.asarray(B).astype(int);return np.isin(np.where(B>=4,(B-4)//8,-1),who() or [-9])
def put():
    import bpy
    G=set(who());L=[o for o in bpy.data.objects if 'who1' in o and int(o['who1']) in G];k={}
    for o in L:n=o.name.split('.')[0][:3];k[n]=k.get(n,0)+1
    if L:bpy.data.batch_remove(L)
    bpy.context.view_layer.update();print('workers gone home:',len(G),'their parts:',k)
if __name__=='__main__':print(len(GONE),len(set(GONE)),'of 152')
