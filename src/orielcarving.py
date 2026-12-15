# SPDX-License-Identifier: GPL-3.0-or-later
"""Oriel, seven Portland stone studies for the north elevation.

Oriel's Commission of Inquiry report §§4.30, 5.5–6 describes Henry Alfred
Pegram's 1911 group. Modelled here by type, without portraits or scanned
geometry. The order, gestures, costume and insignia are interpretations.
Units in the individual studies are metres before architectural scaling.
"""
from math import cos, sin, pi, tau, exp, sqrt, atan2
from mathutils import Vector


def carving(f,x,y,z,h):
    civil=abs(x)<.1
    king=.1<abs(x)<3
    outer=abs(x)>10
    left=x<0
    hand=-1 if left else 1
    scale=h*(.467 if civil else .429 if king else .436)
    g=f.g
    def local(v):
        return f.p(x+scale*v[0],y-.351+scale*v[1],z+.064+scale*v[2])

    def rings(rows,m='stone',smooth=True):
        n=len(rows[0])
        faces=[]
        for i in range(len(rows)-1):
            for j in range(n):
                a=i*n+j
                b=i*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        top=(len(rows)-1)*n
        faces.extend((tuple(reversed(range(n))),tuple(range(top,top+n))))
        g.mesh(m,[local(v) for row in rows for v in row],faces,smooth)

    def loft(keys,fold=None,n=26,m='stone',xf=None):
        rows=[]
        for Z,X,Y,rx,ry in keys:
            row=[]
            for j in range(n):
                a=tau*j/n
                q=fold(a,Z) if fold else 0
                v=(X+(rx+q)*sin(a),Y-(ry+q)*cos(a),Z)
                row.append(xf(*v) if xf else v)
            rows.append(row)
        rings(rows,m)

    def egg(p,r,m='stone',n=10,xf=None):
        X,Y,Z=p
        rx,ry,rz=r
        def key(t):
            return Z+rz*sin(t),X,Y,rx*cos(t),ry*cos(t)
        loft([key((i/(n//2)-.5)*3.04) for i in range(n//2+1)],n=n,m=m,xf=xf)

    def pipe(path,r,m='stone',n=8,xf=None,bend=False):
        pts=[Vector(xf(*p) if xf else p) for p in path]
        if bend:
            # Cubic transitions from sleeve to elbow to cuff and along
            # the coiffure. Radius is interpolated on each segment.
            pts0,pts=pts,[]
            rr=[]
            for j,(a,b) in enumerate(zip(pts0,pts0[1:])):
                u=(b-pts0[max(0,j-1)])*.5
                v=(pts0[min(j+2,len(pts0)-1)]-a)*.5
                for k in range(4):
                    t=k*.25
                    q=t*t*(3-2*t)
                    pts.append((1-q)*a+q*b+t*(1-t)*((1-t)*u-t*v))
                    rr.append((1-q)*r[j]+q*r[j+1])
            pts.append(pts0[-1])
            r=rr+[r[-1]]
        rows=[]
        U=None
        for i,p in enumerate(pts):
            T=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            U=T.orthogonal().normalized() if U is None else (U-U.dot(T)*T).normalized()
            V=T.cross(U)
            w=r[i] if isinstance(r,(list,tuple)) else r
            rows.append([p+w*(U*cos(j*tau/n)+V*sin(j*tau/n)) for j in range(n)])
        rings(rows,m)

    def flap(path,thick=.017,m='stone'):
        # Two parallel faces, with a narrow return along every exposed edge.
        a=path[0]
        if (Vector(path[1])-Vector(a)).cross(Vector(path[2])-Vector(a)).y>0:
            path=path[::-1]
        rings([path[::-1],[(u,v+thick,w) for u,v,w in path[::-1]]],m,False)

    def panel(X,Y,Z,w,d,h,m='stone'):
        f.box(m,x+scale*X,y-.351+scale*Y,z+.064+scale*Z,w*scale,d*scale,h*scale)

    def fingers(u,v,w,sgn,fall=False):
        egg((u,v,w),(.044,.035,.058),n=12)
        for i in range(4):
            j=i-1.5
            if fall:
                a=u+j*.017
                q=w-.078+.004*j*j
                path=[(a,v-.018,w-.002),(a,v-.029,q+.013),(a-.009*sgn,v-.02,q)]
            else:
                a=w+j*.018
                path=[(u,v-.023,a),(u-sgn*.058,v-.044,a-.004),
                      (u-sgn*(.078-.003*j*j),v-.038,a-.023)]
            pipe(path,[.011,.010,.007])
        pipe([(u+sgn*.014,v-.015,w+.031),(u-sgn*.016,v-.04,w+.054),
              (u-sgn*.046,v-.035,w+.037)],[.017,.015,.009])

    # Build the face around a local horizontal eye line. The visor-like
    # brows and scooped orbits are part of the same surface as the cheeks.
    yaw=(-.11 if civil else -hand*(.21 if king else .31 if outer else .12))
    pitch=.216 if civil else .159 if left else .107
    eye=1.626 if civil else 1.617 if king else 1.60 if outer else 1.63
    drift=.014 if civil else .018*hand
    def head(u,v,w):
        a=v*cos(pitch)-w*sin(pitch)
        return (drift+u*cos(yaw)-a*sin(yaw),-.034+u*sin(yaw)+a*cos(yaw),
                eye+w*cos(pitch)+v*sin(pitch))
    def face(u,v,w):
        def gauss(a,b,c,d):
            return exp(-((abs(u)-a)/b)**2-((w-c)/d)**2)
        if v<0:
            v+=.019*gauss(.036,.023,.001,.017)-.012*gauss(.045,.026,-.027,.025)
            v-=.013*gauss(.032,.031,.022,.014)+.009*gauss(0,.024,-.08,.014)
        return head(u,v,w)
    loft([(-.112,0,-.063,.021,.018),(-.106,0,-.04,.042,.058),
          (-.094,0,-.018,.058,.077),(-.072,0,-.008,.074,.087),
          (-.057,0,-.004,.076,.095),(-.042,0,.003,.079,.099),
          (-.03,0,.004,.082,.098),(-.018,0,.005,.084,.098),
          (-.007,0,.004,.084,.098),(.001,0,.004,.085,.098),
          (.011,0,.004,.086,.098),(.022,0,.005,.087,.099),
          (.037,0,.005,.088,.099),(.064,0,.01,.088,.097),
          (.09,0,.013,.076,.083),(.111,0,.014,.05,.06),
          (.126,0,.012,.019,.02)],n=40,xf=face)
    loft([(-.048,0,-.104,.009,.011),(-.039,0,-.103,.019,.028),
          (-.03,0,-.104,.017,.03),(-.013,0,-.098,.013,.026),
          (.012,0,-.096,.011,.014),(.028,0,-.095,.016,.01)],n=16,xf=head)
    for d in (-1,1):
        egg((d*.017,-.104,-.037),(.01,.012,.008),xf=head)
        egg((d*.015,-.114,-.043),(.005,.003,.003),'stain',xf=head)
        egg((d*.083,-.006,-.021),(.015,.018,.033),xf=head)
        pipe([(d*.087,-.018,-.028),(d*.097,-.014,-.002),(d*.094,.003,.005),
              (d*.089,.01,-.012),(d*.088,.004,-.035)],.004,xf=head)
        egg((d*.036,-.071,-.002),(.022,.016,.013),xf=head)
        egg((d*.035,-.087,-.004),(.0045,.0018,.0046),xf=head)
        for lid in (-1,1):
            pipe([(d*(.016+.041*j/8),-.087+.017*(j/8)**2,
                   -.003+lid*.006*sin(j*pi/8)) for j in range(9)],
                 .0038 if lid>0 else .0026,xf=head)
        pipe([(d*.011,-.105,.016),(d*.031,-.103,.025),
              (d*.052,-.088,.025),(d*.071,-.062,.013)],
                 [.004,.007,.006,.002],xf=head,bend=True)
        if civil or king or (outer and left):
            pipe([(d*.003,-.107,-.047),(d*.019,-.11,-.052),
                  (d*.034,-.102,-.06),(d*.049,-.09,-.059 if king else -.072)],
                 [.008,.012,.01,.004],xf=head,bend=True)
            for k in range(3):
                pipe([(d*.006,-.111,-.043-k*.005),(d*.021,-.121,-.047-k*.005),
                      (d*.035,-.111,-.054-k*.005),(d*.048,-.093,-.061-k*.004)],
                     [.001,.002,.0016,.0009],xf=head)
        if king or (not civil and not outer and left):
            pipe([(d*.055,-.057,-.068),(d*.046,-.078,-.095),
                  (d*.027,-.086,-.117),(d*.007,-.083,-.126 if left else -.148)],
                 [.017,.026,.023,.012],xf=head,bend=True)
            for k in range(3):
                pipe([(d*(.012+k*.015),-.102+.004*k,-.077+.004*k),
                      (d*(.014+k*.013),-.111+.004*k,-.106+.005*k),
                      (d*(.007+k*.009),-.099+.004*k,(-.129 if left else -.148)+.005*k)],
                     [.004,.008,.003],xf=head,bend=True)
    for j in (-1,0,1):
        pipe([(u,-.103+.012*(u/.033)**2,-.067+.0037*j-.004*(u/.033)**2)
              for u in [-.033,-.022,-.008,0,.008,.022,.033]],
             .0019 if not j else .0034,'stone' if j else 'stain',xf=head)
    # Swept hair at the temples around a receding parting.
    for j in range(13):
        a=.97+j*(tau-1.94)/12
        u,v=.086*sin(a),-.096*cos(a)
        pipe([(u*.64,.012+v*.72,.097),(u*.94,v*.93,.071),
              (u*1.02,v*.99,.029),(u,v+.015,-.013 if j in (0,12) else -.057)],
             [.015,.018,.014,.005],xf=head,bend=True)
    if not king and (civil or not outer):
        for j in range(10):
            u=-.071+j*.015
            lock=[(u,-.074+.022*(u/.07)**2,.071+.009*cos(j)),
                  (u-.016,-.058,.101-.022*(u/.07)**2),
                  (u-.012,-.025,.121-.026*(u/.07)**2+.005*sin(j)),
                  (u+.003,.049,.112-.023*(u/.07)**2),
                  (u,.088,.078-.019*(u/.07)**2)]
            pipe(lock,[.007,.013,.014,.014,.006],xf=head,bend=True)
            for i in (-1,1):
                pipe([(a+i*.005,b-.006,c+.012) for a,b,c in lock],
                     [.001,.002,.0025,.002,.001],xf=head,bend=True)
    egg((drift*.6,.009,1.481),(.079,.083,.142),n=16)
    for d in (-1,1):
        X=d*.099
        step=-.049 if d*hand>0 else .015
        egg((X,step-.041,.046),(.066,.136,.043),n=14)
        loft([(.001,X,step-.043,.064,.13),(.023,X,step-.043,.067,.136)],n=16)
        if civil:
            loft([(.051,X,step,.083,.092),(.084,X,step-.014,.079,.11),
                  (.115,X,step,.08,.089),(.147,X,step+.013,.072,.078),
                  (.175,X,step,.078,.085),(.331,X,step*.88,.074,.079),
                  (.457,X,step*.77,.08,.079),(.533,X,step*.73,.073,.081),
                  (.582,X,step*.93,.085,.09),(.763,X,step*.43,.093,.101),
                  (.967,.72*X,0,.107,.114)],n=18)
            pipe([(X,step-.114,.09),(X,step-.075,.157),(X,step*.76-.08,.461),
                  (X,step*.92-.09,.579),(X,step*.43-.096,.748)],[.005,.004,.006,.007,.008],bend=True)
            for a0,z0,z1 in [(-1,.105,.148),(1,.166,.204)]:
                pipe([(X+a0*.063,step-.025,z0),(X,step-.075,(z0+z1)*.5),
                      (X-a0*.058,step-.034,z1)],[.002,.008,.002],bend=True)
    if civil:
        loft([(.728,0,0,.225,.154),(.74,0,-.002,.228,.157),
              (.982,0,.007,.206,.16),(1.126,.005,.004,.184,.139),
              (1.259,.014,-.001,.207,.152),(1.355,.015,.004,.223,.14),
              (1.418,.018,.014,.232,.12),(1.454,.017,.017,.198,.115),
              (1.492,.015,.018,.082,.084)],lambda a,t:.006*cos(a*8+t*1.9),38)
        flap([(-.087,-.135,1.419),(.002,-.168,1.147),(.113,-.131,1.427),(.014,-.092,1.498)],.063,'pale')
        for d in (-1,1):
            flap([(.012,-.174,1.127),(.012+d*.149,-.124,1.366),
                  (.012+d*.104,-.14,1.379),(.012+d*.147,-.125,1.405),
                  (.012+d*.076,-.124,1.474)],.057)
            flap([(.012,-.157,1.436),(.012+d*.045,-.164,1.396),
                  (.012+d*.081,-.129,1.478),(.012+d*.015,-.124,1.49)],.051,'pale')
            pipe([(d*.019,-.174,1.12),(d*.021,-.163,.962),
                  (d*.074,-.164,.814),(d*.162,-.12,.727)],.009)
            pipe([(d*.099,-.132,1.002),(d*.186,-.078,.98)],.017)
        pipe([(.014,-.152,1.446),(.014,-.174,1.404),(.01,-.172,1.299),
              (.012,-.168,1.201)],[.025,.014,.029,.01])
        for j in range(4):egg((.021,-.169,1.113-.068*j),(.012,.008,.012),'pale')
        pipe([(.021+.132*j/16,-.17+.051*(j/16)**2,1.043-.057*sin(j*pi/16))
              for j in range(17)],.004)
        for d in (-1,1):
            elbow=(d*.267,-.011,1.112)
            wrist=(.282,-.118,.861) if d>0 else (-.119,-.158,1.009)
            pipe([(d*.151,.012,1.393),(d*.214,.004,1.365),elbow,
                  tuple((u+v)*.5 for u,v in zip(elbow,wrist)),wrist],[.066,.081,.073,.068,.05],n=14,bend=True)
            pipe([tuple(u*.128+v*.872 for u,v in zip(elbow,wrist)),wrist],[.055,.051],'pale',12)
            for j in range(3):
                a=1.134+j*.022
                pipe([(d*.286,-.065,a-.014),(d*.247,-.086,a),(d*.202,-.066,a+.027)],
                     [.003,.009,.002],bend=True)
        fingers(-.089,-.167,.994,-1)
        fingers(.281,-.128,.819,1,True)
        def hat(u,v,w):return (.287+w,-.114+v,.617-u)
        loft([(-.008,0,0,.164,.149),(.009,0,0,.169,.153),(.021,0,0,.099,.091),
              (.037,0,0,.098,.091),(.046,0,0,.095,.087),(.102,0,0,.086,.077),
              (.113,0,0,.076,.064)],xf=hat)
        return

    # Front pleats recede under the elbows. Vary the ridges continuously
    # instead of attaching individual rods to the hems.
    def fold(a,t):
        k=9 if outer else 12
        b=k*a+hand*(1.75*t+.71*sin(3.2*t+3*a))
        return (.023*cos(b)+.004*cos(b*2)+.008*sin(a*5+3*t))*max(.24,1.1-.61*t)
    robes=[(.067,0,0,.272,.161),(.12,0,0,.269,.159),(.51,.012*hand,-.008,.241,.161),
           (.77,.013*hand,.002,.212,.156),(1.04,0,.01,.194,.159),
           (1.173,0,.008,.189,.14),(1.327,drift,0,.221,.153),
           (1.422,drift,0,.239,.142),(1.47,drift,.005,.206,.111),
           (1.504,drift,.01,.105,.09)]
    def sample(t):
        for lo,hi in zip(robes,robes[1:]):
            if t<=hi[0]+1e-6:
                w=(t-lo[0])/(hi[0]-lo[0])
                return tuple(a+w*(b-a) for a,b in zip(lo,hi))
    loft([sample(.067+j*1.437/32) for j in range(33)],fold,56)
    def garment(a,t):
        _,X,Y,rx,ry=sample(t)
        q=fold(a,t)
        return X+(rx+q)*sin(a),Y-(ry+q)*cos(a),t
    for d in (-1,1):
        edge=[garment(d*(.22+.21*sin(j*.192)+.06*hand),.088+j*.052) for j in range(27)]
        pipe(edge,.018,'pale')
        pipe([garment(d*(.235+.21*sin(j*.192)+.06*hand)+d*.116,.088+j*.052) for j in range(27)],.009)
        for j in range(4):
            top=1.449-j*.046
            pipe([garment(d*(.034+u*.146),top+.035*u/9-.027*sin(pi*u/9)) for u in range(10)],.011)
    for h0 in (.09,.119):
        pipe([garment(tau*j/56,h0) for j in range(57)],.01)
    # Overlapping mantle, scalloped chains and central clasp.
    for j in range(2 if king else 1):
        chain=[garment(1.2*u/18,1.232+.177*(u/18)**2-.052*j) for u in range(-18,19)]
        pipe(chain,.012)
        if king:
            for u,v,w in chain[::2]:egg((u,v-.007,w),(.016,.014,.02),'pale')
    egg((.003,-.166,1.209),(.051,.025,.062),'pale',14)
    for j in range(8):
        egg((.003+.031*cos(j*pi/4),-.185,1.209+.039*sin(j*pi/4)),(.009,.006,.009))
    egg((.003,-.191,1.209),(.021,.01,.022))
    for d in (-1,1):
        high=(d==hand)
        at=1.136 if high else .967
        if king:at+=.042 if not left else -.019
        if not king and high and not outer:at=.989 if left else 1.316
        if not king and not high and not left:at=1.012
        elbow=(d*.253,-.064,1.046 if high else .962)
        wrist=(d*(.204 if high else .096),-.204,at)
        if high and not king and not outer and not left:wrist=(.131,-.204,at)
        pipe([(d*.154,.007,1.411),(d*.211,-.011,1.383),
              (d*.249,-.026,1.211),elbow,
              tuple((u+v)*.5 for u,v in zip(elbow,wrist)),wrist],
             [.071,.092,.095,.1,.077,.059],n=16,bend=True)
        for k in range(3):
            t=.19+.098*k
            a=tuple(u*t+v*(1-t) for u,v in zip(elbow,wrist))
            b=tuple(u*(t+.05)+v*(.95-t) for u,v in zip(elbow,wrist))
            pipe([a,b],[.074+.006*k,.072+.006*k],n=14)
        fingers(wrist[0]-d*.021,-.222,at,d)
    if king:
        # Crown rim, paired arches and finial.
        loft([(.052,0,.001,.098,.105),(.064,0,0,.106,.112),
              (.071,0,0,.1,.109),(.092,0,0,.106,.112),(.099,0,0,.11,.116),
              (.118,0,0,.103,.102),(.147,0,0,.078,.079),(.161,0,0,.032,.038)],xf=head)
        for j in range(12):
            a=j*tau/12
            egg((.106*sin(a),-.113*cos(a),.081),(.009,.01,.009),'pale',xf=head)
            if j%2==0:
                pipe([(.109*sin(a)*cos(t),-.11*cos(a)*cos(t),.107+.061*sin(t))
                      for t in [i*pi/16 for i in range(9)]],.008,'pale',xf=head)
            else:
                egg((.099*sin(a),-.105*cos(a),.12),(.015,.016,.021),'pale',xf=head)
        egg((0,0,.177),(.018,.018,.019),xf=head)
        pipe([(0,0,.181),(0,0,.222)],.006,xf=head)
        pipe([(-.016,0,.207),(.016,0,.207)],.006,xf=head)
        egg((-.069*hand,-.194,1.054),(.075,.075,.075),n=16)
        pipe([(-.069*hand,-.204,1.121),(-.069*hand,-.204,1.178)],.009)
        pipe([(-.096*hand,-.204,1.153),(-.042*hand,-.204,1.153)],.009)
        pipe([(.154*hand,-.242,.684),(.154*hand,-.242,1.414)],.013)
        for Z in (.703,1.321,1.376,1.403):
            egg((.154*hand,-.242,Z),(.023,.023,.019),'pale')
    else:
        # A closed book held against the body and an embroidered tab.
        panel(.067*hand,-.185,1.067,.185,.07,.253,'pale')
        for v in (-.146,-.224):panel(.067*hand,v,1.067,.2,.015,.266)
        panel(.067*hand,-.237,1.08,.012,.018,.103,'pale')
        panel(.067*hand,-.237,1.098,.073,.018,.013,'pale')
        if outer and left:
            loft([(.058,0,0,.091,.109),(.068,0,0,.154,.158),
                  (.078,0,0,.154,.158),(.084,0,0,.104,.107),
                  (.149,0,.009,.087,.098),(.169,0,0,.051,.062)],xf=head)
        elif outer:
            loft([(.053,0,0,.093,.113),(.07,0,0,.102,.119),
                  (.122,0,.005,.114,.105),(.253,0,.002,.012,.055)],xf=head)
            pipe([(0,-.122,.069),(0,-.104,.13),(0,-.054,.25)],.008,'pale',xf=head)
