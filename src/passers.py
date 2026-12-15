# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Small groups for the High. Original procedural mid-distance figures.

Local +X forward, +Y left. Neutral height 1.76 m. The subjects are waiting,
conversation partners, people consulting their phones and cyclists at rest.
Grounded feet and wheel contact stay fixed at every frame.
"""
from math import pi, tau, sin, cos, radians, copysign
from random import Random

import bpy
from mathutils import Vector as V

import bicycle
from crossing import G, M, street, pt, collection
from detail import orient

GROUP = "19 / Between lectures"
# Linear albedos. Keep clothing below the value of the stone in overcast light.
CLOTH = {
    "ink": (.014,.021,.036), "pine": (.019,.071,.059),
    "merlot": (.172,.015,.024), "moss": (.096,.113,.055),
    "indigo": (.024,.058,.112), "spice": (.36,.087,.028),
    "mustard": (.51,.25,.031), "oat": (.372,.286,.184),
    "chalk": (.568,.538,.477), "charcoal": (.053,.05,.049),
    "plum": (.091,.031,.05), "slate blue": (.079,.134,.17),
}
HAIR = {"raven": (.015,.01,.009), "chestnut": (.084,.033,.016),
        "amber hair": (.249,.129,.057), "silver": (.23,.199,.161)}
SKIN = {"umber": (.185,.079,.042), "peach": (.427,.223,.131),
        "cool": (.53,.284,.202), "olive": (.31,.146,.078)}


def wardrobe():
    for k, c in {**CLOTH, **HAIR, **SKIN, "hide":(.082,.035,.014),
                 "rubber":(.012,.011,.012), "binding":(.006,.009,.014)}.items():
        m = M[k] = bpy.data.materials.new("High / " + k)
        m.diffuse_color = (*c,1)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c,1)
        b.inputs["Roughness"].default_value = .39 if k=="hide" else .56
        if k in CLOTH:
            b.inputs["Sheen Weight"].default_value = .13
            b.inputs["Coat Weight"].default_value = .15
            b.inputs["Coat Roughness"].default_value = .31
            n = nt.nodes.new('ShaderNodeTexNoise')
            n.location = (-700,-130)
            n.inputs["Scale"].default_value = 137
            n.inputs["Detail"].default_value = 2.3
            bump = nt.nodes.new("ShaderNodeBump")
            bump.location = (-460,-190)
            bump.inputs["Strength"].default_value = .18
            bump.inputs["Distance"].default_value = .0011
            nt.links.new(n.outputs["Fac"],bump.inputs["Height"])
            nt.links.new(bump.outputs[0],b.inputs["Normal"])


def _pow(a,t):
    return copysign(abs(a)**t,a)


def loft(g,m,rows,n=14,power=1,fold=0):
    """Skin a sequence of horizontal cross-sections. Dimensions are radii."""
    v,f = [], []
    for i,(x,y,z,a,b) in enumerate(rows):
        for j in range(n):
            u = tau*j/n
            r = 1 + fold*(sin(u*6+.6*i)+.44*cos(9*u-.4*i))
            v.append((x+a*r*_pow(cos(u),power), y+b*r*_pow(sin(u),power), z))
            if i:
                k = i*n+j
                l = i*n+(j+1)%n
                f.append((k-n,l-n,l,k))
    f += [tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    g.mesh(m,v,f,True)


def oval(g,m,p,rx,ry,rz,n=10):
    x,y,z = p
    loft(g,m,[(x,y,z+rz*sin(t),rx*cos(t),ry*cos(t))
              for t in (-1.45,-.96,-.48,0,.48,.96,1.45)],n)


def seam(g,m,points,r):
    for a,b in zip(points,points[1:]):
        g.rod(m,a,b,r,n=5)


def hood(g,m):
    """A lined hood with a projecting peak, gathered edges and a face opening."""
    n = 22
    v,f = [],[]
    rows = [(-.135,.017,.033),(-.124,.075,.104),(-.071,.112,.15),
            (-.029,.118,.158),(.021,.119,.157),(.059,.113,.153),
            (.084,.111,.149),(.081,.108,.143),(.079,.103,.137)]
    for i,(x,w,d) in enumerate(rows):
        for j in range(n):
            a = tau*j/n
            rise = _pow(sin(a),.83)
            peak = max(0,rise)**4
            p = (x+(peak*.068+.016*rise)*min(1,i/5),
                 w*_pow(cos(a),.88)*(1+.029*cos(a*6+.54*i)),
                 .043+d*rise)
            if i:
                k,l = i*n+j,i*n+(j+1)%n
                f.append((k-n,l-n,l,k))
            v.append(p)
    f.append(tuple(reversed(range(n))))
    g.mesh(m,v,f,True)
    seam(g,"binding",v[-n:]+[v[-n]],.003)


def head(g,skin,hair,hat,accent):
    # Pivot at atlas just below the ear. Nose, chin, brow and hairline
    # deliberately offset in profile so the silhouette reads against the sky.
    loft(g,skin,[(x,0,z,w,d) for z,x,w,d in [
        (-.061,.066,.014,.026),(-.046,.048,.056,.052),
        (-.023,.03,.073,.065),(.013,.019,.082,.074),
        (.043,.009,.094,.078),(.061,.006,.093,.076),
        (.08,.008,.096,.078),(.109,.003,.095,.078),
        (.139,-.005,.083,.066),(.16,-.009,.054,.041),
        (.167,-.012,.024,.019)]],16,.86)
    loft(g,skin,[(.092,0,.011,.009,.014),(.103,0,.019,.022,.014),
                 (.097,0,.061,.006,.007)],8)
    seam(g,"chestnut",[(.101,-.018,-.014),(.105,0,-.016),(.101,.018,-.014)],.0021)
    for h in [-1,1]:
        oval(g,skin,(0,h*.076,.031),.015,.009,.028,8)
        seam(g,hair,[(.104,h*.014,.063),(.097,h*.038,.067),(.087,h*.053,.062)],.003)
        oval(g,"raven",(.098,h*.032,.046),.003,.011,.003,6)
    loft(g,hair,[(x,0,z,w,d) for z,x,w,d in [
        (-.023,-.054,.029,.058),(.01,-.041,.055,.065),
        (.069,-.023,.082,.084),(.101,-.007,.105,.087),
        (.127,-.009,.102,.082),(.155,-.01,.079,.068),
        (.177,-.01,.044,.038),(.18,-.006,.027,.022)]],16,.96,.034)
    for h in [-1,1]:
        loft(g,hair,[(.029,h*.069,.031,.009,.008),(.036,h*.067,.074,.027,.013),
                     (.027,h*.061,.092,.043,.022),(.011,h*.058,.13,.042,.018)],9)
    if hat=="bun":
        oval(g,hair,(-.113,0,.121),.06,.051,.051)
        for h in [-1,1]:
            oval(g,hair,(.024,.069*h,.061),.015,.012,.046)
    if hat=="bob":
        for h in [-1,1]:
            loft(g,hair,[(-.044,h*.081,-.081,.061,.027),(-.026,h*.074,-.018,.083,.031),
                         (-.012,h*.075,.054,.067,.021),(-.008,h*.064,.116,.062,.02)],10,1,.07)
    if hat=="wool":
        loft(g,accent,[(x,0,z,w,d) for z,x,w,d in [
            (.064,-.008,.114,.094),(.071,-.007,.119,.098),
            (.105,-.009,.119,.097),(.11,-.009,.113,.093),
            (.144,-.009,.105,.09),(.177,-.013,.082,.071),
            (.198,-.029,.052,.042),(.209,-.046,.018,.018)]],18,1,.021)
    if hat=="cap":
        oval(g,"ink",(-.002,0,.118),.122,.095,.079)
        oval(g,"ink",(.115,0,.092),.065,.091,.007)
    if hat=="helmet":
        oval(g,"chalk",(0,0,.131),.151,.101,.081,16)
        oval(g,"binding",(.049,0,.098),.115,.102,.02,14)
        for h in (-1,1):
            seam(g,"binding",[(-.059,h*.078,.095),(-.018,h*.08,.005),
                 (.056,h*.047,-.056),(.074,h*.066,.094)],.006)
            for j in range(3):
                oval(g,"binding",(-.06+.062*j,h*.091,.155),.023,.009,.009,8)


def foot(g,m,x,y,toe):
    # A shaped boot with separate welt and rubber sole.
    start = len(g.v)
    loft(g,"rubber",[(.06,0,0,.128,.049),(.06,0,.009,.134,.055),
                      (.06,0,.026,.135,.054)],14,.65)
    loft(g,m,[(.06,0,.025,.134,.054),(.062,0,.051,.13,.054),
              (.036,0,.074,.097,.048),(.004,0,.108,.068,.049),
              (0,0,.149,.06,.05)],14,.79)
    for i in range(3):
        seam(g,"charcoal",[(.071+i*.017,h*.029,.095-i*.009) for h in [-1,1]],.002)
    g.v[start:] = [pt((x,y),toe,*v) for v in g.v[start:]]


def legs(g,m,shoe,span,stride,b):
    for h in (-1,1):
        x,y = h*stride,h*span
        foot(g,shoe,x,y,h*.19)
        k = x*.46+.03
        loft(g,m,[(x,y,.106,.062,.056),(x+.01,y,.132,.067,.059),
            (x-.006,y,.159,.06,.055),(x*.78-.019,y,.291,.073,.064),
            (k-.035,y,.383,.07,.061),(k-.014,y,.424,.064,.057),
            (k,y,.45,.076,.064),(k-.004,y,.469,.072,.062),
            (k+.004,y,.48,.071,.063),(k,y,.503,.074,.064),
            (k-.019,h*.098,.589,.081,.072),(.006,h*.089,.734,.09*b,.084*b),
            (-.017,h*.082,.839,.11*b,.092*b),(-.021,h*.077,.967,.114*b,.1*b)],
            14,.91,.042)


def sleeve(g,m,start,middle,end):
    # Around the elbow use the bisector plane to avoid a break in the cloth.
    a,b,c = map(V,(start,middle,end))
    u,w = (b-a).normalized(),(c-b).normalized()
    d = (u+w).normalized()
    normal = u.cross(w).normalized()
    rows = [(a-.036*u,u,.041),(a,u,.069),(a+.035*u,u,.082),
            (a+.096*u,u,.078),(b-.074*u,u,.064),(b-.047*u,u,.069),
            (b-.032*u,u,.062),(b,d,.071),(b+.031*w,w,.063),
            (b+.049*w,w,.068),(b+.065*w,w,.062),(c-.09*w,w,.057),
            (c-.067*w,w,.061),(c-.048*w,w,.054),(c-.034*w,w,.058),
            (c-.032*w,w,.051),(c,w,.05)]
    v,f = [],[]
    n = 12
    for i,(p,t,r) in enumerate(rows):
        cross = t.cross(normal)
        for j in range(n):
            angle = tau*j/n
            radius = r*(1+.057*cos(angle*5+.4*i))
            v.append(tuple(p+radius*(cos(angle)*normal+sin(angle)*cross)))
            if i:
                k,l = i*n+j,i*n+(j+1)%n
                f.append((k-n,l-n,l,k))
    f += [tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    g.mesh(m,v,f,True)


def umbrella(g,hand,m,r,tilt):
    base = V(hand)
    stem = V((-.15,tilt,1)).normalized()
    e = V((1,0,.15)).normalized()
    f = stem.cross(e)
    crown = base+stem*.816
    g.rod("zinc",base-stem*.07,crown+stem*.037,.007)
    g.rod("binding",base-stem*.082,base+stem*.057,.014)
    g.rod("binding",crown-stem*.029,crown+stem*.05,.013)
    hook = [base+.041*(1-cos(t))*e-stem*(.081+.041*sin(t)) for t in [i*pi/9 for i in range(10)]]
    seam(g,"hide",hook,.013)
    # Chordal silk gores gently scalloped between eight curved ribs.
    def p(i,u,t):
        def a(j):
            return e*cos(j*tau/8)+f*sin(j*tau/8)
        ray = a(i).lerp(a(i+1),u)
        sag = sin(pi*u)
        return crown + ray*(r*t*(1-.035*sag*t)) - stem*(r*(.075*t+.403*t*t-.043*sag*t))
    for i in range(8):
        v,faces = [],[]
        for j in range(9):
            t = max(.008,j/8)
            for l in range(6):
                v.append(tuple(p(i,l/5,t)))
                if j and l:
                    k = 6*j+l
                    faces.append((k-7,k-1,k,k-6))
        g.mesh(m,v,faces,True)
        rib = [p(i,0,t/8) for t in range(9)]
        seam(g,"binding",rib,.0033)
        seam(g,"binding",[p(i,t/5,1) for t in range(6)],.0025)
        g.rod("lead",crown-stem*.316,rib[4],.0038)
        oval(g,"zinc",rib[-1],.005,.005,.008,6)


def coat(g,m,b,long,scarf,raised=False):
    hem = .582 if long else .839
    fringe = (.199,.248) if long else (.157,.211)
    rows = [
        (hem,-.022,*fringe),(hem+.014,-.023,*fringe),
        ((hem+.914)*.5,-.012,.175 if long else .162,.224 if long else .212),(.913,-.011,.157,.205),
        (.956,-.009,.156,.202),(.973,-.008,.147,.198),
        (1.002,-.003,.152,.195),(1.047,.002,.136,.18),
        (1.135,.004,.133,.177),(1.27,.018,.142,.197),
        (1.36,.018,.129,.21),(1.399,.014,.119,.192),
        (1.424,.018,.1,.147),(1.456,.023,.083,.093)]
    loft(g,m,[(x,0,z,w*b,d*b) for z,x,w,d in rows],24,.84,.047)
    # Storm flap and asymmetric pockets.
    seam(g,m,[(x+w*b+.004,-.015,z) for z,x,w,d in rows],.009)
    seam(g,"binding",[(x+w*b+.003,.008,z) for z,x,w,d in rows],.0038)
    for h in [-1,1]:
        seam(g,"binding",[(.119*b,h*.114*b,.928),(.094*b,h*.142*b,1.015),
                          (.081*b,h*.139*b,1.048)],.007)
        seam(g,m,[(.117*b,h*.106*b,.925),(.096*b,h*.138*b,1.01),
                         (.084*b,h*.138*b,1.043)],.0065)
    if long:
        for i in range(5):
            x,y,z = .138,-.03,.904+.08*i
            g.rod("hide",(x*b-.015,y,z),(x*b+.015,y,z),.012,n=8)
        loft(g,m,[(0,0,1.048,.14*b,.185*b),(0,0,1.054,.145*b,.19*b),
                  (0,0,1.093,.143*b,.191*b),(0,0,1.096,.139*b,.185*b)],20,.87,.033)
        g.box("hide",(.148*b,0,1.07),(.018,.079,.042))
        g.box("lead",(.16*b,-.031,1.07),(.006,.011,.048))
        for h in (-1,1):
            g.face(m,(.174*b,.013*h,1.22),(.126*b,.119*h,1.343),
                   (.089*b,.12*h,1.458),(.152*b,.019*h,1.364))
    else:
        # Hood pooled on the back, gathered shoulder yoke and drawcords.
        if not raised:
            loft(g,m,[(-.104,0,1.244,.031,.051),(-.118,0,1.288,.054,.107),
                  (-.124,0,1.374,.071,.146),(-.087,0,1.417,.119,.156),
                  (-.069,0,1.448,.106,.122),(-.049,0,1.459,.08,.109)],18,1,.09)
        else:
            loft(g,m,[(-.027,0,1.38,.087,.12),(-.026,0,1.441,.089,.122),
                      (-.011,0,1.49,.082,.098),(.009,0,1.543,.067,.081)],16,1,.066)
        for h in [-1,1]:
            x,z = .156*b,1.296+h*.037
            seam(g,"charcoal",[(.09,.061*h,1.452),(.137*b,.07*h,1.39),
                             (x,.067*h,z)],.003)
            g.rod("lead",(x,h*.067,z),(x,h*.067,z-.017),.005)
    # Ribbed muffler, second turnover and short fringed end.
    turn = len(g.v)
    loft(g,scarf,[(.045,0,1.387,.099,.103),(.045,0,1.408,.115,.112),
             (.044,0,1.426,.121,.118),(.039,0,1.439,.114,.109),
             (.035,0,1.461,.119,.112),(.033,0,1.496,.101,.097),
             (.029,0,1.506,.081,.084)],18,1,.065)
    g.v[turn:] = [(x,y,z-.21*y-.19*(x-.034)) for x,y,z in g.v[turn:]]
    if long:
        loft(g,scarf,[(.162*b,.046,1.098,.012,.042),(.159*b,.059,1.17,.018,.05),
                 (.159*b,.046,1.293,.018,.042),(.145*b,.022,1.395,.022,.064),
                 (.116*b,.009,1.423,.032,.043)],12,.75,.055)
        for k in range(8):
            y = .016+.009*k
            seam(g,scarf,[(.167*b,y,1.111),(.17*b,y-.011,1.05+.013*(k%3))],.003)


def pack(g,m,b):
    loft(g,m,[(-.18,0,.872,.074,.119),(-.179,0,.898,.097,.158),
              (-.185,0,.951,.096,.16),(-.189,0,1.191,.094,.151),
              (-.201,0,1.257,.094,.147),(-.184,0,1.302,.082,.128),
              (-.181,0,1.323,.056,.096)],18,.476,.031)
    loft(g,"binding",[(-.281,0,.933,.028,.097),(-.277,0,.954,.035,.114),
                      (-.279,0,1.092,.034,.11),(-.274,0,1.115,.021,.1)],12,.5)
    for h in (-1,1):
        seam(g,"binding",[(-.186,h*.08,1.29),(-.103,h*.122*b,1.421),
                          (-.003,h*.129*b,1.433),(.094*b,h*.133*b,1.391),
                          (.128*b,h*.126*b,1.31),(.096*b,h*.167*b,1.24),
                          (.063*b,h*.2*b,1.174),(-.116,h*.172*b,1.001)],.021)
        seam(g,"charcoal",[(-.18,h*.164,.954),(-.183,h*.16,1.186),
                           (-.199,h*.151,1.244),(-.188,h*.13,1.298),
                           (-.178,h*.079,1.326),(-.177,0,1.33)],.005)
        g.box("lead",(.131*b,h*.136*b,1.28),(.013,.04,.03))
        seam(g,"hide",[(-.297,h*.088,1.21),(-.296,h*.083,1.071),
                     (-.312,h*.087,1.017)],.013)
        g.box("lead",(-.317,h*.086,1.061),(.012,.026,.022))
    seam(g,"binding",[(-.184,-.047,1.303),(-.188,-.039,1.36),
                      (-.188,.041,1.36),(-.184,.055,1.303)],.008)


def cycle(g,seed,off=.568):
    """Use the actual handgrip of the procedural bicycle as the wrist target."""
    class Frame(G):
        def rod(self,m,p,q,r1,r2=None,n=8):
            if r1==.016 and r2==.018 and p[1]<0 and p[2]>.87:
                self.handle = V(p).lerp(V(q),.51)
            super().rod(m,p,q,r1,r2,n)
    frame = Frame(g.c)
    bicycle.bicycle(frame,seed)
    offset = V((-.016,off,0))
    k = len(g.v)
    g.v.extend(tuple(V(v)+offset) for v in frame.v)
    g.f.extend(tuple(i+k for i in face) for face in frame.f)
    g.smooth.extend(frame.smooth)
    keys = list(frame.mat)
    g.mi.extend(g.mat.setdefault(keys[i],len(g.mat)) for i in frame.mi)
    return frame.handle + offset


def tote(g,hand):
    x,y,z = hand
    lo = z-.505
    loft(g,"oat",[(x,y,lo,.142,.049),(x,y,lo+.021,.163,.048),
                  (x,y,lo+.258,.174,.056),(x,y,lo+.29,.161,.043)],16,.55,.07)
    for h in [-1,1]:
        seam(g,"oat",[(x-.086,y+h*.046,lo+.242),(x-.073,y+h*.026,lo+.368),
                      (x-.019,y,z),(x+.032,y,z),(x+.069,y+h*.022,lo+.342),
                      (x+.089,y+h*.042,lo+.242)],.011)


def phone(g,hand):
    x,y,z = hand
    # Pitch the screen towards the face. A narrow metal rim around the glass.
    start = len(g.v)
    g.box("binding",(0,0,0),(.012,.077,.15))
    g.box("slate blue",(-.006,0,.002),(.003,.068,.134))
    for k in range(2):
        g.rod('raven',(.004,.019,.042+k*.017),(.009,.019,.042+k*.017),.0077)
    angle = .557
    g.v[start:] = [(x+.013+u*cos(angle)+w*sin(angle), y-.033+v,
                    z+.039+w*cos(angle)-u*sin(angle)) for u,v,w in g.v[start:]]


def figure(g,rng,pose,palette,style,look):
    jacket,trousers,scarf,extra = palette
    skin,hair,hat,long = style
    b = rng.uniform(.913,1.068)
    legs(g,trousers,rng.choice(("hide","rubber")),rng.uniform(.085,.122),
         rng.choice((-1,1))*rng.uniform(.035,.101 if long else .14),b)
    coat(g,jacket,b,long,scarf,'hood' in pose)
    g.rod(skin,(.03,0,1.376),(.047,0,1.588),.064,.069,12)
    if 'pack' in pose:
        pack(g,extra,b)
    if 'bike' in pose:
        grip = cycle(g,rng.choice((7,19,31)))
    accessories = []
    for h in (-1,1):
        first = len(g.v)
        shoulder = (.011,h*.184*b,1.352)
        elbow = (-.055,h*.233*b,1.063)
        hand = (.059,h*.24*b,.738)
        if h<0 and 'rain' in pose:
            elbow = (-.03,-.272,1.063)
            hand = (.237,-.22,1.18)
            umbrella(g,hand,extra,rng.uniform(.528,.596),rng.uniform(.126,.177))
        elif h>0 and 'bike' in pose:
            elbow = (.019,.277,1.055)
            hand = tuple(grip)
        elif h>0 and 'text' in pose:
            elbow = (.091,.237,1.075)
            hand = (.322,.075,1.265)
            phone(g,hand)
        elif h>0 and 'tote' in pose:
            elbow = (-.015,.281,1.058)
            hand = (.097,.307,.76)
            tote(g,hand)
        elif h>0 and 'speak' in pose:
            elbow = (.019,.239,1.054)
            hand = (.301,.109,1.156)
        elif (h>0 and 'pocket' in pose) or (h<0 and 'rain' not in pose and rng.random()<.59):
            elbow = (-.168,h*.251,1.09)
            hand = (.114*b,h*.103*b,.987)
        if len(g.v)>first:
            accessories.append((first,len(g.v),hand))
        p = V(hand)
        u = (p-V(elbow)).normalized()
        sleeve(g,jacket,shoulder,elbow,p-.062*u)
        if abs(hand[1])>.15 or hand[2]>1.07:
            g.rod(skin,p-.068*u,p,.034,.042)
            if hand[2]<.75:
                oval(g,skin,hand,.042,.028,.057)
                for i in range(4):
                    oval(g,skin,p+V((.028-.019*i,-h*.009,-.048+.005*i)),
                         .011,.015,.041-.003*i,6)
                oval(g,skin,p+V((.031,-h*.018,-.008)),.014,.015,.037,8)
            elif h>0 and 'speak' in pose:
                oval(g,skin,hand,.055,.04,.025)
                for i in range(4):
                    oval(g,skin,p+V((.049-.006*i,.025-.017*i,.019-.003*i)),
                         .047-.003*i,.011,.012,6)
                oval(g,skin,p+V((.007,-.036,.022)),.038,.015,.021,8)
            else:
                oval(g,skin,hand,.049,.035,.049)
                for i in range(4):
                    oval(g,skin,p+V((.026,h*.003,.032-.019*i)),.026,.026,.012,6)
                oval(g,skin,p+V((.007,-h*.027,.012)),.041,.016,.019,8)
    start = len(g.v)
    head(g,skin,hair,hat,scarf)
    if 'hood' in pose:
        hood(g,jacket)
    tilt = .428 if 'text' in pose else rng.uniform(-.144,.13)
    yaw = radians(look)
    g.v[start:] = [pt((.053,0,1.581),yaw,
                      x*cos(tilt)+z*sin(tilt),y,z*cos(tilt)-x*sin(tilt))
                   for x,y,z in g.v[start:]]
    # Weight on one hip, and a slight hunch over a phone in the drizzle.
    # Translate the rigid accessories by the displacement at the grip only.
    if 'bike' not in pose:
        lean = .165 if 'text' in pose else rng.uniform(-.024,.074)
        side = rng.choice((-1,1))*rng.uniform(.029,.066)
        def displacement(x,y,z):
            hip = max(0,1-abs(z-.92)/.81)
            return (lean*max(0,z-1),side*hip,0)
        for first,last,hand in accessories:
            du,dv,_ = displacement(*hand)
            for i in range(first,last):
                x,y,z = g.v[i]
                u,v,_ = displacement(x,y,z)
                g.v[i] = (x+du-u,y+dv-v,z)
        g.v[:] = [tuple(V(p)+V(displacement(*p))) for p in g.v]


PALETTES = [
    ("ink","charcoal","mustard","merlot"),
    ("moss","ink","oat","hide"),
    ("slate blue","ink","spice","ink"),
    ("merlot","charcoal","chalk","binding"),
    ("oat","ink","plum","pine"),
    ("indigo","charcoal","merlot","mustard"),
    ("charcoal","ink","pine","slate blue"),
    ("pine","indigo","chalk","binding"),
    ("mustard","ink","charcoal","ink"),
    ("plum","indigo","oat","hide"),
    ("ink","slate blue","oat","binding"),
    ("charcoal","indigo","merlot","ink"),
]
STYLES = [
    ("olive","raven","wool",False),
    ("peach","chestnut","bun",True),
    ("cool","amber hair","bob",False),
    ("peach","silver","short",True),
    ("umber","raven","short",False),
    ("olive","chestnut","cap",False),
    ("cool","chestnut","wool",True),
    ("peach","raven","helmet",False),
    ("olive","raven","bob",True),
    ("cool","chestnut","short",False),
]
# Station and signed offset, heading in degrees east through north,
# approximate height, palette, style, accessories and turn of the head.
CAST = [
    (-44,6.99,84,1.77,10,4,"pack",14),
    (-45.02,6.87,147,1.69,1,1,"rain",-19),
    (17,6.42,-76,1.72,3,6,"pocket",-9),
    (66.7,5.95,-53,1.68,4,2,"text pack",-6),
    (92.2,-5.97,117,1.8,1,9,"rain",14),
    (178,-6.28,124,1.74,2,4,"pack speak hood",31),
    (179.25,-6.32,35,1.7,6,1,"rain",-29),
    (225,-6.34,106,1.79,11,3,"text",5),
    (287,6.29,11,1.78,8,7,"bike pack",-26),
    # North pavement, Queen's screen. A conversation, a reader and a pair
    # studying the frontage. Keep the axis of the gate open.
    (346.8,6.37,-162,1.81,6,0,"rain",3),
    (348.12,6.1,28,1.65,3,2,"speak pack",-11),
    (365.43,7.26,-71,1.73,7,4,"text pack hood",-7),
    (377.2,6.57,112,1.67,0,1,"rain",-19),
    (378.89,6.4,45,1.79,4,3,"tote",21),
    (398.11,5.99,4,1.78,2,7,"bike pack",-28),
    # South pavement, University College.
    (405.1,-7.67,142,1.72,9,8,"rain",33),
    (406.26,-7.96,13,1.81,1,9,"speak pack hood",-15),
    (428.2,-6.79,118,1.69,2,0,"rain",-19),
    (447.4,-7.91,86,1.82,11,4,"text pack",7),
    (451.7,-6.38,166,1.72,4,1,"tote",29),
    (482.21,6.15,-61,1.68,10,6,"text rain",-5),
    (516,6.13,-139,1.78,5,5,"pack",-42),
    (517.7,6.35,-17,1.64,0,1,"rain",20),
    (557.8,-6.34,122,1.71,1,2,"tote",17),
    (618.58,5.72,77,1.66,3,9,"pack hood",-24),
    (669.8,-6.04,6,1.79,7,7,"bike pack",27),
    (720.7,5.86,95,1.71,10,8,"rain",8),
    (745.2,-6.06,45,1.8,11,3,"text",-4),
    (779.04,5.98,125,1.74,1,1,"rain",33),
    (780.43,6.02,13,1.64,8,4,"speak",10),
    (813,-6.11,103,1.77,6,9,"text hood",3),
]


def passers():
    wardrobe()
    group = collection(GROUP)
    for i,(s,d,a,height,colors,style,pose,look) in enumerate(CAST,1):
        name = f"{i:02d} | {s:g} m • {pose}"
        g = G(group,name,street(s,d,.14),orient(s)+radians(a))
        rng = Random(round(s*100)+1853)
        figure(g,rng,pose,PALETTES[colors],STYLES[style],look)
        ob = g.done()
        ob.scale = (height/1.76,)*3
        ob["station_m"] = s
        ob["pavement_offset_m"] = d

