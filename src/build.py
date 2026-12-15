# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rain import *
from bank import *
(base/'proofs').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(1867)
def device(s):
 p=bpy.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='OPTIX';p.refresh_devices()
  for d in p.devices:d.use=d.type=='OPTIX'
  s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
 except: s.cycles.device='CPU'
s=bpy.context.scene;s.name='CHERWELL  |  After the rain';s.render.engine='CYCLES';device(s)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.33
s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.sample_clamp_indirect=4
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.fps=24;s.render.filepath='//proofs/Oxford_'
materials();sky(s)
print('Building site',flush=True)
banks();bridge();highway();precinct()
for name in ['city','extension','arbor','quay','detail','passers','gutter']:
 if (base/'src'/(name+'.py')).exists():getattr(__import__(name),name)()
import district
district.build(s)
c=collection('00   /   Plates   •   cameras')
fog=bpy.data.materials.new('Thames Valley  •  mist');fog.use_nodes=True
tree=fog.node_tree;tree.nodes.remove(tree.nodes.get('Principled BSDF'))
sc=tree.nodes.new('ShaderNodeVolumeScatter');sc.inputs[0].default_value=(.68,.779,.91,1);sc.inputs['Density'].default_value=.00133;sc.inputs['Anisotropy'].default_value=.31
tree.links.new(sc.outputs[0],tree.nodes.get('Material Output').inputs['Volume']);M['fog']=fog
g=G('12   /   Air & lamps','Residual valley mist');g.box('fog',(-380,-10,60),(1350,740,150));vol=g.done();vol.display_type='WIRE'
s.cycles.volume_bounces=0
# Keep lit panes coherent across all triangles of each glazed panel.
from mathutils import Matrix
import numpy as np
for ob in list(s.objects):
 if ob.get('dedicated'):continue
 if ob.type!='MESH' or not ob.data.materials.get('glass') or ob.data.users>1:continue
 me=ob.data;idx=me.materials.find('glass')
 rng=random.Random(ob.name)
 mi=np.empty(len(me.polygons),dtype='i');me.polygons.foreach_get("material_index",mi)
 me.materials.append(M['lamplit']);hot=len(me.materials)-1
 for k in np.nonzero(mi==idx)[0]:
  face=me.polygons[int(k)]
  x,y,z=face.center
  # one seal per opening, quantised at typical storey height
  q=(round(x/2.7),round(y/2.7),round((z-1.7)/3.6))
  if (q[0]*13+q[1]*7+q[2]*17)%19 in (2,8,13):mi[k]=hot
 me.polygons.foreach_set('material_index',mi)
from patina import age_frontages
age_frontages()
import grade
grade.apply_to_site(s)
import stone_views
stone_views.bounced_sky(s)
cameras=[]
def shot(name,p,target,mm,shift=0):
 p=grade.point(p);target=grade.point(target)
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=p
 d.lens=mm;d.clip_end=1500;d.clip_start=.075;d.shift_y=shift
 o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
 cameras.append(o)
# Compose these views solely from the street function and the generated tower.
shot('01  |  Cherwell crossing',street(-72,-2.4,1.76),street(45,5,15),23,.08)
shot('02  |  First light',street(-58,-5.82,1.63),(-72,-30,13.6),33,.018)
shot('03  |  Beneath the bells',street(2,-5.94,1.69),(-71,-27,10.5),20.3,.097)
shot('04  |  College range',street(81,-3.16,1.68),street(129,3.6,6.1),29,.055)
shot('05  |  Danby Gate',(-76.6,-49.6,1.74),(*DANBY[:2],4.39),33)
shot('06  |  Eastgate',street(166,-5.6,1.76),street(232,.4,6.25),32)
shot('07  |  Punts',bridgepoint(17.2,20,-2.69),bridgepoint(-4,11,2.31),23,0)
shot('08  |  West across the Cherwell',(67,-167,119),(-75,-51,0),37)
shot('09  |  From the Plain',street(-110,-3.88,1.72),(-62,-39,14),46)
shot('10  |  The river',(-28.2,-135.5,-3.61),(-15,-91,.26),32)
shot('11  |  The Lodge',street(78,-5.63,1.74),street(99,6.78,3.69),30,.039)
shot('12  |  At the wharf',bridgepoint(13.8,19,-3.15),bridgepoint(-4,10.5,-1.63),29,.0)
shot('13  |  From Rose Lane',street(137,-5.45,1.78),street(78,.6,10.35),28,.067)
shot('14  |  Longwall Street',(-182.7,54,1.72),(-203,36,3.27),25)
s.camera=cameras[0]
for i,o in enumerate(cameras):
 marker=s.timeline_markers.new(o.name,frame=1+i*24);marker.camera=o
s.frame_end=24*len(cameras)
from track import camera_track
walk=camera_track(s,c)
s.frame_set(1)
s.camera=cameras[0]
s.render.use_persistent_data=True
s['Use']='Frames 337–14737 | Magdalen Bridge to Carfax | 10 minutes'
s.render.use_sequencer=False

s.sync_mode='FRAME_DROP'
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=1500;sp.clip_start=.05;sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
   sp.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();sp.region_3d.view_distance=3.5;sp.region_3d.view_location=s.camera.location+sp.region_3d.view_rotation@V((0,0,-3.5));sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12
co=collection('18 / Studies • Colleges to Carfax')
def make(name,p,q,lens,shift):
 p=grade.point(p);q=grade.point(q)
 d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);co.objects.link(ob)
 ob.location=p;ob.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
 d.lens=lens;d.shift_y=shift;d.clip_end=1400
 return ob
views=[
('Queens',street(360,-5.48,1.66),(-349.8,89.2,5.65),19.8,.062),
('Univ',street(454,4.22,1.76),(-402,69.66,6.54),24,.064),
('All Souls',street(477,-4.1,1.68),(-488,84,6.9),22,.061),
('St Mary',street(498,-3.25,1.8),(-535,77,15),21,.114),
('Covered Market',(-699.8,18.9,1.67),(-728,26,4.3),27,.032),
('Carfax',street(831,1.89,1.72),(-835,-4.9,8.3),22,.056),
('The High',street(580,2,1.67),street(490,-2,8.7),44,.032),
('High from above',(-443,-56,128),(-427,85,0),28,0),
('South screen',(-351.05,72.15,1.68),(-349.8,89.2,5.53),17.1,.083),
('Main gate',(-414.74,87.14,1.77),(-414.3,68.65,6.47),16.15,.106),
('Front Quad • north',(-349.5,96.4,1.69),(-346.35,132,9.65),21,.083),
('From the cloister',(-333,119,1.68),(-351,92,6.88),26,.049),
('Main Quad',(-419.7,37,1.72),(-414,63,6.14),22,.051),
('Rain at kerb height',street(397,-3.99,.83),(-355,87,4.51),29,.044)]
camlist=[]
for i,(name,p,q,l,shift) in enumerate(views):
 cam=make(str(i+16)+' | '+name,p,q,l,shift);camlist.append(cam)
 s.timeline_markers.new(cam.name,frame=13+i*24).camera=cam
ed=s.sequence_editor_create()
for j in range(5):
 st=ed.strips.new_sound('Rain • City • Bells',str(base/'Rain.wav'),1,337+2880*j)
 st.frame_final_duration=2880;st.volume=.78
s.render.use_sequencer=True
s.frame_set(1);s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('01 '))
s['Use']='337 to 14737 • 10 min | ambient sound loop | studies 13,37,61,85,109,133,157,181,205,229'
s.name='Oxford High Open'
s['Credits']='Map data © OpenStreetMap contributors • https://www.openstreetmap.org/copyright'
s['Geo']='ODbL 1.0 • https://opendatacommons.org/licenses/odbl/1-0/ • Edited OSM XML and generator included in the source archive'
s['Art']='Oxford High Open contributors • CC BY 4.0 to the extent rights exist and are controlled • https://creativecommons.org/licenses/by/4.0/'
s['Materials']='Poly Haven • CC0 1.0 • see ref/poly-assets.json'
from inputs import design_digest
s['Design SHA256']=design_digest()
s['Project']='Oxford High Open 0.5.0-rc.1 • Magdalen Bridge to Carfax • Oxford High Open contributors'
s['Approach']='Interpretation. The gate scholars, floral panels, porch ornaments and market shops are inventions.'
s['Inspiration']='w1379 • Edinburgh Through the Lens • https://github.com/w1379/Edinburgh-Through-the-Lens • Oxford prompt adapted with permission'
s['Topography']='© Environment Agency copyright and/or database right 2022. All rights reserved. • Open Government Licence v3.0'
s['Origin']='51.752000, -1.246000 | East, North, Up in metres'
for filename in ('NOTICE.md','LICENSE','README.md','ref/poly-assets.json','docs/elevation.md','docs/prompt.md'):
 t=bpy.data.texts.new(Path(filename).name)
 t.from_string((base/filename).read_text('utf-8'))
t=bpy.data.texts.new('00 - Credits')
t.from_string(bpy.data.texts['NOTICE.md'].as_string())
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='TEXT_EDITOR':ar.spaces.active.text=t
s.render.use_stamp_filename=False
s.render.use_stamp_date=False
s.render.use_stamp_note=True
s.render.stamp_note_text='© OpenStreetMap contributors | openstreetmap.org/copyright | © Environment Agency copyright and/or database right 2022. All rights reserved.'
s.render.stamp_background=(.002,.003,.004,.98)
s.render.stamp_foreground=(1,1,1,1)
s.render.use_stamp_labels=False
s.render.use_stamp_sequencer_strip=False
s.render.stamp_font_size=15
for key in ('time','scene','camera','lens','frame','render_time','marker','frame_range','memory','hostname','strip'):
 if hasattr(s.render,'use_stamp_'+key):setattr(s.render,'use_stamp_'+key,False)
s.render.use_stamp=True
s.render.filepath='//proofs/Oxford_'
from cut import edit
cut=edit(s,walk,base)
from thresholds import entrances
entrances(s)
from west import sequence
sequence(s)
stone_views.sequence(s)
from editions import SAMPLES,THRESHOLD
for scene in bpy.data.scenes:
 if scene.name==s.name:continue
 scene.cycles.samples=SAMPLES
 scene.cycles.use_adaptive_sampling=True
 scene.cycles.adaptive_threshold=THRESHOLD
 scene.cycles.use_animated_seed=False
 scene.cycles.seed=0
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
out=base/'Oxford-Open.blend'
if out.exists() and 'replace' not in sys.argv:raise FileExistsError('Use a fresh directory, or pass -- replace after making a backup')
bpy.ops.file.pack_all()
for im in bpy.data.images:
 if im.source=='FILE' and im.packed_file:
  if not im.name.startswith('Rainfall-'):im.filepath_raw='//ref/'+Path(im.filepath).name
for a in bpy.data.sounds:
 if a.packed_file:a.filepath='//proofs/Market.wav' if a.name=='Market.wav' else '//Rain.wav'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False,relative_remap=False)
print('Built',len(s.objects),'objects',len(bpy.data.cameras),'cameras')
