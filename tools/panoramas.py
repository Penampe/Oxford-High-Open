# SPDX-License-Identifier: GPL-3.0-or-later
"""Render twelve credited equirectangular panoramas, east to west.

Run on the complete street, optionally after tools/gallery.py. The optional
arguments court and west restrict the render to subsets for local retakes.
"""
import sys,math,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from grade import point,street
from covered import local
from schools import site
s=bpy.data.scenes['Oxford High Open']
bpy.context.window.scene=s
s.frame_set(1)
s.timeline_markers.clear()
s.render.use_sequencer=False
s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.resolution_x=4096;s.render.resolution_y=2048;s.render.resolution_percentage=100
s.cycles.samples=48;s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.025
s.cycles.denoising_use_gpu=True
try:
 p=bpy.context.preferences.addons['cycles'].preferences
 p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
except Exception:
 s.cycles.device='CPU'
out=root/'proofs/spheres'
out.mkdir(exist_ok=True,parents=True)
cam=s.camera
cam.rotation_mode='XYZ'
cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.shift_x=cam.data.shift_y=0.
s.render.use_stamp=True
s.render.stamp_font_size=18
# All coordinates below are in the horizontal pre-grade frame. Use the
# street elevation once at the camera, leaving the sphere level. Initial
# upward gaze is set by the player, so the horizon remains draggable.
west={'schools','mary','brasenose','saints','market','arcade'}
for name,pos,target in [
 ('bridge',street(-59,-3.35,1.7),(-62,-32)),
 ('schools',site(6.3,15.1,1.76),site(0,-2)),
 ('screen',street(368,-3.1,1.72),(-349.8,89.2)),
 ('quad',(-352.8,99,1.72),(-346.3,131.5)),
 ('univ',street(438,2.8,1.74),(-414.3,70)),
 ('main',(-414.2,39.6,1.81),(-414.3,70)),
 ('mary',street(513,-3.18,1.71),(-534.9,83)),
 ('brasenose',street(604,-3.75,1.75),(-593.1,54.97)),
 ('saints',street(661,-3.31,1.75),(-663,40)),
 ('market',local(45,-12.48,1.66),local(29,0)),
 ('arcade',local(29.86,31.67,1.71),local(29.86,55.62)),
 ('carfax',street(834,1.21,1.77),(-834,-5))]:
 if 'court' in sys.argv and name not in ('screen','quad'):continue
 if 'west' in sys.argv and name not in west:continue
 cam.location=point(pos)
 x,y,z=pos
 cam.rotation_euler=(math.pi/2,0,math.atan2(x-target[0],target[1]-y))
 s.render.filepath=str(out/(name+'.jpg'))
 bpy.ops.render.render(write_still=True)
