# SPDX-License-Identifier: GPL-3.0-or-later
"""Render native frames and the scene's stereo mix. Assemble with tools/encode.py.

Example: blender -b After-Rain-work.blend -P src/preview.py -- frames stone
Add sample for a separate 12-frame quick test, or span=65-128 for a section.
"""
import bpy,sys,hashlib,json,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from editions import FILMS,WIDTH,HEIGHT,FPS,SAMPLES,THRESHOLD,CREDITS,folder,validate

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if any(x not in {*FILMS,'sample','frames'} and not x.startswith('span=') for x in args):
    raise ValueError('Expected frames [high|west|stone|gates|short] [sample] [span=first-last]. To encode, use tools/encode.py.')
selection=[k for k in args if k in FILMS] or ['high']
if len(selection)!=1:raise ValueError(selection)
key=selection[0]
name,stem,title,count=FILMS[key]
sample='sample' in args
s=bpy.data.scenes[name]
bpy.context.window.scene=s
r=s.render
if s.frame_start!=1 or s.frame_end!=count or r.fps!=FPS or r.fps_base!=1:
    raise ValueError('Unexpected timeline')
n=12 if sample else count
size=[960,540] if sample else [WIDTH,HEIGHT]
s.frame_end=n;s.frame_set(1)
r.resolution_x,r.resolution_y=size
r.resolution_percentage=100
r.use_persistent_data=True
r.use_sequencer=True
r.ffmpeg.audio_channels='STEREO'
r.ffmpeg.audio_mixrate=48000
r.use_file_extension=True
r.image_settings.media_type='IMAGE'
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=16
# Credits accompany the intermediates. encode.py burns them into every film.
r.use_stamp=False
r.use_stamp_filename=False
r.use_overwrite=False
r.use_placeholder=False
s.cycles.device='CPU'
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in p.devices):s.cycles.device='GPU'
except (KeyError,TypeError,RuntimeError,AttributeError):
    pass
s.cycles.samples=8 if sample else SAMPLES
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=s.cycles.device=='GPU'
s.cycles.use_animated_seed=False
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.06 if sample else THRESHOLD
s.cycles.seed=0
dest=folder(key,sample)
dest.mkdir(parents=True,exist_ok=True)
def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
metadata=dict(key=key,title=title,fps=FPS,size=size,count=n,samples=s.cycles.samples,
              blender=bpy.app.version_string,device=s.cycles.device,credits=CREDITS,
              blend=digest(bpy.data.filepath),exporter=digest(__file__),
              settings=digest(Path(__file__).with_name('editions.py')))
log=dest/'capture.json'
description=json.dumps(metadata,indent=2,ensure_ascii=False)+'\n'
if log.exists():
    if log.read_text('utf8')!=description:raise ValueError(f'Different source or settings. Keep this take separately: {dest}')
elif any(dest.iterdir()):raise ValueError(f'Unidentified files in {dest}')
else:log.write_text(description,encoding='utf8')
print('CAPTURE',key,n,size,s.cycles.device,s.cycles.samples,flush=True)

wav=dest/'mix.wav'
if not wav.is_file():
    temp=dest/'mix.new.wav'
    result=bpy.ops.sound.mixdown(filepath=str(temp),container='WAV',codec='PCM',format='S16',split_channels=False)
    if 'FINISHED' not in result:raise RuntimeError('Audio mix failed')
    temp.replace(wav)
# Blender can return a partial final audio block. The print trims this tail.
with wave.open(str(wav)) as f:
    print('AUDIO',f.getparams(),flush=True)
    if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(48000,2,2) or abs(f.getnframes()-n*1500)>2048:
        raise ValueError('Check the audio mix')
r.use_sequencer=False
r.filepath=str(dest/'High_####')
spans=[tuple(map(int,x[5:].split('-'))) for x in args if x.startswith('span=')] or [(1,n)]
for a,b in spans:
    if not 1<=a<=b<=n:raise ValueError((a,b))
    for frame in range(a,b+1):
        path=dest/f'High_{frame:04d}.png'
        if path.exists():validate(path,size)
    # A shutter is needed only in the second shot of After Rain.
    cuts=[(1,256,False),(257,512,True),(513,n,False)] if key=='short' else [(1,n,False)]
    for low,high,blur in cuts:
        start,end=max(a,low),min(high,b)
        if start>end:continue
        r.use_motion_blur=blur
        if blur:r.motion_blur_shutter=.38
        s.frame_start=1;s.frame_end=end;s.frame_start=start;s.frame_set(start)
        result=bpy.ops.render.render(animation=True,scene=s.name)
        if 'FINISHED' not in result:raise RuntimeError(result)
        for frame in range(start,end+1):validate(dest/f'High_{frame:04d}.png',size)
        print('CHECKED',key,start,end,flush=True)

