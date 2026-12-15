# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from kernel import *
from anchors import BRIDGE as B, BRIDGE_YAW as A, LENGTH as L, road_nodes
def bridgepoint(x,y,z=0):return pt(B,A,x,y,z)
def lamp(g,x,y,z=0,h=4.6,style=0):
 def post(m,pr,n=12):g.post(m,x,y,[(u+z,r) for u,r in pr],n)
 post('iron',[(0,.18),(.1,.18),(.18,.133),(.26,.11),(.85,.084),(.9,.105),(.96,.102),(1.04,.078),(1.12,.06),(h-.98,.044),(h-.96,.094),(h-.88,.059),(h-.78,.05),(h-.76,.135)])
 if x<-10 or z>1:
  p0=pt(g.o,g.a,x,y,z+h-.38)
  d=bpy.data.lights.new('Sodium • warm pool','POINT');d.energy=118 if not style else 202;d.shadow_soft_size=.31;d.color=(1,.50,.219);d.use_custom_distance=True;d.cutoff_distance=11
  ob=bpy.data.objects.new('Lantern fill',d);collection('12   /   Air & lamps').objects.link(ob);ob.location=(p0[0]+(.88 if style else 0),p0[1],p0[2]-(.51 if style else .56))
 if style:
  p=(x,y,z+h-.9)
  g.rod('iron',p,(x+.86,y,z+h-.66),.035)
  g.box('lead',(x+.82,y,z+h-.64),(.68,.3,.096));g.box('lantern',(x+.82,y,z+h-.7),(.52,.25,.045))
  return
 post('lantern',[(h-.75,.105),(h-.205,.217)],4)
 for i in range(4):
  u,v=cos(i*pi/2),sin(i*pi/2)
  g.rod('iron',(x+.112*u,y+.112*v,z+h-.775),(x+.234*u,y+.234*v,z+h-.2),.013)
 post('iron',[(h-.785,.138),(h-.742,.143)],4)
 post('iron',[(h-.22,.265),(h-.16,.265),(h-.05,.07),(h+.02,.067),(h+.07,.018),(h+.12,.043),(h+.19,0)],4)
def bridge():
 c='02   /   Magdalen Bridge   •   11 arches'
 g=G(c,'01  |  Barrel vaults',B,A)
 # piers and imposts, split river and island
 g.box('block',(L/2,0,-.36),(L,16.4,.704))
 spans=[(1,5.4),(6.65,14.35),(15.75,23.6),(25,32.8),(34.1,38.4),(54.2,69.9),(93.1,97.4),(98.8,106.63),(108,115.86),(117.2,125.1),(126.4,130.8)]
 prev=0
 for i,(a,b) in enumerate(spans):
  g.part('%02d  |  Voussoirs & spandrel'%(i+1))
  w=(b-a)/2;x=a+w;d=8.2;rise=2.68 if w>3 else 2
  g.box('block',((prev+a)*.5,0,-3.56),(a-prev,2*d,5.71))
  for h in [-1,1]:
   if i not in (0,5,6):
    mid=(prev+a)*.5
    g.post('stain',mid,h*d,[(-5.5,.78),(-1.41,.76),(-1.19,.86),(-1.08,.76),(-.79,.25)],8)
   g.box('stone',((prev+a)*.5,h*d,-3.39),(a-prev+.25,.27,.21))
  prev=b
  def arch(t,ext,y):
   return (x+(w+ext)*cos(t),y,-3.72+(rise+ext)*sin(t))
  N=31 if w>3 else 21
  for j in range(N):
   t=j*pi/N;u=(j+1)*pi/N
   g.face('soot',arch(t,0,-d),arch(u,0,-d),arch(u,0,d),arch(t,0,d))
   for h in (-1,1):
    y=h*d
    g.face('block',arch(t,0,y),arch(u,0,y),(arch(u,0,y)[0],y,-.71),(arch(t,0,y)[0],y,-.71))
    y+=.114*h
    g.face('stone' if j%7 else 'stain',arch(t+.002,0,y),arch(u-.002,0,y),arch(u-.002,.47,y),arch(t+.002,.47,y))
    for ex in (0,.47):g.face('stain',arch(t,ex,y),arch(u,ex,y),arch(u,ex,h*d),arch(t,ex,h*d))
   if j==N//2:
    for h in [-1,1]:g.box('pale',(x,h*8.25,rise-3.55),(.48,.54,.89))
 g.box('block',((L+prev)/2,0,-3.56),(L-prev,16.4,5.71))
 g.done()
 for h in [-1,1]:
  path=[(0,h*8),(51.4,h*8),(54.2,h*9.64),(69.9,h*9.64),(72.7,h*8),(L,h*8)]
  for k,(p,q,l,a) in enumerate(trace(path)):
   start=bridgepoint(*p);name=('N' if h>0 else 'S')+' • '+str(k+1)
   g=G(c,'Cornice '+name,start,A+a,.009)
   if k in [1,2,3]:
    g.box('block',(l/2,0,-1.89),(l+.05,1,3.78))
   for z,w,H,m in ((-.46,.65,.19,'stain'),(-.29,.85,.16,'stone'),(-.144,.76,.14,'grit'),(-.05,.935,.098,'stone'),(.19,.54,.40,'grit'),(.397,.46,.079,'stone'),(.456,.49,.048,'stone'),(1.09,.37,.082,'grit'),(1.164,.49,.098,'stone')):
    count=ceil(l/1.45)
    for j in range(count):g.box(m,((j+.5)*l/count,0,z),(l/count-.006,w,H))
   g.done()
   g=G(c,'Pilasters '+name,start,A+a,.006)
   n=round(l/3.87)
   for i in range(n+1):
    X=l*i/n
    if k!=0 and i==0:continue
    for z,w,D,H,m in ((.716,.53,.46,.70,'stone'),(1.048,.63,.541,.1,'stone'),(1.149,.72,.61,.133,'grit'),(1.237,.61,.51,.046,'stone'),(.743,.416,.495,.512,'grit'),(.743,.332,.502,.434,'stone')):
     g.box(m,(X,0,z),(w,D,H))
   g.done()
   g=G(c,'Turned limestone '+name,start,A+a)
   for i in range(n):
    nn=round((l/n-.5)/.312)
    for j in range(nn):
     X=i*l/n+.25+(j+.5)*(l/n-.5)/nn
     g.post(random.choice(['stone','stone','stone','grit','pale']),X,0,[(.47,.119),(.515,.119),(.524,.094),(.557,.087),(.58,.103),(.637,.124),(.68,.127),(.734,.119),(.855,.076),(.916,.068),(.948,.075),(.964,.095),(.984,.084),(1.01,.117),(1.065,.124)],12)
   g.done()
  g=G(c,'Cast iron lanterns',B,A)
  for x in (.18,54.5,69.6,L-.24):
   lamp(g,x,h*(9.59 if 10<x<100 else 8),1.26,3.78)
  g.done()
  if h>0:g=G(c,'Refuge paving',B,A);g.box('walk',(62.05,h*8.6,.05),(18.7,1.985,.17));g.done()
  else:g=G(c,'Refuge paving',B,A);g.box('walk',(62.05,h*8.6,.05),(18.7,1.985,.17));g.done()
def smooth(points,N=9):
 r=[]
 for i in range(len(points)-1):
  x,y=points[i:i+2];a=points[max(0,i-1)];b=points[min(len(points)-1,i+2)]
  for j in range(N):
   t=j/N;r.append(tuple(u+(v-u)*t*t*(3-2*t)+.5*t*(1-t)*((v-s)*(1-t)+(u-q)*t) for s,u,v,q in zip(a,x,y,b)))
 return r+[points[-1]]
# Extend only the background behind Carfax with an authored continuation.
route=smooth(road_nodes()+[(-826,-2),(-859,-1),(-920,-5)])
st=[0]
for u,v in zip(route,route[1:]):st.append(st[-1]+dist(u,v))
import bisect
# The spline doubles back over two very short OSM junction edges.
# Remove the folded pieces, spreading excess chainage over adjacent straight runs.
# Keep the existing station values at both ends for the rest of the street.
for a,b,lo,hi in [(395,462,426,432),(490,559,521,529)]:
 i=bisect.bisect_left(st,a);j=bisect.bisect_right(st,b)-1
 pts=[p for p,d in zip(route[i:j+1],st[i:j+1]) if not lo<d<hi]
 lengths=[0.]
 for u,v in zip(pts,pts[1:]):lengths.append(lengths[-1]+dist(u,v))
 scale=(st[j]-st[i])/lengths[-1]
 st[i:j+1]=[st[i]+d*scale for d in lengths]
 route[i:j+1]=pts
def street(s,y=0,z=0):
 # s increases towards west / positive y on college side
 if s<=0:return bridgepoint(-s,y,z)
 i=max(0,min(len(st)-2,bisect.bisect_right(st,s)-1));t=(s-st[i])/(st[i+1]-st[i]);_,a=line(route[i+1],route[i]);_,b=line(route[min(i+2,len(route)-1)],route[max(0,i-1)])
 drift=.89*exp(-((s-166)/26)**2)+.34*exp(-((s-99)/20)**2)
 return pt([u+(v-u)*t for u,v in zip(route[i],route[i+1])],b,0,y-drift,z)
def w(s):return 5.28-min(1,max(0,s/42))*.73
def highway():
 c='01   /   The High   •   public realm'
 g=G(c,'A420  |  dense asphalt')
 # A second coordinate system follows the bend. U is chainage in
 # metres. V is signed lateral position normalized to a 4.55 m half width.
 strips={}
 def strip(m,u,v,s,t,z):
  P=lambda d,y: street(d,y(d) if callable(y) else y,z)
  pts=[(t,u),(s,u),(s,v),(t,v)]
  strips[len(g.v)]=[(d,(y(d) if callable(y) else y)*4.55/w(d)) for d,y in pts]
  g.face(m,*(P(d,y) for d,y in pts))
 def finish(label):
  import numpy as np
  ob=g.done();me=ob.data
  coords=np.zeros((len(me.vertices),2),'f')
  for k,xy in strips.items():coords[k:k+4]=xy
  ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix)
  layer=me.uv_layers.new(name='Road section')
  layer.data.foreach_set('uv',coords[ix].ravel())
  strips.clear();g.name=label
 for s in range(-160,913):
  strip('asphalt',lambda s:-w(s)-.12,lambda s:w(s)+.12,s,s+1,0)
 for sign in (-1,1):
  finish('Footway & edging')
  for s in range(-157,913):
   if 832<=s<850:
    strip('asphalt',sign*4.56,sign*9.5,s,s+1,-.005)
    continue
   def E(s):
    if 338<=s<=558:return 13.4*sign
    if s<0:return 7.96*sign
    if sign<0:return -(9.35 if s<9 else 12.2 if s<53 else 10.72 if s<68 else 9.40 if s<132 else 10.42 if s<209 else 10.64)
    return (8.65 if s<33 else 7.95 if s<119 else 6.67 if s<185 else 9.0)
   def D(s):return sign*(w(s)+.11)
   if (sign<0 and any(abs(s+.5-a)<r for a,r in ((133,2),(245,3)))) or (sign>0 and any(abs(s+.5-a)<r for a,r in ((200,3),(335,2)))):
    strip('asphalt',D,E,s,s+1,-.001)
    continue
   if any(abs(s+.5-v)<wid for v,wid in ([(708,2),(842,5)] if sign>0 else [(579,2),(633,2),(714,2),(834,5)])):
    strip('asphalt',D,E,s,s+1,.001)
    continue
   strip('walk',D,E,s,s+1,.14)
   for bound in [131,135,242,248,577,581,631,635,712,716] if sign==-1 else [197,203,333,337,706,710]:
    if s==bound or s+1==bound:
     g.face('grit',street(bound,D(bound),.14),street(bound,E(bound),.14),street(bound,E(bound),-.07),street(bound,D(bound),-.07))
   if 122<s<145 or 193<s<210 or 234<s<258:
    g.face('grit',street(s,E(s),.14),street(s+1,E(s+1),.14),street(s+1,E(s+1),-.07),street(s,E(s),-.07))
   p=street(s,sign*w(s),.038);q=street(s+.993,sign*w(s+.993),.038)
   g.block(random.choice(['grit','grit','grit','stain']),p,q,.23,.208)
   for shift in (.24,.394):
    strip('yellow',lambda x:sign*(w(x)-shift),lambda x:sign*(w(x)-shift-.072),s,s+1,.003)
   if s%4 in (0,1) and s<177:strip('stripe',lambda x:sign*(w(x)-(2 if s<1 else 1.42)),lambda x:sign*(w(x)-(2.105 if s<1 else 1.52)),s,s+1,.004)
   if s%14==2:
    _,an=line(q,p);P=street(s,sign*(w(s)-.725))
    g.box('iron',(*P[:2],.006),(.51,.348,.01),an)
    for j in range(-5,6):g.box('dark',pt(P,an,j*.041,0,.013),(.023,.30,.004),an)
  for s in ((11,39,77,116,151,183,226,268,301) if sign==-1 else (23,66,123,191,220,257,291)):
   x,y,_=street(s,sign*(w(s)+.66));lamp(g,x,y,.14,7.4 if s>55 else 5.3,int(s>85))
 finish('Reflective traffic paint')
 for s in range(-153,913,6):
  if s not in range(193,214):strip('stripe',-.055,.055,s,s+2.8,.005)
 for s in (-96,-21,19,64,100,172,254):
  x,y,_=street(s,random.choice([-2.44,.74,1.72]));g.post('iron',x,y,[(.001,.334),(.008,.334),(.009,0)],24)
  for i in range(-6,7):
   for j in range(-6,7):
    if i*i+j*j<46:g.box('lead',(x+i*.043,y+j*.043,.01),(.032,.022,.004),pi/6 if i%2==0 else -pi/6)
 finish('Complete')
