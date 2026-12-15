# SPDX-License-Identifier: GPL-3.0-or-later
"""Longitudinal grade of the High, relative to the low point west of Magdalen.
Contains EA data under OGL v3. See docs/elevation.md. This is a corridor
profile, not a DTM terrain mesh or an absolute survey of the building bases.
"""
import numpy as np
from crossing import *
import levels

def centreline():
    # Reject small scale interpolation artifacts, kerbs and street clutter.
    chain=np.arange(90,856)
    line=np.array([street(i)[:2] for i in chain])
    data=np.array([levels.ground(*np.array([street(i,d)[:2] for i in chain]).T) for d in (-1.8,-.9,0,.9,1.8)])
    ht=np.median(data,axis=0)
    w=np.exp(-.5*(np.arange(-18,19)/6)**2)
    filt=np.convolve(np.pad(ht,18,mode='edge'),w/w.sum(),'valid')
    off=np.clip((chain-90)/48,0,1)
    rel=(filt-filt[0])*off*off*(3-2*off)
    # Preserve the east hand-modelled vaults and banks at their local datum.
    # Mark the end of the measured profile before the opposite pavement.
    return line[::-1,0].copy(),rel[::-1].copy(),float(filt[0]),np.c_[chain,line,ht,rel]
east,profile,datum,samples=centreline()

def lift(x):
    return np.interp(x,east,profile)

def point(p):
    return (p[0],p[1],p[2]+float(lift(p[0])))

def apply_to_site(scene):
    np.savetxt(base/'proofs/grade.csv',samples,fmt='%.4f',delimiter=',',header='chainage,x,y,EA_m_ODN,model_delta_z',comments='')
    print('High St longitudinal rise',datum,float(max(profile)),flush=True)
    scene['Levels']='EA 2022 • smoothed street grade from chainage 90 to 855 m. Bridge datum retained.'
    scene['EA attribution']='© Environment Agency copyright and/or database right 2022. All rights reserved.'
    # A tessellated westward ground apron supports the back of plots. Keep
    # the horizontal floodplain and the river at their own original level.
    g=G('03   /   Cherwell   •   waterways','High Street • rising ground')
    for x in range(-1030,-89,2):
        g.face('soil',(x,-378,-.084),(x+2,-378,-.084),(x+2,327,-.084),(x,327,-.084))
    g.done()
    bpy.context.view_layer.update()
    for ob in list(scene.objects):
        if ob.parent or ob.type=='CAMERA' or ob.name.startswith(('Cherwell   /   two','Residual valley mist')):continue
        if ob.type!='MESH' or ob.data.users>1:
            ob.location.z+=float(lift(ob.location.x))
            continue
        row=np.array(ob.matrix_world[0])
        extent=np.array(ob.bound_box)@row[:3]+row[3]
        if extent.min()>=-89:continue
        if extent.max()-extent.min()<3.4 and 'station_m' not in ob:
            ob.location.z+=float(lift((extent.min()+extent.max())/2))
            continue
        # Use local elevations at contact. Blend back to level storeys on
        # the buildings. A common reference across all pieces of each gate
        # prevents independent details drifting off their supports.
        me=ob.data
        xyz=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',xyz.ravel())
        x=xyz@row[:3]+row[3]
        dh=lift(x)
        group=ob.users_collection[0].name
        high=group.startswith(('08 ','09 ','16 /','17 /')) and ob.name not in ('Street life','Passages','Rose • Longwall • Merton • Queen’s Lane','The Plain   /   approaches to St Clements')
        if group.startswith('19 / Examination') and 'Quadrangle' not in ob.name:
            blend=np.clip((xyz[:,2]+ob.location.z-.27)/1.9,0,1)
            dh=dh+(float(lift(-277.45))-dh)*blend
        elif high:
            ref=row[3] if abs(row[3])>50 else (extent.min()+extent.max())/2
            blend=np.clip((xyz[:,2]+ob.location.z-.27)/1.9,0,1)
            dh=dh+(float(lift(ref))-dh)*blend
        xyz[:,2]+=dh/ob.scale.z
        me.vertices.foreach_set('co',xyz.ravel())
        me.update()
