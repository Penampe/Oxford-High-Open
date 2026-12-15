# SPDX-License-Identifier: GPL-3.0-or-later
"""Probe the four market routes and the open gate on Merton Street."""
import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import covered,schools,grade,district
from collections import Counter
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def check(label,points):
    flags=Counter()
    for i,(x,y,_) in enumerate(points):
        z=grade.lift(x)
        hit,p,_,_,ob,_=s.ray_cast(dg,(x,y,z+1.74),(0,0,-1),distance=2.1)
        if not hit or not -.07<p.z-z<.27:flags['ground '+(ob.name if ob else 'missing')]+=1
        for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
            ok,_,_,_,o,_=s.ray_cast(dg,(x,y,z+1.65),d,distance=.38)
            if ok:flags[o.name]+=1
    print('Probe',label,len(points),sum(flags.values()),flags.most_common(6),flush=True)
    return sum(flags.values())
issues=0
for i,x in enumerate(covered.AXES):
    end=[4.8,16.57,29.86,42.67][i]
    path=[covered.local(x+max(0,min(1,(j*.1-16)/5))*(end-x),.1*j) for j in range(950)]
    issues+=check('Avenue '+str(i+1),path)
issues+=check('Merton gate',[schools.site(42-j*.1,-39.92) for j in range(514)])
duplicates=[ob.name for ob in s.objects if ob.name.split('•')[-1].strip() in {str(n) for n in district.replaced}]
print('Duplicate old shells',duplicates)
if 'verify' in sys.argv:assert not (duplicates or issues)
