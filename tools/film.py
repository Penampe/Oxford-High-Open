# SPDX-License-Identifier: GPL-3.0-or-later
"""After Rain. Six slow full-HD studies of Oxford's High Street.

Use -- edit on the base build, -- scout for framing or -- surfaces for the
weather comparison. To render and mix the six shots, see src/preview.py
and tools/encode.py. The complete edition already includes scene 04.
"""
import sys, math, csv, bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'src')]
from grade import street,point,ways
from kernel import G,M,pt
from math import sin,pi

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=root/'proofs'/'short'
out.mkdir(exist_ok=True,parents=True)
spans=[(i*256+1,i*256+256) for i in range(6)]
names=['01  Cherwell','02  On the High','03  Under the cupola','04  Threshold','05  Queen’s Lane','06  St Martin']
master=bpy.data.scenes['Oxford High Open']
master.frame_set(1)
ed=bpy.data.scenes['03 • Through the gates | 32 fps']
lane=ways[1304105131][0]
departure=[]
bpy.context.window.scene=ed
for n in range(641,897):
    ed.frame_set(n)
    assert ed.camera.name.startswith('Main Quad')
    departure.append((ed.camera.location.copy(),ed.camera.rotation_quaternion.copy()))
assert (departure[-1][0]-departure[0][0]).length>12
ed.frame_set(1)
bpy.context.window.scene=master

def pose(k,j):
    t=j/255
    u=t-.082*sin(2*pi*t)
    if k==0:
        p=street(-39+8.6*u,6.66-.41*u,1.48+.28*u)
        q=(-72,-28,12.6+6.8*u)
    elif k==1:
        p=street(327.6+3.45*u,-4.07+.29*u,1.22+.28*u)
        q=(-349.8-3.2*u,89.2,5.36+1.5*u)
    elif k==2:
        p=(-357.8+7.7*u,73.14+4.95*u,1.63)
        q=(-349.8,89.2,5.52-1.86*u)
    elif k==3:
        return departure[j]
    elif k==4:
        x,y=[a+(b-a)*(.9-.86*u) for a,b in zip(lane[2],lane[3])]
        p=(x,y,1.73)
        q=(-318-7.2*u,61,3.22+1.87*u)
    elif k==5:
        p=street(816+9*u,.35+1.52*u,1.65)
        q=(-834.6,-5.16,7.87+5.52*u)
    a,b=Vector(point(p)),Vector(point(q))
    return a,(b-a).to_track_quat('-Z','Y')

def approaches(s):
    # Local setts in the two recesses beside the narrow lane, fitted to
    # its flanks, with a pair of bollards at the entrance to the High.
    import random
    rng=random.Random(1955)
    M.update({m.name:m for m in bpy.data.materials})
    g=G(s.collection,'Queen’s Lane • sandstone margins',b=.003)
    a=math.atan2(lane[3][1]-lane[1][1],lane[3][0]-lane[1][0])
    def P(d,y,h):
        return point(pt(lane[1],a,d,y,h))
    for side in (-1,1):
        for j in range(29):
            d=3.65+.596*j
            g.box('grit',P(d,side*3.87,.014),(.601,4.58,.117),a)
            for l in range(8):
                y=side*(1.651+.282+.555*l)
                g.box(rng.choice(['block','block','grit','walk','walk']),
                      P(d+.12*(l%2),y,.08+rng.uniform(-.002,.002)),(.59,.55,.039),a)
            g.box('stone',P(d,side*1.64,.051),(.592,.152,.12),a)
        x,y,z=P(4.85,side*1.875,.112)
        g.post('iron',x,y,[(z+t,r) for t,r in [(0,.094),(.08,.096),(.11,.074),(.61,.061),(.67,.083),(.69,.066),(.75,.073),(.80,.043),(.82,0)]],16)
        g.post('gold',x,y,[(z+.631,.075),(z+.65,.083)],16)
    g.done()

def assemble():
    s=master.copy()
    s.name='04 • After Rain | 1080p'
    s.use_fake_user=True
    s.timeline_markers.clear()
    s.sequence_editor_clear()
    s.frame_start=1;s.frame_end=1536
    s.render.fps=32;s.render.fps_base=1
    dg=bpy.context.evaluated_depsgraph_get()
    table=[]
    for k,(start,end) in enumerate(spans):
        mm=[28.5,36,18.8,22.4,25,48][k]
        lens=bpy.data.cameras.new(names[k])
        lens.clip_start=.045;lens.clip_end=1500;lens.lens=mm
        lens.shift_y=[.051,.049,.016,0,.035,.036][k]
        cam=bpy.data.objects.new(names[k],lens)
        cam.rotation_mode='QUATERNION'
        s.collection.objects.link(cam)
        s.timeline_markers.new(names[k],frame=start).camera=cam
        if k==0:s.camera=cam
        last=None
        for j in range(256):
            p,r=pose(k,j)
            if last and r.dot(last)<0:r.negate()
            last=r
            cam.location=p;cam.rotation_quaternion=r
            for field in ['location','rotation_quaternion']:
                cam.keyframe_insert(data_path=field,frame=start+j)
            for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
                ok,_,_,_,ob,_=master.ray_cast(dg,p,d,distance=.31)
                if ok:raise ValueError((names[k],j,tuple(p),ob.name))
            if j%4==0:
                v=r@Vector((0,0,-1))
                table.append((start+j,p.x,-p.y,math.degrees(math.atan2(v.x,v.y))))
        print(names[k],mm,'mm',table[-64],table[-1],flush=True)
    ed.frame_set(1)
    with (root/'proofs/short.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(('frame','x','minus_y','angle'));writer.writerows(table)
    bpy.context.window.scene=s
    s.frame_set(1)
    approaches(s)
    if not any(name in args for name in ('scout','surfaces')) or 'rider' in args:
        import cyclist
        cyclist.add(s)
        s.frame_set(1)
    return s

def configure(s):
    r=s.render
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.use_persistent_data=True;r.use_sequencer=False
    r.use_stamp=True;r.stamp_font_size=15
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX';p.refresh_devices()
        for d in p.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
    except Exception:s.cycles.device='CPU'
    from editions import SAMPLES,THRESHOLD
    s.cycles.samples=SAMPLES
    s.cycles.use_adaptive_sampling=True
    s.cycles.seed=0
    s.cycles.use_denoising=True
    s.cycles.denoising_use_gpu=True
    s.cycles.use_animated_seed=False
    s.cycles.adaptive_threshold=THRESHOLD
    r.use_file_extension=True
    r.image_settings.file_format='JPEG'
    r.image_settings.quality=98
    r.filepath=str(out/'After_####')
    return r

def main():
    if not any(x in args for x in ('edit','scout','surfaces')):
        raise ValueError('Choose edit, scout or surfaces')
    s=bpy.data.scenes.get('04 • After Rain | 1080p')
    if s is None:
        s=assemble()
    elif 'edit' in args:
        raise ValueError('Already contains the fourth scene. Start with the base build without scene 04.')
    else:
        bpy.context.window.scene=s
        s.frame_set(1)
    r=configure(s)
    if 'scout' in args:
        r.resolution_percentage=40;s.cycles.samples=5
        for k,(a,b) in enumerate(spans):
            for i in ([a+58,a+71,a+85,a+97,a+113,a+147] if k==1 and 'rider' in args else [a,b]):
                s.frame_set(i);r.filepath=str(out/f'View_{i:04d}.jpg')
                print(i,s.camera.name,flush=True)
                bpy.ops.render.render(write_still=True,scene=s.name)
    if 'surfaces' in args:
        import weather
        bpy.context.window.scene=master
        master.frame_set(325)
        assert 'kerb height' in master.camera.name
        r=configure(master)
        master.cycles.samples=28
        folder=root/'Surfaces'
        folder.mkdir(exist_ok=True)
        for state in ['dry','clearing','fresh']:
            weather.apply(state)
            r.filepath=str(folder/(state+'.jpg'))
            bpy.ops.render.render(write_still=True,scene=master.name)
    elif 'edit' in args:
        import foley
        path=root/'After-Rain-work.blend'
        if path.exists():raise FileExistsError(path)
        s.sequence_editor_create().strips.new_sound('Location sound',str(foley.make(root)),1,1)
        r.use_sequencer=True
        r.image_settings.file_format='PNG'
        r.filepath='//proofs/short/After_####'
        s['Use']='Six views • 8 s each • rider at 257–512 • original stereo ambience'
        r.motion_blur_shutter=.38
        # The switch is not animatable. The frame exporter enables it for shot 2.
        r.use_motion_blur=False
        s.frame_set(1)
        bpy.ops.file.pack_all()
        bpy.context.window.scene=master
        master.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=False,relative_remap=False)
main()
