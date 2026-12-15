# SPDX-License-Identifier: GPL-3.0-or-later
"""Read back the encoded files through Blender, including the audio stream."""
from pathlib import Path
import bpy,sys,wave,numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'proofs/playback'
out.mkdir(parents=True,exist_ok=True)
name,frames=sys.argv[-2],int(sys.argv[-1])
file=root/(name+'.mp4')
s=bpy.context.scene
r=s.render
r.fps=32;r.fps_base=1
w,h=(1920,1080)
r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
s.frame_start=1;s.frame_end=frames
s.view_settings.view_transform='Standard'
r.use_sequencer=True
r.image_settings.file_format='JPEG';r.image_settings.quality=95
e=s.sequence_editor_create()
v=e.strips.new_movie(name,str(file),2,1)
a=e.strips.new_sound('Audio',str(file),1,1)
print('Movie',name,v.frame_duration,v.fps,v.elements[0].orig_width,v.elements[0].orig_height,'Sound',a.frame_duration)
assert v.frame_duration==frames and abs(v.fps-32)<.001
assert v.elements[0].orig_width==w and v.elements[0].orig_height==h
assert abs(a.frame_duration-frames)<=2
for n in sorted({1,frames//4,frames//2,3*frames//4,frames-1}):
 s.frame_set(n)
 r.filepath=str(out/f'{name}-{n}.jpg')
 bpy.ops.render.render(write_still=True)
p=out/f'{name}.wav'
bpy.ops.sound.mixdown(filepath=str(p),container='WAV',codec='PCM',format='S16',split_channels=False)
with wave.open(str(p)) as f:
 assert f.getnchannels()==2
 hz=f.getframerate()
 pcm=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape((-1,2))/32768.
 sec=len(pcm)/hz
 rms=np.sqrt((pcm**2).mean(0))
 print('Readback',sec,'s',hz,'Hz',rms,'peak',abs(pcm).max())
 assert abs(sec-frames/32)<.08 and min(rms)>.004 and abs(pcm).max()<.99995
 if sec>=2:
  bins=np.sqrt(np.mean(pcm[:int(sec)*hz].reshape(-1,hz,2)**2,axis=(1,2)))
  print('Quietest second RMS',bins.min())
  assert bins.min()>.0001
