# SPDX-License-Identifier: GPL-3.0-or-later
"""St Mary the Virgin, High Street, Oxford. Independent exterior study.

Local plan axes follow the south aisle of OSM way 60903337. The section
uses the project's Environment Agency DSM minus DTM, rounded to allow for
thin copings and vanes. Tracery and carved figures are interpretations.
"""
from kernel import G, V, pt, ways, cos, sin, sqrt, pi, tau, atan2
from random import Random

EXCLUDE={60903337}
GROUP='16 / The High  •  University Church of St Mary the Virgin'
P=ways[60903337][0]
ORIGIN=P[19]
ANGLE=atan2(P[1][1]-P[0][1],P[1][0]-P[0][0])


def piece(title):
    return G(GROUP,'St Mary  |  '+title,(*ORIGIN,.14),ANGLE)


class Face:
    """The outward normal points in the local negative y direction."""
    def __init__(self,g,x=0,y=0,angle=0):
        self.g,self.origin,self.a=g,(x,y),angle
    def p(self,x,y,z):
        return pt(self.origin,self.a,x,y,z)
    def box(self,m,x,y,z,w,d,h):
        self.g.box(m,self.p(x,y,z),(w,d,h),self.a)
    def rod(self,m,a,b,r,t=None,n=7):
        self.g.rod(m,self.p(*a),self.p(*b),r,t,n)
    def sheet(self,m,y,profile):
        self.g.face(m,*(self.p(x,y,z) for x,z in profile))
    def mould(self,m,y,profile,r,d):
        # Sweep a rectangular stone rib, using the tangent of the bisector
        # for each joint. A carved section, including returns, casts shadows.
        v=[];f=[]
        for j,(x,z) in enumerate(profile):
            a,b=profile[max(0,j-1)],profile[min(len(profile)-1,j+1)]
            th=atan2(b[1]-a[1],b[0]-a[0])
            u,w=-r*sin(th),r*cos(th)
            for i,k in [(1,1),(1,-1),(-1,-1),(-1,1)]:
                v.append(self.p(x+u*i,y+k*d,z+w*i))
            if j:
                t=j*4
                for i in range(4):
                    l=(i+1)%4
                    f.append((t-4+i,t-4+l,t+l,t+i))
        f.extend([(3,2,1,0),tuple(range(len(v)-4,len(v)))])
        self.g.mesh(m,v,f)


def head(x,z,w,h,n=12,point=.54):
    # Two curving haunches with a sharp change in tangent at their crown.
    return [(x+w*.5*sin(pi*i/(2*n)),
             z+h*(cos(pi*i/(2*n))*(1-point)+point*(1-abs(i)/n)))
            for i in range(-n,n+1)]


def loop(f,x,y,z,w,h,r,n=14,m='stone',lobes=0):
    a=[(x+w*cos(t)*(1+.155*cos(lobes*t) if lobes else 1),
        z+h*sin(t)*(1+.155*cos(lobes*t) if lobes else 1)) for t in [i*tau/n for i in range(n+1)]]
    f.mould(m,y,a,r,r*1.5)


def light(f,x,sill,w,H,n=4,transoms=1,point=.47,slim=False):
    """Perpendicular window. Independently curved lights and upper panels."""
    rise=min(w*.52,H*.29)
    spring=sill+H-rise
    band=min(.11,w*.036)
    half=w/2
    b=f.box
    arch=head(x,spring,w,rise,14,point)
    f.sheet('glass',-.047,[(x-half,sill),(x+half,sill)]+arch[::-1])
    f.mould('stain',-.082,arch,.14 if w>2 else .067,.073)
    f.mould('stone',-.155,arch,band*.66,.103)
    f.mould('pale',-.147,head(x,spring,w+band*3.47,rise+band*1.65,14,point),band*.42,.105)
    for side in (-1,1):
        xp=x+side*half
        for off,depth,W,m in [(.033,.138,1.52,'stain'),(.002,.193,.81,'pale'),(.142,.099,.59,'stone')]:
            b(m,xp+side*off,-depth*.63,(sill+spring)*.5,band*2*W,depth*1.45,spring-sill+.06)
        b('stone',xp+side*band*1.8,-.136,spring,.196,.285,.16)
        b('stone',xp+side*band*1.88,-.114,spring-.128,.137,.209,.215)
    b('stone',x,-.13,sill-.108,w+.51,.417,.224)
    b('pale',x,-.184,sill+.005,w+.565,.377,.077)
    pitch=w/n
    for i in range(1,n):
        xx=x-half+pitch*i
        zm=arch[round(i*28/n)][1]-.063
        b('stone',xx,-.119,(zm+sill)*.5,band*(1.28 if i==n/2 else .93),.215,zm-sill)
        b('pale',xx,-.224,(zm+sill)*.5,band*.51,.039,zm-sill)
    # The leadwork is shallow. Bars sit behind the moulded transoms.
    for j in range(1,transoms+1):
        z=sill+(spring-sill)*j/(transoms+1)
        b('stone',x,-.156,z,w,.21,band)
        b('pale',x,-.183,z+.045,w,.224,band*.42)
    count=max(2,round((spring-sill)/.51))
    for j in range(1,count):
        b('lead',x,-.061,sill+(spring-sill)*j/count,w,.023,.024)
    for j in range(n):
        u=x-half+(j+.5)*pitch
        hi=min(arch[round(j*28/n)][1],arch[round((j+1)*28/n)][1])
        z0=spring-.39*pitch
        for dz in ([0] if slim else [-.185,.185]):
            b('lead',u+pitch*dz,-.062,(spring+sill)*.5,.014,.016,spring-sill)
        f.mould('stone',-.142,head(u,z0,pitch-.025,.58*pitch,7),.039,.084)
        for si in (-1,1):
            f.mould('pale',-.133,head(u+si*pitch*.272,z0-.026,pitch*.42,.218*pitch,5),.023,.079)
        if hi>z0+pitch*.91:
            cap=hi-.26*pitch
            b('stone',u,-.121,(cap+z0+pitch*.58)*.5,.051,.148,cap-z0-pitch*.58)
            for si in (-1,1):
                f.mould('stone',-.137,head(u+si*pitch*.25,cap,pitch*.468,.239*pitch,5),.025,.059)
    if n>=4:
        for s in (-1,1):
            f.mould('stone',-.145,head(x+s*w*.248,spring,w*.492,rise*.6,10),band*.47,.075)
        if n%2:
            loop(f,x,-.169,sill+H-.35*rise,pitch*.30,pitch*.31,.049,24,'stone',4)


def spike(g,x,y,z,size):
    # Four slender crocketed arrises and a carved terminal.
    r=.088*size
    g.box('stone',(x,y,z+.10*size),(2*r,2*r,.35*size))
    g.box('pale',(x,y,z+.266*size),(2.44*r,2.44*r,.051*size))
    g.rod('stone',(x,y,z+.28*size),(x,y,z+.91*size),r*1.42,r*.153,4)
    for k in range(4):
        a=k*pi/2
        dx,dy=cos(a),sin(a)
        for j in range(3):
            d=r*(1.2-j*.28)
            h=z+size*(.36+.165*j)
            g.rod('pale',(x+d*dx,y+d*dy,h),(x+d*1.34*dx,y+d*1.34*dy,h+size*.057),r*.266,r*.149,5)
    g.post('pale',x,y,[(z+size*t,r*e) for t,e in ((.83,.24),(.875,.36),(.898,.64),(.928,.34),(.957,.41),(1,.019))],6)


def pier(f,x,h,foot=.14,scale=1,pin=True):
    b=f.box
    for low,high,d,w,m in [(0,.116,1.21,1.01,'block'),(.116,.38,1,.865,'ashlar'),
                            (.38,.71,.782,.758,'ashlar'),(.71,.982,.562,.65,'limestone')]:
        b(m,x,-d*scale/2+.05,foot+h*.5*(low+high),w*scale,d*scale,h*(high-low))
        b('stone',x,-d*scale/2+.04,foot+h*high,scale*(w+.146),scale*(d+.12),.137)
        b('stain',x,-d*scale/2+.05,foot+h*high-.086,scale*(w+.076),scale*(d+.09),.064)
    z=foot+h
    b('stone',x,-.279,z+.068,.738*scale,.824*scale,.26)
    b('pale',x,-.312,z+.242,.864*scale,.865*scale,.102)
    if pin:
        X,Y,_=f.p(x,-.306,0)
        spike(f.g,X,Y,z+.3,2.44*scale)
    else:
        f.rod('grit',(x,-.38,z-.31),(x,-.741,z-.414),.101,.093,8)


def parapet(f,w,z,n,openwork=False):
    b=f.box
    for level,h,d,m in [(-.17,.21,.33,'stain'),(-.051,.102,.441,'pale'),(.17,.35,.28,'stone')]:
        b(m,w/2,0,z+level,w+.076,d,h)
    step=w/n
    for j in range(n):
        x=(j+.5)*step
        b('limestone',x,0,z+.517,.55*step,.278,.37)
        b('pale',x,0,z+.734,.62*step,.35,.081)
        if openwork:
            for side in (-1,1):
                u=x+side*.118*step
                b('stain',u,-.15,z+.383,.135*step,.025,.455)
                f.mould('stone',-.171,head(u,z+.555,.168*step,.112,5),.027,.031)
        b('stone',x-step*.5,0,z+.378,.51*step,.345,.073)


def roof(g,x0,x1,y0,y1,z,rise):
    mid=(y0+y1)*.5
    for side,Y in [(-1,y0),(1,y1)]:
        v=[(x0,Y,z),(x1,Y,z),(x1,mid,z+rise),(x0,mid,z+rise)]
        g.face('lead',*(v if side<0 else v[::-1]))
        n=round((x1-x0)/.711)
        for i in range(n):
            x=x0+(x1-x0)*i/n
            g.rod('zinc',(x,Y,z),(x,mid,z+rise),.024,n=5)
    for x in (x0,x1):
        g.face('ashlar',(x,y0,z),(x,y1,z),(x,mid,z+rise))
    g.rod('zinc',(x0,mid,z+rise),(x1,mid,z+rise),.065)


def stonework(g,block,x0,x1,y0,y1,H):
    g.box(block,((x0+x1)*.5,(y0+y1)*.5,H*.5-.12),(x1-x0,y1-y0,H+.24))
    for m,z,h,d in [('block',.271,.63,.29),('stone',.661,.17,.43),('stain',.792,.102,.31),('pale',.872,.08,.319)]:
        g.box(m,((x0+x1)*.5,(y0+y1)*.5,z),(x1-x0+d,y1-y0+d,h))


def nave():
    g=piece('Perpendicular nave and south aisle')
    L,W=29.4,18.7
    X=2.1
    stonework(g,'ashlar',X,X+L,0,W,8.18)
    stonework(g,'limestone',X,X+L,4.98,13.72,14.42)
    roof(g,X,X+L,4.99,13.71,14.42,.78)
    for side in (0,1):
        f=Face(g,X if not side else X+L,0 if not side else W,pi*side)
        parapet(f,L,8.275,24,True)
        bays=([L*k/6 for k in range(7)] if side else [0,5.38,13.58,17.61,21.57,25.44,L])
        for k,x in enumerate(bays):
            if side==1 and k<5:continue
            pier(f,x,8.49)
            if k==6 or (not side and k==1):continue
            width=bays[k+1]-x
            light(f,x+width/2,1.55,min(width-1.19,3.39),6.21)
        g.part('Clerestory • '+('north' if side else 'south'))
        f=Face(g,X if not side else X+L,4.98 if not side else 13.72,pi*side)
        parapet(f,L,14.45,24,True)
        for j in range(7):
            x=j*L/6
            pier(f,x,5.77,8.78,.65)
            if j<6:light(f,x+L/12,9.49,3.43,4.55,4,0,point=.29)
        g.face('lead',f.p(0,-4.966,8.25),f.p(L,-4.966,8.25),f.p(L,0,9.14),f.p(0,0,9.14))
        for j in range(43):
            a=(j+.5)*L/43
            f.rod('zinc',(a,-4.93,8.26),(a,0,9.157),.018,n=5)
        if not side:g.part('North aisle')
    # Close both ends of the inclined aisle roofs. The chancel is narrower
    # than the nave. The eastern return is visible all the way up the High.
    for east in (False,True):
        for north in (False,True):
            x=X+L if east else X
            y=W if north else 0
            other=W-4.98 if north else 4.98
            f=Face(g,x,min(y,other) if east else max(y,other),pi/2 if east else -pi/2)
            a,b=(8.25,9.14) if east!=north else (9.14,8.25)
            f.sheet('ashlar',0,[(0,8.13),(4.98,8.13),(4.98,b),(0,a)])
            f.mould('stone',-.055,[(0,a+.023),(4.98,b+.023)],.106,.21)
            if east and not north:
                light(f,2.19,1.69,2.78,5.88,3,1)
                f.rod('lead',(.53,-.127,.19),(.53,-.127,8.35),.057)
    g.part('West front • St Mary’s Passage')
    f=Face(g,X,W,-pi/2)
    for x in (2.49,W-2.49):
        light(f,x,1.59,3.18,6.03)
        parapet(Face(g,X,W-x+2.49,-pi/2),4.98,8.27,4)
    for x in (0,W,4.98,W-4.98):pier(f,x,8.62 if x in (0,W) else 14.44)
    light(f,W/2,4.14,6.25,9.58,7,1)
    f.box('oak',W/2,-.105,1.56,2.07,.181,3.15)
    f.mould('stone',-.234,head(W/2,3.05,2.2,.81),.135,.17)
    f.sheet('oak',-.1,head(W/2,3.05,2.13,.81)[::-1])
    parapet(Face(g,X,13.72,-pi/2),8.74,14.48,7,True)
    for s in (-1,1):f.rod('stone',(W/2+s*4.4,-.04,14.89),(W/2,-.04,15.97),.154,n=6)
    f.rod('stone',(W/2,0,15.89),(W/2,0,17.5),.1)
    f.rod('stone',(W/2-.49,0,16.94),(W/2+.49,0,16.94),.091)
    g.done()


def bead(g,x,y,z,w,h,m='stone',n=9):
    g.post(m,x,y,[(z+h*sin(i*pi/6),max(.002,w*cos(i*pi/6))) for i in range(-3,4)],n)


def sculpture(f,x,y,z,h):
    # Distant tower niches retain a modest level of detail.
    g=f.g
    def p(a,b,c):return f.p(x+a*h,y+b*h,z+c*h)
    def r(a,b,t,v=None,m='stone'):g.rod(m,p(*a),p(*b),t*h,(v or t)*h,7)
    x0,y0,z0=p(0,0,0)
    g.post('stone',x0,y0,[(z0+a*h,h*b) for a,b in [(0,.171),(.23,.143),(.39,.127),(.59,.112),(.70,.134),(.767,.114),(.821,.064)]],10)
    bead(g,*p(.012,-.041,.886),.085*h,.116*h,'pale')
    bead(g,*p(.012,-.017,.92),.099*h,.092*h)
    r((.015,-.101,.911),(.016,-.148,.88),.016,.014)
    for i in range(-3,4):
        d=i*.042
        r((d,-.164+abs(d)*.56,.032),(d*.61,-.114+abs(d)*.28,.592),.022,.012,'pale' if i%3 else 'stain')
    for s in (-1,1):
        r((s*.11,0,.732),(s*.176,-.063,.544),.052,.064)
        r((s*.176,-.063,.544),(s*.063,-.19,.63+s*.036),.057,.032,'pale')
        r((s*.077,-.012,.95),(s*.151,.046,.632),.035,.068)


def belfry():
    g=piece('Early tower  •  paired belfry lights')
    X,Y=31.85,22.05
    R=4.383
    stonework(g,'ashlar',X-R,X+R,Y-R,Y+R,26.53)
    g.box('ashlar',(X,15.696,6.477),(R*2,4.16,13.19))
    for dz,w,d,m in [(9.91,.14,.18,'pale'),(14.58,.22,.38,'stone'),(14.75,.106,.208,'pale'),
                     (17.26,.21,.26,'stone'),(24.92,.155,.224,'stain'),(25.15,.32,.53,'stone'),
                     (25.42,.151,.673,'pale'),(26.53,.204,.564,'stone')]:
        g.box(m,(X,Y,dz),(2*R+d,2*R+d,w))
    for k in range(4):
        a=k*pi/2
        fx,fy,_=pt((X,Y),a,0,-R)
        f=Face(g,fx,fy,a)
        light(f,0,10.44,2.381,3.72,2,0)
        for s in (-1,1):
            u=s*1.498
            # Louvered belfry under a double lancet hood.
            for v in (-.545,.545):
                x=u+v
                f.box('dark',x,-.102,20.64,.949,.16,4.216)
                f.sheet('dark',-.181,head(x,22.68,.963,.952,7)[::-1])
                for i in range(15):
                    f.box('oak',x,-.167,18.704+i*.282,.923,.151,.098)
                for side in (-1,1):f.box('stone',x+side*.499,-.184,20.64,.113,.244,4.226)
                f.mould('pale',-.199,head(x,22.698,.977,.958),.076,.119)
            loop(f,u,-.153,23.51,.294,.311,.067,18,'stone',4)
            f.mould('stone',-.168,head(u,22.697,2.494,1.755),.101,.132)
            f.box('stone',u,-.151,18.45,2.5,.322,.204)
            f.rod('grit',(s*3.37,-.28,24.88),(s*3.37,-1.06,24.66),.169,.143)
            f.box('stone',s*3.37,-1.048,24.694,.298,.295,.234)
            for e in (-1,1):f.box('stone',s*3.37+e*.102,-1.042,24.822,.067,.153,.14)
            for j in range(3):
                f.box('stain',s*(.479+j*1.072),-.046,25.974,.729,.085,.648)
                loop(f,s*(.479+j*1.072),-.106,25.988,.267,.261,.046,20,'pale',4)
            for j in range(3):
                width=1.183-j*.191
                z=[0,10.3,17.45,25.4]
                f.box('ashlar',s*3.82,-width*.32,(z[j+1]+z[j])*.5,width,width*.938,z[j+1]-z[j])
                f.box('stone',s*3.82,-width*.32,z[j+1],width+.157,width*1.148,.186)
    g.part('Octagonal spire • stone courses and roll mouldings')
    # A strongly octagonal spire. Vane stands above the narrow stone tip.
    def point(i,z,off=0):
        a=(i+.5)*pi/4
        d=.096+4.49*max(0,(55.06-z)/29.6)+off
        return X+cos(a)*d,Y+sin(a)*d,z
    rng=Random(824)
    for i in range(8):
        for j in range(47):
            z=25.52+j*.628
            h=z+.628
            m=rng.choice(['stone','stone','stone','limestone','limestone','stain' if j%14==0 else 'stone'])
            g.face(m,point(i,z),point(i+1,z),point(i+1,h),point(i,h))
            if j%2==1:g.rod('grit',point(i,z),point(i+1,z),.022,n=5)
        g.rod('stone',point(i,26,.041),point(i,55.057,.019),.155,.042,7)
        for j in range(21):
            z=27.1+j*1.205
            g.rod('stone',point(i,z,.083),point(i,z+.147,.283-.005*j),.125-.003*j,.057,6)
    g.post('stone',X,Y,[(54.771,.189),(55.23,.127),(55.37,.279),(55.67,.231),(55.91,.177),(56.1,.09)],9)
    g.rod('iron',(X,Y,55.85),(X,Y,57.593),.046)
    g.rod('gold',(X-.597,Y,56.732),(X+.583,Y,56.732),.041)
    bead(g,X,Y,56.11,.211,.231,'gold')
    g.part('Pinnacle lanterns • pierced gables and canopies')
    for i in range(8):
        a=i*pi/4
        ox,oy,_=pt((X,Y),a,0,-(4.97 if i%2 else 3.975))
        h=5.98 if i%2 else 4.33
        r=.724 if i%2 else .578
        z=25.36
        g.post('stone',ox,oy,[(z-.51,r*1.293),(z+.13,r*1.343),(z+.381,r),(z+1.148,r),(z+1.381,r*1.244)],8)
        g.rod('stone',(ox,oy,z+.441),(ox,oy,z+1.38),r,r)
        for k in range(4):
            px,py,_=pt((ox,oy),a+k*pi/2,0,-r*.743)
            f=Face(g,px,py,a+k*pi/2)
            xx=r*.769
            x,y,_=f.p(xx,0,0)
            g.rod('stone',(x,y,z+.87),(x,y,z+h-.124),.109,.092,7)
            for d in (1.533,h-1.436,h-.392):
                g.box('pale',(x,y,z+d),(.295,.291,.152),a)
            f.mould('pale',-.055,head(0,z+h-1.45,xx*2,1.08,7),.105,.112)
            f.mould('stone',0,[(-xx-.06,z+h-.778),(0,z+h+.597),(xx+.06,z+h-.778)],.103,.117)
            spike(g,x,y,z+h-.428,1.904)
            if k==0 or (i%2 and k in (1,3)):
                sculpture(f,0,.095,z+1.4,1.698)
        g.rod('stone',(ox,oy,z+h-.382),(ox,oy,z+h+.031),r*1.318,r*.833,8)
        spike(g,ox,oy,z+h-.139,4.6 if i%2 else 3.188)
        for k in (-1,1):
            def rib(d,y,t):return pt((ox,oy),a,d,y,z+t)
            g.rod('stone',rib(.516*k,0,h),rib(0,2.16,h+1.343),.135,.083,6)
            g.rod('stone',rib(.516*k,0,h-1.15),rib(.146*k,1.086,h-.182),.079,.074,6)
    g.done()


def choir():
    g=piece('Chancel  •  Catte Street')
    x0,x1=31.5,52.92
    L=x1-x0
    stonework(g,'limestone',x0,x1,4.93,13.77,13.854)
    roof(g,x0,x1,4.93,13.77,13.858,.932)
    f=Face(g,x0,4.93)
    parapet(f,L,13.948,16,True)
    for i in range(5):
        x=L*i*.25
        pier(f,x,14.08,scale=1.24)
        if i==4:break
        light(f,x+L/8,2.016,3.62,10.934,4,1)
        f.rod('lead',(x+.53,-.136,.11),(x+.53,-.136,13.92),.062)
    f=Face(g,x1,4.93,pi/2)
    light(f,4.42,2.13,6.7,10.96,7,2)
    for x in (0,8.84):pier(f,x,14.18,scale=1.15)
    for s in (-1,1):f.rod('stone',(4.42+s*4.46,-.05,14.061),(4.42,-.05,15.152),.174)
    f.rod('stone',(4.42,0,15.04),(4.42,0,16.311),.091)
    f.rod('stone',(4.04,0,15.90),(4.8,0,15.90),.078)
    g.part('Adam de Brome Chapel and Congregation House')
    for start,end,y,n in [(10.89,27.62,26.24,4),(36.20,51.75,26.64,4)]:
        w=end-start
        Y=18.67 if start<20 else 13.72
        H=8.78 if start<20 else 9.47
        stonework(g,'ashlar',start,end,Y,y,H)
        roof(g,start,end,Y,y,H,.91)
        f=Face(g,end,y,pi)
        parapet(f,w,H+.045,n*4)
        for i in range(n):
            X=(i+.5)*w/n
            pier(f,i*w/n,H,scale=.76,pin=False)
            if start<20:light(f,X,1.79,2.56,6.105,3,1)
            else:
                light(f,X,4.61,2.69,4.38,3,1)
                light(f,X,.71,1.842,2.6,2,0)
        f=Face(g,end,Y,pi/2)
        if start>20:
            for j in range(3):
                light(f,2.32+4.18*j,4.536,2.62,4.26,3,1)
                light(f,2.32+4.18*j,.66,1.835,2.7,2,0)
            parapet(f,y-Y,H,12)
        else:
            light(Face(g,start,y,-pi/2),3.83,1.8,3.33,5.9)
    g.done()


def salomonic(f,x,side):
    """Helicoidal ashlar shaft beneath a foliated, scrolled capital."""
    g=f.g
    b=f.box
    y=-.682
    X,Y,_=f.p(x,y,0)
    for z,w,h,m in [(.211,1.121,.27,'grit'),(.403,1.018,.118,'stone'),(.835,.855,.823,'ashlar'),
                    (1.216,.96,.093,'stone'),(1.289,1.038,.075,'pale')]:
        b(m,x,y,z,w,w,h)
    for s in (-1,1):
        b('stone',x+s*.287,y-.452,.834,.041,.061,.556)
        b('stone',x,y-.452,.834+s*.277,.568,.061,.047)
    g.post('stone',X,Y,[(1.304,.483),(1.39,.481),(1.438,.404),(1.526,.324),(1.561,.377),(1.616,.345)],24)
    def axis(j):
        t=j/96
        a=side*(3.51*tau*t-.314)
        e=.103*min(1,8*t,8-8*t)
        return x+e*cos(a),y+e*sin(a),1.594+2.698*t,a
    v=[];faces=[]
    n=28
    for j in range(97):
        u,v0,z,A=axis(j)
        for k in range(n):
            a=tau*k/n
            r=(.313-.041*j/96)*(1+.039*cos(a*6-3*A))
            v.append(f.p(u+r*cos(a),v0+r*sin(a),z))
        if j:
            for k in range(n):
                p=(j-1)*n
                faces.append((p+k,p+(k+1)%n,p+(k+1)%n+n,p+k+n))
    g.mesh('stone',v,faces,True)
    for j in range(1,96):
        def scroll(idx):
            u,y0,z,A=axis(idx)
            return f.p(u+.304*cos(A),y0+.304*sin(A),z)
        g.rod('pale',scroll(j-1),scroll(j),.029,.027,7)
        if j%6==1:
            u,v0,z,A=axis(j)
            g.rod('stone',scroll(j),f.p(u+.375*cos(A+.263),v0+.375*sin(A+.263),z+.097),.042,.006,6)
    g.post('pale',X,Y,[(4.255,.284),(4.276,.332),(4.333,.35),(4.36,.303),(4.397,.331),
                       (4.634,.437),(4.731,.504),(4.773,.436),(4.797,.513)],24)
    for k in range(12):
        a=k*tau/12
        g.rod('stone',(X+.324*cos(a),Y+.324*sin(a),4.337),
              (X+.466*cos(a),Y+.466*sin(a),4.605+.079*(k%2)),.077,.028,6)
    b('pale',x,y,4.786,1.06,1.06,.157)
    for s in (-1,1):
        loop(f,x+s*.393,y-.473,4.686,.116,.119,.042,m='pale')
        bead(g,*f.p(x+s*.394,y-.46,4.679),.078,.074)
    from sculpt import Carver
    from niches import leaf,blossom
    c=Carver(g,lambda p:f.p(*p))
    for side in (-1,1):
        for j in range(3):
            h=4.434+j*.061
            leaf(c,(x,y-.383,h),(x+side*.173,y-.534,h+.025),
                 (x+side*.286,y-.505,h+.077),.042,'pale')
    blossom(c,(x,y-.514,4.572),.151,7)


def porch():
    # After the 1637 south entrance. Construct a real vaulted reveal and
    # passage from iron gates at the outer arch to the inset timber doors.
    g=piece('Virgin Porch  •  vaulted entrance')
    f=Face(g,11.73,-2.779)
    b=f.box
    for j in range(4):
        b('grit' if j==0 else 'stone',0,-1.414+j*.273,.045+j*.069,5.68-.116*j,.445,.139)
    b('walk',0,1.125,.205,5.44,3.987,.213)
    for side in (-1,1):
        b('ashlar',side*2.261,1.335,2.473,1.448,2.939,4.897)
        b('limestone',side*2.518,1.48,4.161,1.257,2.91,1.393)
        # Side return, mouldings and raised panel.
        for z,h,d,m in [(.441,.741,1.448,'block'),(.84,.138,1.56,'pale'),(3.13,.197,1.607,'pale')]:
            b(m,side*2.257,1.328,z,d,3.08,h)
        b('stone',side*1.583,-.146,1.698,.322,.478,2.83)
        b('pale',side*1.439,-.314,1.697,.115,.229,2.883)
        b('stain',side*1.56,-.178,.477,.471,.477,.298)
        b('pale',side*1.563,-.209,2.981,.531,.54,.164)
        b('stone',side*1.31,2.47,1.61,.194,.397,2.7)
    # A continuous barrel, relieved on the street by alternating voussoirs.
    arc=head(0,3.063,3.098,1.521,20,0)
    for i,((x,z),(X,Z)) in enumerate(zip(arc,arc[1:])):
        g.face('limestone',f.p(x,-.121,z),f.p(x,2.685,z),f.p(X,2.685,Z),f.p(X,-.121,Z))
        f.sheet('ashlar',-.13,[(x,z),(X,Z),(X,4.971),(x,4.971)])
    for y in (-.258,.528,1.546,2.568):f.mould('stone',y,arc,.119,.116)
    f.mould('pale',-.39,head(0,3.063,2.991,1.455,22,0),.065,.059)
    for i in range(17):
        a=pi*i/17+.002
        c=a+pi/17-.004
        f.sheet(('stone','limestone','stone','pale')[i%4],-.301,
                [(cos(t)*r,3.063+sin(t)*r) for t,r in [(a,1.553),(a,1.81),(c,1.81),(c,1.553)]])
    f.mould('stone',-.32,head(0,3.063,3.613,1.81,20,0),.053,.064)
    b('pale',0,-.397,4.694,.317,.243,.441)
    b('oak',0,2.431,1.693,2.57,.342,2.75)
    f.sheet('dark',2.22,head(0,3.056,2.567,1.264,16,0)[::-1])
    for i in range(16):b('dark',(i-7.5)*.161,2.246,1.695,.011,.047,2.735)
    for side in (-1,1):
        for z in (.81,1.892,2.701):
            b('iron',side*.662,2.208,z,1.11,.063,.065)
        loop(f,side*.201,2.118,1.564,.092,.101,.018,m='gold')
    for j in range(13):
        a=j*pi/12
        f.rod('iron',(0,2.181,3.04),(1.27*cos(a),2.181,3.04+1.257*sin(a)),.021)
    for j in range(-9,10):
        x=j*.145
        H=2.44-.38*abs(x)+.173*cos(3.87*x)
        f.rod('iron',(x,-.105,.336),(x,-.105,H),.018)
        f.rod('iron',(x,-.105,H-.021),(x,-.105,H+.166),.045,.003)
        if j%2:loop(f,x,-.107,.664,.092,.151,.012,10,'iron')
    for z in (.425,.89,1.807):b('iron',0,-.116,z,2.835,.046,.062)
    for side in (-1,1):
        b('iron',side*.041,-.117,1.432,.037,.079,2.27)
        for j in range(5):
            loop(f,side*(.145+.272*j),-.109,1.966,.126,.198,.014,15,'iron')
            loop(f,side*(.145+.272*j),-.109,1.397,.117,.263,.012,15,'iron')
    g.part('Porch • barley twist shafts and foliate capitals')
    for side in (-1,1):
        salomonic(f,side*2.315,side)
        f.mould('pale',-.496,[(side*x,z) for x,z in [(1.91,3.98),(1.648,4.165),(1.359,4.39),(.85,4.562),(.71,4.735)]],.056,.055)
    g.part('Porch • broken pediments and sculptural niche')
    b('ashlar',0,1.318,5.16,5.932,2.847,.56)
    for z,d,h,w,m in [(4.899,4.24,.161,6.071,'stone'),(5.048,4.332,.096,6.202,'pale'),
                      (5.213,4.272,.288,6.17,'ashlar'),(5.411,4.41,.147,6.219,'stone'),
                      (5.528,4.56,.09,6.36,'pale'),(5.627,4.753,.111,6.442,'stone')]:
        b(m,0,.526,z,w,d,h)
    for j in range(-16,17):
        b('stone',j*.183,-1.739,5.408,.099,.182,.126)
    for side in (-1,1):
        profile=[(side*(3.25-t*2.24),5.703+1.503*t-.47*t*t) for t in [i/16 for i in range(17)]]
        f.sheet('limestone',-1.284,profile+[(side*1.013,5.705)])
        for dz,m,y,w,d in [(.034,'stone',-1.437,.155,.362),(.204,'pale',-1.423,.064,.39)]:
            f.mould(m,y,[(x,z+dz) for x,z in profile],w,d)
        loop(f,side*1.282,-1.676,6.376,.178,.196,.063,m='stone')
    b('ashlar',0,.521,6.565,1.783,3.386,2.19)
    b('stain',0,-1.207,6.564,1.26,.112,1.447)
    f.sheet('stain',-1.263,head(0,7.214,1.26,.523,14,0)[::-1])
    f.mould('pale',-1.322,head(0,7.184,1.283,.605,14,0),.088,.168)
    for s in (-1,1):
        f.rod('stone',(s*.763,-1.278,5.752),(s*.763,-1.278,7.306),.141,.121,12)
        for z in (5.872,7.187):b('pale',s*.761,-1.236,z,.398,.507,.132)
        f.rod('pale',(s*1.113,-1.456,7.756),(0,-1.456,8.161),.141,n=6)
    b('pale',0,-1.318,5.868,1.998,1.192,.194)
    b('stone',0,-1.063,7.739,2.109,1.15,.172)
    f.sheet('ashlar',-1.395,[(-1.073,7.762),(1.073,7.762),(0,8.158)])
    from marystatue import portal
    portal(f)
    bead(g,*f.p(0,-1.448,8.184),.221,.243,'stone')
    g.done()


def rail():
    g=piece('Churchyard railings and Yorkstone margins')
    r=Random(615)
    # Short courses avoid slicing into the graded footway.
    for j in range(59):
        x=j-.97
        for y,d in [(-2.563,4.934),(.871,2.05)]:
            g.box('walk',(x,y,-.062),(.996,d,.145))
    for x0,x1,Y in [(1.171,8.036,.48),(15.42,31.86,.4),(31.86,53.86,4.856)]:
        lo=-2.051 if x0<30 else -1.298
        g.box('grass',((x1+x0)/2,(Y+lo)/2,-.045),(x1-x0,Y-lo,.28))
        n=round((x1-x0)/2.18)
        for i in range(n):
            d=(x1-x0)/n
            x=x0+(i+.5)*d
            for z,h,w,m in [(.178,.42,.403,'block'),(.429,.108,.471,'stone'),(.502,.048,.492,'grit'),(1.227,.051,.069,'iron')]:
                g.box(m,(x,lo,z),(d-.003,w,h))
            g.box('iron',(x-d/2,lo,.913),(.058,.058,.943))
            for j in range(14):
                X=x+d*((j+.5)/14-.5)
                g.rod('iron',(X,lo,.493),(X,lo,1.306),.012,n=5)
                g.rod('iron',(X,lo,1.304),(X,lo,1.422),.033,.003,5)
            for j in range(29):
                X=x+r.uniform(-d*.49,d*.49)
                y=lo+r.uniform(.29,.463)
                g.rod('stems',(X,y,.031),(X+r.uniform(-.121,.121),y+r.uniform(-.061,.06),r.uniform(.152,.307)),.024,.004,4)
        for x in (x0,x1):
            g.box('ashlar',(x,lo,.702),(.55,.55,1.468))
            g.box('stone',(x,lo,1.466),(.684,.684,.143))
            g.rod('stone',(x,lo,1.546),(x,lo,1.78),.381,.013,4)
    g.done()


def build():
    nave()
    choir()
    belfry()
    porch()
    rail()
