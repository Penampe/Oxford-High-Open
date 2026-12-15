# SPDX-License-Identifier: GPL-3.0-or-later
"""High Street Building, St Mary's Quad, Oriel College.

Model of the 1909–11 north range using the massing of OSM way 62124679,
the local EA elevation extract and the architectural description in NHLE
1046662. See orielcarving for the sculptural studies. The arms are stylised.
"""
from kernel import G, pt, ways, cos, sin, pi, tau, atan2, sqrt, exp, hypot
from stmary import Face, loop, bead, head
from orielcarving import carving
from random import Random

EXCLUDE = {62124679}
OUTLINE = ways[62124679][0]
ORIGIN = (*OUTLINE[5],.14)
ANGLE = atan2(OUTLINE[3][1]-OUTLINE[8][1],OUTLINE[3][0]-OUTLINE[8][0])
GROUP = '16 / The High  •  Oriel College  •  High Street Building'


def piece(name):
    return G(GROUP,'Oriel  |  '+name,ORIGIN,ANGLE)


def volute(f,x,y,z,r,side=1,m='stone'):
    def p(i):
        a=(i/40)*tau*1.37
        d=r*(1-.881*i/40)
        return x-side*d*cos(a),z+d*sin(a)
    f.mould(m,y,[p(i) for i in range(41)],r*.159,r*.276)
    bead(f.g,*f.p(x,y,z),r*.22,r*.263,'pale',8)


def plaque(f,x,y,z,scale=1):
    # Sandstone shield, strapwork and scroll frame without a reproduced device.
    for dy,s,m in [(0,1,'stain'),(-.056,.88,'pale'),(-.091,.697,'stone')]:
        f.sheet(m,y+dy*scale,[(x+a*scale*s,z+b*scale*s) for a,b in
                             [(0,-.487),(.29,-.242),(.331,.073),(.361,.356),
                              (0,.315),(-.361,.356),(-.331,.073),(-.29,-.242)]])
    f.rod('pale',(x-.177*scale,y-.137*scale,z+.142*scale),
          (x+.133*scale,y-.137*scale,z-.132*scale),.043*scale)
    for side in (-1,1):
        volute(f,x+side*scale*.367,y-.05*scale,z+.173*scale,scale*.129,side)
        f.rod('pale',(x+side*scale*.436,y,z+.14*scale),(x+side*scale*.265,y,z-.363*scale),scale*.049)
    bead(f.g,*f.p(x,y,z+.394*scale),.107*scale,.117*scale,'stone')


def niche(f,x,y,z,h=2.41,style=0):
    """Moulded jambs and a shadowed round head behind the figure."""
    b=f.box
    g=f.g
    w=h*.412
    b('stain',x,y-.036,z+h*.428,w,.126,h*.853)
    f.sheet('stain',y-.111,head(x,z+h*.82,w,h*.19,11,0)[::-1])
    for s in (-1,1):
        for k in range(7):
            b('stone' if k%2 else 'limestone',x+s*w*.526,y-.119,
              z+h*(k+.5)*.1176,w*.213,.27,h*.113)
    f.mould('pale',y-.185,head(x,z+h*.824,w*1.121,h*.221,14,0),.086,.129)
    b('stone',x,y-.12,z+h*1.046,.136,.243,.272)
    b('pale',x,y-.23,z-.041,w+.231,.748,.154)
    b('stone',x,y-.187,z-.208,w+.058,.529,.192)
    if f.a==0:
        for off,r,m in [(.49,.021,'pale'),(.446,.012,'stone')]:
            f.mould(m,y-.232,[(x-off*w,z+.036)]+head(x,z+h*.82,2*off*w,h*.18,24,0)+[(x+off*w,z+.036)],r,r*1.28)
        for dy,dh,W,D,H,m in [(.244,.029,.716,.731,.072,'stone'),(.206,-.119,1.16,.659,.052,'pale'),
                               (.171,-.292,.896,.52,.066,'limestone'),(.142,-.341,.634,.424,.046,'pale')]:
            b(m,x,y-dy,z+dh,W*w,D,H)
        carving(f,x,y,z,h)
        return
    X,Y,_=f.p(x,y-.342,z)
    rng=Random(300+style)
    tilt=rng.uniform(-.07,.07)
    # Separate robe panels and folded arms. The head is deliberately faceless.
    for i in range(-3,4):
        d=w*.081*i
        f.rod('stone' if i%3 else 'pale',(x+d,y-.456+abs(d)*.37,z+.026),
              (x+d*.671+tilt,y-.496,z+h*.546),.068,.051,7)
    g.post('stone',X,Y,[(z+t*h,a*w) for t,a in [(0,.278),(.241,.223),(.478,.179),
                                                (.637,.215),(.703,.196),(.726,.067)]],11)
    for s in (-1,1):
        f.rod('stone',(x+s*w*.13,y-.345,z+h*.668),(x+s*w*.276,y-.442,z+h*.441),.078,.094,7)
        f.rod('pale',(x+s*w*.276,y-.442,z+h*.441),(x+s*.042,y-.588,z+h*(.56+s*tilt)),.087,.056,7)
    bead(g,*f.p(x+tilt*.57,y-.371,z+h*.79),w*.125,.081*h,'pale')
    if style%2:bead(g,*f.p(x+tilt*.57,y-.361,z+h*.847),w*.143,.041*h)


def opening(f,x,y,z,w,h,n=4,bow=0,transom=.61):
    """Mullioned glazed lights. Each segment of the bow turns in plan."""
    def pos(j):
        d=j/n-.5
        return x+w*d,y-bow*(1-4*d*d)
    g=f.g
    for j in range(n):
        u,v=pos(j)
        U,V=pos(j+1)
        X,Y,_=f.p((u+U)/2,(v+V)/2,0)
        local=Face(g,X,Y,f.a+atan2(V-v,U-u))
        pitch=hypot(U-u,V-v)
        b=local.box
        b('greenGlass' if (j+int(x*3))%9==0 else 'glass',0,-.083,z+h*.5,pitch,.066,h)
        bars=max(3,round(h/.361))
        for k in range(1,bars):
            b('lead',0,-.133,z+h*k/bars,pitch,.023,.02)
        b('lead',0,-.126,z+h*.5,.02,.031,h)
        b('stone',0,-.173,z+h*transom,pitch,.208,.103)
        b('pale',0,-.279,z+h*transom+.03,pitch,.047,.035)
        for level,m,d,H in [(z-.141,'stain',.311,.148),(z-.044,'stone',.47,.121),
                            (z+h+.047,'stone',.375,.098),(z+h+.139,'pale',.49,.068)]:
            b(m,0,-.122,level,pitch+.081,d,H)
        if bow:
            # Infill to the masonry forms a continuous canted apron.
            for level,H in [(z-.327,.248),(z+h+.261,.211)]:
                b('limestone',0,.042+bow*.292,level,pitch+.047,bow+.52,H)
    for j in range(n+1):
        u,v=pos(j)
        thick=.147 if j in (0,n) else .098
        f.box('stone',u,v-.142,z+h*.5,thick,.262,h+.182)
        f.box('pale',u,v-.276,z+h*.5,thick*.44,.056,h+.076)
        if j in (0,n):f.box('stain',u,v-.051,z+h*.5,.263,.178,h+.228)
        if j==n//2 and n%2==0:f.box('pale',u,v-.292,z+h*.5,.053,.107,h+.147)


def arch(f,x,y,z,R,H,depth,door=False):
    # Segmental vault spanning a stone recess, with individual radial voussoirs.
    rise=R*(1 if door else .709)
    sh=z+H-rise
    n=17 if door else 13
    g=f.g
    b=f.box
    curve=head(x,sh,2*R,rise,n,0)
    for j,((u,v),(U,V)) in enumerate(zip(curve,curve[1:])):
        g.face('limestone',f.p(u,y,v),f.p(u,y+depth,v),f.p(U,y+depth,V),f.p(U,y,V))
        f.sheet('ashlar',y+.018,[(u,v),(U,V),(U,z+H+.376),(u,z+H+.376)])
    b('stain',x,y+depth,z+(sh-z)*.501,2*R,.071,sh-z+.096)
    f.sheet('soot',y+depth-.044,curve[::-1])
    for side in (-1,1):
        X=x+side*(R+.104)
        b('stone',X,y+depth/2,(z+sh)*.5,.224,depth+.004,sh-z)
        b('pale',X,y-.052,sh-.017,.417,.41,.154)
        for j in range(6):
            b('ashlar',X,y-.064,(sh-z)*(j+.5)/6+z,.282,.132,(sh-z)/6-.023)
    for j in range(n):
        a=pi*j/n+.005
        A=pi*(j+1)/n-.005
        kt=j==n//2
        d=.351 if kt else .24
        def tile(t,k):
            return x+cos(t)*(R+k*d),sh+sin(t)*(rise+k*d)
        profile=[tile(a,0),tile(a,1),tile(A,1),tile(A,0)]
        front=y-(.178 if kt else .126)
        f.sheet('stone' if j%4 else 'limestone',front,profile)
        for p,q in zip(profile,profile[1:]+profile[:1]):
            g.face('grit',f.p(p[0],front,p[1]),f.p(q[0],front,q[1]),f.p(q[0],y+.049,q[1]),f.p(p[0],y+.049,p[1]))
    f.mould('pale',y-.052,head(x,sh,R*2,rise,n,0),.041,.082)
    if not door:
        opening(f,x,y+depth-.035,z+.256,2*R-.329,sh-z-.394,3,0,.668)
        return
    b('oak',x,y+depth-.126,(sh+z)*.5,2*R,.14,sh-z)
    for s in (-1,1):
        for j in range(6):b('dark',x+s*R*(j+.5)/6,y+depth-.203,(sh+z)*.5,.012,.025,sh-z)
        for Z in (z+.279,sh-.433):
            b('iron',x+s*.839,y+depth-.221,Z,.929,.076,.102)
        loop(f,x+s*.168,y+depth-.261,z+1.26,.083,.108,.018,m='gold')
    for j in range(17):
        a=j*pi/16
        f.rod('iron',(x,y+depth-.118,sh),(x+R*cos(a),y+depth-.118,sh+rise*sin(a)),.023)
    b('block',x,y+depth*.5,z-.091,R*2+.518,depth+.698,.176)


def gable(f,x,y,z,w):
    """Stepped volutes flank the top-storey dormer."""
    b=f.box
    b('ashlar',x,y+1.418,z+1.473,w*.736,2.879,3.147)
    opening(f,x,y-.05,z+.314,w*.614,2.226,4,0,.626)
    b('stone',x,y-.038,z+2.991,w*.841,.44,.121)
    b('pale',x,y-.09,z+3.12,w*.877,.399,.113)
    for side in (-1,1):
        shape=[(.498,0),(.452,.277),(.436,.757),(.371,1.018),(.352,2.82),(.3,3.08),
               (.232,3.199),(.201,3.456),(.116,3.542),(.072,3.768),(0,3.861)]
        coords=[(x+side*w*u,z+t) for u,t in shape]
        f.sheet('limestone',y-.022,coords+[(x,z+3.039),(x+w*side*.339,z+2.792),(x+w*side*.339,z)])
        f.mould('stone',y-.088,coords,.085,.128)
        volute(f,x+side*.423*w,y-.108,z+.529,.206,side)
        volute(f,x+side*.254*w,y-.119,z+3.331,.199,-side)
        b('stone',x+side*.349*w,y-.107,z+1.896,.156,.248,1.949)
        for dz in [.942,2.83]:
            b('pale',x+side*.349*w,y-.124,z+dz,.267,.3,.114)
        bead(f.g,*f.p(x+side*.396*w,y-.039,z+3.329),.132,.169)
    loop(f,x,y-.117,z+3.415,.224,.248,.062,18)
    bead(f.g,*f.p(x,y-.03,z+3.971),.147,.19,'pale')


def column(f,x,y,z,H,r,rich=False):
    g=f.g
    X,Y,_=f.p(x,y,0)
    for zz,w,h in [(.06,2.788,.122),(.137,3.18,.047),(.926,2.791,.053),(.967,3.038,.043)]:
        f.box('stone',x,y,z+H*zz,r*w,r*w,h*H)
    g.post('pale',X,Y,[(z+H*t,r*u) for t,u in
           [(.141,1.346),(.184,1.349),(.197,1.179),(.224,1.228),(.239,1),(.483,1),(.819,.842),
            (.829,.961),(.851,.964),(.862,.899),(.904,1.278),(.922,1.293)]],20)
    if rich:
        for j in range(10):
            a=j*pi/5
            g.rod('stone',(X+.802*r*cos(a),Y+.802*r*sin(a),z+.831*H),
                  (X+1.258*r*cos(a),Y+1.258*r*sin(a),z+.903*H),r*.277,.028,6)
        for side in (-1,1):
            volute(f,x+side*1.079*r,y-r*1.046,z+.917*H,r*.412,side)


def facade():
    g=piece('North range • rusticated arcades')
    rng=Random(1909)
    f=Face(g)
    b=f.box
    # x increases westwards as seen from across the High.
    for side in (-1,1):
        for wing in (False,True):
            x0=10.42 if wing else 3.063
            x1=(17.57 if side>0 else 17.917) if wing else 10.42
            X=(x0+x1)*.5*side
            w=x1-x0
            y=.479 if wing else .903
            b('ashlar',X,(11.14+y)*.5,7.479,w,11.14-y,5.877)
            b('limestone',X,(11.14+y)*.5+.588,2.24,w,9.965-y,4.971)
            b('limestone',X,10.705,10.819,w,.907,1.115)
            for k in range(2):
                u=side*(x0+w*(k+.5)/2)
                R=1.193 if wing else 1.342
                if wing:
                    b('ashlar',u,y+.701,2.239,w*.5,1.156,4.962)
                    opening(f,u,y+.06,1.049,2.444,2.872,4)
                    for dz in (.375,.573,.779):
                        b('grit',u,y+.029,dz,2.106,.143,.083)
                else:
                    arch(f,u,y,.516,R,3.478,.767)
                    b('block',u,y+.564,.113,w*.5,1.148,.911)
                    b('ashlar',u,y+.394,4.438,w*.5,.845,.385)
                W=w/4-R
                for sign in (-1,1):
                    p=u+sign*(R+.5*W)
                    b('ashlar',p,y+.562,2.312,W,1.151,4.77)
                    for j in range(11):
                        b(rng.choice(['ashlar','ashlar','limestone']),p,y-.041,.247+.395*j,W-.009,.147,.362)
                opening(f,u,y-.026,5.098,2.409 if wing else 2.253,3.366,4,.379 if wing else .143)
                plaque(f,u,y-.41,9.114,.779)
                for sign in (-1,1):volute(f,u+sign*.522,y-.357,9.054,.279,sign)
                gable(f,u,y,9.974,w*.478)
            for Z,D,H,m in [(.32,.289,.608,'block'),(.681,.298,.125,'stone'),
                            (4.322,.321,.164,'stain'),(4.467,.519,.122,'stone'),(4.631,.68,.207,'pale'),
                            (9.66,.472,.172,'stone'),(9.774,.69,.082,'stain'),(9.899,.82,.168,'pale')]:
                b(m,X,y-.088,Z,w+.037,D,H)
            for j in range(22):
                b('stone',X+w*((j+.5)/22-.5),y-.272,9.532,.146,.196,.149)
            niche(f,X,y,5.532,2.805,int(wing)+int(side))
            for dx in (x0+.119,x1-.123):
                b('stone',side*dx,y-.093,7.047,.21,.241,4.633)
            for k in (x0+.26,x1-.253):
                f.rod('lead',(side*k,y-.22,.613),(side*k,y-.22,9.53),.044)
    g.done()


def entrance():
    g=piece('Closed passage and Doric pairs')
    f=Face(g)
    b=f.box
    # A full-depth, closed entrance. St Mary's Quad is on the other side.
    arch(f,0,0,.269,1.455,3.745,2.15,True)
    b('grit',0,3.266,2.208,6.199,2.016,4.921)
    b('walk',0,6.931,.058,6.14,8.738,.218)
    for side in (-1,1):
        X=side*2.258
        b('ashlar',X,5.419,2.198,1.619,10.891,4.928)
        for j in range(11):b('limestone',X,-.046,.224+j*.398,1.587,.121,.365)
        for dx in (1.966,2.696):
            column(f,side*dx,-.412,.063,4.187,.248)
        for j in range(4):
            b('stone',X,-.283,4.305+j*.081,1.661,1.112+j*.048,.09)
        for j in range(3):
            b('pale',X+side*(j-1)*.532,-.788,4.341,.153,.132,.236)
    b('stone',0,.009,4.428,6.216,.484,.271)
    b('stone',0,5.877,4.433,6.142,10.642,.401)
    b('pale',0,-.115,4.598,6.409,1.274,.157)
    plaque(f,0,-.394,4.047,.945)
    g.part('Oriel  |  Sculptural niches and curved oriel')
    b('limestone',0,5.61,7.423,6.151,11.176,5.913)
    for side in (-1,1):
        X=side*2.184
        for j in range(12):
            b('ashlar',X,.015,4.887+j*.391,1.735,.219,.367)
        niche(f,X,-.151,5.434,2.986,int(side+1))
        b('stone',side*2.973,-.148,7.16,.251,.39,4.871)
        volute(f,side*.612,-.504,9.153,.29,side)
    opening(f,0,-.044,5.071,2.437,3.493,4,.41)
    plaque(f,0,-.502,9.217,.96)
    for z,m,w,d,h in [(9.613,'stain',6.224,.547,.123),(9.74,'stone',6.431,.848,.163),
                      (9.886,'pale',6.609,1.036,.145),(10.125,'ashlar',6.219,.572,.356)]:
        b(m,0,-.094,z,w,d,h)
    g.part('Oriel  |  Shell canopy and broken pediment')
    b('ashlar',0,2.683,12.204,6.145,5.235,4.161)
    b('limestone',0,8.611,11.817,6.167,4.889,3.434)
    for side in (-1,1):
        for u in (1.725,2.62):
            column(f,side*u,-.319,10.103,4.069,.236,True)
        for j in range(10):
            b('limestone',side*2.169,-.024,10.281+j*.404,1.767,.218,.378)
        # Small Solomonic shafts, separate from the flanking Corinthian pairs.
        X=side*1.016
        for j in range(39):
            def P(k):
                a=side*k*tau/14
                return X+.045*cos(a),-.523+.045*sin(a),10.758+k*.063
            f.rod('pale',P(j),P(j+1),.122,.122,11)
        for z in (10.706,13.191):
            b('pale',X,-.49,z,.423,.48,.193)
            b('stone',X,-.49,z+.136,.337,.412,.103)
    niche(f,0,-.136,10.82,2.711,2)
    b('stone',0,-.373,10.419,2.698,.981,.537)
    b('grit',0,-.871,10.431,2.358,.06,.348)
    # Chronogram. Blender's built-in lettering and original spacing.
    for row,title in enumerate(('E : LARGA : MVNIFICENTIA','CAECILII : RHODES')):
        g.text('stone',title,(0,-.909,10.506-row*.153),.177)
    # Shell ribs fan toward a scalloped hood under the upper cornice.
    for j in range(23):
        a=j*pi/22
        f.rod('stone',(0,-.519,13.257),(1.071*cos(a),-.35-.428*sin(a),13.249+.683*sin(a)),.036,.07)
    f.mould('pale',-.714,head(0,13.244,2.341,.786,18,0),.104,.18)
    for z,m,w,h,d in [(14.01,'stone',6.4,.172,1.026),(14.18,'pale',6.621,.185,1.287),(14.41,'stone',6.178,.333,.863)]:
        b(m,0,-.216,z,w,d,h)
    for side in (-1,1):
        p=[(side*3.204,14.304),(side*.683,15.501)]
        f.sheet('ashlar',-.461,p+[(side*.684,14.315)])
        f.mould('stone',-.556,p,.145,.39)
        f.mould('pale',-.586,[(x,z+.17) for x,z in p],.078,.414)
        volute(f,side*.945,-.686,14.716,.33,side)
        for j in range(10):
            u=j/9
            bead(g,*f.p(side*(.32+1.28*u),-.795,14.596-.227*sin(pi*u)),.091,.127,'stone')
    b('stone',0,-.171,14.945,1.593,.74,1.21)
    plaque(f,0,-.644,15.167,1.536)
    for side in (-1,1):volute(f,side*.44,-.623,15.829,.221,side)
    bead(g,*f.p(0,-.446,15.939),.137,.19,'pale')
    g.done()


def attic(g,x0,x1,y0,y1,z,h,axis=0):
    # Welsh slate slopes, flashing and lead ridge roll. Local y runs inwards.
    Y=(y0+y1)*.5
    def T(x,y,H):return (x,y,H) if not axis else (y,x,H)
    for side in (-1,1):
        a=y0 if side<0 else y1
        v=[T(x0,a,z),T(x1,a,z),T(x1,Y,z+h),T(x0,Y,z+h)]
        g.face('slate',*(v if (side<0)!=bool(axis) else v[::-1]))
        for k in range(1,14):
            u=k/14
            y=(1-u)*a+u*Y
            g.rod('lead',T(x0,y,z+h*u),T(x1,y,z+h*u),.016,n=5)
    g.rod('lead',T(x0,Y,z+h),T(x1,Y,z+h),.117,n=9)
    for x in (x0,x1):
        g.face('ashlar',T(x,y0,z),T(x,y1,z),T(x,Y,z+h))


def rear():
    g=piece('St Mary’s Quad • rear range')
    # The two courtyard returns are unequal in depth and height.
    for east in (True,False):
        x0,x1,depth,H=((-17.865,-10.33,21.17,12.09) if east else (10.01,17.739,23.431,10.315))
        X=(x0+x1)*.5
        g.box('ashlar',(X,(depth+10.867)/2,H*.5-.084),(x1-x0,depth-10.867,H+.213))
        t=x1 if east else x0
        f=Face(g,t,11.164 if east else depth,pi/2 if east else -pi/2)
        for j in range(3):
            u=(depth-11.13)*(j+.5)/3
            for k in range(3):
                opening(f,u,0,H*(k+.213)/3,2.029,H*.196,3)
        for z in [.488,H*.329,H*.661,H+.024]:
            f.box('stone',(depth-11.108)/2,-.03,z,depth-11.108,.349,.201)
        g.box('stone',(X,depth-.023,H),(x1-x0+.129,.287,.224))
        attic(g,10.669,depth,x0,x1,H,2.838,1)
    f=Face(g,0,11.2,pi)
    f.box('ashlar',0,.356,4.845,20.453,.771,10.152)
    arch(f,0,-.707,.164,1.352,3.72,.651,True)
    for side in (-1,1):
        for u in (1.872,2.484):
            column(f,side*u,-.497,.016,4.19,.186)
        for j in range(2):
            u=side*(4.776+j*3.621)
            opening(f,u,-.091,1.029,2.239,2.679)
            opening(f,u,-.102,5.279,2.114,3.226)
            gable(f,u,-.116,9.977,3.446)
        for u in (2.196,6.624):niche(f,side*u,-.187,5.642,2.413,int(u))
    for z in (.466,4.372,4.51,9.797,9.921):
        f.box('stone',0,-.103,z,20.572,.749,.193)
    opening(f,0,-.094,5.185,2.482,3.37,4,.176)
    opening(f,0,-.116,10.429,3.224,2.671,5)
    g.part('Oriel  |  Roof runs and clustered chimney pots')
    attic(g,-17.843,17.559,.94,11.171,10.231,5.027)
    for x in (-15.819,-10.336,-3.626,3.616,9.973,15.71):
        y=6.237 if abs(x)<12 else 7.679
        h=16.731 if abs(x)>9 else 16.163
        g.box('ashlar',(x,y,(h+12.135)/2),(.789,1.611,h-12.135))
        for z,w,m in [(h-.853,.904,'stone'),(h-.137,.938,'stain'),(h,1.002,'stone')]:
            g.box(m,(x,y,z),(w,w+.849,.148))
        for j in range(3):
            g.post('stain',x,y+(j-1)*.502,[(h,.154),(h+.482,.122),(h+.521,.17),(h+.587,.154),(h+.587,.028)],9)
    g.done()


def build():
    facade()
    entrance()
    rear()
