# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from crossing import *
from anchors import TOWER,RANGE_YAW,DANBY,GARDEN_YAW
def island(g,ps,z,m='grass',edge='stain'):
 if ps[-1]==ps[0]:ps=ps[:-1]
 if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(ps,ps[1:]+ps[:1]))<0:ps=ps[::-1]
 g.mesh(m,[(x,y,z) for x,y in ps],[tuple(range(len(ps)))])
 for p,q,l,a in trace(ps+[ps[0]]):
  g.face(edge,(*p,-5.9),(*q,-5.9),(*q,z),(*p,z))
def banks():
 g=G('03   /   Cherwell   •   waterways','Cherwell   /   two channels')
 g.face('water',(-620,-720,-4.54),(630,-720,-4.54),(630,550,-4.54),(-620,550,-4.54))
 from punting import notch
 ps=notch(ways[176982921][0][:63]);island(g,ps+[(-1300,-390),(-1300,380)],-.055,'soil','block')
 ps=ways[849784498][0];island(g,ps+[(560,-480),(120,-480)],-.053)
 for idx,z in [(176768213,-3.23),(46671729,-3.56),(95658269,-3.15)]:
  island(g,ways[idx][0],z)
 g.done()
def precinct():
 import garden,college,tower
 c='04   /   Magdalen   •   Great Tower'
 t=TOWER;a=RANGE_YAW
 place(c,'Tower',tower.tower,t,a)
 c='05   /   Magdalen   •   High Street'
 place(c,'West range',college.college,pt(t,a,-4.125,-4.125),a,52)
 place(c,'East range',college.east,pt(t,a,4.125,-4.125),a)
 p=pt(t,a,-56.125,-3.825);q=ways[38505814][0][0];d,an=line(p,q)
 g=G(c,'Return railings',p,an)
 g.box('ashlar',(d/2,0,.52),(d,.59,1.04));g.box('stone',(d/2,0,1.06),(d,.65,.12))
 for z in (1.22,3.02,3.12):g.box('iron',(d/2,0,z),(d,.068,.044))
 for i in range(int(d/.138)):
  x=(i+.5)*d/int(d/.138)
  g.post('iron',x,0,[(1.1,.017),(3.23,.017),(3.26,.041),(3.41,0)],6)
 g.done()
 c='06   /   Physic Garden   •   1621'
 o=DANBY;a=GARDEN_YAW
 for fn,x,y in [(garden.gate,0,0),(garden.lodge,31.65,-1.35),(garden.daubeny,-32,0),(garden.greenhouse,47.4,-4.3)]:
  place(c,fn.__name__,fn,pt(o,a,x,y),a)
 for x,y in [(61.8,-30.8),(63,-46.1),(67,-64.3),(67,-80.2)]:place(c,'Glasshouses',garden.greenhouse,pt(o,a,x,y,-.03),a+pi/2)
 for p,q,l,a in trace(ways[1155000143][0]):
  if -78<p[0]<-72:continue
  place(c,'Fences',garden.railing,(*p,.11),a,l+.02)
  if p[0]<-80 or -67<p[0]<-48:
   g=G(c,'Beech',p,a,.085);g.box('hedge',(l/2,1,1),(l+.05,1.62,2.02));g.done()
 for name in ['rose','swithun','hall','eastgate','punting','planting','rushes']:
  if (base/('src/'+name+'.py')).exists() and hasattr(__import__(name),name):place('07   /   '+name.title(),name,getattr(__import__(name),name),(0,0,.14 if name=='hall' else 0))
