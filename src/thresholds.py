# SPDX-License-Identifier: GPL-3.0-or-later
"""Two continuous 14 second excursions through the college gates.
Sample the finished geometry at the centre of the stairs and smooth the
camera height over the tread transitions. Metres, seconds, 32 fps.
"""
from kernel import *
from grade import lift
from cut import smooth
import numpy as np
import csv

def ease(t):
    u=min(1.,max(0.,t))
    return u*u*(3-2*u)

def entrances(master):
    master.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    seq=master.copy()
    seq.name='03 • Through the gates | 32 fps'
    seq.use_fake_user=True
    seq.timeline_markers.clear()
    seq.sequence_editor_clear()
    seq.render.fps=32
    n=448
    seq.frame_start=1;seq.frame_end=n*2
    seq.render.filepath='//proofs/Threshold_'
    seq['Use']='01 The Queen’s College • towards the clock | 449 University College • out to the High'
    e=seq.sequence_editor_create()
    st=e.strips.new_sound('Acoustics • two passages',str(base/'Rain.wav'),1,1-54*32)
    st.frame_offset_start=54*32
    st.frame_final_duration=2*n
    for sec,power in [(0,0),(.84,.91),(5.2,.83),(7.65,.35),(9.5,.43),(11.5,.71),(13.66,.72),(14,.54),(18.2,.56),(19.6,.32),(23.8,.32),(25.2,.86),(27.26,.92),(27.97,0)]:
        st.volume=power
        st.keyframe_insert(data_path='volume',frame=round(sec*32)+1)
    table=[]
    for k,(title,origin,angle,a,b) in enumerate([
      ('South screen to Front Quad',(-349.8,89.2),-.08,-14.75,12.65),
      ('Main Quad to the High',(-414.3,69.6),pi+.017,21.46,-6.10)]):
        data=bpy.data.cameras.new(title)
        data.lens=20.2 if k==0 else 21.2
        data.clip_start=.044;data.clip_end=1500
        cam=bpy.data.objects.new(title,data)
        seq.collection.objects.link(cam)
        cam.rotation_mode='QUATERNION'
        start=1+n*k
        seq.timeline_markers.new(title,frame=start).camera=cam
        if k==0:seq.camera=cam
        points=[];hs=[];directions=[]
        last=None
        for j in range(n):
            t=j/(n-1)
            # A short soft start and arrival, most of the move at constant pace.
            u=t-.088*sin(tau*t)
            y=a+(b-a)*u
            side=(1.53*ease((-y-3)/11)-.44*ease((y-4)/7)) if k==0 else (-.94*ease((y-12)/9)+.85*ease((-y-1)/6))
            x=side+.053*sin(1.68*tau*t)
            xp,yp,_=pt(origin,angle,x,y)
            z=float(lift(xp))
            hit,loc,_,_,ob,_=master.ray_cast(dg,(xp,yp,z+1.3),(0,0,-1),distance=1.6)
            if not hit or loc.z>z+.82: raise RuntimeError((title,j,ob))
            hs.append(loc.z)
            points.append((xp,yp))
            if k==0:
                pitch=.050+.287*ease((-y-3.7)/10)+.281*ease((y-1.8)/10.1)
                yaw=-.096*ease((-y-1)/11)+.034*ease((y-3)/8)
            else:
                pitch=.039+.236*ease((y-11)/10)+.123*ease((1-y)/7)
                yaw=.058*ease((y-11)/10)-.55*ease((1.6-y)/8.2)
            beta=angle+(pi/2 if k==0 else -pi/2)-yaw
            forward=V((cos(pitch)*cos(beta),cos(pitch)*sin(beta),sin(pitch)))
            q=forward.to_track_quat('-Z','Y')
            if last is not None and last.dot(q)<0:q.negate()
            last=q
            directions.append(q)
        for j,((x,y),z,q) in enumerate(zip(points,smooth(np.asarray(hs),7),directions)):
            cam.location=(x,y,z+1.621+.009*sin(tau*j/21))
            cam.rotation_quaternion=q
            if j%4==0:
                v=q@V((0,0,-1))
                table.append((start+j,x,-y,degrees(atan2(v.x,v.y))))
            for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
                ok,_,_,_,ob,_=master.ray_cast(dg,cam.location,d,distance=.36)
                if ok:raise ValueError(('Gate clearance',title,j,ob.name))
            cam.keyframe_insert(data_path='location',frame=start+j)
            cam.keyframe_insert(data_path='rotation_quaternion',frame=start+j)
        print('Gate camera',title,n,'clear poses',flush=True)
    with (base/'proofs/gates.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(('frame','x','minus_y','angle'))
        writer.writerows(table)
    seq.frame_set(1)
    return seq
