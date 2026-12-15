# SPDX-License-Identifier: GPL-3.0-or-later
"""Reproduce the ODbL geographic layer used by the offline film player.

Map data © OpenStreetMap contributors. The elevation components are from
the Environment Agency, OGL v3. See data/README.md for the notices.
"""
import csv,json,math,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from survey import ways
from anchors import controls
TABLES=('pace','carving','west','grade','short','gates')

def compose(tables):
    def rows(name):
        with (tables/name).open(encoding='utf8') as f:
            return [[float(x) for x in row] for row in list(csv.reader(f))[1:]]

    def cut(name,frames):
        data=rows(name)
        # The scripts export every fourth pose. Accept a full-rate table too.
        if len(data)==frames:
            assert all(row[0]==i+1 for i,row in enumerate(data)),name
            data=data[::4]
        assert len(data)==frames//4,name
        assert all(len(row)==4 and row[0]==4*i+1 for i,row in enumerate(data)),name
        return [[round(x,3) for x in row] for row in data]

    grades=rows('grade.csv')
    poses=rows('pace.csv')
    carving=cut('carving.csv',1024)
    west=cut('west.csv',1536)
    short=cut('short.csv',1536)
    gates=cut('gates.csv',896)
    assert len(poses)==4254 and all(r[0]==i+1 and abs(r[1]-i/32)<1e-6 for i,r in enumerate(poses))
    # These are approach markers on the westbound master, in metres of
    # chainage. The nearest retimed camera pose gives each exact seek time.
    chapter=[
        (-83,'Magdalen Bridge','桥面'),(-22,'Magdalen College','大塔'),
        (86,'Rose Lane','花园'),(161,'Longwall Street','东门'),
        (237,'Examination Schools','考试大楼'),(308,'The Queen’s College','皇后学院'),
        (382,'University College','大学学院'),(505,'St Mary’s','圣母大学教堂'),
        (576,'Brasenose College','学院门楼'),(648,'Lincoln College Library','诸圣堂'),
        (722,'Covered Market','市场入口'),(790,'Carfax','钟塔')]
    parts=[]
    for s,name,text in chapter:
        nominal=337+(s+83)*14400/923
        t=min(poses,key=lambda a:abs(nominal-a[2]))[1]
        parts.append([t,name,text])
    assert all(a[0]<b[0] for a,b in zip(parts,parts[1:]))
    path=[];distance=0
    for i,(_,t,_,x,y,z,*q) in enumerate(poses):
        if i:distance+=math.dist((x,y,z),poses[i-1][3:6])
        # Distances are for the camera, not survey chainages.
        if i%4==0 or i==len(poses)-1:
            h=min(grades,key=lambda row:abs(row[1]-x))[-1]
            a,b,c,d=q
            sx=-2*(b*d+a*c);sy=-2*(c*d-a*b)
            path.append([round(k,3) for k in (t,x,-y,distance,h,math.degrees(math.atan2(sx,sy)))])
    buildings=[]
    for pts,tag in ways.values():
        if 'building' not in tag or len(pts)<4 or pts[0]!=pts[-1]:continue
        if not any(-894<x<110 and -186<y<203 for x,y in pts):continue
        buildings.append('M'+' '.join(f'{x:.1f},{-y:.1f}' for x,y in pts)+'Z')
    track='M'+' '.join(f'{a[1]},{a[2]}' for a in path[::3]+[path[-1]])
    data=json.dumps(dict(chapters=parts,path=path,blocks=''.join(buildings),route=track,carving=carving,west=west,gates=gates,short=short),
                    ensure_ascii=False,separators=(',',':'),allow_nan=False)
    return data

def export():
    tables=root/'proofs'
    dest=tables/'export'
    dest.mkdir(exist_ok=True)
    for key in TABLES:
        f=key+'.csv'
        (dest/f).write_bytes((tables/f).read_bytes().replace(b'\r\n',b'\n'))
    for key in ('audit.json','plates.json'):
        (dest/key).write_bytes((tables/key).read_bytes())
    (dest/'anchors.json').write_bytes((json.dumps(controls(),indent=2,allow_nan=False)+'\n').encode())
    (dest/'guide.json').write_bytes((compose(dest)+'\n').encode('utf8'))
    print('Wrote data to',dest)

def check(complete=False):
    if not __debug__:raise RuntimeError('Keep assertions enabled')
    tables=root/'data'
    assert {p.name for p in tables.iterdir()}=={'guide.json','anchors.json','README.md','audit.json','plates.json'}|{k+'.csv' for k in TABLES}
    for key in TABLES:
        f=key+'.csv'
        raw=(tables/f).read_bytes()
        if complete:assert raw==(root/'proofs'/f).read_bytes(),key
        lines=raw.decode('utf8').splitlines()
        width=10 if key=='pace' else 5 if key=='grade' else 4
        assert all(len(row)==width and all(math.isfinite(float(n)) for n in row)
                   for row in csv.reader(lines[1:])),key
        if key=='grade':
            assert len(lines)==767
            assert [float(r[0]) for r in csv.reader(lines[1:])]==list(range(90,856))
    if complete:
        for key in ('audit.json','plates.json'):
            assert (tables/key).read_bytes()==(root/'proofs'/key).read_bytes()
    audit=json.loads((tables/'audit.json').read_text('utf8'))
    assert len(audit['photos'])==28 and len(audit['route'])==1801
    assert not any(audit[k] for k in ('issues','unpacked','trees_to_check','gate_camera_issues',
                                       'west_camera_issues','stone_camera_issues'))
    assert len(audit['packed'])==30 and audit['cut']['frames']==4254
    register=json.loads((tables/'plates.json').read_text('utf8'))
    frames={row['frame']:row for row in audit['photos']}
    for pose in register.values():
        if pose['source'].startswith('01 / '):
            master=frames[int(pose['source'].split()[-1])]
            assert math.dist(pose['xyz'],master['position'])<.002
            assert abs(master['lens']-pose['lens_mm'])<.001
    def same(a,b):
        if isinstance(b,dict):
            return isinstance(a,dict) and a.keys()==b.keys() and all(same(a[k],b[k]) for k in b)
        if isinstance(b,(list,tuple)):
            return isinstance(a,list) and len(a)==len(b) and all(same(i,j) for i,j in zip(a,b))
        if isinstance(b,float):return abs(a-b)<1e-8
        return a==b
    assert same(json.loads((tables/'anchors.json').read_text('utf8')),controls())
    src=(tables/'guide.json').read_text('utf8').strip()
    assert src==compose(tables)
    sys.path.insert(0,str(root/'tools'))
    from atlas import render
    assert (root/'Oxford-Atlas.html').read_text('utf8')==render()
    if complete:
        template=(root/'tools/walk.html').read_text('utf8')
        assert template.count('__ROUTE_DATA__')==1
        assert (root/'index.html').read_text('utf8')==template.replace('__ROUTE_DATA__',src)
    print('Site controls, six tables, two camera registers and viewer geometry checked')
if __name__=='__main__':
    if '--export' in sys.argv:export()
    else:check((root/'MEDIA-SHA256SUMS').exists())
