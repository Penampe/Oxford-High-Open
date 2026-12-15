# SPDX-License-Identifier: GPL-3.0-or-later
"""Render individual sculpture plates in the same light as the route."""
import sys,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from stone_views import plates,pose
s=bpy.data.scenes['Oxford High Open']
bpy.context.window.scene=s
s.timeline_markers.clear()
s.frame_set(1)
ob=bpy.data.objects.new('Study lens',bpy.data.cameras.new('Study lens'))
s.collection.objects.link(ob)
ob.rotation_mode='QUATERNION'
ob.data.clip_start=.03
ob.data.clip_end=1400
s.camera=ob
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    s.cycles.device='GPU' if any(dev.use for dev in p.devices) else 'CPU'
except Exception:s.cycles.device='CPU'
scout='scout' in sys.argv
r=s.render
r.use_sequencer=False
r.use_persistent_data=True
r.use_stamp=True
r.stamp_font_size=10 if scout else 19
r.image_settings.file_format='JPEG'
r.image_settings.quality=97
r.resolution_x=960 if scout else 2560
r.resolution_y=r.resolution_x*9//16
r.resolution_percentage=100
s.cycles.samples=9 if scout else 68
s.cycles.denoising_use_gpu=True
s.cycles.adaptive_threshold=.018
dest=root/'proofs'/('scout' if scout else 'carvings')
dest.mkdir(exist_ok=True,parents=True)
for label,a,b,q,mm in plates():
    ob.location,ob.rotation_quaternion=pose(a,b,q,.5)
    ob.data.lens=mm
    r.filepath=str(dest/(label+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)

