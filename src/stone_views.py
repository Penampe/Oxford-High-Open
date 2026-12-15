# SPDX-License-Identifier: GPL-3.0-or-later
"""Street and masonry studies. Positions in the shared site datum."""
import bpy,csv,math
from kernel import pt,base,pi,V
from grade import point
from schools import site
from anchors import TOWER, RANGE_YAW, DANBY, GARDEN_YAW

def plates():
    def quad(x,y,z):return pt((-414.3,69.6,.12),pi+.017,x,y,z)
    def queens(x,y,z):return pt((-349.8,89.2,.12),-.08,x,y,z)
    def danby(x,y,z):return pt(DANBY,GARDEN_YAW,x,y,z)
    def gate(x,y,z):return pt(TOWER,RANGE_YAW,x-53.025,y-4.125,z)
    return [
        ('danby',danby(-4.24,8.26,3.18),danby(-2.61,7.85,3.67),danby(-3.03,2.81,4.32),39),
        ('magdalen',gate(-3.19,-3.22,2.71),gate(-2.37,-2.94,2.91),gate(-2.713,-.57,3.105),43),
        ('schools',site(-4.29,7.88,5.89),site(-1.82,7.09,6.11),site(0,.82,6.75),25),
        ('viva',site(-2.95,3.62,6.29),site(-1.97,3.39,6.634),site(-2.17,.92,6.82),31),
        ('caroline',queens(-.97,-6.25,9.74),queens(.73,-6.01,10.16),queens(0,.615,10.52),35),
        ('crown',queens(-.36,-2.79,11.09),queens(.42,-2.35,11.32),queens(.026,.623,11.46),49),
        ('mary',quad(-36.12,-8.05,7.31),quad(-34.46,-7.85,7.7),quad(-34.7,-2.3,7.99),32),
        ('anne',quad(1.51,-7.34,7.91),quad(.22,-6.13,8.29),quad(0,-2.44,8.61),44),
        ('james',quad(-.861,15.42,7.14),quad(1.28,14.95,7.69),quad(0,9.62,7.66),34),
        ('porch',(-546.5,55.98,4.27),(-548.07,56.4,4.72),(-548.58,65.62,6.1),38),
        ('madonna',(-546.83,60.38,6.08),(-547.97,61.30,6.66),(-548.585,65.604,6.86),42),
        ('oriel',(-535.55,60.56,10.97),(-534.2,60.11,11.82),(-533.606,54.668,12.20),43),
        ('kings',(-536.24,62.11,5.39),(-534.71,61.52,6.03),(-533.56,54.68,6.82),32),
        ('allegory',queens(-30.39,-9.43,16.61),queens(-26.33,-9.16,16.3),queens(-28,-.33,18.14),57),
        ('founder',danby(-.47,5.531,7.28),danby(.409,5.991,7.45),danby(0,2.971,7.525),39),
        ('dial',gate(2.1,-3.23,2.62),gate(3.28,-3.02,2.91),gate(2.713,-.57,3.104),42),
        ('oxlip',gate(-.68,-3.67,4.77),gate(.5,-3.34,5.08),gate(0,-.286,5.22),48),
    ]
def pose(a,b,target,u):
    p=V(point(V(a).lerp(V(b),u)))
    v=V(point(target))-p
    return p,v.to_track_quat('-Z','Y')

def bounced_sky(master):
    # A broad, local fill under the deep canopy stands in for sky scattered
    # from the pale paving. It is present for the street and court views too.
    from grade import lift
    key=bpy.data.lights.new('South range • bounced daylight','AREA')
    key.size=3.3;key.energy=59
    key.color=(1,.933,.813)
    key.use_custom_distance=True;key.cutoff_distance=7.8
    ob=bpy.data.objects.new(key.name,key)
    master.collection.objects.link(ob)
    ob.location=pt((-349.8,89.2,.12+lift(-349.8)),-.08,-1.46,-2.77,10.74)
    ob.rotation_euler=V((1.76,3.22,.24)).to_track_quat('-Z','Y').to_euler()

def sequence(master):
    s=master.copy()
    s.name='06 • Stone carving | 32 fps'
    s.use_fake_user=True
    s.timeline_markers.clear()
    s.sequence_editor_clear()
    s.render.fps=32;s.render.fps_base=1
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.frame_start=1;s.frame_end=1024
    s.render.filepath='//proofs/cutstone/High_####'
    s['Use']='8 architectural details from the garden threshold to Oriel • 4 seconds each'
    shots=plates()
    rows=[]
    for k,index in enumerate((0,1,3,4,6,7,10,11)):
        label,a,b,target,mm=shots[index]
        name=f'{k+1:02d} • Stone | {label}'
        data=bpy.data.cameras.new(name)
        data.lens=mm;data.clip_end=1400;data.clip_start=.027
        cam=bpy.data.objects.new(name,data);s.collection.objects.link(cam)
        cam.rotation_mode='QUATERNION'
        start=k*128+1
        s.timeline_markers.new(name,frame=start).camera=cam
        if k==0:s.camera=cam
        last=None
        for i in range(128):
            u=i/127
            p,r=pose(a,b,target,u-.077*math.sin(math.tau*u))
            if last is not None and last.dot(r)<0:r.negate()
            last=r
            cam.location=p;cam.rotation_quaternion=r
            for attr in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=attr,frame=start+i)
            if i%4==0:
                v=r@V((0,0,-1))
                rows.append((start+i,p.x,-p.y,math.degrees(math.atan2(v.x,v.y))))
    with (base/'proofs/carving.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(('frame','x','minus_y','angle'));writer.writerows(rows)
    strip=s.sequence_editor_create().strips.new_sound('Rain and bells',str(base/'Rain.wav'),1,1)
    strip.frame_final_duration=s.frame_end
    for frame,gain in [(1,0),(29,.72),(968,.72),(1024,0)]:
        strip.volume=gain;strip.keyframe_insert(data_path='volume',frame=frame)
    s.render.use_sequencer=True
    s.frame_set(1)

