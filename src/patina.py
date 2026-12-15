# SPDX-License-Identifier: GPL-3.0-or-later
"""Capture facade profiles from our own meshes. One texel is 25 mm.
Generated maps are packed, linear, and never need external assets.
"""
from kernel import *
import numpy as np

def smear(a,n,axis):
 for _ in range(n):
  a=(np.roll(a,1,axis)+np.roll(a,-1,axis)+a*2)*.25
 return a

def runoff(label,obs,xmin,xmax,height,seed):
 # The college builders share one set of local axes per frontage.
 rate=40
 H,W=height*rate,(xmax-xmin)*rate
 depth=np.zeros((H,W),dtype=np.float32)
 R=np.random.default_rng(seed)
 for ob in obs:
  me=ob.data
  xyz=np.empty((len(me.vertices),3),'f')
  me.vertices.foreach_get('co',xyz.ravel())
  if label=='Schools':
   xyz[:,1]*=-1
   xyz[:,1]-=1.76
  uv=np.stack(((xyz[:,0]-xmin)/(xmax-xmin),xyz[:,2]/height),axis=1)
  idx=np.empty(len(me.loops),'i')
  me.loops.foreach_get('vertex_index',idx)
  lay=me.uv_layers.new(name='Street elevation')
  lay.data.foreach_set('uv',uv[idx].ravel())
  # Bin shallow projecting panels, sills, returns and the buttress caps.
  c=np.empty(len(me.polygons),'i')
  me.polygons.foreach_get('loop_start',c)
  lo=np.minimum.reduceat(xyz[idx],c,axis=0)
  hi=np.maximum.reduceat(xyz[idx],c,axis=0)
  good=(lo[:,1]<.36)&(hi[:,1]-lo[:,1]<.34)&(hi[:,0]-lo[:,0]>.03)&(hi[:,2]-lo[:,2]>.027)
  for (x,y,z),(a,b,d) in zip(lo[good],hi[good]):
   u=depth[max(0,int(z*rate)):max(0,ceil(d*rate)),max(0,int((x-xmin)*rate)):max(0,ceil((a-xmin)*rate))]
   np.maximum(u,.42-y,out=u)
 # Incoming water concentrates at the ends of a drip edge. The underside
 # stays in a rain shadow and accumulates a darker particulate crust.
 step=np.maximum(0,np.diff(depth,axis=0,append=depth[-1:]))
 edge=np.clip((step-.022)*6,0,1)
 ends=np.clip(abs(np.roll(edge,3,1)-np.roll(edge,-3,1)),0,1)
 inlet=smear((edge*(.16+.93*ends)),2,1)
 wet=np.zeros_like(edge);shelter=np.zeros_like(edge)
 streaks=smear(R.uniform(.15,1.45,W),2,0)
 for i in range(H-2,-1,-1):
  old=wet[i+1]
  wet[i]=np.maximum(inlet[i]*streaks,(old*.945+.017*(np.roll(old,1)+np.roll(old,-1)))*np.clip(1-.82*edge[i],0,1))
  shelter[i]=np.maximum(edge[i],shelter[i+1]*.864)
 wet=smear(wet,3,1);shelter=smear(smear(shelter,4,0),3,1)
 def grain(sx,sz):
  return R.uniform(-1,1,(H//sz+1,W//sx+1))[np.arange(H)[:,None]//sz,np.arange(W)[None,:]//sx]
 g=smear(smear(grain(6,8),5,1),8,0)*.42+grain(1,1)*.15
 foot=np.exp(-np.arange(H)[:,None]/(21+smear(R.random(W),23,0)*14))
 # Independently tinted replacements in coursed stone, with staggered joints.
 rows=np.arange(H)[:,None]//12
 cells=R.random((H//12+2,W//31+3))[rows,(np.arange(W)[None,:]+(rows%2)*15)//31]
 lime=smear(smear(np.where(cells>.951,.195,np.where(cells<.072,-.121,0)),1,1),1,0)
 soot=np.clip((.58*shelter+.32*wet+.19*foot)*(1+g),0,.67)
 algae=np.clip(.23*foot*(1+g)+.094*wet,0,.46)
 rgb=np.stack([1-soot-algae+lime,1-soot-.55*algae+lime,1-soot*.93-algae*.74+lime*1.17],axis=2)
 if label=='Univ':rgb*=np.array([1,.979,.95])
 data=np.ones((H,W,4),'f');data[:,:,:3]=np.clip(rgb/1.25,.01,1)
 image=bpy.data.images.new('Rainfall-'+label+'.png',width=W,height=H,alpha=False)
 image.colorspace_settings.name='Non-Color'
 image.pixels.foreach_set(data.ravel())
 image.filepath_raw='//proofs/'+image.name
 image.update();image.pack()
 print('Rainfall',label,W,H,'projection faces',len(obs),'cover',round(float((depth>0).mean()),3),flush=True)
 cache={}
 for ob in obs:
  for i,mat in enumerate(ob.data.materials):
   if mat.name not in ('ashlar','stone','pale','stain','grit','limestone','block'):continue
   if mat.name not in cache:
    new=mat.copy();cache[mat.name]=new;new.name=label+' / '+mat.name+' • runoff'
    t=new.node_tree
    b=t.nodes.get('Principled BSDF')
    prev=b.inputs['Base Color'].links[0].from_socket
    uv=t.nodes.new('ShaderNodeUVMap');uv.uv_map='Street elevation';uv.location=(626,1790)
    tex=t.nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='EXTEND'
    tex.label='Rain shadows • sills • splash zone';tex.location=(863,1790)
    t.links.new(uv.outputs[0],tex.inputs['Vector'])
    mul=t.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE'
    mul.inputs['Scale'].default_value=1.25;mul.location=(1170,1780)
    t.links.new(tex.outputs[0],mul.inputs[0])
    m=t.nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=1;m.location=(1394,1090)
    t.links.new(prev,m.inputs[1]);t.links.new(mul.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],b.inputs['Base Color'])
    b.location=(1680,540);t.nodes.get('Material Output').location=(2070,540)
   ob.data.materials[i]=cache[mat.name]

def age_frontages():
 schools=[ob for ob in bpy.context.scene.objects if ob.name.startswith(('Schools • High Street','Schools • North porch'))]
 assert len(schools)==2
 runoff('Schools',schools,-21,21,20,1882)
 for tag,label,x0,x1,h,seed in [('The Queen','Queens',-36,36,19,1740),('University College','Univ',-61,25,21,1719)]:
  objects=[o for c in bpy.data.collections if c.name.startswith('16 / The High') and tag in c.name for o in c.objects if o.type=='MESH']
  assert len(objects)>3,(tag,len(objects))
  runoff(label,objects,x0,x1,h,seed)
