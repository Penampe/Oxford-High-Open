# SPDX-License-Identifier: GPL-3.0-or-later
"""A passing rider for the second shot of the 32 fps film.

Call add(scene) on an opened Oxford High scene. Geometry shares materials
with the street. All poses are baked, without drivers or event handlers.
Forward is local +X, left is +Y, road level is Z=0, dimensions in metres.
"""
from bisect import bisect_right
from math import atan2, sin, cos, tau, sqrt
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V, Matrix

src = str(Path(__file__).resolve().parents[1] / "src")
if src not in sys.path:
    sys.path.insert(0, src)
from grade import street, point
from kernel import G, M
from bicycle import _wire, _saddle, _carrier, _revolve, _line, _bezier
from passers import loft, oval, sleeve, foot, head, coat, seam


HUB = .345
HALF = .53
BB = V((-.107, 0, .292))
HIP = V((-.259, 0, 1.010))
START, END = 257, 512


def _running_gear(g):
    # Two bead lines and a narrow reflecting strip on the wet sidewalls.
    _revolve(g, "rubber", 0, 0, 0, [
        (HUB-.019+.019*cos(i*tau/14), .020*sin(i*tau/14)) for i in range(14)], 88)
    _revolve(g, "zinc", 0, 0, 0, [(.31,-.012),(.31,.012),(.302,.012),
                                  (.291,.004),(.291,-.004),(.302,-.012)], 72)
    for s in [-1,1]:
        _wire(g, 0, 0, s*.018, .319, .0016, "oat", 72)
        g.rod("zinc", (0,s*.027,0), (0,s*.035,0), .027, n=16)
    g.rod("zinc", (0,-.04,0), (0,.04,0), .014, n=12)
    for i in range(32):
        s = 1 if i%2 else -1
        a = tau*i/32
        b = a+(.62 if i%4 < 2 else -.62)
        p = (.022*cos(b),s*.033,.022*sin(b))
        q = (.297*cos(a),0,.297*sin(a))
        g.rod("zinc", p, q, .00105, n=5)
    g.rod("dark", (.272,0,.026), (.296,0,.028), .003)
    g.box("amber", (-.195,0,.0), (.015,.012,.059))


def _bicycle(g):
    # Lugged steel frame with a swept fork, cable loops and chrome bell.
    paint = "green"
    seat = (-.229,0,.782)
    lower, upper = (.384,0,.721), (.339,0,.856)
    g.rod(paint, BB, seat, .017,.016,12)
    g.rod(paint, BB, lower, .021,.018,12)
    g.rod(paint, lower, upper, .023,n=14)
    g.rod(paint, seat, (.348,0,.829), .016,n=12)
    g.rod("zinc", seat, (-.259,0,.879), .014,n=12)
    g.rod("lead", (-.259,0,.866), (-.259,0,.909), .020)
    _saddle(g, -.259,.912,"hide")
    _carrier(g,-HALF,HUB,1)
    oval(g,"stop light",(-.726,0,.710),.011,.025,.015)
    for x in [-HALF,HALF]:
        g.rod("lead",(x,-.072,HUB),(x,.072,HUB),.01)
        _revolve(g,paint,x,HUB,0,[(.345,-.025),(.359,-.022),(.364,0),
            (.359,.022),(.345,.025)],44,.6 if x>0 else .3,3.90,False)
        for s in (-1,1):
            for a in (2.98,3.59):
                g.rod("zinc",(x,s*.057,HUB),(x+.358*cos(a),s*.021,HUB+.358*sin(a)),.0028)
            g.box("dark",(x,s*.019,HUB+.304),(.043,.012,.017))
            _line(g,"zinc",[(x,s*.021,.65),(x,s*.043,.679),(x-.023,0,.718)],.005)
    g.rod("iron",(-HALF,-.073,HUB),(-HALF,-.06,HUB),.038,n=22)
    g.rod("iron",BB+V((0,-.101,0)),BB+V((0,.101,0)),.025,n=14)
    _revolve(g,"iron",BB.x,BB.z,-.072,[(.086,-.004),(.086,.004),
                                        (.077,.004),(.077,-.004)],40)
    g.rod("zinc",upper,(.294,0,.995),.013,n=12)
    g.rod("zinc",(.294,0,.995),(.425,0,1.02),.014,n=12)
    for s in (-1,1):
        rear = (-HALF,s*.064,HUB)
        _line(g,paint,[seat,(-.31,s*.043,.670),rear,(-.18,s*.038,.302),BB],.009,n=9)
        _bezier(g,paint,[(HALF,s*.055,HUB),(.468,s*.063,.355),
                       (.414,s*.051,.67),lower],.012,n=10)
        g.rod("lead",(-HALF,-.071,HUB+s*.038), (BB.x,-.071,BB.z+s*.086),.0038)
        _bezier(g,"zinc",[(.425,0,1.02),(.437,s*.161,1.023),(.471,s*.146,1.079),
                           (.438,s*.192,1.090)],.011,n=10)
        g.rod("hide",(.438,s*.192,1.09),(.368,s*.302,1.095),.0175,n=12)
        _line(g,"zinc",[(.438,s*.192,1.09),(.487,s*.217,1.056),
                         (.442,s*.283,1.049)],.005)
        _bezier(g,"dark",[(.487,s*.217,1.056),(.678,s*.164,.934),
                         (.459,-s*.139,.804),lower],.0028)
    oval(g,"zinc",(.44,.174,1.108),.024,.024,.017)
    g.rod("iron",lower,(.486,0,.778),.009)
    g.rod("lead",(.462,0,.784),(.534,0,.784),.025,.039,16)
    g.rod("warm",(.534,0,.784),(.54,0,.784),.035,n=16)


def _rider(g):
    # Aim torso toward the bars, keeping the gaze nearly level. A fitted
    # shoulder cape has a dipped rear hem and reflective piping.
    coat(g,"mustard",1,False,"merlot")
    tilt = Matrix.Rotation(.55,3,'Y')
    g.v[:] = [tuple(tilt @ (V(p)-V((0,0,.95)))) for p in g.v]
    rows = [(-.133,.193,.231,.232),(-.126,.208,.233,.236),
            (-.107,.250,.220,.249),(-.062,.328,.205,.259),
            (-.020,.377,.179,.242),(.042,.415,.154,.188),
            (.108,.434,.113,.143)]
    # The front is tucked under the arms. Broad folds lie over the back.
    rows = [(x+.13,0,z,r,w) for x,z,r,w in rows]
    k = len(g.v)
    loft(g,"mustard",rows,36,.9,.043)
    hem = g.v[k:k+36]
    seam(g,"oat",hem+[hem[0]],.004)
    for s in [-1,1]:
        shoulder = (.201,s*.172,.350)
        elbow = (.361,s*.264,.094)
        wrist = (.618,s*.249,.093)
        sleeve(g,"mustard",shoulder,elbow,wrist)
        g.rod("binding",(.591,s*.25,.095),(.631,s*.247,.093),.050,.043,12)
        oval(g,"hide",(.663,s*.248,.087),.061,.051,.042)
        oval(g,"hide",(.692,s*.23,.067),.024,.040,.032)
        seam(g,"binding",[(.002,.232*s,.232),(.01,.249*s,.276),(.095,.243*s,.38)],.003)
    g.rod("olive",(.252,0,.418),(.351,0,.509),.062,.059,12)
    i = len(g.v)
    head(g,"olive","chestnut","helmet","merlot")
    turn = Matrix.Rotation(.056,3,'Y')
    g.v[i:] = [tuple(turn @ V(p)+V((.343,0,.503))) for p in g.v[i:]]


def _trousers(g,thigh):
    # Each section is modelled below its own joint in local coordinates.
    if thigh:
        rows = [(-.464,.044),(-.44,.065),(-.401,.074),(-.368,.069),
                (-.353,.075),(-.281,.079),(-.14,.092),(-.03,.098),(.037,.088)]
    else:
        rows = [(-.409,.059),(-.387,.062),(-.378,.058),(-.359,.065),
                (-.254,.066),(-.174,.076),(-.086,.068),(-.05,.061),(-.031,.070),
                (-.009,.068),(.017,.062),(.039,.045)]
    loft(g,"ink",[(0,0,z,r,r*.9) for z,r in rows],18,.92,.048)
    if not thigh:
        loft(g,"slate blue",[(0,0,z,r,r*.9) for z,r in
             [(-.413,.062),(-.408,.065),(-.378,.065),(-.373,.061)]],16,1,.022)


def _key(o,frame,*attrs):
    for name in attrs:
        o.keyframe_insert(data_path=name,frame=frame)


def _lane():
    # Centreline chainage is not distance travelled on the inside of a bend.
    # Integrate along the rider's own wheel line. Pin frame 385 exactly to
    # the requested chainage, measuring both ways from that point.
    positions = [V(point(street(337.5+i*.125,-2.8))) for i in range(-160,161)]
    metres = [0.]
    for p,q in zip(positions,positions[1:]):
        metres.append(metres[-1]+(q-p).length)
    def at(offset):
        m = metres[160]+offset
        i = bisect_right(metres,m)-1
        return positions[i].lerp(positions[i+1],(m-metres[i])/(metres[i+1]-metres[i]))
    return at


def add(scene):
    """Install the animated rig in this scene only. Return its parent empty."""
    c = bpy.data.collections.new("02 / A bicycle on the High")
    scene.collection.children.link(c)
    root = bpy.data.objects.new("Cyclist | 4.30 m per second",None)
    c.objects.link(root)
    for mat in bpy.data.materials:
        M[mat.name.removeprefix("High / ")] = mat
    bulb = M["stop light"] = bpy.data.materials.new("Bicycle / tail lamp")
    bulb.use_nodes = True
    b = bulb.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.35,.002,.001,1)
    b.inputs["Emission Color"].default_value = (.78,.021,.007,1)
    b.inputs["Emission Strength"].default_value = 3.7
    def bind(g,parent=root):
        o = g.done()
        o.parent = parent
        for f,hide in [(256,True),(257,False),(512,False),(513,True)]:
            o.hide_render = o.hide_viewport = hide
            _key(o,f,"hide_render","hide_viewport")
        return o
    g = G(c,"Roadster / lamp and pannier")
    _bicycle(g)
    bind(g)
    g = G(c,"Waxed cotton / rider",HIP)
    _rider(g)
    trunk = bind(g)
    g = G(c,"Merino scarf",(.232,.036,.439))
    for i in range(7):
        def loop(j):
            return [(-.052*j,.009*j+y,-.042*sin(.38*j)-.007*j+z)
                    for y,z in [(-.031,-.008),(-.031,.008),(.031,.008),(.031,-.008)]]
        g.mesh("merlot" if i!=5 else "oat",loop(i)+loop(i+1),
               [(a,(a+1)%4,(a+1)%4+4,a+4) for a in range(4)]+
               ([(3,2,1,0)] if i==0 else [(4,5,6,7)] if i==6 else []))
    for i in range(6):
        g.rod("merlot",(-.364,.038+.01*i,-.069),(-.393,.052+i*.01,-.082),.0025)
    scarf = bind(g,trunk)
    g = G(c,"Chainset",BB)
    for j in range(5):
        a = tau*j/5
        g.rod("zinc",(0,-.071,0),(.08*cos(a),-.071,.08*sin(a)),.009,.006)
    for s in (-1,1):
        g.rod("zinc",(0,s*.095,0),(s*.165,s*.099,0),.015,.011,9)
    crank = bind(g)
    wheels, legs = [], {}
    for s in (-1,1):
        label = ("Right " if s<0 else "Left ")
        g = G(c,"Rear wheel" if s<0 else "Front wheel",(s*HALF,0,HUB))
        _running_gear(g)
        wheels.append(bind(g))
        g = G(c,label+"thigh")
        _trousers(g,True)
        thigh = bind(g)
        g = G(c,label+"calf")
        _trousers(g,False)
        shin = bind(g)
        thigh.rotation_mode = shin.rotation_mode = 'QUATERNION'
        g = G(c,label+"pedal and boot")
        g.rod("zinc",(0,-s*.044,0),(0,s*.058,0),.007)
        g.box("dark",(0,0,0),(.086,.095,.020))
        for end in [-1,1]:
            g.box("amber",(end*.043,0,0),(.006,.069,.009))
        k = len(g.v)
        foot(g,"hide",-.083,0,0)
        g.v[k:] = [(x,y,z+.010) for x,y,z in g.v[k:]]
        legs[s] = (thigh,shin,bind(g))
    lane = _lane()
    for f in range(START,END+1):
        t = (f-385)*4.3/32
        dist = (f-START)*4.3/32
        p = lane(t)
        forward = (lane(t+HALF)-lane(t-HALF)).normalized()
        root.location = p
        root.rotation_euler = (0,-atan2(forward.z,forward.xy.length),atan2(forward.y,forward.x))
        _key(root,f,"location","rotation_euler")
        for wheel in wheels:
            wheel.rotation_euler.y = dist/HUB
            _key(wheel,f,"rotation_euler")
        # 42:19 gearing. Positive pitch gives forward rolling at ground level.
        phase = dist/HUB*19/42+.84
        crank.rotation_euler.y = phase
        _key(crank,f,"rotation_euler")
        trunk.rotation_euler = (.021*sin(phase),.009*cos(phase*2),.006*sin(phase))
        _key(trunk,f,"rotation_euler")
        scarf.rotation_euler = (.13*sin(phase),.16*sin(phase*1.6),.14*cos(phase*.61))
        _key(scarf,f,"rotation_euler")
        for s,(thigh,shin,shoe) in legs.items():
            hip = HIP + V((0,s*.093,0))
            shoe.location = BB+V((s*.165*cos(phase),s*.141,-s*.165*sin(phase)))
            shoe.rotation_euler.y = .10+.13*s*cos(phase-.76)
            ankle = shoe.location + shoe.rotation_euler.to_matrix() @ V((-.083,0,.103))
            # Two-link IK in the sagittal plane, knee projecting forward.
            axis = ankle-hip
            d = axis.length
            a = (.437**2-.428**2+d*d)/(2*d)
            side = axis.cross(V((0,1,0))).normalized()
            knee = hip + axis*(a/d) + side*sqrt(.437**2-a*a)
            for o,start,end in [(thigh,hip,knee),(shin,knee,ankle)]:
                o.location = start
                o.rotation_quaternion = V((0,0,-1)).rotation_difference(end-start)
                _key(o,f,"location","rotation_quaternion")
            _key(shoe,f,"location","rotation_euler")
    scene.frame_set(scene.frame_current)
    return root
