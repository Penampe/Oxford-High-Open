# SPDX-License-Identifier: GPL-3.0-or-later
"""Original niche studies for Oxford High Open, 2026-12-14.

This is an imaginary academic cycle. A reader and a dial maker flank an
oxlip in a mandorla. The south porch has two ears of wheat and seed bosses.
The same vocabulary links the two sites without modelling modern carvings.
Dimensions below are fractions of the height of a niche, front facing -Y.
"""
from math import pi, tau, sin, cos
from sculpt import Carver, curve, pair

def leaf(c, root, mid, end, width, hue='carve', rib=True):
    """Fold both edges back around a keel. Close the back for raking light."""
    rows=[]
    steps=9
    centres=curve([root,mid,end],steps)
    for i,(x,y,z) in enumerate(centres):
        p,q=centres[max(i-1,0)],centres[min(i+1,2*steps)]
        dx,dz=q[0]-p[0],q[2]-p[2]
        f=max(.0001,(dx**2+dz**2)**.5)
        a=sin(pi*i/(2*steps))**.85
        w=width*(.048+.96*a)*(.945+.064*cos(i*pi*5/steps))
        rows.append([(x+dz/f*w*u,y+width*v*(a+.08),z-dx/f*w*u) for u,v in
                     ((0,-.37),(.55,-.19),(1,.04),(.95,.19),(.39,.21),
                      (0,.18),(-.39,.21),(-.95,.19),(-1,.04),(-.55,-.19))])
    c.skin(rows,hue)
    if rib:
        c.sweep([(x,y-width*.39*sin(pi*j/(2*steps)),z) for j,(x,y,z) in enumerate(centres)],
                [width*(.116-.04*j/steps) for j in range(len(centres))],hue,n=8,k=1)
        if width>.033:
            for j in (5,9,12):
                x,y,z=centres[j]
                X,Y,Z=centres[j+3]
                dx,dz=X-x,Z-z
                f=max(.001,(dx*dx+dz*dz)**.5)
                for side in (-1,1):
                    w=width*side*.64*sin(pi*(j+3)/(2*steps))
                    c.sweep([(x,y-width*.367,z),
                             ((x+X)/2+dz*w*.378/f,(y+Y)/2-width*.328,(z+Z)/2-dx*w*.378/f),
                             (X+dz*w/f,Y-width*.12,Z-dx*w/f)],
                            [width*.046,width*.041,width*.012],hue,n=6,k=2)

def blossom(c, centre, r, count=5):
    x,y,z=centre
    for i in range(count):
        a=(i+.19)*tau/count
        def p(ratio,depth):
            return (x+sin(a)*r*ratio,y+depth*r,z+cos(a)*r*ratio)
        leaf(c,p(.05,0),p(.63,-.22),p(.97,-.42),r*.34,'pale',False)
    c.bead((x,y-.27*r,z),(.27*r,.246*r,.27*r),'carve',14)
    for i in range(7):
        a=i*tau/7
        c.bead((x+.2*r*cos(a),y-.418*r,z+.2*r*sin(a)),r*.062,'pale',6)

def console(c):
    # A projecting fan of leaves under a beaded double ledge.
    c.loft([(-.184,.061,.048,0,.089),(-.154,.081,.071,0,.079),
            (-.083,.188,.154,0,.042),(-.065,.236,.178,0,.017),
            (-.051,.239,.176,0,.016),(-.038,.222,.163,0,.011),
            (-.018,.246,.193,0,.009),(.002,.246,.191,0,.006)],12,'stone')
    for i in range(-3,4):
        a=i*.393
        leaf(c,(sin(a)*.044,.008,-.165),(sin(a)*.145,-cos(a)*.075,-.101),
             (sin(a)*.22,-cos(a)*.166,-.052),.034,'carve')
    c.torc(0,.01,-.039,.231,.171,.008,'pale',32)
    c.bead((0,.069,-.188),(.048,.041,.039),'carve',14)

def stem(c):
    for s in (-1,1):
        c.sweep([(0,.009,.077),(s*.141,.019,.289),(s*.19,.017,.503),
                 (s*.141,.032,.749),(0,.017,.969)], [.032,.024,.022,.027,.017],'carve',10,6)
        c.sweep([(0,-.042,.13),(s*.103,-.084,.263),(s*.089,-.076,.392),
                 (s*.061,-.103,.441)], [.018,.013,.011,.009],'pale',8,5)
        for j in range(3):
            h=.159+j*.13
            leaf(c,(0,-.074,h),(s*.078,-.128,h+.045),
                 (s*(.121-.013*j),-.099,h+.145),.044)
        blossom(c,(s*.09,-.109,.62-s*.033),.091,5)
        c.sweep([(0,-.071,.438),(s*.066,-.092,.51),(s*.09,-.104,.62-s*.033)],.013)
    c.sweep([(0,-.012,.014),(0,-.103,.21),(.009,-.121,.536),(0,-.126,.799)],.021)
    blossom(c,(0,-.131,.789),.122,6)
    for h,w in ((.033,.104),(.06,.076),(.101,.141)):
        c.torc(0,0,h,w,w*.88,.019)

def hand(c,wrist,tip,sign):
    palm=pair(wrist,tip,.66)
    c.sweep([wrist,palm,tip],[.021,.027,.015],n=12)
    for j in range(4):
        x,y,z=tip
        z+=(j-1.5)*.0085
        a=(x+sign*.008,y-.004,z)
        b=(x-sign*(.018+.004*sin(j)),y-.012,z+.004)
        c.sweep([palm,a,b,(b[0]-sign*.006,b[1]+.008,b[2])],
                [.0064,.0061,.005,.003],n=8,k=3)
    c.sweep([palm,(tip[0]+.006*sign,tip[1]-.009,tip[2]+.03),
             (tip[0]-.013*sign,tip[1]-.012,tip[2]+.019)],[.009,.008,.005])

def codex(c):
    # Fanned leaves with an inclined top edge, incised ruling, a folded corner
    # and leather boards. The reader looks down into the book.
    for side in (-1,1):
        def p(u,v,w=0):
            return (side*(u*.135+.004),-.219+.054*u+.044*v+w,
                    .51+.168*v+.031*u+.008*sin(pi*u))
        def page(v0,v1,depth,m):
            uvals=[i/12 for i in range(13)]
            c.skin([[p(u,k,depth) for u in uvals] for k in (v0,v1)],
                   m,loop=False,cap=False,reverse=side<0)
        page(-.046,1.025,0,'recess')
        for j in range(7):
            page(-.017+.005*j,.996-.006*j,.004+.003*j,'carve')
        for u in (0,1):
            c.skin([[p(u,v,w) for w in (0,.021)] for v in (0,1)],'stone',loop=False,cap=False)
        for u in (.091,.942):
            c.sweep([p(u,v,-.003) for v in (.051,.41,.946)],.002,'stone',6,2)
        for v in (.051,.946):
            c.sweep([p(u,v,-.003) for u in (.091,.38,.75,.942)],.002,'stone',6,2)
        for i in range(8):
            for start,end in ((.166,.429),(.496,.871 if i%3 else .712)):
                c.sweep([p(u,.147+.091*i,-.004) for u in (start,(start+end)*.5,end)],
                        [.001,.0018,.0011],'stone',6,2)
        for u in (.125,.921):
            for v in (.086,.908):
                c.bead(p(u,v,-.006),.004,'pale',10)
        for v in (-.029,1.015):
            c.sweep([p(u,v,0) for u in (0,.25,.69,1)],.007,'stone',7,2)
        c.sweep([p(1,-.04),p(1,.49),p(1,1.01)],.006,'stone')
    c.sweep([(0,-.22,.497),(0,-.204,.557),(0,-.174,.682)],.009)
    c.sweep([(-.031,-.212,.513),(-.042,-.202,.486),(-.023,-.193,.41)],.008,'stone')

def dial(c):
    def p(a,r,y=-.187):return (r*cos(a),y,.583+r*sin(a))
    for r,w in ((.136,.013),(.103,.004),(.075,.004)):
        c.sweep([p(tau*i/60,r) for i in range(61)],w,'pale',10,1)
    for i in range(36):
        a=tau*i/36
        c.sweep([p(a,.111 if i%3 else .099),p(a,.13)],.0029,'carve',6,1)
    for i in range(6):
        a=i*pi/3
        c.sweep([p(a,.006),p(a+.19,.053),p(a,.101)],.0075,'carve')
    c.bead((0,-.198,.583),.022,'pale',16)
    c.sweep([p(.83+pi,.093,-.208),p(.83,0,-.212),p(.83,.123,-.206)],
            [.006,.009,.003],'carve',10)
    c.sweep([(cos(tau*j/24)*.018,-.185,.74+.019*sin(tau*j/24)) for j in range(25)],.006,n=7,k=1)

def scholar(c, reader):
    side=1 if reader else -1
    h=.843 if reader else .864
    turn=.186*side
    pitch=-.305 if reader else .085
    def face(p):
        a,b,d=p
        y=b*cos(pitch)+d*sin(pitch)
        z=-b*sin(pitch)+d*cos(pitch)
        return (.012*side+.102*(a*cos(turn)-y*sin(turn)),
                -.067+.102*(a*sin(turn)+y*cos(turn)),h+.102*z)
    # Turn the reader down towards the book in the local -Y frame.
    head=c.sub(face)
    head.face(man=reader,crown=False,beard=reader,fine=True)
    if reader:
        head.loft([(.585,.65,.706,0,.046),(.676,.723,.79,0,.037),
                   (.818,.655,.735,-.062,.094),(.912,.345,.422,-.174,.111),
                   (.971,.091,.087,-.207,.126)],32,rip=lambda a,z:.049*cos(9*a))
        head.torc(0,.053,.607,.672,.73,.052)
        head.bead((-.207,.124,.982),.087)
    else:
        for s in (-1,1):
            for i in range(3):
                c.sweep([(s*.057,-.07,.869),(s*(.066+.007*i),-.075,.781),
                         (s*(.096+.016*i),-.072,.747),(s*.082,-.087,.67)],
                        [.008,.014,.013,.003])
    def folds(a,z):
        return (.048+.028*cos(5*z))*(sin(17*a+3*z)+.55*cos(9*a-2*z)+.31*sin(27*a))
    c.loft(curve([(.022,.192,.127,-.012*side,.011),(.048,.199,.117,-.012*side,.009),
                  (.197,.163,.116,0,.003),(.362,.158,.128,.004*side,0),
                  (.506,.119,.082,.015*side,.01),(.645,.143,.097,0,0),
                  (.722,.154,.082,0,0),(.753,.119,.073,0,-.017),(.781,.054,.061,0,-.028)],6),
           84,rip=folds)
    for s in (-1,1):
        c.bead((s*.061,-.083,.024),(.045,.079,.024),n=16)
        # Broad pendent sleeves with an inset on the wrist.
        shoulder=(s*.129,-.026,.695)
        elbow=(s*.168,-.071,.492+s*.011)
        end=(s*.119,-.184,.562+s*.028) if reader else (s*.109,-.193,.58+s*.063)
        wrist=(s*.149,-.147,end[2]-.031)
        c.sweep([shoulder,(s*.156,-.039,.635),elbow,pair(elbow,wrist,.54),wrist],
                [.056,.058,.06,.052,.032],n=22,k=4)
        hand(c,wrist,end,s)
        for i in range(3):
            u=.52+i*.106
            c.sweep([pair(elbow,wrist,u),pair(elbow,wrist,u+.067)],
                    [.054-i*.004,.052-i*.004],'stone',16,1)
        for i in range(5):
            u=s*(.178-.018*i)
            c.sweep([(s*.184,-.076,.507),(u,-.091,.422-.014*i),
                     (u*.99,-.103,.354-.021*i),(s*.11,-.061,.23-.018*i)],
                    [.009,.015,.017,.004],n=10)
        c.sweep([(s*.065,-.064,.756),(s*.108,-.104,.702),
                 (s*.086,-.132,.626),(.004*side,-.128,.563)], [.021,.027,.022,.011])
        for j in range(7):
            a=(j+1)*.195
            c.bead((s*.126*cos(a),-.098-.027*sin(a),.705-.086*sin(a)),.0067,'pale',8)
    # A continuous cloth edge. The lower hem has more slack on one side.
    rows=[]
    for j in range(43):
        v=j/42
        row=[]
        for i in range(39):
            u=i/38
            dip=sin(pi*u)
            z=.497-.051*u-.104*dip-v*(.054+.091*u+.088*dip)
            x=side*(.301*u-.153+.013*v*v)
            y=-.064-.088*dip+.016*cos(23*v+u*3.7)*(.25+.75*dip)-.014*v*dip
            row.append((x,y,z))
        rows.append(row)
    c.skin(rows,loop=False,cap=False,reverse=side>0)
    for row in (rows[0],rows[-1]):c.sweep(row,.0065,n=8,k=1)
    c.skin([rows[-1],[(x*.8,y+.097,z+.021) for x,y,z in rows[-1]]],
           loop=False,cap=False,reverse=side>0)
    for i in range(9):
        x=(i-4)*.035
        c.sweep([(x*.76,-.105+.27*abs(x),.367),(x+.01*side,-.118+.19*abs(x),.21),
                 (x*1.13,-.133+.27*abs(x),.069),(x*1.18,-.12+.21*abs(x),.046)],
                [.004,.013,.01,.004],n=9)
    if reader:codex(c)
    else:dial(c)

def gate(front,x,y,z,size,role):
    def local(p):
        return front.p((x+size*p[0],y+size*p[1],z+size*p[2]))
    c=Carver(front.g,local)
    console(c)
    if role:scholar(c,role<0)
    else:stem(c)

def church(front,side):
    """A sheaf of wheat within a stone urn, plus two foliate bosses."""
    c=Carver(front.g,lambda p:front.p(*p))
    def at(x,y,z,scale):
        return c.sub(lambda p:(side*x+p[0]*scale,y+p[1]*scale,z+p[2]*scale))
    q=at(1.787,-1.632,6.886,.91)
    q.loft([(-.137,.14,.122,0,.026),(-.069,.221,.19,0,.03),(-.012,.222,.191,0,.029),
            (.013,.136,.123,0,.009),(.083,.087,.084,0,0),(.137,.176,.16,0,0),
            (.24,.203,.183,0,0),(.337,.152,.142,0,0),(.411,.182,.168,0,0)],24,
           'stone',lambda a,z:.051*sin(14*a))
    q.torc(0,0,.396,.184,.169,.022,'pale')
    for j in range(-2,3):
        x=j*.082
        h=.963-.075*abs(j)
        q.sweep([(x*.31,0,.355),(x*.77,-.044,.57),(x,-.093,h)], [.021,.015,.009])
        for k in range(7):
            p=x*(.82+.028*k)
            z=h-.223+.029*k
            s=1 if k%2 else -1
            leaf(q,(p,-.077,z),(p+.023*s,-.108,z+.054),(p+.045*s,-.087,z+.083),
                 .025,'pale',False)
    for s in (-1,1):
        leaf(q,(.017*s,-.124,.37),(.106*s,-.163,.478),(.251*s,-.099,.657),.059)
    for x,y,z,r in ((1.464,-.507,4.514,.72),(.605,-1.965,5.727,.68)):
        q=at(x,y,z,r)
        q.bead((0,.043,0),(.212,.114,.193),'stone',18)
        for s in (-1,1):
            for j in (-1,1):
                leaf(q,(0,.023,0),(.249*s,-.066,.079*j),(.482*s,.031,.196*j),.084)
        blossom(q,(0,-.091,0),.206,7)
