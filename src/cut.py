# SPDX-License-Identifier: GPL-3.0-or-later
"""Make an independent 32 fps edit, sharing scene geometry with the 24 fps walk."""
import bpy
import numpy as np
from mathutils import Vector
from pathlib import Path

def smooth(v,r):
    x=np.arange(-3*r,3*r+1)
    w=np.exp(-.5*(x/r)**2)
    return np.convolve(np.pad(v,3*r,mode='edge'),w/w.sum(),mode='valid')

def delta(values):
    unit=values/np.linalg.norm(values,axis=1)[:,None]
    return np.degrees(np.arccos(np.clip(np.sum(unit[:-1]*unit[1:],axis=1),-1,1)))

def measure(p,v,t):
    a=np.cumsum(np.r_[0,delta(v)])
    d=np.cumsum(np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)])
    ticks=np.arange(.25,t[-1]-.25,.05)
    def peak(seq):
        return float(2*np.max(np.interp(ticks+.25,t,seq)-np.interp(ticks-.25,t,seq)))
    return tuple(round(float(x),4) for x in (d[-1],t[-1],peak(d),peak(a)))

def edit(master,walk,base):
    # Evaluate the existing animation once at the old timestamps. Use
    # float64 for direction normalization near zero angular differences.
    old=np.arange(3840)/32
    s=old/old[-1]
    frames=337+14400*(s+.019*np.sin(np.pi*2*s))
    def poses(times):
        loc=[];rot=[];look=[]
        for t in times:
            master.frame_set(int(t),subframe=float(t%1))
            loc.append(tuple(walk.location))
            q=walk.rotation_quaternion.normalized()
            rot.append(tuple(q));look.append(tuple(q@Vector((0,0,-1))))
        return np.array(loc),np.array(rot),np.array(look)
    p,_,view=poses(frames)
    d=np.linalg.norm(np.diff(p,axis=0),axis=1)
    dt=np.maximum(1/32,np.maximum(d/7.8,delta(view)/10))
    times=np.cumsum(np.r_[0,smooth(np.maximum(dt,smooth(dt,12)),6)])
    times=np.where(times<1,2*np.sqrt(times),times+1)
    left=times[-1]-times
    times=np.where(left<1.5,times[-1]+1.5-np.sqrt(np.maximum(0,left)*6),times)
    # Preserve the film's 132.9375-second stereo programme while easing
    # individual turns on the newly surveyed western half.
    out=np.linspace(0,times[-1],4254)
    source=np.interp(out,times,frames)
    pp,qq,vv=poses(source)
    stats=measure(pp,vv,np.arange(len(out))/32)
    print('PACE / metres, time, peak m/s, peak deg/s',measure(p,view,old),'to',stats,flush=True)
    np.savetxt(base/'proofs/pace.csv',np.c_[1+np.arange(len(out)),np.arange(len(out))/32,source,pp,qq],
               fmt=['%d']+['%.7f']*9,delimiter=',',header='frame,time,source_frame,x,y,z,qw,qx,qy,qz',comments='')
    master.frame_set(1)
    s=master.copy()
    s.use_fake_user=True
    s.name='02 • High Street | 32 fps'
    s.timeline_markers.clear()
    s.sequence_editor_clear()
    s.render.fps=32;s.render.fps_base=1
    s.frame_start=1;s.frame_end=len(pp)
    s['Use']='Space • continuous real camera poses • from Magdalen Bridge to Carfax'
    s['Measure']='Metres, travel seconds, peak metres per second, peak degrees per second over 0.5 s'
    s['Pace']=stats
    s.render.filepath='//proofs/Film_'
    cam=bpy.data.objects.new('Promenade • time compensated',walk.data.copy())
    cam.rotation_mode='QUATERNION'
    s.collection.objects.link(cam);s.camera=cam
    # Bulk f-curve insertion. Cubic interpolation between dense samples
    # is unnecessary and can introduce overshoot on the two bends.
    for path,vec in [('location',pp),('rotation_quaternion',qq)]:
        setattr(cam,path,vec[0])
        cam.keyframe_insert(data_path=path,frame=1)
    action=cam.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    vec=pp if curve.data_path=='location' else qq
                    curve.keyframe_points.add(len(vec)-1)
                    data=np.column_stack((np.arange(len(vec))+1,vec[:,curve.array_index])).astype('f')
                    curve.keyframe_points.foreach_set('co',data.ravel())
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
                    curve.update()
    ed=s.sequence_editor_create()
    audio=ed.strips.new_sound('High Street • stereo',str(base/'Rain.wav'),1,1)
    audio.volume=.82
    assert audio.frame_final_end>=len(pp)+1,(audio.frame_final_end,len(pp))
    s.frame_set(1)
    return s
