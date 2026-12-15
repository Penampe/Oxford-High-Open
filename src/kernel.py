# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
import bpy,math,random
from math import *
from mathutils import Vector as V
from survey import *
M={}
col={}
def collection(n):
 if n not in col:
  c=col[n]=bpy.data.collections.new(n)
  bpy.context.scene.collection.children.link(c)
 return col[n]
def rot(p,a):return (cos(a)*p[0]-sin(a)*p[1],sin(a)*p[0]+cos(a)*p[1])
def pt(o,a,x,y,z=0):
 u,v=rot((x,y),a);return (o[0]+u,o[1]+v,z+(o[2] if len(o)>2 else 0))
def xy(p):return p[:2]
def line(p,q):return (math.dist(xy(p),xy(q)),atan2(q[1]-p[1],q[0]-p[0]))
class G:
 def __init__(self,c,name='Model',o=(0,0,0),a=0,b=0):
  self.c=collection(c) if isinstance(c,str) else c
  self.o=(*o[:2],o[2] if len(o)>2 else 0); self.a=a;self.b=b;self.name=name
  self.objects=[]; self.clear()
 def clear(self):
  self.v=[];self.f=[];self.mat={};self.mi=[];self.smooth=[]
 def part(self,name):
  self.done();self.name=name
 def done(self):
  if not self.f:return
  me=bpy.data.meshes.new(self.name)
  me.from_pydata(self.v,[],self.f)
  for m in self.mat:
   if m not in M: print('MISSING MAT',m,flush=True)
   me.materials.append(M.get(m,M['stone']))
  me.polygons.foreach_set('material_index',self.mi)
  me.polygons.foreach_set('use_smooth',self.smooth)
  me.update()
  obj=bpy.data.objects.new(self.name,me);self.c.objects.link(obj);obj.location=self.o;obj.rotation_euler.z=self.a;self.objects.append(obj)
  if self.b:
   md=obj.modifiers.new('Worn arrises','BEVEL');md.width=self.b;md.segments=2;md.limit_method='ANGLE';md.angle_limit=.73;md.use_clamp_overlap=False;md.harden_normals=True
  self.clear();return obj
 def mesh(self,m,v,f,smo=False):
  k=len(self.v);self.v.extend(v);mi=self.mat.setdefault(m,len(self.mat))
  for face in f:
   self.f.append(tuple(i+k for i in face));self.mi.append(mi);self.smooth.append(smo)
 def face(self,m,*v): self.mesh(m,v,[range(len(v))])
 def box(self,m,p,s,angle=0):
  x,y,z=p;w,d,h=[v*.5 for v in s];c=cos(angle);a=sin(angle)
  self.mesh(m,[(x+u*c-v*a,y+u*a+v*c,z+t) for t in (-h,h) for u,v in ((-w,-d),(w,-d),(w,d),(-w,d))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def rod(self,m,p1,p2,r1,r2=None,n=8):
  p=V(p1);q=V(p2);T=(q-p).normalized()
  if T.length<.5:return
  u=T.orthogonal().normalized();v=T.cross(u);rr=r2 if r2 is not None else r1
  fan=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
  self.mesh(m,[tuple(c+t*r) for c,r in ((p,r1),(q,rr)) for t in fan],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
 def post(self,m,x,y,profile,n=12):
  self.mesh(m,[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in profile for t in range(n)],[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(profile)-1) for j in range(n)],True)
 def block(self,m,p,q,w,h):
  l,a=line(p,q); self.box(m,tuple((i+j)*.5 for i,j in zip(p,q)),(l,w,h),a)
 def text(self,m,body,p,size,angle=0):
  cu=bpy.data.curves.new(body,'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.001;cu.materials.append(M[m])
  ob=bpy.data.objects.new(body,cu);self.c.objects.link(ob);ob.location=pt(self.o,self.a,*p);ob.rotation_euler=(pi/2,0,self.a+angle)
def place(c,name,fn,o=(0,0,0),a=0,*args):
 g=G(c,name,o,a);fn(g,*args);g.done();return g.objects
def inst(o,p,a=0,scale=(1,1,1),c=None):
 ob=bpy.data.objects.new(o.name.split('.')[0],o.data);(c or o.users_collection[0]).objects.link(ob);ob.location=p;ob.rotation_euler.z=a;ob.scale=scale;return ob
def trace(ps):
 for p,q in zip(ps,ps[1:]):
  l,a=line(p,q)
  if l>.02:yield p,q,l,a
