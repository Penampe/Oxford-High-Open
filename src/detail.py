# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from crossing import *
import bicycle
from anchors import DANBY, GARDEN_YAW
C='11   /   Street furniture   •   cycles'
def rack(g):
 path=[(-.41,-.08),(-.41,.68),(-.39,.74),(-.35,.782),(-.294,.796),(.294,.796),(.35,.782),(.39,.74),(.41,.68),(.41,-.08)]
 for (x,z),(y,w) in zip(path,path[1:]):g.rod('zinc',(x,0,z),(y,0,w),.026,n=10)
 for x in [-.41,.41]:
  g.rod('zinc',(x,0,0),(x,0,.028),.058,n=12)
  g.rod('gold',(x,0,.494),(x,0,.56),.0267,n=12)
def orient(s):return line(street(s+1),street(s-1))[1]
def tr(s,d,z=.14):return street(s,d,z)
def bin(g):
 g.post('green',0,0,[(0,.264),(.077,.27),(.131,.23),(.764,.285),(.836,.295),(.91,.294),(.931,.26),(.984,.221),(.992,0)],16)
 for z in [.141,.803,.887]:g.post('gold',0,0,[(z,.247 if z<.2 else .299),(z+.014,.247 if z<.2 else .299)],16)
 for a in [0,pi,pi/2,-pi/2]:g.box('dark',pt((0,0),a,0,-.287,.712),(.235,.021,.138),a)
 g.text('gold','LITTER',(0,-.288,.544),.078)
def sign(g,txt,bg='blue',fg='white',size=.92):
 for x in [-size*.38,size*.38]:
  g.rod('zinc',(x,0,-.04),(x,0,2.968),.032)
 g.box('zinc',(0,0,2.463),(size*1.5,.085,1.04))
 g.box(fg,(0,-.05,2.463),(size*1.471,.016,1.01))
 g.box(bg,(0,-.061,2.463),(size*1.397,.014,.953))
 for j,t in enumerate(txt):g.text(fg,t,(0,-.075,2.73-j*.263),.152*size)
def post(g):
 g.post('iron',0,0,[(-.04,.085),(.096,.086),(.113,.068),(.65,.054),(.672,.072),(.703,.072),(.72,.061),(.851,.062),(.878,.076),(.918,.067),(.963,.036),(.97,0)],12)
 g.post('gold',0,0,[(.746,.064),(.782,.064)],12)
def signals(g):
 g.rod('iron',(0,0,-.01),(0,0,3.3),.064,n=12)
 g.box('white',(0,0,2.83),(.451,.121,1.20))
 g.box('iron',(0,-.076,2.83),(.41,.206,1.15))
 for j,z in enumerate([2.508,2.83,3.152]):
  g.rod('red' if j==2 else 'dark',(0,-.176,z),(0,-.198,z),.12,n=20)
  g.box('iron',(0,-.239,z+.14),(.244,.179,.038))
 g.box('yellow',(0,-.089,1.17),(.204,.157,.328));g.box('dark',(0,-.17,1.18),(.164,.017,.26));g.rod('zinc',(0,-.172,1.123),(0,-.185,1.123),.033)
def detail():
 R=random.Random(141)
 templates=[]
 for i in range(8):
  g=G(C,'OX  /  cycle '+str(i+1));bicycle.bicycle(g,i);templates.append(g.done())
 def cycle(p,a,i,stand=True):
  if stand:place(C,'Sheffield stand',rack,p,a)
  ob=inst(templates[i%8],pt(p,a,R.uniform(-.21,.21),-.132,0),a+R.choice([0,pi])+R.uniform(-.09,.09))
  ob.rotation_euler.x=R.uniform(-.092,-.028)
 for i,(s,d) in enumerate([(-84,7.21),(-27,-7.21),(-29.2,-7.21),(11,-8.23),(13.4,-8.39),(30,-8.81),(32.4,-8.87),(34.6,-8.74),(37.1,-8.73),(43,-8.67),(46,-8.83),(70,-7.83),(72.5,-7.84),(75,-7.94),(85,5.61),(87.33,5.62),(115,-7.67),(117.6,-7.59),(120.1,-7.61),(156,-6.8),(159,-6.85),(211,6.91),(213.55,6.88),(218,-6.73),(239,-6.96),(270,6.1),(289,6.25),(316,-5.83)]):
  cycle(tr(s,d),orient(s),i)
 for i in range(6):
  p=pt(DANBY[:2],GARDEN_YAW,3.62,9.82+i*.901,.095)
  cycle(p,-pi/6,i+3)
 for o in templates:bpy.data.objects.remove(o,do_unlink=True)
 for s,d in [(4.2,7.11),(22,-8.52),(64,-7.17),(88,-6.7),(128,-7.84),(188,-6.81),(223,6.16),(273,-6.0)]:place(C,'Litter bin',bin,tr(s,d),orient(s))
 for s in [6,8.1,10.4,12.46,14.55,16.62,18.71]:place(C,'Bollards   /  wharf',post,tr(s,7.99))
 for s,d in [(57.1,-5.03),(53,5.06),(197,5.15),(204,5.24),(195,-5.24),(242,5.05),(248,-5.15),(341,-5.12)]:
  place(C,'Signal',signals,tr(s,d),orient(s)+pi/2 if d<0 else orient(s)-pi/2)
 for s,d,t,clr in [(-3.2,-7.38,('City centre','The High','Oxford'),'green'),(102,-7.12,('Botanic Garden','Entrance','Rose Lane'),'oak'),(191,-7.44,('Longwall St','  A 4 2 0','Eastgate'),'green')]:
  place(C,'Roadside panels',sign,tr(s,d),orient(s)+pi/2,t,clr)
 # small stone setts, seams along the kerb, worn patches
 g=G(C,'York flags   /   rebated joints')
 for h in [-1,1]:
  for s in range(-136,314):
   if (h<0 and (131<=s<=135 or 242<=s<=247)) or (h>0 and (197<=s<=202 or 333<=s<=336)):continue
   width=2.38 if s<1 else (2.03 if h>0 else 3.67)
   for j in range(1,round(width/.63)+1):
    y=h*(w(s)+.116+j*.61)
    g.block('grit',tr(s,y,.141),tr(s+1,h*(w(s+1)+.116+j*.61),.141),.0086,.003)
    k=s+(.435 if j%2 else .0)
    g.block('grit',tr(k,y,.141),tr(k,y-.61*h,.141),.009,.003)
  for s in range(-135,297,4):
   if s<0 and abs(s)%22>16:continue
   a=orient(s)
   for j in range(R.randint(7,24)):
    t=s+R.uniform(0,4); y=h*(w(t)-R.uniform(.154,.86))
    g.box(R.choice(['grit','soot','stain','dark']),tr(t,y,.006),(R.uniform(.006,.038),R.uniform(.009,.023),R.uniform(.004,.02)),R.random()*pi)
 g.part('Bitumen   /   cracks and repairs')
 for i in range(137):
  s=R.uniform(-132,311);d=R.uniform(-3.68,3.68);z=.0016+R.random()*.001
  for j in range(R.randint(6,27)):
   v=s+R.uniform(.086,.372);dd=d+R.uniform(-.114,.135)
   g.block('patch',tr(s,d,z),tr(v,dd,z),R.uniform(.009,.041),.0015);s=v;d=dd
 for i in range(31):
  s=R.uniform(-134,256);d=R.uniform(-3.6,3.6);z=.001+R.random()*.00074
  g.box('patch',tr(s,d,z),(R.uniform(.6,3.8),R.uniform(.16,.96),.0012),orient(s)+R.uniform(-.168,.16))
 g.done()
