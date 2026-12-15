# SPDX-License-Identifier: GPL-3.0-or-later
"""Print the native Blender sequence with sound and visible attribution.

Needs an independent FFmpeg installation with libx264, AAC and drawtext.
Only system-rendered glyphs are used. This tool does not bundle fonts or
executables. Run with ordinary Python 3.11+ and assertions enabled.
"""
from pathlib import Path
import argparse, json, shutil, subprocess, sys, wave
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from editions import FILMS,WIDTH,HEIGHT,FPS,CREDITS,ROOT,folder,validate
from stream_audit import check

def find_font(given):
    if given:
        candidates=[given]
    else:
        candidates=[Path(p) for p in (
            'C:/Windows/Fonts/arial.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf',
            '/System/Library/Fonts/Supplemental/Arial.ttf',
            '/Library/Fonts/Arial.ttf')]
    for p in candidates:
        if p.is_file():
            p=p.resolve()
            if any(c in p.name for c in "':,;[]\\%"):raise ValueError('Use a plain font filename')
            return p
    raise FileNotFoundError('Pass --font with a local font path')

def credits(font,title,n,scale):
    # A transparent lower panel eases in over the uninterrupted last shot.
    # This layer has the same rate as the sequence. No fps conversion filter.
    width,h=WIDTH//scale,218//scale
    start=max(0,n-7*FPS)
    def label(text,y,size,color):
        if any(c in text for c in "':;\\%"):raise ValueError(text)
        return (f"drawtext=fontfile='{font.name}':text='{text}':expansion=none:"
                f"fontcolor={color}:fontsize={size//scale}:x={88//scale}:y={y//scale}")
    filters=[
        f'color=0x0b191f@0.91:s={width}x{h}:r={FPS}', 'format=rgba',
        f'drawbox=x={64//scale}:y={27//scale}:w={4//scale}:h={164//scale}:color=0xecc389:t=fill',
        label(title,26,34,'0xffdfaf'),
        label('AI-assisted   /   Blender Cycles   /   32 fps',36,20,'0xffdfaf').replace(
            f':x={88//scale}:',f':x=w-tw-{80//scale}:'),
        *[label(t,83+36*i,22,'0xf3f5ee') for i,t in enumerate(CREDITS)],
        f'fade=t=in:s={start}:n={min(n//2,16)}:alpha=1']
    return (','.join(filters)+'[type];[0:v][type]overlay=x=0:y=H-h:format=rgb:shortest=1,'
            'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,'
            'format=yuv420p[video]')

def encode(key,opt):
    _,stem,title,count=FILMS[key]
    n=12 if opt.sample else count
    size=[960,540] if opt.sample else [WIDTH,HEIGHT]
    src=folder(key,opt.sample)
    destination=(src/'sample.mp4') if opt.sample else ROOT/(stem+'.mp4')
    temp=src/'print.mp4'
    if destination.exists() or temp.exists():raise FileExistsError('Keep the previous print separately')
    info=json.loads((src/'capture.json').read_text('utf8'))
    for field,value in dict(count=n,size=size,fps=FPS,key=key,credits=list(CREDITS)).items():
        if info[field]!=value:raise ValueError(f'Mismatch in capture field {field}')
    seq=sorted(src.glob('High_*.png'))
    if seq!=[src/f'High_{i:04d}.png' for i in range(1,n+1)]:raise ValueError('Unexpected frame list')
    for path in seq:validate(path,size)
    audio=src/'mix.wav'
    with wave.open(str(audio)) as f:
        if (f.getframerate(),f.getsampwidth(),f.getnchannels())!=(48000,2,2) or abs(f.getnframes()-n*1500)>2048:
            raise ValueError('Unexpected stereo mix')
    font=find_font(opt.font)
    executable=shutil.which(opt.ffmpeg)
    if not executable:raise FileNotFoundError(opt.ffmpeg)
    # A stereo sample count of 1,500 per image gives exactly 32 pictures/s.
    samples=n*1500
    fade=min(12000,samples//6)
    sound=(f'apad=whole_len={samples},atrim=end_sample={samples},'
           f'afade=t=in:ss=0:ns={min(fade,2400)},afade=t=out:ss={samples-fade}:ns={fade}')
    args=[str(Path(executable).resolve()),'-hide_banner','-loglevel','warning','-stats','-nostdin','-n',
          '-filter_complex_threads','4','-framerate',str(FPS),'-start_number','1','-i',str(src/'High_%04d.png'),
          '-i',str(audio),'-filter_complex',credits(font,title,n,2 if opt.sample else 1),
          '-map','[video]','-map','1:a:0','-map_metadata','-1','-fps_mode:v','passthrough',
          '-c:v','libx264','-threads:v','12','-pix_fmt','yuv420p','-preset','slow','-crf','15','-g','64',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
          '-c:a','aac','-af',sound,'-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',
          '-movie_timescale','48000','-video_track_timescale','32768',
          '-metadata','title=Oxford High Open | '+title,
          '-metadata','artist=Oxford High Open contributors',
          '-metadata','copyright=Oxford High Open contributors, CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/',
          '-metadata','comment=AI-assisted procedural 3D reconstruction and synthesised sound | '+' | '.join(CREDITS[1:])+' | https://www.openstreetmap.org/copyright | See NOTICE.md',
          str(temp)]
    subprocess.run(args,check=True,cwd=font.parent)
    check(temp,n,tuple(size))
    if destination.exists():raise FileExistsError(destination)
    temp.rename(destination)
    print('Saved',destination)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film',choices=FILMS)
    parser.add_argument('--ffmpeg',default='ffmpeg')
    parser.add_argument('--font',type=Path)
    parser.add_argument('--sample',action='store_true')
    options=parser.parse_args()
    encode(options.film,options)
