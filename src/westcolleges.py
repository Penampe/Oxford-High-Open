# SPDX-License-Identifier: GPL-3.0-or-later
"""Turl Street to St Mary's Passage, north side of the High.

Coordinates measured in a local frame from OpenStreetMap ways (ODbL).
The EA surface crop locates the two tower peaks. Jackson's bay count
and oriels follow his description quoted by Oxford History, High 24–31.
The standing All Saints church is now the library of Lincoln College.
Small carving, colours, glazing and shop trades are interpretations.
"""
from kernel import G, pt, rot, ways, col
from mathutils import Matrix, Vector
from math import atan2, pi, tau, sin, cos, sqrt
from random import Random

EXCLUDE = {297710648, 301661553, 301661556, 297710652, 113000687}
O = ways[301661556][0][0]
P = ways[297710648][0][3]
A = atan2(P[1]-O[1],P[0]-O[0])
BNC = '16 / Brasenose • High Street and St Mary’s Passage'
LIB = '16 / Lincoln College • All Saints, Turl Street'
ROW = '17 / Five surviving plots • 19 to 23 High Street'

def xy(u,v=0):
    return pt(O,A,u,v)[:2]

def face(g,x,y,a=0):
    return G(g.c,g.name,pt(g.o,g.a,x,y,0),g.a+a)

def block(g,m,x,z,w,h,y=0,d=.2):
    g.box(m,(x,y,z),(w,d,h))

def bar(g,m,x0,z0,x1,z1,y,r=.035,n=6):
    g.rod(m,(x0,y,z0),(x1,y,z1),r,n=n)

def roundel(g,m,x,z,r,y,th,n=12):
    for i in range(n):
        a=tau*i/n; b=tau*(i+1)/n
        bar(g,m,x+r*cos(a),z+r*sin(a),x+r*cos(b),z+r*sin(b),y,th,5)

def tracery(g,x,z,r,y):
    g.rod('soot',(x,y+.055,z),(x,y+.014,z),r,n=16)
    roundel(g,'stone',x,z,r,y,.039)
    for j in range(4):
        a=j*pi/2
        roundel(g,'pale',x+.41*r*cos(a),z+.41*r*sin(a),r*.372,y-.014,.026,8)
    g.rod('stone',(x,y+.01,z),(x,y-.085,z),r*.16,n=6)

def arch(g,x,z,w,h,y,r,m='stone',fill=None,goth=False,n=22):
    """Half-ellipse with a mild ogee on the pointed upper arches."""
    def path(t,extra):
        u=cos(t)
        return (x+(w*.5+extra)*u,z+(h+extra)*sin(t)*(1-.32*abs(u) if goth else 1))
    for i in range(n):
        a=pi*i/n; b=pi*(i+1)/n
        p,q=path(a,0),path(b,0)
        if fill:
            g.face(fill,(x,y+.04,z),(p[0],y+.04,p[1]),(q[0],y+.04,q[1]))
        if r>0:
            v=[p,path(a,r),path(b,r),q]
            g.mesh(m,[(u,j,t) for j in (y,y+.17) for u,t in v],
                   [(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2),(0,4,5,1),(3,2,6,7)])

def window(g,x,z,w,h,n=3,y=0,style='tudor',light=False):
    # z denotes sill height. Each light receives its own head and cames.
    tudor=style=='tudor'
    trim='stone' if tudor else 'white'
    block(g,'stain',x,z+h/2,w+.15,h+.15,y-.018,.07)
    block(g,'amber' if light else 'glass',x,z+h/2,w,h,y-.071,.06)
    for i in range(n+1):
        u=x-w/2+i*w/n
        block(g,trim,u,z+h/2,.114 if tudor else .064,h+.102,y-.122,.177)
        if i<n and tudor and h>1.55:
            cx=u+w/(2*n)
            arch(g,cx,z+h-.25,w/n-.159,.212,y-.189,.063,'pale',goth=True,n=8)
            block(g,'lead',cx,z+h/2,.014,h-.12,y-.122,.019)
    for i in range(1,6 if tudor else 4):
        if tudor and i==4:continue
        block(g,'lead' if tudor else trim,x,z+h*i/(6 if tudor else 4),w,.017 if tudor else .03,y-.119,.036)
    for level,ww,hh,m in [(z-.078,w+.355,.133,'stone'),(z+h+.066,w+.27,.144,trim),
                         (z+h*(.657 if tudor else .53),w+.09,.106 if tudor else .063,trim)]:
        block(g,m,x,level,ww,hh,y-.134,.24 if tudor else .19)
    if tudor:
        block(g,'pale',x,z+h+.157,w+.566,.084,y-.171,.309)
        for s in (-1,1):
            block(g,'stone',x+s*(w/2+.198),z+h+.018,.105,.29,y-.166,.245)

def copes(g,x,z,w,h,y=0):
    for s in (-1,1):
        bar(g,'stone',x+s*w/2,z,x,z+h,y,.146,8)
        bar(g,'pale',x+s*w/2,z+.106,x,z+h+.106,y-.05,.076,8)

def seal(g,x,z,y,w):
    # A plain escutcheon with abstract raised bands.
    g.face('grit',(x-w*.5,y,z+w*.52),(x-w*.44,y,z-w*.22),(x,y,z-w*.64),
           (x+w*.44,y,z-w*.22),(x+w*.5,y,z+w*.52))
    block(g,'stone',x,z+.13*w,.82*w,.59*w,y-.033,.067)
    for s in (-1,1):
        bar(g,'pale',x,z-.5*w,x+s*.44*w,z-.21*w,y-.06,.035)
        bar(g,'pale',x+s*.43*w,z-.22*w,x+s*.46*w,z+.5*w,y-.06,.033)
    block(g,'pale',x,z+.513*w,w*1.02,.081,y-.033,.149)

def pinnacle(g,x,y,z,h):
    g.post('stone',x,y,[(z,.135),(z+.18*h,.149),(z+.24*h,.193),
                        (z+.31*h,.161),(z+.85*h,.043),(z+.92*h,.079),(z+h,0)],8)

def oriel(g,x,z=4.11,w=3.51,h=2.44,depth=1.038):
    p=w/2
    v=[(x-p-.37,0),(x-p+.38,-depth),(x+p-.38,-depth),(x+p+.37,0)]
    for i,((a,b),(c,d)) in enumerate(zip(v,v[1:])):
        width=((c-a)**2+(d-b)**2)**.5
        sub=face(g,(a+c)/2,(b+d)/2,atan2(d-b,c-a))
        sub.name='Oriel • angled return' if i!=1 else 'Oriel • mullions and leadwork'
        block(sub,'ashlar',0,z+h/2,width+.08,h+1.24,.15,.35)
        window(sub,0,z,width-.26,h,4 if i==1 else 1,-.02)
        for t,span,hh,m in [(-.73,.23,.22,'stone'),(-.53,.2,.16,'pale'),(h+.36,.34,.236,'stone'),
                            (h+.514,.23,.105,'lead')]:
            block(sub,m,0,z+t,width+.12,hh,-.062,span)
        if i==1:
            for u in (-1.08,-.54,0,.54,1.08):
                block(sub,'grit',u,z-.327,.436,.282,-.063,.089)
                seal(sub,u,z-.327,-.136,.233)
        sub.done()
    block(g,'ashlar',x,z+h/2,2*p-.51,h+1.26,-depth*.5,depth)
    block(g,'lead',x,z+h+.646,2*p-.44,.092,-depth*.49,depth+.08)
    for dx in (-1.26,-.46,.46,1.26):
        g.rod('stone',(x+dx,-.164,z-1.38),(x+dx,-depth+.063,z-.723),.104,.207,8)
        block(g,'pale',x+dx,z-.83,.36,.11,-depth+.051,.312)

def shaft(g,u,y,z,h):
    for t,r,k in [(0,.16,.275),(.11,.105,.154),(h-.19,.21,.397)]:
        block(g,'stain',u,z+t,r,k,y,.305)
    g.rod('iron',(u,y-.141,z),(u,y-.141,z+h),.059,n=9)
    for i in range(2,int(h),3):
        block(g,'iron',u,z+i,.19,.051,y-.09,.17)

def chimney(g,x,y,z,w):
    block(g,'ashlar',x,z+1.12,w,2.24,y,.865)
    for t in (.36,1.978,2.19):
        block(g,'stone',x,z+t,w+.15,.097,y,.998)
    for j in range(4):
        xx=x+w*((j+.5)/4-.5)
        g.post('stain',xx,y,[(z+2.23,.151),(z+2.66,.113),(z+2.696,.139),(z+2.79,.135),
                             (z+2.79,.082),(z+2.63,.082)],10)

def gable(g,x,w,idx):
    # The two campaigns abut the tower, with three gables to its west.
    h=10.74 if idx<3 else 10.63
    m='limestone' if idx<3 else 'ashlar'
    block(g,m,x,h/2-.05,w-.004,h+.25,5.7,11.40)
    w2=w/2
    # Closed gable and cross roof. The last bay spans the full masonry
    # return, with a slate hip over the east parapet on St Mary's Passage.
    top=h+2.858
    g.mesh('slate',[(u,y,z) for y in (-.051,5.65) for u,z in
                    ((x-w2,h+.035),(x+w2,h+.035),(x,h+2.83))],
           [(0,3,4,1),(0,2,5,3),(1,4,5,2),(3,5,4)])
    g.face(m,(x-w2,-.051,h+.035),(x+w2,-.051,h+.035),(x,-.051,h+2.83))
    left=x-w2; right=x+w2+(1.315 if idx==6 else 0)
    ridge=right-(1.852 if idx==6 else 0)
    low=h+.041
    points=[(left,-.07,low),(right,-.07,low),(right,11.536,low),
            (left,11.536,low),(left,5.65,top),(ridge,5.65,top)]
    g.mesh('slate',points,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(0,3,2,1)])
    g.rod('lead',points[4],points[5],.081,n=8)
    if idx==6:
        for k in (1,2):g.rod('lead',points[5],points[k],.076,n=8)
    copes(g,x,h,w,2.83,-.13)
    pinnacle(g,x,-.13,h+2.81,1.089)
    for t,hh,d,m in [(.28,.62,.28,'grit'),(.63,.104,.31,'stone'),(3.26,.156,.24,'stone'),
                     (7.26,.134,.24,'stone'),(10.27,.164,.246,'stone')]:
        block(g,m,x,t,w,hh,-.05,d)
    window(g,x,.91,2.18,1.918,3)
    for side in (-1,1):
        window(g,x+side*2.11,1.105,.831,1.594,1)
        window(g,x+side*2.191,4.31,.824,2.029,1,light=idx==1 and side>0)
        window(g,x+side*2.135,7.83,.832,1.604,1)
    oriel(g,x)
    window(g,x,7.748,2.281,1.93,3)
    window(g,x,10.77,1.411,1.322,2)
    block(g,'stain',x-w/2,5.417,.366,10.58,-.105,.31)
    block(g,'pale',x-w/2,10.58,.479,.167,-.126,.468)
    shaft(g,x-w/2+.182,-.242,.55,h-1.06)
    pinnacle(g,x-w/2,-.18,h,1.28)
    if idx in [0,2,4,6]:chimney(g,x+w*.32,5.12,12.40,1.69)
    g.part('New Quad • inner side of range')
    back=face(g,x,11.433,pi)
    back.name='New Quad • return windows'
    for j in (-1,1):
        for v in (1.18,4.62,7.97):
            window(back,j*1.485,v,1.692,1.918,2)
    back.done()

def turret(g,x,y,z,h,r):
    g.post('ashlar',x,y,[(z,r),(z+h-.56,r),(z+h-.41,r+.112),(z+h-.33,r+.121),(z+h,r)],8)
    g.post('pale',x,y,[(z+h-.53,r+.13),(z+h-.4,r+.13),(z+h-.288,r+.04)],8)
    for j in range(8):
        a=j*pi/4
        xx=x+r*.788*cos(a); yy=y+r*.788*sin(a)
        block(g,'stone',xx,z+h+.173,r*.573,.431,yy,r*.45)
    g.post('lead',x,y,[(z+h-.04,0),(z+h,r*.921)],8)

def gate(g,x):
    # Short gateway tower. The ground floor is a recessed, closed oak gate.
    block(g,'ashlar',x,8.16,7.49,16.584,4.30,9)
    for z,h,w in [(1,.14,.17),(5.65,.13,.28),(10.382,.16,.30),
                  (14.61,.19,.38),(15.053,.396,.42),(16.266,.203,.493)]:
        block(g,'stone',x,z,7.69,h,-.251,w)
    for s in (-1,1):
        for dx in (2.61,3.052):
            block(g,'stone',x+s*dx,7.65,.357,15.341,-.309,.535)
        turret(g,x+s*3.223,-.246,.18,18.662,.724)
        turret(g,x+s*3.223,7.712,.18,17.075,.672)
    for j in range(6):
        block(g,'stone',x+(j-2.5)*1.055,16.786,.672,.759,-.119,.515)
        block(g,'pale',x+(j-2.5)*1.055,17.15,.719,.104,-.119,.587)
    block(g,'oak',x,1.534,3.646,2.82,-.369,.111)
    arch(g,x,2.944,3.69,1.155,-.516,.202,'stone','oak',True)
    for j in range(19):
        dx=1.78*(j-9)/9
        f=abs(dx)/1.845
        hh=2.88+1.155*sqrt(1-f*f)*(1-.32*f)
        block(g,'dark',x+dx,.149+hh/2,.016,hh,-.497,.045)
        for z in (.45,1.78,2.724):
            g.rod('iron',(x+dx,-.534,z),(x+dx,-.585,z),.024,n=6)
    for z in (.6,2.352):
        block(g,'iron',x,z,3.598,.103,-.53,.052)
    block(g,'iron',x,1.967,.096,3.621,-.521,.091)
    for k in range(3):
        r=1.96+.164*k
        arch(g,x,2.934,2*r,1.26+.16*k,-.651+k*.061,.181,'pale' if k==0 else 'stone',goth=True)
        for s in (-1,1):
            block(g,'stone',x+s*(r+.082),1.55,.185,2.881,-.496+k*.06,.323)
    seal(g,x,4.936,-.624,.903)
    for s in (-1,1):
        for j in range(5):
            u=x+s*(.794+j*.25)
            tracery(g,u,4.824,.183,-.435)
    for j in (-1,0,1):
        window(g,x+j*1.662,6.19,1.187,3.43,2,-.234)
        tracery(g,x+j*1.662,11.061,.52,-.397)
    for s in (-1,1):
        u=x+s*1.417
        block(g,'stain',u,13.051,.86,1.994,-.296,.193)
        arch(g,u,14.043,.86,.473,-.46,.104,'pale','stain',True)
        for d in (-1,1):
            block(g,'stone',u+d*.517,13.028,.134,2.2,-.462,.166)
            pinnacle(g,u+d*.509,-.49,14.031,.851)
        block(g,'pale',u,11.946,1.26,.222,-.546,.559)
    window(g,x,12.098,.76,1.977,1,-.222)
    for i in range(11):
        block(g,'stone',x+(i-5)*.463,15.76,.327,.629,-.26,.155)
    g.done()


def corner(g):
    """Octagonal return to St Mary's Passage at the Principal's house."""
    x,y=65.75,.87
    r=1.891
    for j in range(8):
        a=j*pi/4-pi/2
        sub=face(g,x+r*cos(a),y+r*sin(a),a+pi/2)
        sub.name='Principal’s house • octagonal corner bay'
        w=2*r*(sqrt(2)-1)
        block(sub,'ashlar',0,5.913,w+.019,12.11,.106,.234)
        for z in (.68,3.286,7.242,10.39,11.933):
            block(sub,'stone',0,z,w+.121,.161,-.031,.261)
        if j in (0,1,2,3,7):
            for z,hh in [(1.043,1.812),(4.12,2.29),(7.83,1.893)]:
                window(sub,0,z,.88,hh,2)
            tracery(sub,0,11.18,.362,-.129)
        sub.done()
        u=a+pi/8
        barbase=(x+2.059*cos(u),y+2.059*sin(u))
        g.rod('stone',(*barbase,.12),(*barbase,12.15),.122)
        pinnacle(g,*barbase,12.12,.89)
        g.rod('lead',(*barbase,12.164),(x,y,16.25),.039,.019)
    g.post('slate',x,y,[(11.93,2.06),(12.28,1.945),(16.33,.028)],32)
    pinnacle(g,x,y,16.16,1.067)
    g.done()

def brasenose():
    g=G(BNC,'Tower staircase • Tudor arch',xy(0,0),A)
    gate(g,35.97)
    for i in range(7):
        g.name=('1911 • west gable ' if i<3 else '1887 • east gable ')+str(i+1)
        w=6.64
        x=12.31+(i+.5)*w if i<3 else 39.71+(i-3+.5)*w
        gable(g,x,w,i)
    g.name='Eastern shoulder • Principal’s house'
    block(g,'ashlar',66.89,5.231,1.29,10.84,6.417,10.205)
    for z in (3.38,7.25,10.711):
        block(g,'stone',66.9,z,1.48,.206,6.417,10.253)
    g.done()
    corner(g)
    # The through lane is retained between this wall and St Mary's church.
    east=G(BNC,'St Mary’s Passage • east return',xy(67.55,6.951),A+pi/2)
    for u in (-2.53,.56,3.613):
        for z in (1.152,4.47,7.854):
            window(east,u,z,1.61,1.932,2)
    east.done()
    # Lower court edges beyond the principal street frontage.
    g.name='Amsterdam Quad • shallow return'
    block(g,'ashlar',8.404,4.884,7.55,10.0,12.346,3.71)
    block(g,'lead',8.4,9.92,7.88,.181,12.34,3.77)
    block(g,'grit',36.03,4.201,7.246,8.74,10.09,2.872)
    g.done()
    g=G('19 / North footway • infill','St Mary’s Passage • margin',xy(69.1,.2),A)
    for i in range(10):
        block(g,'walk',.117*i,.042,3.47,.151,i*2.28+1,2.31)
    g.done()

def trades(g,i,w,tr,goods):
    """A dark reveal, fittings and a shallow display for each of the five plots."""
    bay=(w-.41)/4
    door=3 if i%2==0 else 0
    transom=(2.30,2.25,2.39,2.283,2.463)[i]
    brass='gold'
    block(g,tr,0,1.901,w-.09,3.538,-.064,.165)
    for z in (.292,.51,transom,2.887,3.536,3.66):
        block(g,tr,0,z,w-.02,.101,-.382,.268)
    for z in (2.935,3.48):
        block(g,brass,0,z,w-.32,.017,-.529,.027)
    for j in range(5):
        x=(j-2)*bay
        block(g,tr,x,1.643,.157 if j in (0,4) else .073,2.563,-.325,.353)
        if j in (0,4):
            block(g,tr,x,1.881,.204,3.585,-.366,.27)
            block(g,brass,x,2.915,.277,.043,-.406,.343)
            block(g,tr,x,.465,.282,.615,-.368,.348)
        else:
            block(g,brass,x,1.455,.012,1.708,-.508,.018)
    for j in range(4):
        x=(j-1.5)*bay
        # A few panes of lit fan glass among the darker transoms.
        lamp=(('amber','lamplit','amber','lamplit'),
              ('greenGlass','amber','amber','amber'),
              ('lamplit','amber','lamplit','lamplit'),
              ('amber','greenGlass','greenGlass','greenGlass'),
              ('lamplit','lamplit','lamplit','amber'))[i][j]
        block(g,lamp,x,(transom+2.887)*.5,bay-.06,2.887-transom,-.329,.064)
        for k in range(-1,2):
            if i==4 and k:continue
            block(g,tr,x+k*bay*.238,(transom+2.887)*.5,.029,2.887-transom,-.387,.052)
        if i in (0,2):
            block(g,tr,x,(transom+2.887)*.5,bay,.029,-.394,.046)
        if j==door:
            block(g,tr,x,transom/2+.077,bay-.053,transom-.13,-.291,.241)
            block(g,'greenGlass' if i==1 else 'glass',x,(transom+.681)/2,bay-.26,transom-.994,-.434,.061)
            block(g,'dark',x,.556,bay-.269,.48,-.426,.042)
            block(g,tr,x,.556,bay-.347,.396,-.461,.038)
            block(g,brass,x,.72,bay*.467,.063,-.488,.034)
            handle=x+(.5 if door==0 else -.5)*(bay-.247)
            for z in (.989,1.368):
                g.rod(brass,(handle,-.411,z),(handle,-.543,z),.027,n=10)
            g.rod(brass,(handle,-.543,.989),(handle,-.543,1.368),.019,n=10)
            if i in (0,1,4):
                for k in (-1,0,1):
                    block(g,tr,x+k*bay*.191,transom-.412,.025,.532,-.487,.04)
                block(g,tr,x,transom-.678,bay-.16,.045,-.47,.071)
            continue
        display=j-(door==0)
        z=.61
        block(g,'lamplit' if i in (1,4) else 'glass',x,1.439,bay-.054,1.98,-.18,.055)
        block(g,tr,x,z-.042,bay,.109,-.349,.379)
        block(g,brass,x,z,bay-.052,.018,-.524,.018)
        block(g,tr,x,.369,bay-.065,.294,-.306,.293)
        if i==0:
            # Books on two shelves, with a third display copy facing out.
            for row in range(2):
                yy=z+row*.518
                block(g,'oak',x,yy,bay-.06,.052,-.349,.261)
                for k in range(7):
                    hh,cover=goods[(k+display*3+row)%len(goods)]
                    xx=x+(k-3)*bay*.114
                    block(g,cover,xx,yy+.027+hh*.436,.106,hh*.87,-.347,.146)
                    block(g,brass,xx,yy+.11,.096,.012,-.427,.011)
            block(g,'oak',x,1.638,bay-.054,.049,-.354,.265)
            block(g,('claret','paper','green')[display],x,1.883,.302,.441,-.329,.058)
            block(g,brass,x,1.972,.188,.052,-.367,.019)
        elif i==1:
            # Lacquered tea canisters, porcelain and pendant shades.
            for j2 in range(2):
                zz=z+.324*j2
                block(g,'oak',x,zz,bay-.128,.054,-.317,.263)
                for k in range(5):
                    xx=x+(k-2)*.221
                    enamel=('green','paper','claret')[(k+display+j2)%3]
                    g.post(enamel,xx,-.342,[(zz+.027,.085),(zz+.242,.085)],12)
                    g.post(brass,xx,-.342,[(zz+.24,.09),(zz+.268,.09),(zz+.268,0)],12)
                    block(g,'paper',xx,zz+.138,.089,.067,-.425,.012)
            block(g,'oak',x,1.268,bay-.123,.038,-.311,.259)
            for offset in (-.23,.16):
                g.post('white',x+offset,-.362,[(1.29,.06),(1.397,.096),(1.40,.081),(1.313,.044)],12)
                roundel(g,'white',x+offset+.106,1.354,.043,-.353,.009)
            g.rod('iron',(x,-.346,1.935),(x,-.346,transom),.009)
            g.post('copper',x,-.346,[(1.872,.138),(2.008,.038)],12)
            g.rod('warm',(x,-.346,1.841),(x,-.346,1.909),.042,.051,10)
        elif i==2:
            # Letter paper, envelopes and a pencil pot on a narrow shelf.
            for col in (-1,1):
                for k in range(4+display):
                    block(g,('paper','green','claret','paper')[k%4],x+col*.293,.65+k*.061,
                          .446,.059,-.351,.188)
            block(g,'oak',x,1.162,bay-.08,.058,-.326,.276)
            g.post(brass,x+.31,-.348,[(1.192,.093),(1.412,.097)],10)
            for k in range(-3,4):
                g.rod(('red','paper','oak')[k%3],(x+.31,-.362,1.206),
                      (x+.31+.04*k,-.362,1.76-.021*abs(k)),.012)
            for k in range(2):
                xx=x-.416+k*.364
                block(g,'paper',xx,1.336,.31,.222,-.399,.025)
                for s in (-1,1):bar(g,'grit',xx,1.303,xx+s*.153,1.439,-.414,.006)
        elif i==3:
            # Alternating portrait and landscape mounts with skyline silhouettes.
            a,b=(.689,.908) if display!=1 else (.896,.666)
            block(g,'oak',x,1.434,a,b,-.355,.092)
            block(g,'gold',x,1.434,a-.063,b-.063,-.406,.028)
            block(g,'paper',x,1.434,a-.1,b-.1,-.427,.024)
            block(g,'stain',x,1.43,a-.23,b-.256,-.446,.013)
            for k in range(7):
                hh=.053+((3*k+display)%7)*.024
                block(g,'dark',x+(k-3)*(a-.23)/7,1.42-b*.25+hh/2,(a-.242)/7,hh,-.457,.012)
            for s in (-1,1):
                bar(g,'iron',x+s*a*.245,1.42+b*.49,x+s*a*.245,transom,-.308,.008)
            for k in range(4):block(g,'paper',x,.645+k*.047,.61,.044,-.374,.182)
        else:
            # Three dress forms, with shaped shoulders, lapels and contrasting ties.
            coat=('green','lead','claret')[display]
            block(g,'oak',x,.69,.644,.14,-.336,.288)
            g.rod(brass,(x,-.331,.756),(x,-.331,1.416),.021)
            prof=[(1.04,.249),(1.361,.21),(1.727,.298),(1.826,.31),(1.913,.117)]
            g.mesh(coat,[(x+r*cos(k*pi/8),-.336+.428*r*sin(k*pi/8),t) for t,r in prof for k in range(16)],
                   [(r*16+k,r*16+(k+1)%16,r*16+(k+1)%16+16,r*16+k+16) for r in range(4) for k in range(16)],True)
            g.post('oak',x,-.333,[(1.893,.086),(2.032,.087),(2.053,.026),(2.102,0)],12)
            g.face('white',(x-.106,-.49,1.919),(x,-.49,1.503),(x+.106,-.49,1.919))
            for s in (-1,1):
                g.face('dark',(x+s*.19,-.477,1.821),(x+s*.121,-.477,1.879),(x,-.477,1.436))
            g.face('claret',(x-.042,-.499,1.903),(x,-.499,1.564),(x+.042,-.499,1.903))
            for k in range(3):g.rod(brass,(x,-.444,1.188+k*.092),(x,-.461,1.188+k*.092),.015)
    if i in (1,4):
        xx=-w*.327 if i==4 else w*.308
        block(g,'iron',xx,3.679,.064,.064,-.859,1.491)
        g.rod('iron',(xx,-.244,3.193),(xx,-1.01,3.688),.029)
        for y in (-.816,-1.431):
            g.rod('iron',(xx,y,3.298),(xx,y,3.678),.018)
        block(g,brass,xx,3.044,.078,.641,-1.126,.86)
        block(g,tr,xx,3.044,.094,.567,-1.126,.789)
        for s in (-1,1):
            g.text('gold','TEA' if i==1 else '23',(xx+s*.052,-1.126,3.044),.223,s*pi/2)

def five_houses():
    rng=Random(1911)
    shops=[(-15.45,-10.68,12.63,'stucco','dark','BOOKS'),
           (-10.68,-4.61,13.118,'limestone','green','TEA ROOM'),
           (-4.61,1.309,12.832,'ashlar','claret','STATIONER'),
           (1.309,6.578,11.329,'stucco','oak','PRINTS'),
           (6.578,12.322,12.143,'limestone','dark','TAILOR')]
    for i,(u,v,h,m,tr,sign) in enumerate(shops):
        w=v-u
        g=G(ROW,str(19+i)+' High Street • dormers and sash windows',xy((u+v)/2,-.032*i),A)
        block(g,m,0,h/2,w-.008,h,7.176,14.355)
        for z,d,hh in [(3.729,.328,.18),(h-.496,.235,.191),(h-.328,.299,.114),(h,.323,.124)]:
            block(g,'stone',0,z,w+.03,hh,-.048,d)
        for s in (-1,1):
            g.face('slate' if i!=1 else 'tile',(-w/2,5.426,h+1.91),(w/2,5.426,h+1.91),
                   (w/2,5.426+s*5.366,h-.082),(-w/2,5.426+s*5.366,h-.082))
            x=w*s/2
            g.face('stain',(x,0,h-.12),(x,5.426,h+1.91),(x,10.9,h-.12))
        block(g,'slate',0,h-.042,w,.104,12.31,4.108)
        chimney(g,w*.354,6.215,h+1.1,1.213)
        for j in range(3):
            y=3.803+(j+.147)*(h-4.348)/3
            hh=(h-4.31)*(.224 if j<2 else .192)
            if i in (1,4) and j!=2:
                block(g,m,0,y+hh*.42,w-.751,hh+.62,-.373,.751)
                block(g,'white',0,y-.184,w-.663,.181,-.391,.87)
                block(g,'lead',0,y+hh+.286,w-.636,.118,-.423,.921)
                for k in (-1,0,1):
                    window(g,k*1.473,y,1.112,hh,2,-.77,'sash',k==0 and i==1 and j==0)
            else:
                for s in (-1,1):
                    window(g,s*w*.227,y,w*.255,hh,2,0,'sash',rng.random()<.121)
        shaft(g,w*.47,-.118,.21,h-.69)
        g.part(f'{19+i} High Street • shopfront')
        x=(-1 if i%2 else 1)*(w-.41)*.375
        block(g,tr,0,3.189,w-.18,.55,-.426,.182)
        g.text('gold',sign,(0,-.532,3.189),.309)
        goods=[]
        for j in range(15):
            xx=(j-7)*(w-.59)/16
            if abs(xx-x)<.77:continue
            hh=rng.uniform(.197,.497)
            goods.append((hh,rng.choice(['oak','paper','claret','green','gold'])))
        trades(g,i,w,tr,goods)
        g.done()
    # The gap to All Saints is a real break in the street wall.
    g=G('19 / North footway • infill','Churchyard • walls and paving',xy(-18.46,0),A)
    block(g,'walk',0,.014,6.25,.228,7.952,16.331)
    block(g,'ashlar',0,.48,6.12,.872,.263,.451)
    block(g,'pale',0,.961,6.14,.146,.263,.554)
    for i in range(29):
        g.post('iron',(i-14)*.202,.263,[(1,.022),(2.026,.022),(2.03,.046),(2.183,0)],6)
    block(g,'iron',0,1.875,6.14,.066,.263,.065)
    for k in (-1,1):
        block(g,'stone',k*2.779,1.156,.489,2.415,.247,.534)
        block(g,'pale',k*2.779,2.371,.638,.165,.247,.672)
    g.done()

def vase(g,x,y,z,s=1):
    g.post('stone',x,y,[(z+a*s,r*s) for a,r in [(0,.211),(.13,.218),(.19,.112),(.26,.133),
           (.48,.244),(.62,.265),(.716,.194),(.779,.234),(.842,.186),(.913,.09),(1.04,0)]],12)

def cap(g,x,y,z,s=1):
    for h,w,d in [(-.383,.73,.271),(-.095,.933,.316),(.025,1.053,.386)]:
        block(g,'pale',x,z+h*s,w*s,.113*s,y,d*s)
    for j in (-1,1):
        roundel(g,'stone',x+j*.344*s,z-.219*s,.117*s,y-.189*s,.051*s)
        for a in (0,.17,.28):
            bar(g,'stone',x+j*a*s,z-.417*s,x+j*(a+.085)*s,z-.145*s,y-.169*s,.063*s,5)

def classical_light(g,x,z,w,h,y=0,door=False):
    m='oak' if door else 'glass'
    block(g,m,x,z+h/2,w,h,y-.047,.119)
    arch(g,x,z+h,w,w/2,y-.237,.18,'stone','glass',n=24)
    arch(g,x,z+h,w+.362,w/2+.181,y-.185,.088,'pale',n=23)
    for s in (-1,1):
        block(g,'stone',x+s*(w/2+.108),z+h/2,.223,h+.08,y-.112,.249)
        block(g,'pale',x+s*(w/2+.11),z+h-.042,.439,.183,y-.157,.344)
    r=w/2
    for j in range(1,10):
        a=j*pi/10
        bar(g,'lead',x,z+h,x+r*cos(a),z+h+r*sin(a),y-.211,.022)
    for j in range(1,7):
        block(g,'dark' if door else 'lead',x+w*(j/7-.5),z+h/2,.034,h,y-.145,.069)
    if door:
        for a in (-1,1):
            for yy in (.27,.74):
                block(g,'dark',x+a*w*.251,z+h*yy,w*.316,h*.357,y-.158,.065)
                block(g,'oak',x+a*w*.251,z+h*yy,w*.274,h*.322,y-.194,.062)
            g.rod('gold',(x+a*.159,y-.24,z+h*.54),(x+a*.159,y-.303,z+h*.54),.059,n=10)
    else:
        for j in range(1,12):
            block(g,'iron' if j%3==0 else 'lead',x,z+j*h/12,w,.066 if j%3==0 else .031,y-.147,.046)
    block(g,'iron',x,z+h,w,.081,y-.161,.097)
    block(g,'pale',x,z-.068,w+.649,.141,y-.184,.395)
    block(g,'pale',x,z+h+r+.119,.323,.535,y-.231,.285)

def balusters(g,x,y,z,w,n):
    block(g,'stone',x,z+.094,w,.191,y,.366)
    block(g,'stone',x,z+.944,w,.169,y,.368)
    for i in range(n):
        u=x+((i+.5)/n-.5)*w
        g.post('stone',u,y,[(z+t,r) for t,r in [(.172,.099),(.246,.113),(.326,.058),(.464,.106),(.596,.063),(.784,.047),(.884,.116)]],8)


def palladian(g,w,n,door=False,porch=False):
    """Corinthian order with round-headed windows below the attic."""
    pitch=(w-1.59)/n
    for z,hh,d,m in [(.419,.922,.33,'grit'),(1.063,.241,.481,'pale'),
                     (10.849,.19,.364,'stone'),(11.064,.151,.49,'pale'),(11.399,.53,.346,'stone'),
                     (11.73,.153,.449,'pale'),(12.164,.245,.666,'stone'),
                     (12.363,.169,.804,'pale'),(14.36,.206,.468,'stone'),(14.504,.147,.552,'pale')]:
        block(g,m,0,z,w+.27,hh,-.105,d)
    for k in range(n+1):
        x=(k-.5*n)*pitch
        block(g,'limestone',x,5.865,.713,9.698,-.153,.385)
        for zz,hh,b in [(1.267,.126,1.012),(1.393,.111,.934),(1.519,.144,.863)]:
            block(g,'pale',x,zz,b,hh,-.183,.567)
        cap(g,x,-.247,10.718)
        block(g,'stone',x,13.386,.759,2.053,-.071,.288)
        block(g,'stone',x,15.04,.632,1.015,-.083,.524)
        block(g,'pale',x,15.564,.784,.105,-.083,.683)
        if k in (0,n):vase(g,x,-.081,15.603,.924)
        if k==n:continue
        u=x+pitch*.5
        center=k==n//2
        if center and door:
            classical_light(g,u,.441,2.13,3.43,door=True)
            classical_light(g,u,6.071,2.6,2.568)
            for j in range(3):block(g,'grit',u,.178+.09*j,3.964-.144*j,.168,-.917+.165*j,1.82-.333*j)
        else:
            classical_light(g,u,1.818,2.653,6.546)
            block(g,'stain',u,1.432,2.301,.312,-.038,.094)
        block(g,'stain',u,13.342,2.271,1.36,-.062,.146)
        block(g,'glass',u,13.346,2.093,1.052,-.159,.079)
        for j in range(-3,4):
            block(g,'lead',u+.251*j,13.344,.027,1.054,-.209,.039)
        for j in (-1,0,1):
            block(g,'lead',u,13.346+.262*j,2.09,.029,-.217,.039)
        for s in (-1,1):
            block(g,'stone',u+s*1.103,13.346,.146,1.271,-.174,.161)
            block(g,'pale',u,13.346+s*.633,2.411,.098,-.182,.192)
        balusters(g,u,-.07,14.535,pitch-.48,12)
    for j in range(int(w/.295)):
        block(g,'stone',j*.295-w/2+.14,11.915,.159,.229,-.361,.196)
    if porch:
        # Paired supports, set forward of the main wall.
        for d in (-1,1):
            x=1.799*d
            block(g,'stone',x,.678,.712,.911,-.755,.735)
            g.post('limestone',x,-.75,[(1.1,.349),(1.239,.349),(1.293,.266),
                       (4.689,.231),(4.829,.289),(4.928,.313)],16)
            cap(g,x,-.754,5.044,.801)
        block(g,'stone',0,5.178,4.53,.38,-.523,1.247)
        block(g,'pale',0,5.401,4.77,.133,-.53,1.412)
        g.face('limestone',(-2.27,-1.129,5.42),(2.27,-1.129,5.42),(0,-1.129,6.208))
        copes(g,0,5.43,4.682,.809,-1.167)
    g.done()

def belfry():
    x,y=-47.98,8.946
    g=G(LIB,'All Saints • rusticated square tower',xy(x,y),A)
    block(g,'limestone',0,12.441,7.42,25.156,0,7.42)
    # West and north sides of the low lobby.
    block(g,'limestone',-3.05,6.051,2.454,12.437,-1.325,9.334)
    block(g,'stone',-3.012,12.231,2.77,.27,-1.342,9.792)
    block(g,'lead',-3.07,12.457,2.63,.184,-1.343,9.53)
    for d in range(4):
        p=rot((0,-3.72),d*pi/2)
        f=face(g,*p,d*pi/2)
        f.name='Tower • louvres, jambs and rusticated quoins'
        for z,h,D in [(15.537,.202,.333),(16.107,.119,.368),(16.744,.173,.451),
                      (22.706,.236,.42),(23.355,.19,.657),(23.682,.205,.899),(24.89,.271,.512)]:
            block(f,'stone',0,z,7.83,h,-.099,D)
        for a in (-1,1):
            for i in range(18):
                w=1.197 if i%2 else .781
                block(f,'stone',a*(3.812-w*.5),15.98+i*.413,w,.388,-.073,.238)
        classical_light(f,0,17.559,2.55,3.022)
        for k in range(25):
            v=17.636+k*.169
            q=sqrt(max(0,1.269**2-max(0,v-20.581)**2))
            block(f,'dark',0,v,q*2,.171,-.211,.101)
            block(f,'lead',0,v+.067,q*2,.037,-.289,.127)
        balusters(f,0,-.043,23.866,6.895,18)
        for a in (-1,1):
            block(f,'stone',a*3.413,24.447,.644,1.259,-.048,.468)
        f.done()
    f=face(g,-4.279,-.87,-pi/2);f.name='Turl Street • west entry'
    classical_light(f,0,.22,1.792,3.091,door=True)
    classical_light(f,0,6.216,1.352,3.118)
    f.done()
    f=face(g,-3.015,-6.013);f.name='Turl Street • tower flank'
    for z in (1.648,6.284):classical_light(f,0,z,1.171,3.24)
    f.done()
    for i in (-1,1):
        for j in (-1,1):
            vase(g,3.231*i,3.224*j,25.01,1.564)
    g.part('All Saints • Corinthian lantern')
    g.post('stone',0,0,[(24.447,2.923),(25.047,3.108),(25.396,3.108),(25.571,2.889),(25.69,1.891)],32)
    g.post('stain',0,0,[(25.52,1.837),(30.844,1.837)],32)
    for i in range(12):
        ang=i*pi/6
        u=2.456*cos(ang);v=2.456*sin(ang)
        g.post('pale',u,v,[(25.463,.318),(25.749,.302),(25.891,.227),
                 (30.138,.193),(30.276,.245),(30.419,.283),(30.598,.313)],14)
        for j in range(6):
            b=j*pi/3
            g.rod('stone',(u+.198*cos(b),v+.198*sin(b),30.173),
                   (u+.273*cos(b),v+.273*sin(b),30.408),.052,.085,6)
        angle=ang+pi/12
        g.box('dark',(1.839*cos(angle),1.839*sin(angle),28.219),(.084,.653,3.703),angle)
    g.post('stone',0,0,[(30.508,2.926),(30.761,3.024),(30.876,2.853),(31.249,2.857),
                 (31.362,3.107),(31.534,3.123),(31.701,2.338),(32.011,2.011),(32.211,1.919)],32)
    g.part('All Saints • tapering stone spire')
    g.post('limestone',0,0,[(32.071,1.98),(32.356,1.875),(43.316,.175),(43.643,.103)],12)
    for i in range(12):
        ang=i*tau/12
        g.rod('pale',(1.891*cos(ang),1.891*sin(ang),32.364),(.17*cos(ang),.17*sin(ang),43.36),.048,.032)
    g.post('gold',0,0,[(43.39,.114),(43.52,.229),(43.694,.253),(43.811,.089),
                       (45.31,.034),(45.423,0)],14)
    bar(g,'gold',-.799,44.742,.782,44.742,0,.038)
    g.face('gold',(-.65,0,44.484),(-.21,0,44.714),(-.65,0,45.003))
    g.done()

def lincoln():
    g=G(LIB,'Lincoln College Library • former All Saints',xy(-34.163,.176),A)
    width=25.248;depth=16.045
    block(g,'limestone',0,7.132,width,14.688,depth/2,depth)
    block(g,'slate',0,14.517,width,.138,depth/2,depth)
    for d in (-1,1):
        y=(1+d)*depth/2
        g.face('slate',(-12.57,y,14.551),(12.53,y,14.551),
               (11.178,depth*.5,18.741),(-11.169,depth*.5,18.741))
        g.face('lead',(d*12.57,0,14.52),(d*12.57,depth,14.52),(d*11.15,depth*.5,18.758))
        for i in range(-10,11):
            g.rod('lead',(i*1.143,y,14.567),(i*1.067,depth*.5,18.768),.021,n=5)
    block(g,'lead',0,18.682,22.78,.184,depth*.5,.384)
    g.done()
    for x,y,a,n,w,lab in [(0,0,0,5,width,'High Street • five bays'),
                     (0,depth,pi,5,width,'North side • library yard'),
                     (width/2,depth/2,pi/2,3,depth,'Eastern end'),
                     (-width/2,depth/2,-pi/2,3,depth,'Turl Street return')]:
        f=face(g,x,y,a);f.name=lab
        palladian(f,w,n,door=a==0,porch=a==0)
    belfry()

def build():
    brasenose()
    five_houses()
    lincoln()
    # The road rises from the church to the Turl. Give the small window
    # meshes and the adjoining masonry one datum per building. The grade
    # pass still fits stone plinths and the footway at ground level.
    for group,datum,station in [(BNC,xy(35.97),617.0),(LIB,xy(-34.16),687.0)]:
        origin=Vector((*datum,0))
        for ob in col[group].objects:
            if ob.type!='MESH':continue
            local=ob.rotation_euler.to_matrix().transposed()@(ob.location-origin)
            ob.data.transform(Matrix.Translation(local))
            ob.location=origin
            ob['station_m']=station
