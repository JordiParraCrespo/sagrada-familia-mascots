# adds the newer photographs to the page's list, and leaves everything else in it as it is: the upright ones for screens held upright, and two for the sides of the pond, which only wide screens show
import json,os,sys;from pdefs import PL,UP;import asis;from rays import Cam
f='web/out/scene.json';s=open(f).read();m=json.loads(s);N=json.load(open('web/near.json'))
def add(n):
    if not os.path.exists('web/out/p-%s.webp'%n):print('not there yet:',n);m['plates'].pop(n,None);return False
    c=Cam(**PL[n]);m['plates'][n]=dict(p=[round(float(x),3) for x in c.p],R=[round(float(x),6) for x in c.R.ravel()],f=round(c.f/c.w,6),cy=round(c.cy/c.h,6),a=round(c.w/c.h,6),w=c.w,near=PL[n].get('near') or round(N[n]['near']*.8,2),**(dict(back=1) if PL[n].get('near') else {}),**(dict(part=1) if n[:5]=='raftT' else {}),**(dict(fine=1) if n=='raftT4' else {}),bytes=os.path.getsize('web/out/p-%s.webp'%n));return True
for v in m['views']:
    n='hero' if v['id']=='plaza' else v['id']+'P'
    if n!='hero' and not add(n):v.pop('tall',None);continue
    v['tall']=n
for v in m['views']: # and more of these from either side or all the way round, in the order in which a phone hangs them
    L=[n for n in UP[v['id']] if add(n)]
    if L:v['ups']=L
    else:v.pop('ups',None)
side=[n for n in('raftE','raftW') if add(n)];v=m['views'][0];assert v['id']=='plaza';add('raftL');add('raftR');tele=[n for n in('raftT1','raftT2','raftT3','raftT4') if add(n)];close=[n for n in('raftB1','raftB2','raftB3') if add(n)];shore=[n for n in('raftK1','raftK2','raftK3') if add(n)];L=[n for n in v['set'] if n[:5] not in('raftE','raftW','raftB','raftK','raftT')];i=L.index('hero')+1;v['set']=L[:i]+tele+L[i:]+close+shore+side # the crew through a long lens comes right after the opening picture
if shore:v['shore']=1 # one of the photographs of the far shore alone is always in use, for what the crew on the water hides
else:v.pop('shore',None);m['wide']=side
v['dist']=[8,19.5] # further back one would stand in the street, with nothing but asphalt in front
for v,L in(('mason','masonB2 masonB3 masL2 masR2'),('facade','facadeE facadeU4 facadeU5 facadeW'),('beam','beamD1 beamD2'),('crown','crownD1 crownD2 crownD3 crownD4')):
    q=next(x for x in m['views'] if x['id']==v);L=L.split();q['set']=[n for n in q['set'] if n not in L]+[n for n in L if add(n)]
    if v=='mason':q['wall']=20;q['backs']=4;q['open']=3.5;q['focus']=.94 # an open lens, as at f/1.6, focused on the mason's face
    if v=='beam':q['open']=1.;q['focus']=.98 # the city far below is a trace softer than the lunch party
    if v=='crown':q['open']=.8;q['focus']=.97
for n in('masonX','beamX','crownX','facadeX','aerialX'):add(n) # finer main photographs for very sharp screens
q=next(x for x in m['views'] if x['id']=='city');L=['ring%d'%i for i in range(8,16)];q['set']=[n for n in q['set'] if n not in L]+[n for n in L if os.path.exists('web/out/p-%s.webp'%n) and add(n)] # half-way between the eight all round
next(x for x in m['views'] if x['id']=='crown')['backs']=2 # the crown hides much of the ground in its own photographs: those of the ground alone count double there
m['chisel']=[-4.824,-57.730,.999] # where its tip meets the stone
m['cutout']['lat']=json.load(open('web/seen.json'))['lat']
if os.path.exists('web/wide.json') and os.path.exists('web/out/trees-wide.webp'):m['cutout']['wide']={k:[round(x,6) for x in v] for k,v in json.load(open('web/wide.json')).items()}
for n,q in m['plates'].items():q['bytes']=os.path.getsize('web/out/p-%s.webp'%n);c=Cam(**PL[n]);assert abs(q['f']-c.f/c.w)<2e-5 and abs(q['a']-c.w/c.h)<2e-3 and abs(q['cy']-c.cy/c.h)<2e-4,(n,q,c.f/c.w,c.cy/c.h);q['w']=c.w # some have been taken again, larger
o='{\n'+',\n'.join('"%s":%s'%(k,json.dumps(v,separators=(',',':'),ensure_ascii=False)) for k,v in m.items())+'\n}\n';open(f,'w').write(o);print(len(m['plates']),'photographs',[(v['id'],v.get('tall')) for v in m['views']],[len(v['set']) for v in m['views']],m['wide'],round(len(o)/1e6,3),'MB')
