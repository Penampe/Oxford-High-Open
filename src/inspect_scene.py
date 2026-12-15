# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
import sys,bpy,json,math
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import grade
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
root=Path(__file__).resolve().parent.parent
(root/'proofs').mkdir(exist_ok=True)
print('SCENE',len(s.objects),'objects',len(bpy.data.meshes),'meshes',sum(len(me.polygons) for me in bpy.data.meshes),'faces',len(bpy.data.cameras),'cameras')
print('Water:',[o.name for o in s.objects if o.type=='MESH' and 'Cherwell   /   two' in o.name])
water=next(o for o in s.objects if o.name.startswith('Cherwell   /   two'))
bvh=BVHTree.FromPolygons([v.co for v in water.data.vertices],[p.vertices[:] for p in water.data.polygons])
apron=next(o for o in s.objects if o.name.startswith('High Street • rising ground'))
apron_bvh=BVHTree.FromPolygons([v.co for v in apron.data.vertices],[p.vertices[:] for p in apron.data.polygons])
floating=[]
for o in bpy.data.collections['10   /   Riparian woodland   •   autumn'].objects:
 if 'leaves' in o.name or 'Leaf fall' in o.name:continue
 x,y,z=o.location
 hits=[t.ray_cast((x,y,12),(0,0,-1))[0] for t in (bvh,apron_bvh)]
 contact=max((h for h in hits if h is not None),key=lambda v:v.z,default=None)
 if contact and contact.z<z-.65: floating.append([o.name,*(round(i,2) for i in (x,y,z,contact.z))])
print('UNSUPPORTED',len(floating),floating[:25])
assert all(cam.data.clip_end>600 for cam in s.objects if cam.type=='CAMERA')
report={'objects':len(s.objects),'meshes':len(bpy.data.meshes),'faces':sum(len(me.polygons) for me in bpy.data.meshes),'materials':len(bpy.data.materials),'unpacked':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'packed':[i.name for i in bpy.data.images if i.packed_file],'trees_to_check':floating,'photos':[]}
print('TEX',len(report['packed']),report['unpacked'][:4])
for i in range(14):
 s.frame_set(1+i*24)
 ob=s.camera;target=ob.matrix_world.to_3x3()@V((0,0,-1))
 assert ob.name.startswith(str(i+1).zfill(2))
 report['photos'].append({'name':ob.name,'frame':s.frame_current,'position':[round(v,3) for v in ob.location],'dir':[round(v,3) for v in target],'lens':round(ob.data.lens,2)})
for i in range(14):
 s.frame_set(13+i*24)
 ob=s.camera;target=ob.matrix_world.to_3x3()@V((0,0,-1))
 assert ob.name.startswith(str(16+i))
 report['photos'].append({'name':ob.name,'frame':s.frame_current,'position':[round(v,3) for v in ob.location],'dir':[round(v,3) for v in target],'lens':round(ob.data.lens,2)})
path=[];dg=bpy.context.evaluated_depsgraph_get();problems=[];gaze=[]
for f in range(337,14738,8):
 s.frame_set(f);cam=s.camera;assert cam.name.startswith('15')
 p=cam.location.copy();q=cam.matrix_world.to_3x3()@V((0,0,-1))
 path.append(tuple(round(a,3) for a in p))
 gaze.append(q)
 # Test clear horizontal radius at eye level and support underneath.
 hit,v,_,_,obj,_=s.ray_cast(dg,p,(0,0,-1),distance=2.12)
 if not hit or abs(v.z-grade.lift(v.x))>.195:problems.append((f,'ground',obj.name if obj else '-'))
 for dr in [q,(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]:
  hit,v,_,_,obj,_=s.ray_cast(dg,p,dr,distance=.7)
  if hit:problems.append((f,'clearance',obj.name))
report['route']=path;report['issues']=problems;report['length']=round(sum(math.dist(x,y) for x,y in zip(path,path[1:])),2)
print('PATH',report['length'],len(path),'problems',len(problems),problems[:7])
speed=[math.dist(u,v)*3 for u,v in zip(path,path[1:])]
omega=[math.degrees(u.angle(v))*3 for u,v in zip(gaze,gaze[1:])]
report['speed_range_mps']=[round(min(speed),3),round(max(speed),3)]
report['maximum_pan_deg_sec']=round(max(omega),3)
print('Speed',report['speed_range_mps'],'Peak pan',report['maximum_pan_deg_sec'],'at',337+omega.index(max(omega))*8)
print('LAST FRAME',s.frame_end,'seq',s.render.fps)
# Sample straight lines through the open arches, at shoulder height.
report['gates']={}
for name,origin,a in [('Queens',(-349.8,89.2),-.08),('Univ',(-414.3,69.6),math.pi+.017)]:
 issues=[];hs=[]
 for y in np.arange(-4,22.01,.25):
  x=0.
  xx=origin[0]+x*math.cos(a)-y*math.sin(a)
  yy=origin[1]+x*math.sin(a)+y*math.cos(a)
  h=grade.lift(xx)
  ok,loc,_,_,o,_=s.ray_cast(dg,(xx,yy,h+1.64),(0,0,-1),distance=2.)
  if not ok or loc.z>h+.88:issues.append((y, 'support',o.name if o else '-'))
  hs.append(loc.z-h)
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   ok,loc,_,_,o,_=s.ray_cast(dg,(xx,yy,h+1.5),(dx,dy,0),distance=.38)
   if ok:issues.append((y,'obstacle',o.name))
 report['gates'][name]=issues
 print('Gate',name,len(issues),issues[:3],'step range',min(hs),max(hs),'max jump',max(abs(np.diff(hs))))
print('Scenes',[(sc.name,sc.frame_end,sc.render.fps,sc.camera.name) for sc in bpy.data.scenes])
film=bpy.data.scenes['02 • High Street | 32 fps']
bpy.context.window.scene=film
print('Embedded sound',[(snd.name,snd.filepath,bool(snd.packed_file)) for snd in bpy.data.sounds])
print('Film audio',[(st.frame_start,st.frame_final_end) for st in film.sequence_editor.strips])
print('Walk audio',[(st.frame_start,st.frame_final_end) for st in s.sequence_editor.strips])
coords=[];views=[]
for f in range(1,film.frame_end+1):
 film.frame_set(f)
 coords.append(tuple(film.camera.location));views.append(tuple(film.camera.rotation_quaternion.normalized()@V((0,0,-1))))
from cut import measure
stats=measure(np.array(coords),np.array(views),np.arange(len(coords))/32)
report['cut']={'frames':film.frame_end,'measured':stats}
print('Cut',stats,'start',coords[0],'final',coords[-1])
gates=bpy.data.scenes['03 • Through the gates | 32 fps']
bpy.context.window.scene=gates
assert gates.frame_end==896 and gates.render.fps==32
checks=[];dg=bpy.context.evaluated_depsgraph_get()
for i in range(1,897):
 gates.frame_set(i)
 cam=gates.camera
 assert cam.name.startswith('South screen' if i<449 else 'Main Quad')
 p=cam.location.copy()
 for dr in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
  hit,v,_,_,obj,_=gates.ray_cast(dg,p,dr,distance=.36)
  if hit:checks.append((i,obj.name))
 hit,v,_,_,obj,_=gates.ray_cast(dg,p,(0,0,-1),distance=2.25)
 if not hit or not 1.25<p.z-v.z<1.95:checks.append((i,'floor'))
report['gate_camera_issues']=checks
print('Gate camera issues',len(checks),checks[:4])
if 'verify' in sys.argv:assert not checks
west=bpy.data.scenes['05 • The High | School to market']
bpy.context.window.scene=west
assert west.render.fps==32 and west.frame_end==1536 and len(west.timeline_markers)==12
assert west.sequence_editor.strips[0].frame_final_end==1537
dg=bpy.context.evaluated_depsgraph_get()
checks=[]
for frame in range(1,1537):
 west.frame_set(frame)
 cam=west.camera
 assert cam.name.startswith(f'{1+(frame-1)//128:02d} | ')
 p=cam.location.copy()
 forward=cam.matrix_world.to_3x3()@V((0,0,-1))
 for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),forward]:
  hit,v,_,_,obj,_=west.ray_cast(dg,p,d,distance=.34)
  if hit:checks.append((frame,obj.name))
 hit,v,_,_,obj,_=west.ray_cast(dg,p,(0,0,-1),distance=2.25)
 if not hit or not 1.18<p.z-v.z<2.12:checks.append((frame,'floor',round(p.z-v.z,3)))
report['west_camera_issues']=checks
print('School to market camera issues',len(checks),checks[:8])
if 'verify' in sys.argv:assert not checks
detail=bpy.data.scenes['06 • Stone carving | 32 fps']
bpy.context.window.scene=detail
assert detail.render.fps==32 and detail.frame_end==1024
assert detail.sequence_editor.strips[0].frame_final_end==1025
assert len(detail.timeline_markers)==8
dg=bpy.context.evaluated_depsgraph_get()
checks=[];aims=[]
for frame in range(1,1025):
 detail.frame_set(frame)
 cam=detail.camera
 assert cam.name.startswith(f'{1+(frame-1)//128:02d} • Stone')
 p=cam.location.copy()
 forward=cam.matrix_world.to_3x3()@V((0,0,-1))
 for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),forward]:
  hit,v,_,_,obj,_=detail.ray_cast(dg,p,d,distance=.21)
  if hit:checks.append((frame,obj.name))
 if frame%128==65:
  hit,v,_,_,obj,_=detail.ray_cast(dg,p,forward,distance=25)
  aims.append(obj.name if hit else None)
report['stone_camera_issues']=checks
report['stone_sightlines']=aims
print('Carving studies',len(checks),checks[:3],aims)
if 'verify' in sys.argv:assert not checks and all(aims)
audit_path=root/('proofs/local-audit.json' if (root/'MEDIA-SHA256SUMS').exists() else 'proofs/audit.json')
audit_path.write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
if 'verify' in sys.argv:assert not report['unpacked'] and not problems and len(report['packed'])>=25


if 'verify' in sys.argv:
 import hashlib
 files={Path(f['path']).name:f['sha256'] for a in json.loads((root/'ref/poly-assets.json').read_text('utf8'))['assets'] for f in a['files']}
 images={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
 for name in ['Rainfall-Queens.png','Rainfall-Univ.png','Rainfall-Schools.png']:
  im=bpy.data.images[name]
  assert im.packed_file and im.colorspace_settings.name=='Non-Color' and im.size[0]>=(1680 if 'Schools' in name else 2800)
  del images[name]
 assert images==files and len(files)==27
 short=bpy.data.scenes.get('04 • After Rain | 1080p')
 expected=['Rain.wav','proofs/Market.wav']+(['proofs/Foley.wav'] if short else [])
 assert len(bpy.data.sounds)==len(expected)
 for rel in expected:
  snd=bpy.data.sounds[Path(rel).name]
  assert snd.packed_file and hashlib.sha256(snd.packed_file.data).digest()==hashlib.sha256((root/rel).read_bytes()).digest()
 if short:
  bpy.context.window.scene=short
  assert short.render.fps==32 and short.frame_end==1536 and short.render.resolution_x==1920
  assert short.sequence_editor.strips[0].frame_final_end==1537
  rider=short.objects['Cyclist | 4.30 m per second']
  assert rider.name not in s.objects
  for f in [1,256,257,350,512,513,768,769,1024,1025,1280,1281,1536]:
   short.frame_set(f)
   assert short.camera.name.startswith('%02d '%(1+(f-1)//256))
  print('Six full-HD shots and stereo track verified')
 assert {t.name for t in bpy.data.texts}=={'00 - Credits','LICENSE','README.md','NOTICE.md','poly-assets.json','elevation.md','prompt.md'}
 assert not any(t.use_module or t.filepath for t in bpy.data.texts)
 assert all(f.filepath=='<builtin>' and not f.packed_file for f in bpy.data.fonts)
 assert not bpy.data.movieclips and not bpy.data.cache_files and not bpy.data.volumes
 for datablock in bpy.data.all_ids:
  driver=getattr(datablock,'animation_data',None)
  assert not (driver and len(driver.drivers)),datablock.name
 for asset in list(bpy.data.sounds)+list(bpy.data.images):
  resource_name=asset.filepath.replace(chr(92),'/')
  assert resource_name.startswith('//') and '..' not in resource_name.split('/'),resource_name
  assert asset.packed_file and len(asset.packed_file.data)>0,asset.name
 for sc in bpy.data.scenes:
  if sc.sequence_editor:
   assert all(q.type=='SOUND' and q.sound.packed_file for q in sc.sequence_editor.strips)
  assert sc.render.filepath.startswith('//') and '..' not in sc.render.filepath
 print('Embedded texts, linked content, built-in lettering, drivers and sound strips verified')
 assert not bpy.data.libraries
 assert bpy.data.texts['00 - Credits'].as_string()==bpy.data.texts['NOTICE.md'].as_string()
 for marker in ('Bodley • Reader and codex','Bodley • Dial maker','Bodley • Oxlip',
                'Porch • Wheat and rosettes west','Porch • Wheat and rosettes east','Avenue 3 •'):
  assert any(marker in ob.name and ob.type=='MESH' and len(ob.data.polygons)>100 for ob in s.objects),marker
 assert not any(any(bad in ob.name.casefold() for bad in ['bishop','angel attendant','winged capitals'])
                for ob in bpy.data.objects)
 from inputs import design_digest
 expected_digest=design_digest()
 print('Design inputs',expected_digest)
 for scene in bpy.data.scenes:
  assert scene['Design SHA256']==expected_digest
  assert 'w1379' in scene['Inspiration'] and 'Environment Agency' in scene['Topography']
  assert scene.render.resolution_x==1920 and scene.render.resolution_y==1080
  assert scene.render.use_stamp and 'openstreetmap.org/copyright' in scene.render.stamp_note_text
  assert not scene.render.use_stamp_filename
 for rel in ['NOTICE.md','LICENSE','README.md','ref/poly-assets.json','docs/elevation.md','docs/prompt.md']:
  assert bpy.data.texts[Path(rel).name].as_string().rstrip()==(root/rel).read_text('utf8').rstrip(),rel
 assert len(report['photos'])==28 and not floating
 assert not any(report['gates'].values())
 assert len(coords)>4200 and 919<stats[0]<921 and stats[2]<8 and stats[3]<11
 assert math.dist(coords[0],path[0])<.003 and math.dist(coords[-1],path[-1])<.003
 assert film.render.fps==32 and film.sequence_editor.strips[0].frame_final_end>film.frame_end
 print('Embedded content verified')


