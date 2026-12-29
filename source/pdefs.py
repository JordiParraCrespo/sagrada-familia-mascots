# every projected photograph: camera, size, samples. Shared by Blender, the healer and the page exporter
import math
def rot(t,p,deg,z=None):
    a=math.radians(deg);dx,dy=p[0]-t[0],p[1]-t[1];c,s=math.cos(a),math.sin(a);return (round(t[0]+dx*c-dy*s,3),round(t[1]+dx*s+dy*c,3),p[2] if z is None else z)
HP,HT=(3,-194.3,1.62),(-2.6,-20,1.62);HO=(2.46,-177.3,1.62)
FP,FT=(21,-88,13),(-1.5,-30,31);BP,BT_=(-58.6,-34.4,80.3),(-61.6,-22,79.45);CP_,CT=(-8.4,-16.9,164.4),(.45,-.5,160.9);MP,MT=(-4.35,-62.7,1.28),(-4.05,-57.5,1.10);AP,AT=(-150,-190,112),(-14,0,80)
PL={
 'hero':dict(p=HP,t=HT,lens=22.6,sy=.318,w=1706,h=2560,final=1),
 'beam':dict(p=BP,t=BT_,lens=28,fstop=1.3,focus=12.5,w=2400,h=1600,final=1),
 'facade':dict(p=FP,t=FT,lens=26,w=2400,h=1600,final=1),
 'crown':dict(p=CP_,t=CT,lens=28,fstop=.74,focus=18.4,w=2133,h=2133,final=1),
 'mason':dict(p=MP,t=MT,lens=37,fstop=1.7,focus=4.9,w=2400,h=1600,final=1),
 'aerial':dict(p=AP,t=AT,lens=22,w=2400,h=1600,final=1),
 'heroW':dict(p=HP,t=HT,lens=10.86,sy=.1529,w=2912,h=1400,spp=36),
 'heroC':dict(p=HP,t=HT,lens=10.86,sy=.1529,w=2912,h=1400,spp=24,clean=1),
 'lawn':dict(p=HP,t=HT,lens=32.7,sy=-.313,w=2200,h=500,spp=26),
 'raftL':dict(p=rot(HO,HP,-34),t=HO,lens=15.5,sy=.20,w=1500,h=1000,spp=24),
 'raftR':dict(p=rot(HO,HP,34),t=HO,lens=15.5,sy=.20,w=1500,h=1000,spp=24),
 'beamL':dict(p=rot(BT_,BP,-48),t=BT_,lens=24,w=1500,h=1000,spp=24),
 'beamR':dict(p=rot(BT_,BP,48),t=BT_,lens=24,w=1500,h=1000,spp=24),
 'facL':dict(p=rot(FT,FP,-42,16),t=FT,lens=22,w=1650,h=1100,spp=24),
 'facR':dict(p=rot(FT,FP,34,16),t=FT,lens=22,w=1650,h=1100,spp=24),
 'crown2':dict(p=rot(CT,CP_,90),t=CT,lens=22,w=1500,h=1000,spp=24),
 'crown3':dict(p=rot(CT,CP_,180),t=CT,lens=22,w=1500,h=1000,spp=24),
 'crown4':dict(p=rot(CT,CP_,270),t=CT,lens=22,w=1500,h=1000,spp=24),
 'crown5':dict(p=rot(CT,CP_,-33),t=CT,lens=22,w=1500,h=1000,spp=22),
 'crown6':dict(p=rot(CT,CP_,57),t=CT,lens=22,w=1500,h=1000,spp=22),
 'crown7':dict(p=rot(CT,CP_,147),t=CT,lens=22,w=1500,h=1000,spp=22),
 'crown8':dict(p=rot(CT,CP_,237),t=CT,lens=22,w=1500,h=1000,spp=22),
 'masL':dict(p=rot(MT,MP,-28),t=MT,lens=33,fstop=2.2,focus=5.1,w=1350,h=900,spp=28),
 'masR':dict(p=rot(MT,MP,28),t=MT,lens=33,fstop=2.2,focus=5.1,w=1350,h=900,spp=28),
}
for i in range(0,8):PL['ring%d'%i]=dict(p=rot(AT,AP,45*i),t=AT,lens=22,w=1650,h=1100,spp=18)
def above(t,p,az,pol,k=1.): # the viewer's own position, walked round by az degrees and lifted until it stands pol degrees from straight above
    d=[p[i]-t[i] for i in range(3)];L=math.sqrt(sum(x*x for x in d))*k;h=math.atan2(d[1],d[0])+math.radians(az);v=math.radians(pol)
    return (round(t[0]+L*math.sin(v)*math.cos(h),3),round(t[1]+L*math.sin(v)*math.sin(h),3),round(t[2]+L*math.cos(v),3))
def out(t,p,az,down): # what a viewer sees behind the subject: from the subject itself, looking away from the viewer and down
    h=math.atan2(t[1]-p[1],t[0]-p[0])+math.radians(az);v=math.radians(down);return (round(t[0]+50*math.cos(v)*math.cos(h),3),round(t[1]+50*math.cos(v)*math.sin(h),3),round(t[2]-50*math.sin(v),3))
OLD=set(PL);S_=dict(w=1500,h=1000)
for i_,a_ in enumerate((-48,0,48)):PL['beamU%d'%(i_+1)]=dict(p=above(BT_,BP,a_,62,1.2),t=BT_,lens=18,spp=18,**S_)
for i_,a_ in enumerate((-60,0,60)):PL['beamB%d'%(i_+1)]=dict(p=BT_,t=out(BT_,BP,a_,22),lens=17,near=10.5,spp=16,**S_)
for i_,a_ in enumerate((10,100,190,280)):PL['crownU%d'%(i_+1)]=dict(p=above(CT,CP_,a_,58,1.1),t=CT,lens=18,spp=18,**S_)
for i_,a_ in enumerate((0,90,180,270)):PL['crownB%d'%(i_+1)]=dict(p=(CT[0],CT[1],CT[2]+2),t=out((CT[0],CT[1],CT[2]+2),CP_,a_,32),lens=17,near=22.,spp=16,**S_)
for i_,a_ in enumerate((-34,4,42)):PL['facadeU%d'%(i_+1)]=dict(p=above(FT,FP,a_,70,.95),t=FT,lens=18,spp=18,**S_)
for i_,a_ in enumerate((-17,17)):PL['masonU%d'%(i_+1)]=dict(p=above(MT,MP,a_,66,1.05),t=MT,lens=26,fstop=1.9,focus=5.4,spp=18,**S_)
PL['masonB1']=dict(p=MP,t=MT,lens=25,fstop=1.49,focus=5.1,near=7.6,spp=18,**S_)
for i_,a_ in enumerate((0,72,144,216,288)):PL['cityU%d'%(i_+1)]=dict(p=above(AT,AP,a_,56),t=AT,lens=17,spp=16,**S_)
def upright(p,t,lo,hi,hw,w,**k): # for screens held upright: from the main photograph's own spot, from lo to hi (slopes above and below the axis), hw to either side
    H=hi-lo;q=dict(p=p,t=t,lens=round(36/H,4),sy=round((lo+hi)/2/H,5),w=w,h=2*round(w*H/hw/4),spp=22);q.update(k);return q
PL['masonP']=upright(MP,MT,-.52,.89,.39,1520,fstop=1.681,focus=5.1)
PL['facadeP']=upright(FP,FT,-.71,1.13,.445,1170)
PL['beamP']=upright(BP,BT_,-.65,.62,.40,1170)
PL['crownP']=upright(CP_,CT,-.80,.70,.445,1170)
PL['cityP']=upright(AP,AT,-.75,.42,.445,1170)
def ahead(p,deg,r=17.):import math;return(p[0]+r*math.sin(math.radians(deg)),p[1]+r*math.cos(math.radians(deg)),p[2])
for n_,a_,d_ in(('raftE',-38,78),('raftW',38,-78)): # the houses and the path at the outer edges, when the viewer at the pond has turned as far as possible
    p_=rot(HO,HP,a_);p_=(float(p_[0]),float(p_[1]),HP[2]);PL[n_]=upright(p_,ahead(p_,d_),-.40,.55,.62,1560);PL[n_].update(h=1396,sy=PL[n_]['sy']-100/1560) # 200 rows more at the bottom, for the lawn at the viewer's feet
# and what else comes into the picture only when the viewer has turned as far as possible, taken from exactly there
for n_,a_,m_,hw_,w_ in(('masonB2',-34,.41,.31,1500),('masonB3',34,-.36,.36,1700)): # m_: how far to the side of the mason it looks, hw_: half the width; everything in focus, as the scaffold's own tubes on the page are
    p_=rot(MT,MP,a_);d_=(MT[0]-p_[0],MT[1]-p_[1]);PL[n_]=dict(p=p_,t=(p_[0]+d_[0]+m_*d_[1],p_[1]+d_[1]-m_*d_[0],p_[2]),lens=round(18/hw_,4),sy=round(.21/2/hw_,5),w=w_,h=2*round(w_*.58/hw_/4),near=7.6,spp=18)
for n_,a_ in(('masL2',-34),('masR2',34)):PL[n_]=dict(p=rot(MT,MP,a_),t=MT,lens=31,fstop=2.07,focus=5.1,w=1650,h=1100,spp=30) # the mason from where the viewer can turn to at most
PL['facadeE']=dict(p=rot(FT,FP,44),t=FT,lens=26,w=1800,h=1200,spp=20)
PL['facadeW']=dict(p=rot(FT,FP,-50),t=FT,lens=26,w=1800,h=1200,spp=20)
for i_,a_ in enumerate((23,-15)):PL['facadeU%d'%(i_+4)]=dict(p=above(FT,FP,a_,70,.95),t=FT,lens=18,spp=18,**S_)
for i_,a_ in enumerate((-16.7,73.3,163.3,253.3)):PL['crownD%d'%(i_+1)]=dict(p=above(CT,CP_,a_,107,1.2),t=CT,lens=33,spp=20,**S_) # the undersides of the great cross and of the boards round it
for i_,a_ in enumerate((-62,62)):PL['beamD%d'%(i_+1)]=dict(p=above(BT_,BP,a_,102),t=BT_,lens=22,spp=18,**S_)
NEW=[k for k in PL if k not in OLD];ALSO={v:[k for k in NEW if k.startswith(v)] for v in('beam','crown','facade','mason','city')}
for k,v in PL.items(): # plates for the page: trees hidden from the camera (they are drawn separately), shadows kept
    if not v.get('final') and k!='heroW':v['clean']=1;v['spp']=min(v['spp'],22)
for n_ in('raftL','raftR'):PL[n_].update(h=1100,sy=PL[n_]['sy']-50/1500) # likewise, 100 rows
for n_,a_ in(('raftB1',0),('raftB2',-29),('raftB3',29)): # close to the crew on the pond
    q_=rot(HO,HP,a_);d_=[float(q_[i])-float(HO[i]) for i in(0,1)];k_=8.7/math.hypot(*d_);PL[n_]=dict(p=(float(HO[0])+d_[0]*k_,float(HO[1])+d_[1]*k_,HP[2]),t=HO,lens=36/2.24,sy=.0245,w=1800,h=840,spp=22,clean=1)
# the photographs all round, taken again at the size of a sharp screen
BIG=dict(crown3=(2400,1600),crown7=(2400,1600),crownU3=(2250,1500))
for n_,(w_,h_) in BIG.items():PL[n_].update(w=w_,h=h_)

import json as _j,os as _o
_f=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'big.json')
if _o.path.exists(_f):
    for n_,(w_,h_) in _j.load(open(_f)).items():PL[n_].update(w=w_,h=h_)
# the city from above, sharp enough to come closer: rows of narrow windows need the pixels
for n_ in ('cityU1','cityU2','cityU3','cityU4','cityU5'):PL[n_].update(w=3240,h=2160)
# the five main pictures once more for very sharp screens, from the very same spots, without trees (the page has its own)
for n_ in ('mason','beam','crown','facade','aerial'):PL[n_+'X']=dict(PL[n_],w=int(PL[n_]['w']*1.44),h=int(PL[n_]['h']*1.44),spp=24,**({} if n_=='mason' else {'clean':1}))

# the crew on the pond through a long lens, from the opening place and from either side: from there the wide pictures show each of them a hundred pixels wide, too few for their fur
for n_,p_,m_,w_,h_,c_ in(('raftT1',HP,0,2640,760,400),('raftT2',PL['raftL']['p'],-5.7,1920,770,450),('raftT3',PL['raftR']['p'],9.9,2600,650,325)):
    q_=HT if n_=='raftT1' else HO;m_=m_ if n_!='raftT1' else -5.6;d_=(q_[0]-p_[0],q_[1]-p_[1]);k_=math.radians(-m_);u_=(d_[0]*math.cos(k_)-d_[1]*math.sin(k_),d_[0]*math.sin(k_)+d_[1]*math.cos(k_));PL[n_]=dict(p=p_,t=(p_[0]+u_[0],p_[1]+u_[1],p_[2]),lens=round(36*2200/w_,4),sy=round((c_-h_/2)/w_,5),w=w_,h=h_,spp=30,clean=1)
p_=PL['raftR']['p'];a_=math.radians(-5.7);PL['raftT4']=dict(p=p_,t=(p_[0]+20*math.sin(a_),p_[1]+20*math.cos(a_),p_[2]),lens=round(36*6000/2200,4),sy=round((60-290)/2200,5),w=2200,h=580,spp=64,clean=1) # the two waders in the shade of the trees, closer still: soft light needs more pixels and more light to show their pile
for n_ in 'LR':PL['tree'+n_]=dict(p=PL['raft'+n_]['p'],t=HO,lens=10.86,sy=.1529,w=3072,h=1477,spp=26) # the trees alone, from where the raft is photographed from either side, as wide as the page's lens
for n_ in 'LR':PL['tree'+n_+'D']=dict(PL['tree'+n_],h=500,sy=(1107.5+.1529*4608-2175-375)/4608) # the plants at the viewer's feet: at 1.5 times its size it starts 2175 rows down in the picture above
# the far shore of the pond alone, for what the crew on the water hides when the viewer steps aside
for n_,p_,t_ in(('raftK1',HP,HT),('raftK2',PL['raftL']['p'],HO),('raftK3',PL['raftR']['p'],HO)):PL[n_]=dict(p=p_,t=t_,lens=18,sy=.0667,w=2400,h=400,spp=22,near=42.,clean=1)
# the plants alone from the opening place: the lower part of the wide portrait (the bank at the viewer's feet; its rows continue those of t_heroWH.exr), and what lies beyond its left and right edge
PL['homeC']=dict(p=HP,t=HT,lens=10.86,sy=(979.5+.1529*4076-1726-430.5)/4076,w=4076,h=861,spp=30)
PL['homeD']=dict(PL['homeC'],sy=(1155+.1529*4804-2035-507)/4804,w=4804,h=1014) # the same rows for the finer portrait (heroW at 1.65 times its size), a whole number of pixels lower
for n_,a_ in(('homeL',68),('homeR',-68)):
    x_,y_,_=rot(HP,HT,a_);PL[n_]=dict(p=HP,t=(x_,y_,HP[2]),lens=16.36,sy=.25,w=810,h=3300,spp=26)
# half-way between the eight photographs of the city all round: with one every 22.5 degrees nothing on the page is seen from more than 11 degrees beside a photograph
for i_ in range(8):PL['ring%d'%(8+i_)]=dict(p=rot(AT,AP,45*i_+22.5),t=AT,lens=22,w=2880,h=1920,spp=18,clean=1)
# upright ones for the turned views as well: on a phone the wide photographs show nothing of the upper and lower part of the screen, and far too few pixels of the rest
UP=dict(plaza=[],mason=[],facade=[],beam=[],crown=[],city=[]) # in the order in which a phone hangs them
def up_(v,n,a,*q,**k):PL[n]=upright(*q,**k);PL[n]['clean']=1;UP[v].append(n)
for n_,a_ in(('heroPR',32),('heroPL',-32)):up_('plaza',n_,a_,rot(HO,HP,a_),HO,-.29,1.303,.40,1170,spp=22)
for n_,a_ in(('masonPR',28),('masonPL',-28)):up_('mason',n_,a_,rot(MT,MP,a_),MT,-.52,.89,.39,1200,fstop=1.681,focus=5.1,spp=22)
for n_,a_ in(('facadePR',34),('facadePL',-38)):up_('facade',n_,a_,rot(FT,FP,a_),FT,-.71,1.13,.445,1170,spp=20)
for n_,a_ in(('beamPR',46),('beamPL',-46)):up_('beam',n_,a_,rot(BT_,BP,a_),BT_,-.63,.95,.40,1170,spp=22)
for i_ in(1,7,2,6,3,5,4):up_('crown','crownP%d'%i_,45*i_,rot(CT,CP_,45*i_),CT,-.78,.98,.445,1170,spp=22)
for i_ in(1,7,2,6,3,5,4):up_('city','cityP%d'%i_,45*i_,rot(AT,AP,45*i_),AT,-.73,.72,.445,1170,spp=20)
