# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate credited stills from the open scene. Writes to proofs/gallery."""
import bpy,sys
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'proofs/gallery'
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
assert s.name=='Oxford High Open'
s.render.use_sequencer=False
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=97
s.render.stamp_note_text='© OpenStreetMap contributors | openstreetmap.org/copyright | © Environment Agency copyright and/or database right 2022. All rights reserved.'
s.render.stamp_foreground=(1,1,1,1)
s.render.stamp_background=(.002,.003,.004,.98)
s.render.use_stamp_labels=False
s.render.use_stamp_sequencer_strip=False
s.render.use_stamp_filename=False
s.render.use_stamp_date=False
s.render.use_stamp=True
s.render.stamp_font_size=16
s.cycles.samples=64
s.cycles.adaptive_threshold=.021
s.cycles.denoising_use_gpu=True
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for d in p.devices:
        d.use=d.type=='OPTIX'
    s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
except Exception:
    s.cycles.device='CPU'
views=[(37,'univ'),(13,'queens'),(253,'court'),(277,'cloister'),(301,'main'),(325,'kerb'),(1,'bridge'),(133,'carfax'),(205,'screen'),(229,'entrance'),(181,'aerial'),(85,'mary')]
if 'court' in sys.argv:views=[(i,name) for i,name in views if i in (13,181,205,253,277,325)]
if 'edition' in sys.argv:views=[(i,name) for i,name in views if name!='mary']
s.render.use_persistent_data=True
if 'exhibition' in sys.argv:
    out=out.parent/'prints'
    out.mkdir(exist_ok=True)
    views=[(325,'The-High'),(37,'University-College'),(1,'Magdalen-Bridge'),(253,'Front-Quad'),(13,'Queens-College')]
    s.render.resolution_x=3840
    s.render.resolution_y=2160
    s.render.stamp_font_size=25
    s.render.image_settings.quality=98
    s.cycles.samples=84
    s.cycles.adaptive_threshold=.019
    s.cycles.denoising_use_gpu=True
if 'test' in sys.argv:
    s.cycles.samples=12
    s.render.resolution_percentage=66
    s.render.stamp_font_size=11
    views+=[(7100,'sweep'),(7865,'opposite'),(9988,'west'),(14366,'finish')]
for frame,view in views:
    s.frame_set(frame)
    s.render.filepath=str(out/(view+'.jpg'))
    bpy.ops.render.render(write_still=True)
