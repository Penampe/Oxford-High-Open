# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from crossing import *
import numpy as np
CO='10   /   Riparian woodland   •   autumn'
def specimen(seed):
 # branch whorls, bifurcating leaders and sprays
 R=random.Random(seed+582);u=R.uniform
 g=G(CO,['Black poplar','Lime','Copper beech','Plane','Willow','Field maple'][seed])
 points=[]
 def limb(p,v,r,level):
  axis=v.normalized()
  if level<3:steps=3
  else:steps=2
  for h in range(steps):
   q=p+v/steps+V((u(-.085,.085),u(-.085,.085),u(-.061,.061)))*v.length
   end=r*(1-.38/steps)
   g.rod('bark',p-(q-p)*.05,q+(q-p)*.06,r,end,n=9 if r>.085 else 5)
   p=q;r=end
   if level<4 and (h>0 or level==3):
    count=(2 if h==steps-1 else 1) if level<3 else 2
    angle=u(0,tau)
    for b in range(count):
     z=u(-.75,.8)
     if seed==4 and level>=2:z-=.78
     a=angle+2.73*b
     v1=(axis*u(.6,1.15)+V((cos(a),sin(a),z))+V((0,0,.27))).normalized()*v.length*u(.52,.79)
     limb(p,v1,r*(.56 if level==0 else .69),level+1)
   if level==4 and h==1:points.append(tuple(p))
 p=V((0,0,-.22))
 for i in range(9):
  v=V((u(-.38,.38),u(-.38,.38),u(.88,1.31)));r=.315-i*.029
  if i==0:g.rod('bark',p-V((0,0,.55)),p+v*1.11,.432,r,11)
  else:g.rod('bark',p-v*.067,p+v*1.095,r+.034,r,11)
  p=p+v
  if i>=2:
   for j in range(2):
    a=(i*2+j)*2.4+u(-.35,.35)
    vv=V((cos(a),sin(a),u(.42,1.07)+i*.06))
    if seed==0:vv.z+=.97
    limb(p,vv.normalized()*u(2.8,4.57),r*.69,1)
 obj=g.done()
 rng=np.random.default_rng(seed+962)
 m=rng.uniform
 data=np.array(points)
 copies=65 if seed!=4 else 62
 p=np.repeat(data,copies,axis=0)
 n=len(p)
 # terminal foliage clouds with correlated twig directions
 xyz=rng.normal(0,1,(n,3));xyz*=np.array([.262,.262,.335 if seed==4 else .218])
 p=p+xyz
 theta=m(0,tau,n);k=m(.064,.154,n)
 axis=np.column_stack([np.cos(theta),np.sin(theta),m(-1.18,.43,n)])*k[:,None]
 cross=np.column_stack([-np.sin(theta),np.cos(theta),m(-.63,.73,n)])*k[:,None]*.56
 if seed==4:axis[:,2]-=.145;cross*=.65
 g=G(CO,obj.name+'   •   leaves')
 matlist=[['leaf4','leaf1','leaf2'],['leaf1','leaf2','leaf3'],['leaf5','leaf4','leaf3'],['leaf2','leaf3','leaf1'],['leaf1','leaf4','leaf2'],['leaf3','leaf6','leaf2']][seed]
 xyz=np.stack([p-axis,p-axis*.24+cross,p+axis,p-axis*.18-cross],axis=1).astype(np.float32).reshape(-1,3)
 me=bpy.data.meshes.new(g.name);me.vertices.add(n*4);me.vertices.foreach_set('co',xyz.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32))
 for name in matlist:me.materials.append(M[name])
 idx=np.repeat(rng.choice([0,1,2],len(data),p=[.65,.26,.09]),copies);idx[::7]=1;me.polygons.foreach_set('material_index',idx.astype(np.int32))
 me.update();ob=bpy.data.objects.new(g.name,me);g.c.objects.link(ob)
 return [obj,ob]
def arbor():
 R=random.Random(193);u=R.uniform
 trees=[specimen(i) for i in range(6)]
 from mathutils.bvhtree import BVHTree
 me=next(o.data for o in bpy.context.scene.objects if o.name.startswith('Cherwell   /   two'))
 ground=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
 def supported(x,y,z):
  for a,b in [(0,0),(.53,0),(-.53,0),(0,.53),(0,-.53)]:
   c=ground.ray_cast((x+a,y+b,.9),(0,0,-1))[0]
   if not c or (c.z<z-.28 or c.z>z+.65):return False
  return True
 def put(x,y,z,h,v):
  if x<-309:return
  dx=(x-B[0])*cos(A)+(y-B[1])*sin(A);dy=-(x-B[0])*sin(A)+(y-B[1])*cos(A)
  if -5.86<dx<165 and abs(dy)<10.33:return
  if -10<x<160 and y<-124 and z< -2 and y<-183:return
  a=u(0,tau);s=h/13;sc=(s*u(.8,1.06),s*u(.71,1.07),s)
  if not supported(x,y,z):
   candidates=((x+r*cos(t*pi/8),y+r*sin(t*pi/8)) for r in (.85,1.72,2.61,4.1,6.4) for t in range(16))
   new=next(((xx,yy) for xx,yy in candidates if supported(xx,yy,z) and not(-4<((xx-B[0])*cos(A)+(yy-B[1])*sin(A))<162 and abs(-(xx-B[0])*sin(A)+(yy-B[1])*cos(A))<10.18)),None)
   if new is None:return
   x,y=new
  for o in trees[v]:inst(o,(x,y,z),a,sc)
 for i,x,y,h in [(1,-44,-79,13),(3,-53,-75,16),(0,-62,-66,12),(4,-33,-92,14),(3,-38,-104,17),(1,-39.6,-110,13),(5,-26.35,-68.12,11.5),(1,-119,18,10),(1,-141,31,10),(3,-133,-6,8),(0,-137,-7,10),(2,-119,-28,13),(3,-112,-25,9),(1,-38,-42,13),(1,-29,-48,12),(0,-24,-43,14),(2,-26,-36,12),(5,-115,-102,11),(1,-103,-85,10),(0,-91,-95,12),(3,-89,-105,12),(2,-92,-126,12),(4,-76,-132,11),(3,-103,-118,12),(1,-112,-144,13),(3,-158,-80,12),(0,-103,-156,11),(1,-80,-150,11),(1,-88,-166,11),(4,-153,-107,15),(2,-139,-144,11),(1,-110,-174,13),(5,-102,-137,10),(1,-81,-115,8),(0,-131,-120,13),(2,-137,-99,9),(3,-147,-124,11),(0,-170,-34,12),(1,-187,-45,13),(1,-70,31,13),(2,-84,24,12),(3,-86,55,14)]:put(x,y,-.11,h,i)
 for i,x,y,h in [(1,6,-85,18),(3,17,-94,20),(2,29,-103,17),(4,-13,-113,18),(1,-2,-116,19),(1,6,-124,19),(0,16,-129,18),(3,27,-143,20),(4,-20,-127,13),(4,-15,-166,16),(2,4,-164,14),(0,33,-154,16),(3,37,-117,16),(1,43,-128,16),(4,85,-127,17),(2,107,-119,15),(1,6,-52,17),(4,6,-37,13),(1,13,-26,15),(5,10,-63,18)]:put(x,y,-3.52,h,i)
 for idx in (46671729,176768213):
  for p,q,L,a in trace(ways[idx][0]):
   for j in range(round(L/9.5)):
    x,y,z=pt(p,a,u(0,L),u(-1,1))
    if (-35<y<100 and x>15 or -130<y<-34 and x>42 or y<-133 and x<21) and x<245:put(x,y,-3.69,u(10,18),R.choice([0,0,1,1,3,4]))
 for x,y in [(-240,-99),(-288,-56),(-266,114),(-200,140),(-57,100),(-117,130),(-410,85),(105,-228),(84,-186),(-229,-146),(-128,-196),(-136,-68)]:
  for i in range(5):put(x+u(-20,20),y+u(-18,18),-.15,u(10,19),R.choice([0,1,3,4,5]))
 for pair in trees:
  for o in pair:bpy.data.objects.remove(o,do_unlink=True)
 # windrows of fallen leaves
 g=G(CO,'Leaf fall   •   along the granite gutters')
 for j in range(280):
  ss=u(-133,215);sign=R.choice([-1,1]);off=u(-.42,.42)
  for k in range(R.randint(8,35)):
   s=ss+R.gauss(0,1.06);f=off+R.gauss(0,.28);x,y,z=street(s,sign*(w(s)+f),(.149 if f>-.11 else .012)+u(0,.004))
   a=u(0,tau);l=u(.034,.084)
   g.face(R.choice(['leaf3','leaf2','leaf6','stems','oak','leaf5']),*[pt((x,y,z),a,b*l,d*l,e*l) for b,d,e in [(-1,0,.04),(-.3,-.6,.04),(.26,-.68,.06),(1,0,.19),(.2,.64,.05),(-.38,.6,.16)]])
 g.done()
