# SPDX-License-Identifier: GPL-3.0-or-later
"""West of Queen's Lane: repairs, drains and autumn material caught at the kerb."""
from detail import *

def gutter():
 r=random.Random(6518)
 group='20 / Channels • Oxford High'
 g=G(group,'Utility repairs • bituminous seams')
 for _ in range(105):
  x=r.uniform(317,827);d=r.choice([-1,1])*r.uniform(.47,3.61)
  a=orient(x)
  if r.random()<.3:
   g.box('patch',street(x,d,.0013),(r.uniform(.62,3.65),r.uniform(.29,.97),.0015),a+r.gauss(0,.024))
  for i in range(r.randrange(11,31)):
   v=x+r.uniform(.064,.281);c=d+r.gauss(0,.096)
   g.block('patch',street(x,d,.002),street(v,c,.002),r.uniform(.005,.021),.0013)
   x,d=v,c
 g.part('Service covers • diamond plate')
 for x,d in [(321,2.4),(349,-1.85),(371,3.32),(396,-3.64),(403,.95),(442,-3.1),(469,2.43),(505,-1.7),(522,-3.23),(592,3.29),(648,-2.98),(701,1.7),(772,-3.3),(807,1.48)]:
  u,v,_=street(x,d)
  g.post('patch',u,v,[(.002,.428),(.003,.428),(.003,0)],22)
  for rad,z,m in [(.366,.005,'iron'),(.338,.006,'lead'),(.308,.007,'iron')]:
   g.post(m,u,v,[(.002,rad),(z,rad),(z,0)],32)
  for i in range(-6,7):
   for j in range(-5,6):
    if (i*.043)**2+(j*.05)**2<.083:
     g.box('lead',(u+i*.043,v+j*.05,.008),(.036,.011,.004),.83*(-1)**(i+j))
 g.part('Water channel • gravel and plane leaves')
 for side in (-1,1):
  for _ in range(210):
   x=r.uniform(272,829)
   if min(abs(x-c) for c in (334,579,630,710))<4:continue
   for j in range(r.randint(4,13)):
    s=x+r.gauss(0,.79)
    pavement=r.random()<.17
    d=side*(w(s)+(.132+r.random()**1.8*.59 if pavement else -.14-r.random()**2*.62))
    z=(.144 if pavement else .0044)+r.uniform(.0004,.004)
    o=street(s,d,z);a=r.random()*tau
    if j%3==0:
     g.box(r.choice(['grit','stain','soot','dark']),o,(.029,.022,.013),a)
     continue
    m=r.choice(['leaf3','leaf4','leaf5','leaf6','leaf3','oak'])
    k=r.uniform(.036,.096)
    outline=[(-.82,0),(-.48,.32),(-.59,.58),(-.09,.42),(.16,.73),(.3,.29),(1,.03),(.37,-.16),(.18,-.64),(-.08,-.28),(-.58,-.55),(-.42,-.13)]
    vs=[o]+[pt(o,a,u*k,v*k,r.random()**2*.017) for u,v in outline]
    g.mesh(m,vs,[(0,(j+1)%12+1,j+1) for j in range(12)])
    if s<505:g.rod('stems',pt(o,a,-1.5*k,0,.002),o,.0017,n=4)
  # Jointed stone edging follows the continuous footway without covering
  # the transverse road cut-outs.
  for s in range(314,570):
   if side>0 and 333<=s<=336:continue
   for j in range(1,8):
    d=side*(4.67+j*.597)
    g.block('grit',tr(s,d,.1405),tr(s+1,d,.1405),.008,.002)
    q=s+(.48 if j%2 else .0)
    g.block('grit',tr(q,d,.1405),tr(q,d-.597*side,.1405),.008,.002)
 g.done()
 for s in [322,378,430,482,553,604,679,719,810]:
  for j in range(3):
   x=s+2.32*j
   place(group,'Cycle rail',rack,street(x,-5.81,.14),orient(x))
 for s,d in [(345,5.41),(394,5.86),(422,-5.56),(465,5.7),(527,-5.7),(706,5.76)]:
  place(group,'Cast iron litter bin',bin,street(s,d,.14),orient(s)+(pi if d<0 else 0))
