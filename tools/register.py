# SPDX-License-Identifier: GPL-3.0-or-later
"""Record the virtual views used by the three still exporters, in metres.

Run after opening the model. No image files are used to infer a camera pose.
Each row includes the actual rotation as a Blender quaternion in WXYZ order.
"""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from stone_views import plates,pose
rows={}
def record(name,source,p,q,lens,shift=0):
    if name in rows:raise ValueError(name)
    v=q@Vector((0,0,-1))
    def fmt(values):return [round(val,7) for val in values]
    rows[name]=dict(source=source,xyz=fmt(p),wxyz=fmt(q),
                    heading=round(math.degrees(math.atan2(v.x,v.y))%360,4),
                    pitch=round(math.degrees(math.atan2(v.z,math.hypot(v.x,v.y))),4),
                    lens_mm=round(lens,3),shift_y=round(shift,5))
def select(s,key,frame,scene):
    s.frame_set(frame)
    cam=s.camera
    assert cam.data.type=='PERSP' and abs(cam.data.shift_x)<1e-7
    record('images/'+key,f'{scene} / {frame}',cam.matrix_world.translation,
           cam.matrix_world.to_quaternion(),cam.data.lens,cam.data.shift_y)

s=bpy.data.scenes['Oxford High Open']
bpy.context.window.scene=s
for frame,key in [(37,'univ'),(13,'queens'),(253,'court'),(277,'cloister'),(301,'main'),
                  (325,'kerb'),(1,'bridge'),(133,'carfax'),(205,'screen'),(229,'entrance'),(181,'aerial')]:
    select(s,key,frame,'01')
s=bpy.data.scenes['05 • The High | School to market']
bpy.context.window.scene=s
for i,key in enumerate('schools quad mary porch oriel brasenose gate lincoln market avenue arcade clock'.split()):
    select(s,key,65+128*i,'05')
for key,a,b,target,mm in plates():
    p,q=pose(a,b,target,.5)
    record('carvings/'+key,'plates / '+key,p,q,mm)
assert len(rows)==40
dest=root/'proofs'/'plates.json'
dest.parent.mkdir(exist_ok=True)
dest.write_bytes((json.dumps(rows,ensure_ascii=False,allow_nan=False,indent=2,sort_keys=True)+'\n').encode())
print('Saved camera register',len(rows))
