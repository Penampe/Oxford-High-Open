# SPDX-License-Identifier: GPL-3.0-or-later
"""Study cameras for the north and south sides of the High."""
from kernel import *
from grade import point,street
from schools import site
from covered import local
import csv

def views():
    return [
      ('Schools',site(14,14.86,1.76),site(6.3,15.1,1.76),site(0,-2,6.54),18.35,.052),
      ('Quadrangle',site(36.6,-39.85,1.72),site(27.8,-39.92,1.72),site(-11.4,-39.93,6.53),21,.06),
      ('St Mary',street(504,-3.41,1.71),street(513,-3.18,1.71),(-534.9,83,19.6),16.5,.14),
      ('South porch',(-541.32,55.44,1.69),(-547.24,54.05,1.69),(-548.51,66.2,4.17),19,.053),
      ('Oriel',(-539.74,65.1,1.72),(-534.79,66.01,1.72),(-533.4,53.99,5.86),16.75,.063),
      ('Brasenose',street(572,-3.28,1.76),street(581,-3.11,1.75),(-591.17,54.91,7.3),21,.037),
      ('Brasenose gate',street(604,-3.75,1.75),street(610,-3.69,1.75),(-593.1,54.97,7.84),16.9,.075),
      ('All Saints',street(652,-3.41,1.75),street(661,-3.31,1.75),(-663,40,10.78),18.5,.085),
      ('New Parade',local(52,-12.3,1.66),local(45,-12.48,1.66),local(29,0,4.18),22,.03),
      ('Avenue 3',local(31.58,-4.08,1.74),local(31.58,4.11,1.74),local(31.58,10,1.97),18.9,.017),
      ('Arcade',local(29.86,23,1.71),local(29.86,31.67,1.71),local(29.86,56.07,3.52),20,.041),
      ('Clock',local(29.86,42,1.73),local(29.86,48.19,1.73),local(29.86,55.62,3.37),24,.028)]

def study(s):
    rows=[]
    s.timeline_markers.clear()
    s.sequence_editor_clear()
    s.render.fps=32;s.render.fps_base=1
    s.frame_start=1;s.frame_end=len(views())*128
    for index,(label,a,b,q,mm,shift) in enumerate(views()):
        name=f'{index+1:02d} | {label}'
        d=bpy.data.cameras.new(name)
        ob=bpy.data.objects.new(name,d);s.collection.objects.link(ob)
        d.lens=mm;d.clip_end=1500;d.clip_start=.045;d.shift_y=shift
        ob.rotation_mode='QUATERNION'
        first=1+index*128
        s.timeline_markers.new(name,frame=first).camera=ob
        if not index:s.camera=ob
        prev=None
        for j in range(128):
            u=j/127;u-=.053*sin(tau*u)
            v=V(a).lerp(V(b),u)
            p=V(point(v))
            r=(V(point(q))-p).to_track_quat('-Z','Y')
            if prev is not None and r.dot(prev)<0:r.negate()
            prev=r
            ob.location=p;ob.rotation_quaternion=r
            if j%4==0:
                forward=r@V((0,0,-1))
                rows.append((first+j,p.x,-p.y,degrees(atan2(forward.x,forward.y))))
            for field in ('location','rotation_quaternion'):ob.keyframe_insert(data_path=field,frame=first+j)
    with (base/'proofs/west.csv').open('w',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(('frame','x','minus_y','angle'))
        writer.writerows(rows)
    s.frame_set(1)
    return s

def sequence(master):
    s=master.copy()
    s.name='05 • The High | School to market'
    s.use_fake_user=True
    study(s)
    s.render.filepath='//proofs/arches/Visit_####'
    s['Use']='12 short studies at 32 fps • between the High and the market clock'
    e=s.sequence_editor_create()
    from market_sound import make
    e.strips.new_sound('From the street to the clock',str(make(base)),1,1)
    s.render.use_sequencer=True
    s.frame_set(1)
    return s
