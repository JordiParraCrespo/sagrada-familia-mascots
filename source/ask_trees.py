# asks the scene server where trees, lamps, shrubs and people stand near the plaza
import bpy,json,re
O=[]
for o in bpy.data.objects:
    k=o.name.split('.')[0]
    if re.match(r'(tree|jaca|lamp|shrub|folk\|?_?stand|folk)',k) and -90<o.location.x<50 and -205<o.location.y<-68 and o.type=='EMPTY':O.append([re.sub(r'[\d]+','#',k)[:12],round(o.location.x,2),round(o.location.y,2),round(o.location.z,2),round(o.scale[0],3)])
json.dump(O,open('./park_things.json','w'));n={}
for a in O:n[a[0]]=n.get(a[0],0)+1
print(n);print([a for a in O if a[0][:4] in('tree','jaca')][:5])
