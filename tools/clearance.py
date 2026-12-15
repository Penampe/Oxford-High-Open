# SPDX-License-Identifier: GPL-3.0-or-later
"""Look for raised street fabric across the usable carriageway."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from grade import lift,street
import numpy as np

def check(s):
    hits={}
    dg=bpy.context.evaluated_depsgraph_get()
    for t in np.arange(-83,840.01,.5):
        for d in np.arange(-4.,4.01,.5):
            x,y,_=street(t,d)
            h=float(lift(x))
            hit,v,n,i,obj,_=s.ray_cast(dg,(x,y,h+.65),(0,0,-1),distance=.89)
            if not hit or v.z-h>.055 or v.z-h<-.06:
                name=obj.name if obj else 'No surface'
                hits.setdefault(name,[]).append((round(float(t),2),round(float(d),2),round(v.z-h,3)))
    for key,arr in hits.items():
        t=sorted(set(a[0] for a in arr));runs=[]
        for a in t:
            if not runs or a-runs[-1][1]>1:runs.append([a,a])
            else:runs[-1][1]=a
        print(key,len(arr),runs,arr[:3],arr[-2:])
    print('Carriageway probes',1847*17,'flags',sum(map(len,hits.values())))
    return hits

if __name__=='__main__':
    hits=check(bpy.context.scene)
    if 'verify' in sys.argv:assert not hits
