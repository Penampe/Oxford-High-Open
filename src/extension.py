# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from crossing import *
from detail import orient, rack, sign
import bicycle
def extension():
 rng=random.Random(1761)
 def run(label,x,y,a=0):
  nonlocal g
  if g:g.done()
  g=G('16 / The High  •  '+label,label,(x,y,.12),a)
 g=None
 def b(x,z,w,h,m='stone',y=0,d=.23):g.box(m,(x,y,z),(w,d,h))
 def rod(x,z,Z,r,m='stone',y=-.22,rr=None):g.rod(m,(x,y,z),(x,y,Z),r,rr,12)
 def arch(x,z,w,h,y=-.23,m='pale',r=.097,goth=True):
  for s in [-1,1]:
   for i in range(12):
    def P(j):
     t=j*pi/24
     return (x+s*w/2*(cos(t) if not goth else 1-(1-cos(t))**.75),y,z+h*(sin(t) if not goth else sin(t)*.78+.22*(1-cos(t))))
    g.rod(m,P(i),P(i+1),r,n=6)
 def win(x,z,w,h,style=0,y=0):
  m='pale' if style==0 else 'stone'
  b(x,z,w,h,'glass',y-.038,.12)
  for s in [-1,1]:
   b(x+s*w/2,z,.132,h+.12,m,y-.098,.18)
   b(x,z+s*h/2,w+.31,.138,m,y-.159,.264)
  b(x,z+.17,w,.087,m,y-.169,.095)
  count=3 if style else 2
  for i in range(1,count):b(x-w/2+w*i/count,z,.078 if style else .045,h,m,y-.16,.123)
  for off in [-.33,-.16,.25]:b(x,z+off*h,w,.024,'lead',y-.141,.032)
  if style:
   for i in [-1,0,1]:arch(x+i*w/3,z+h*.29,w/3,.19*h,y-.186,'stone',.047)
   b(x,z+h/2+.14,w+.56,.103,'pale',y-.21,.19)
  else:
   b(x,z+h/2+.17,w+.41,.132,'stone',y-.189,.33)
   for j in [-1,1]:b(x+j*w*.23,z,.025,h,'white',y-.152,.045)
 def wing(x,w,H,style=0,n=3,depth=11):
  m='ashlar' if style else 'limestone'
  b(x,H/2-.1,w,H+.2,m,depth/2,depth)
  for z,D,h in [(.28,.48,.56),(.64,.39,.08),(H-.55,.29,.145),(H-.26,.45,.19),(H,.6,.17)]+[(H*j/n,.28,.19) for j in range(1,n)]:
   b(x,z,w+.11,h,'stone',0,D)
  N=max(1,round(w/(3.66 if style else 3.22)))
  for i in range(N):
   u=x-w/2+w*(i+.5)/N
   for j in range(n):win(u,H*(j+.51)/n,min(w/N*.61,2.21 if style else 1.51),H/n*.578,style)
   if style:
    b(u,H+.37,w/N,.65,m,.18,.44)
    for j in [-.28,.28]:b(u+j*w/N,H+.96,w/N*.27,.64,'stone',.21,.48)
   if i%3==0:
    b(u,H+1.8,1.35,4.25,m,2.7,.68)
    for j in [-.4,0,.4]:rod(u+j,H+3.94,H+4.73,.153,'stain',2.7)
    b(u,H+3.92,1.54,.22,'stone',2.7,.89)
   elif i%2:
    b(u,H+1.03,1.65,1.99,'slate',1.76,2.2)
    win(u,H+1.04,1.06,1.39,0,.63)
    b(u,H+2.06,1.89,.16,'lead',1.72,2.42)
  for j in [-1,1]:
   X=x+j*w/2
   for i in range(int(H/.4)):b(X,H-.4*i-.21,.67 if i%2 else .42,.38,'stone',0,.38)
   g.rod('iron',(X-j*.52,-.24,0),(X-j*.52,-.24,H),.059)
  for s in (0,depth):g.face('slate',(x-w/2,s,H),(x+w/2,s,H),(x+w/2,depth/2,H+3.31),(x-w/2,depth/2,H+3.31))
  b(x,H+3.32,w,.128,'lead',depth/2,.19)
  for j in (-1,1):
   X=x+w/2*j;g.face(m,(X,0,H),(X,depth,H),(X,depth/2,H+3.31))
 def fin(x,y,z,h):
  rod(x,z,z+h*.42,.293,'stone',y,.217)
  rod(x,z+h*.42,z+h,.287,'pale',y,.018)
  for i in range(5):rod(x,z+h*(.42+i*.11),z+h*(.449+i*.11),.34-i*.053,'stone',y)
 def portal(x,H=18,w=8):
  b(x,H/2,w,H,'ashlar',4,10)
  for j in [-1,1]:
   u=x+j*(w/2-.25)
   rod(u,0,H+1,.59,'stone',-1)
   for z in [1,5.7,10.3,H-.62,H]:rod(u,z,z+.22,.715,'pale',-1)
   fin(u,-1,H,4.4);fin(u,8,H,4)
  for z in [5.8,10.42,H-.31,H]:b(x,z,w+.48,.23,'stone',-1,.52)
  for i in range(5):b(x+(i-2)*w/5,H+.57,w*.105,.94,'stone',-1,.46)
  b(x,2,3.38,4,'oak',-1.05,.19)
  for i in range(-8,9):b(x+i*.19,1.97,.022,3.87,'soot',-1.158,.029)
  for i in range(3):
   arch(x,3,3.43+i*.35,1.55+i*.14,-1.28,'pale' if i==1 else 'stone',.144)
   for side in [-1,1]:rod(x+side*(1.71+i*.175),0,3,.142,'stone',-1.28)
  for z in (1,2.47):b(x,z,3.25,.107,'iron',-1.18,.075)
  win(x,8,3.5,3.3,1,-1);win(x,(H+10.3)/2,2.38,3.31,1,-1)
  for j in [-1,1]:
   b(x+2.45*j,7.64,1.04,2.48,'stain',-1.12,.26)
   fin(x+j*2.45,-1.49,8.91,1.32)
   rod(x+2.45*j,6.68,8.21,.369,'pale',-1.47,.19);rod(x+2.45*j,8.21,8.61,.199,'stone',-1.47)
 run("The Queen’s College",-349.8,89.2,-.08)
 from hawksmoor import south
 south(g)
 run('University College • Main & Radcliffe',-414.3,69.6,pi+.017)
 from univ_finish import univ
 univ(g)
 run('All Souls',-488.5,82.86,.215)
 portal(0,17.5);wing(-9.5,11,10.7,1);wing(20,32,11.8,1)
 run('Warden’s Lodgings',-432,90,.06);wing(0,34,12.21,1)
 run('Queen’s west range',-399.25,92.31,.014);wing(0,30.85,11.88,0)
 run('Carfax • St Martin',-834.53,-5.16,pi/2)
 portal(0,21.7,8.26)
 b(0,12.89,5.09,5.41,'stone',-1.39,.53)
 for r,y,m in [(2.37,-1.71,'gold'),(2.21,-1.77,'blue')]:g.rod(m,(0,y,12.91),(0,y-.12,12.91),r,n=64)
 for i in range(12):
  a=i*pi/6
  g.text('gold',['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],(1.8*sin(a),-1.916,12.91+1.8*cos(a)),.51)
 for a,l in [(1.14,1.18),(-.83,1.68)]:g.rod('gold',(0,-2,12.91),(l*sin(a),-2,12.91+l*cos(a)),.068)
 for j in [-1,1]:
  g.rod('stone',(j*2.84,-1.8,15.53),(0,-1.8,17.1),.22)
  rod(j*1.21,8.59,9.74,.27,'claret',-1.85,.19);rod(j*1.21,9.74,10.12,.18,'gold',-1.85)
 b(0,10.58,5.21,.5,'green',-1.6,.69);g.text('gold','FORTIS EST VERITAS',(0,-1.97,10.58),.339)
 run('Street life',0,0);g.o=(0,0,0)
 from city import extraRoad
 for i in [1675301,1675378,1675379,1675381,1675914,2988082,141323831]:
  ps=ways[i][0]
  if i in (2988082,141323831):ps=ps[2:]
  if i in (1675379,1675381,1675914):ps=ps[1:]
  extraRoad(ps,7 if i in (2988082,141323831) else 4.01,g)
 # Densify the crossroad surface to match the curved vertical profile.
 # The unclipped junction arms would otherwise strand traffic islands.
 for x in range(-841,-792):
  g.box('asphalt',(x+.5,-3,-.072),(1,28,.11))
 for x in range(-860,-813):
  g.box('walk',(x+.5,-3,.037),(1,29,.136))
 for x in range(-813,-796):
  for j in (-1,1):
   g.box('stripe',(x+.5,-2+j*3.72,.008),(.115,.118,.004))
 for i in range(15):
  x=-814.27
  g.box('grit',(x,-9+i,.064),(.18,.98,.114))
  if i%3==1:
   g.post('iron',x-.624,-9+i,[(.09,.109),(.18,.109),(.2,.073),(.878,.066),(.89,.081),(.974,.056),(.998,0)])
   g.post('gold',x-.624,-9+i,[(.772,.069),(.81,.069)])
 for u in range(264,835,15):
  if 313<u<582:continue
  for side in [-1,1]:
   if u<690 and side==1:continue
   if min(abs(u-t) for t in (630,710,839,584))<9:continue
   d=side*6.18
   g.box('iron',street(u,d,.58),(.37,.38,.89))
   g.box('gold',street(u,d,.91),(.39,.39,.035))
 g.done()
 for j,(s,side,w,txt) in enumerate([(819,1,9,'THE HIGH')]):
  g=G('17 / Shops',txt,street(s,side*7.38,.12),orient(s)+(pi if side<0 else 0))
  m=['green','claret','blue','oak'][j%4]
  b(0,1.94,w,3.88,m,1.4,3.2);b(0,1.72,w-.32,2.79,'glass',-.23,.115)
  for i in range(9):b((i-4)*(w-.19)/8,1.66,.108,2.96,m,-.34,.147)
  for z in [.23,2.47,3.21,3.96]:b(0,z,w+.1,.127,m,-.36,.234)
  b(0,3.59,w,.68,m,-.335,.19);g.text('gold',txt,(0,-.45,3.6),.355)
  for i in range(22):
   hh=rng.uniform(.14,.52);b(rng.uniform(-w*.44,w*.44),.43+hh/2,.124,hh,rng.choice(['oak','paper','gold','brick']),-.31,.09)
  g.done()
 g=G('17 / Shops','Passages')
 for s in range(272,841,32):
  for side in (-1,1):
   if s>=817:continue
   if side==1 and s==368:continue
   x,y,_=street(710 if s==720 and side<0 else s+side*5,side*5.19);lamp(g,x,y,.14,6.8,1)
 for s in [322,378,430,482,553,604,679,719,810]:
  for j in range(3):
   p=street(s+j*2.32,-5.66,.14);place('11 / Western cycles','Roadster',bicycle.bicycle,p,orient(s),j)
 g.done()
