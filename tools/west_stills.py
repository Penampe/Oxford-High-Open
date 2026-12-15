# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the western gallery and optional UHD prints. No .blend changes are saved."""
from pathlib import Path
import sys, bpy
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from grade import point, street
from covered import local
from schools import site

s=bpy.data.scenes['05 • The High | School to market']
bpy.context.window.scene=s
r=s.render
r.use_sequencer=False
r.use_stamp=True
r.use_persistent_data=True
r.resolution_percentage=100
r.image_settings.file_format='JPEG'
r.image_settings.quality=96
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    s.cycles.device='GPU' if any(dev.use for dev in p.devices) else 'CPU'
except Exception:
    s.cycles.device='CPU'
s.cycles.denoising_use_gpu=True
s.cycles.use_denoising=True

def size(w,quality):
    r.resolution_x=w
    r.resolution_y=w*9//16
    r.stamp_font_size=16 if w<3000 else 25
    s.cycles.samples=quality
    s.cycles.adaptive_threshold=.019

def save(folder,key):
    dest=root/'proofs'/folder
    dest.mkdir(exist_ok=True,parents=True)
    r.filepath=str(dest/(key+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)

if 'prints' not in sys.argv:
    size(1920,64)
    for i,key in enumerate('schools quad mary porch oriel brasenose gate lincoln market avenue arcade clock'.split()):
        s.frame_set(1+128*i+64)
        save('landmarks',key)
    # Alternative sight lines for the two most foreshortened frontages.
    cam=s.camera.copy()
    cam.data=s.camera.data.copy()
    cam.animation_data_clear()
    s.collection.objects.link(cam)
    s.timeline_markers.clear()
    s.camera=cam
    def look(key,at,target,lens,shift):
        cam.location=V(point(at))
        cam.rotation_quaternion=(V(point(target))-cam.location).to_track_quat('-Z','Y')
        cam.data.lens=lens
        cam.data.shift_y=shift
        save('landmarks',key)
    look('library',street(683,-4,1.77),(-661.5,40.2,7.19),17,.09)
    look('parade',local(31.5,-13.1,1.70),local(31,0,4.75),18,.037)
    look('schools-front',site(1.1,15,1.77),site(0,-2,6.2),17.7,.055)
else:
    size(3840,84)
    r.image_settings.quality=98
    for frame,name in [(56,'Examination-Schools'),(355,'St-Mary'),(698,'Brasenose'),(975,'All-Saints'),(1083,'New-Parade'),(1346,'Covered-Market')]:
        s.frame_set(frame)
        save('prints',name)
