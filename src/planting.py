# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Physic Garden: the northern forecourt, Rose Garden and the Walled Garden.

Path control points and wall returns in metres in the Danby Arch frame.
All objects are emitted in survey coordinates using the same transform as bank.
"""
from math import cos,sin,atan2,hypot,pi,dist,tau
from random import Random
from garden import _Frame,_box as box,_lathe,_ball,_pyramid,_arch,_archhead,wall,railing
from rose import _type
from survey import ways

from anchors import DANBY, GARDEN_YAW, enclosure, garden_local as _from_world

def _pave(g,p,q,w,z=.062,m='walk',lap=0):
    d=dist(p,q)
    x,y=p;u,v=q
    g.box(m,((x+u)/2,(y+v)/2,(z-.092)/2),(d+lap,w,z+.092),atan2(v-y,u-x))

def _plot(g,x0,x1,y0,y1,z,m):
    box(g,m,(x0+x1)/2,(y0+y1)/2,(z-.126)/2,x1-x0,y1-y0,z+.126)

def _segment(g,p,q):
    return _Frame(g,p[0],p[1],atan2(q[1]-p[1],q[0]-p[0]))

def _wall(g,p,q):
    wall(_segment(g,p,q),dist(p,q))

def _medallion(g,x,y,z):
    box(g,'stone',x,y,z,.951,1.152,.278)
    box(g,'stain',x,y,z+.176,.895,1.037,.118)
    _lathe(g,'stone',x,y,[(z+.225,.326),(z+.331,.326),(z+.392,.229),(z+.451,.174)],12)
    _ball(g,'stain',x,y,z+.724,.298,1,1.11,12)

def _garden_door(g,side):
    # Scaled-down classical gateways in the secondary garden walls.
    r=1.366 if side!='S' else 1.768
    for s in (-1,1):
        x=s*(r+.706)
        box(g,'ashlar',x,0,2.258,1.426,.971,4.714)
        box(g,'stain',x,0,.327,1.474,1.166,.774)
        box(g,'stone',x,0,.775,1.518,1.191,.124)
        for y in (-.533,.533):
            for i in range(9):
                box(g,('stain','stone','stone')[i%3],s*(r+.229),y,.187+i*.332,.456,.264,.324)
            for z,w,h in ((.916,.652,.18),(2.855,.587,3.698),(4.715,.688,.127)):
                box(g,'stone',s*(r+1.034),y,z,w,.361,h)
    _archhead(g,0,-.483,3.008,r,.966,4.849)
    for y in (-.63,.469):
        _arch(g,0,y,3.008,r,.181,.356,'stone',15,.078)
        box(g,'stone',0,y+.082,4.862,.379,.218,.418)
    for z,h,d,m in ((4.794,.231,1.04,'ashlar'),(4.983,.14,1.177,'stone'),(5.152,.213,1.338,'stone'),(5.284,.093,1.472,'stain')):
        box(g,m,0,0,z,2*r+2.864,d,h)
    # Shallow segmental cap over small gateway.
    for k in range(17):
        x=(k-8)*(2*r+2.864)/17
        h=.807-.726*((k-8)/8.1)**2
        box(g,'ashlar',x,0,5.33+h/2,(2*r+2.864)/17,.922,h)
        box(g,'stone',x,0,5.33+h,(2*r+2.864)/17,1.193,.135)
    if side=='W':
        for i in range(21):
            x=(i-10)*r/10.5;h=3.005+(r*r-x*x)**.5
            box(g,'oak',x,0,h/2,.124,.136,h)
        for y in (-.082,.082):
            for z in (.451,2.293,3.061):
                box(g,'iron',0,y,z,2.713,.06,.088)
    elif side=='E':
        for s in (-1,1):
            for i in range(11):
                box(g,'iron',s*1.342,.498+.119*i,1.374,.024,.02,2.627)
                _pyramid(g,'iron',s*1.342,.498+.119*i,2.691,.04,.119)
            for z in (.143,1.862,2.49): box(g,'iron',s*1.342,1.084,z,.055,1.343,.047)

def _walls(g):
    start,w,sw,s,se,e,end=enclosure()
    def step(p,dx,dy):return p[0]+dx,p[1]+dy
    for p,q in [(start,step(w,0,2.77)),(step(w,0,-2.77),sw),
                (sw,step(s,-3.17,0)),(step(s,3.17,0),se),
                (se,step(e,0,-2.77)),(step(e,0,2.77),end)]:
        _wall(g,p,q)
    for (x,y),a,side in ((w,pi/2,'W'),(e,pi/2,'E'),(s,0,'S')):
        _garden_door(_Frame(g,x,y,a),side)
    for x,y in (sw,se,end):
        box(g,'ashlar',x,y,2.36,1.02,1.02,4.921)
        _medallion(g,x,y,4.858)

def _bench(g,x,y,a,z=.055):
    # Local +Y is the seating direction.
    f=_Frame(g,x,y,a)
    for k in range(5):
        box(f,'oak',0,-.194+.102*k,z+.461,1.841,.092,.043)
    for k in range(4):
        box(f,'oak',0,-.235-.022*k,z+.572+.101*k,1.85,.043,.092)
    for s in (-1,1):
        u=s*.755
        box(f,'iron',u,0,z+.416,.064,.521,.061)
        f.rod('iron',(u,-.206,z+.4),(u,-.327,z+.933),.026)
        for j in (-1,1):
            f.rod('iron',(u,j*.246,z-.126),(u,j*.185,z+.429),.029)
            box(f,'iron',u,j*.224,z+.014,.096,.146,.052)
            f.rod('iron',(u,j*.197,z+.397),(u,j*.195-.044,z+.717),.023)
        box(f,'oak',u,-.034,z+.732,.074,.557,.043)
    box(f,'gold',0,-.247,z+.775,.194,.024,.068)

def _bin(g,x,y):
    _lathe(g,'iron',x,y,[(.029,.211),(.212,.206),(.844,.252),(.887,.274),(.937,.273),(.956,.187)],16)
    g.rod('dark',(x,y,.933),(x,y,.959),.182,.182,16)
    for k in range(18):
        a=tau*k/18
        g.rod('oak',(x+.211*cos(a),y+.211*sin(a),.177),(x+.255*cos(a),y+.255*sin(a),.811),.017,.019,5)
    for z,r in ((.188,.228),(.81,.272)):
        g.rod('iron',(x,y,z),(x,y,z+.049),r,r,16)

def _sign(g,x,y,a,lines,wide=1.026,h=1.576):
    f=_Frame(g,x,y,a)
    for s in (-1,1):
        box(f,'iron',s*wide*.401,0,h/2,.043,.055,h+.155)
    box(f,'iron',0,.054,h-.144,wide,.093,.836)
    box(f,'green',0,.108,h-.144,wide-.045,.032,.79)
    for k,(text,sz) in enumerate(lines):_type(f,'white',text,0,.129,h+.092-k*.167,sz)
    box(f,'gold',0,.126,h-.423,wide-.161,.014,.018)

def _urn(g,x,y):
    _lathe(g,'grit',x,y,[(.028,.284),(.155,.284),(.165,.248),(.611,.392),(.634,.437),(.724,.432),(.741,.397)],16)
    g.rod('soil',(x,y,.741),(x,y,.748),.393,.393,16)

def _fountain(g):
    # Oxford's circular basin at the cross-axis, measured from OSM 112185733.
    x=-1.936;y=-54.774
    g.rod('walk',(x,y,-.088),(x,y,.072),6.025,6.025,64)
    for i in range(42):
        a=i*tau/42
        f=_Frame(g,x+3.108*cos(a),y+3.108*sin(a),a)
        for z,h,m,r in ((.151,.273,'grit',.338),(.302,.104,'stone',.443),(.375,.064,'stone',.413)):
            box(f,m,0,0,z,r,.47,h)
    g.rod('water',(x,y,.156),(x,y,.307),2.982,2.982,64)
    _lathe(g,'stone',x,y,[(.246,.518),(.464,.518),(.535,.411),(.618,.321),(.922,.242),(1.042,.328),
                          (1.06,.452),(1.203,.698),(1.234,.778),(1.324,.778)],28)
    g.rod('water',(x,y,1.321),(x,y,1.335),.72,.72,28)
    g.rod('water',(x,y,1.329),(x,y,2.042),.031,.008,7)
    for i in range(17):
        a=i*2.399;r=.22+i*.023
        seq=[(x+r*cos(a)*t,y+r*sin(a)*t,1.947+.68*t-1.312*t*t) for t in (0,.2,.4,.6,.8,1)]
        for p,q in zip(seq,seq[1:]):g.rod('water',p,q,.005,.008,4)
    for x,y in [(3.17,-49.92),(-6.7,-60.62),(-7.56,-50.44),(2.75,-60.3)]:
        _bench(g,x,y,atan2(-54.774-y,-1.936-x)-pi/2)
    # Smaller lily pond outside the south wall.
    poly=[_from_world(p) for p in ways[112185734][0][:-1]]
    g.mesh('water',[(x,y,.021) for x,y in poly],[tuple(reversed(range(len(poly))))])
    for p,q in zip(poly,poly[1:]+poly[:1]): _pave(g,p,q,.279,.171,'stone',.085)

def _roses(g,r,x,y,z,h,n=5,flower=True):
    # Five spiralling canes and sprays of paired leaflets. Few late blooms.
    for j in range(n):
        a=2.4*j+r.random()*.84;w=h*r.uniform(.123,.539)
        tx=x+w*cos(a);ty=y+w*sin(a);tz=z+h*r.uniform(.632,1.058)
        g.rod('stems',(x,y,z),(tx,ty,tz),.009,.004,4)
        for k in range(9):
            u=.15+k*.101;ang=a+2.407*k
            px=x+u*(tx-x);py=y+u*(ty-y);pz=z+u*(tz-z)
            length=r.uniform(.122,.244)*min(1,h*1.75);width=.3*length
            dx,dy=cos(ang),sin(ang);dz=r.uniform(-.49,.51)*length
            g.mesh(r.choice(('leaf4','leaf4','leaf1','leaf2')),
                   [(px,py,pz),(px+dx*length*.42+dy*width,py+dy*length*.42-dx*width,pz+.027),
                    (px+dx*length,py+dy*length,pz+dz),
                    (px+dx*length*.49-dy*width,py+dy*length*.49+dx*width,pz+.034)],[(0,1,2,3)])
        if flower and r.random()<.343:
            # Curved cup and loose petals, rose hips in the outer whorl.
            col=r.choice(('claret','leaf5','claret','red','paper','leaf6'))
            for k in range(7):
                u=k*2.4+a;dx=.042*cos(u);dy=.042*sin(u)
                g.mesh(col,[(tx,ty,tz-.012),(tx+dx+dy*.637,ty+dy-dx*.637,tz+.014),
                         (tx+dx*1.233,ty+dy*1.233,tz+.038),(tx+dx-dy*.637,ty+dy+dx*.637,tz+.02)],[(0,1,2,3)])
            g.rod('leaf6',(tx,ty,tz-.006),(tx,ty,tz+.028),.011,.016,5)

def _tuft(g,r,x,y,z,h,kind=0,n=18):
    # Blades arch outwards from a single root. Three silhouettes for borders.
    mats=(('leaf1','leaf4','leaf2'),('leaf3','leaf6','leaf2'),('leaf4','leaf1','leaf4'),('leaf5','leaf3','leaf1'))[kind]
    for j in range(n):
        a=j*2.399+r.uniform(-.38,.38)
        d=h*r.uniform(.24,1.17)
        w=h*r.uniform(.045,.15)*(1.41 if kind==2 else 1)
        dx,dy=cos(a),sin(a)
        t=h*r.uniform(.849,1.237)
        tip=z+t-d*.8
        g.mesh(r.choice(mats),[(x,y,z),(x+d*.446*dx+w*dy,y+d*.446*dy-w*dx,z+t*.651),
                  (x+d*dx,y+d*dy,tip),(x+d*.446*dx-w*dy,y+d*.446*dy+w*dx,z+t*.684)],[(0,1,2,3)])

def _hoop(g,x,y):
    # Small double wrought-iron bow over a path in the rose garden.
    for d in (-.314,.314):
        for s in (-1,1):
            g.rod('iron',(x+s*.933,y+d,-.042),(x+s*.933,y+d,1.879),.022)
        pts=[(x+.933*cos(j*pi/18),y+d,1.879+.893*sin(j*pi/18)) for j in range(19)]
        for a,b in zip(pts,pts[1:]):g.rod('iron',a,b,.021)
    for k in range(9):
        xx=x+.933*cos(k*pi/8);zz=1.879+.893*sin(k*pi/8)
        g.rod('iron',(xx,y-.314,zz),(xx,y+.314,zz),.013)
    for s in (-1,1):
        for j in range(6):
            g.rod('iron',(x+s*.933,y-.314,.332*j+.1),(x+s*.933,y+.314,.332*j+.1),.012)

def _ivy(g,r,x,y,z,h,w,side=1):
    """Trailing shoots and self-clinging growth on a plane normal to Y."""
    for k in range(11):
        a=k/10-.5
        ht=h*r.uniform(.41,.91)*(1.07-.81*abs(a))
        last=(x+w*a*.53,y,z)
        for j in range(1,12):
            t=j/11
            p=(x+w*a*(.54+t*.54)+r.uniform(-.064,.064),y+r.random()*.032*side,z-ht*t)
            g.rod('stems',last,p,.008,.005,4)
            for k in (-1,1):
                u=p[0];v=p[1]+side*r.uniform(.02,.093);s=p[2];L=r.uniform(.082,.192)
                g.mesh(r.choice(('leaf4','leaf4','leaf1','leaf2','leaf5')),
                    [p,(u+k*.51*L,v,s+L*.19),(u+k*.89*L,v,s-L*.228),
                     (u+k*.664*L,v+side*.054,s-L*.911),(u+k*.16*L,v,s-L*.588)],[(0,1,2,3,4)])
            last=p

def _shrub(g,r,x,y,z,h,kind):
    """Shaded shrubs in the deep mixed borders, inflorescences on spent stems."""
    for j in range(10):
        a=j*2.4+r.uniform(-.21,.21)
        L=h*r.uniform(.252,.615)
        xx=x+L*cos(a);yy=y+L*sin(a);zz=z+h*r.uniform(.593,1.003)
        g.rod('bark',(x,y,z),(xx,yy,zz),.01,.005,4)
        for k in range(13):
            t=k*.046+.41
            px=x+(xx-x)*t;py=y+(yy-y)*t;pz=z+(zz-z)*t
            b=k*2.391+a;d=r.uniform(.092,.229)
            u,v=d*cos(b),d*sin(b)
            g.mesh(r.choice((kind,kind,'leaf4','leaf1','leaf2')),
                [(px,py,pz),(px+.481*u+.352*v,py+.481*v-.352*u,pz+.01),
                 (px+u,py+v,pz+r.uniform(-.119,.159)),(px+.541*u-.283*v,py+.541*v+.283*u,pz+.022)],
                 [(0,1,2,3)])
        if r.random()<.24:
            _ball(g,'leaf6' if kind=='leaf3' else 'stems',xx,yy,zz,.031,.93,1.761,5)

def _soften(g,r,a,b,h,density=19):
    """Uneven skin of boxwood over the sheared hedge mass."""
    for i in range(round(dist(a,b)*density)):
        t=r.random();u=a[0]+t*(b[0]-a[0]);v=a[1]+t*(b[1]-a[1])
        px=u+r.uniform(-.122,.122);py=v+r.uniform(-.122,.122)
        _tuft(g,r,px,py,h-r.uniform(.04,.082),r.uniform(.075,.157),2,5)

def _front(g,r):
    # High Street appproach. Reinstate two short fence returns between nodes
    # 14 and 16, leaving a 3.70 m opening aligned with the OSM footway.
    p=_from_world(ways[1155000143][0][14]);q=_from_world(ways[1155000143][0][16])
    a=atan2(p[1]-q[1],p[0]-q[0])
    f=_Frame(g,-.693,23.932,a)
    railing(_Frame(f,1.85,0),dist(p,(-.693,23.932))-1.85+.022)
    railing(_Frame(f,-dist(q,(-.693,23.932)),0),dist(q,(-.693,23.932))-1.85+.021)
    for s in (-1,1):
        x=1.852*s
        for xx in (-.113,.113):
            box(f,'iron',x+xx,0,1.16,.054,.216,2.369)
            _pyramid(f,'iron',x+xx,0,2.343,.069,.181)
        for z in (.279,1.837,2.247):
            box(f,'iron',x,0,z,.384,.281,.068)
        gate=_Frame(f,x,-.119,s*.961)
        for i in range(14):
            yy=-.191-.124*i
            box(gate,'iron',0,yy,1.092,.034,.021,1.939)
            _pyramid(gate,'iron',0,yy,2.059,.041,.121)
        for z in (.211,.354,1.852,1.978):box(gate,'iron',0,-.978,z,.054,1.906,.056)
    _sign(f,2.982,0,0,[('OXFORD',.165),('BOTANIC GARDEN',.09),('Entrance',.119)],1.179,1.746)
    _sign(f,-3.178,0,0,[('UNIVERSITY OF',.083),('OXFORD',.152),('Garden & Shop',.089)],1.038,1.713)
    # Broad paved forecourt, service path, side access and graded join.
    _plot(g,-5.757,5.645,2.216,19.187,.095,'walk')
    _plot(g,5.601,10.509,2.144,8.229,.093,'walk')
    _plot(g,6.858,10.406,-9.588,2.41,.089,'walk')
    _pave(g,(-.317,18.946),(-.824,27.133),4.285,.116)
    _pave(g,(-67.08,8.561),(-5.633,9.32),3.392,.087)
    _pave(g,(5.56,9.279),(54.74,7.822),3.026,.085)
    _pave(g,(0,2.448),(-.381,-14.138),3.488,.081)
    _pave(g,(8.823,-5.27),(11.531,-4.11),1.746,.091)
    _pave(g,(11.774,-7.801),(7.893,-7.849),1.481,.083)
    _plot(g,10.61,22.636,2.4,7.46,.033,'grass')
    _plot(g,6.217,20.861,10.763,14.932,.031,'grass')
    _plot(g,6.228,14.849,14.913,16.578,.033,'grass')
    _plot(g,6.221,11.865,16.563,18.494,.035,'grass')
    # Small fluted urns and modest planting keep the two arches readable.
    for x,y in ((4.593,3.954),(-4.581,4.051),(6.224,3.359),(9.924,3.489)):
        _urn(g,x,y)
        for j in range(4):
            a=j*pi/2
            _tuft(g,r,x+.143*cos(a),y+.143*sin(a),.731,.612,2,35)
        _roses(g,r,x,y,.729,.784,8)
    for i in range(41):
        x=r.uniform(11.283,22.093)
        _roses(g,r,x,r.uniform(2.912,4.011),.031,r.uniform(.638,1.143),5)
    for i in range(72):
        x=r.uniform(6.561,20.722)
        _tuft(g,r,x,r.uniform(11.995,14.128),.028,r.uniform(.42,.934),r.choice((0,0,1,2)))
    for i in range(21):
        _shrub(g,r,11.601+i*.523,r.uniform(2.887,3.52),.029,r.uniform(.784,1.911),'leaf1')
    for i in range(14):
        _shrub(g,r,6.648+i*.741,r.uniform(13.124,14.974),.026,r.uniform(.883,1.376),'leaf3')
    for x,h,width in ((11.624,2.89,3.714),(14.288,2.733,2.791),(21.206,4.157,3.134)):
        _ivy(g,r,x,2.525,4.325,h,width)
    # A short winding tendril on the return over the postern.
    _ivy(g,r,9.441,2.512,4.325,1.485,1.226)
    # A marker for the cross-route beyond the ticket office.
    _sign(g,10.918,-7.052,-pi/2,[('Glasshouses',.096),('Walled Garden',.083),('Lower Garden',.084)],.991,1.431)
    _plot(g,-5.346,-3.862,17.834,18.786,.136,'stain')
    box(g,'grit',-4.594,18.301,.292,1.36,.745,.498)
    box(g,'stone',-4.594,18.301,.586,1.404,.764,.117)
    box(g,'iron',-4.594,18.301,.655,.894,.514,.025)
    _sign(g,5.465,5.651,-.349,[('Botanic Garden',.099),('Entrance',.121),('Tickets  &  shop',.079)],1.06,1.469)
    _bin(g,-5.071,8.289)
    _bench(g,-4.922,12.072,-pi/2,.093)
    for x,y in ((6.84,-12.35),(9.613,-12.108),(-10.487,-10.817),(41.01,-10.567),(52.893,-10.894)):
        _bench(g,x,y,pi)
    _bench(g,36.7,10.456,pi)
    # Memorial bed beyond the eastern service approach.
    _sign(g,-4.826,15.655,-pi/2,[('Memorial Garden',.071),('Rose Lane',.093)],.854,1.224)

def _memorial(g,r):
    # Heights vary with the wedge between High St and the northern buildings.
    div=[-56.16,-48.974,-41.34,-32.993,-25.09,-17.456,-8.63]
    _pave(g,(-63.497,13.954),(-8.63,13.72),1.307,.051)
    _pave(g,(-8.63,18.812),(-4.902,18.979),1.334,.059)
    _pave(g,(-63.741,30.274),(-8.807,23.126),1.394,.047)
    for j,x in enumerate(div):
        ytop=21.963-.13*x
        _pave(g,(x,13.871),(x-.311,ytop),1.466,.053)
        if j==0: continue
        left=div[j-1]+.93;right=x-1.186
        mid=(left+right)/2;yt=ytop-.83
        ym=17.061-.039*x if j%2 else 21.09-.047*x
        _pave(g,(left-.922,ym),(right+1.102,ym),1.071,.054)
        for s,t in ((14.66,ym-.734),(ym+.719,yt)):
            if t-s<.77:continue
            _plot(g,left,right,s,t,.06,'grass')
            _plot(g,left+.318,right-.322,s+.317,t-.312,.071,'soil')
            for a,b in (((left,s),(right,s)),((left,t),(right,t)),((left,s),(left,t)),((right,s),(right,t))):
                h=r.uniform(.379,.453)
                _pave(g,a,b,.265,h,'hedge',.146)
                _soften(g,r,a,b,h)
            for a in range(6):
                for b in range(max(1,round((t-s)/.813))):
                    xx=left+.471+a*(right-left-.951)/5+r.uniform(-.11,.12)
                    yy=s+(.571+b)*(t-s)/max(1,round((t-s)/.813))
                    _roses(g,r,xx,yy,.065,r.uniform(.68,1.067),4)
    for x,y in ((-17.61,19.164),(-33.16,20.284),(-49.14,22.976)):
        _hoop(g,x,y)
        for s in (-1,1):
            _roses(g,r,x+s*.936,y,.011,1.858,7)
        _ivy(g,r,x,y+.301,2.739,1.103,1.012)
    for x in (-44.061,-32.421,-19.733):
        _bench(g,x,11.926,0)
    for j in range(56):
        x=-55.226+j*.795
        _shrub(g,r,x,22.911-.134*x,-.055,r.uniform(.658,1.439),'leaf3')
    _bench(g,-60.829,21.715,-pi/2)
    _bench(g,-13.002,12.13,0)
    _bin(g,-7.668,13.368)
    _sign(g,-10.13,18.78,-pi/2,[('Penicillin',.092),('Research',.083)],.618,1.21)

def _walled(g,r):
    # Path endpoints preserve the offset axis and asymmetrical walled enclosure.
    for i in (35286678,35286679,35286681,35286682,35286683,35286684,35286685,35286686,35286687):
        p=[_from_world(t) for t in ways[i][0]]
        for k,(a,b) in enumerate(zip(p,p[1:])):
            if i==35286681 and a[1]<-106:break
            if i==35286687 and b[1]<-94:break
            _pave(g,a,b,3.496 if i in (35286679,35286681,35286683,35286686) else 2.479,.059+.00041*(i%9)+.00011*k,'walk',.537)
    _plot(g,-55.059,53.865,-13.118,-9.343,.042,'grass')
    _pave(g,(8.772,-8.767),(8.772,-14.346),2.733,.084)
    _pave(g,(52.441,-13.86),(59.324,-13.816),2.34,.051)
    for x0,x1 in ((-53.98,-36.857),(-33.21,-4.642),(.716,28.23),(31.86,49.327)):
        for y0,y1 in ((-52.056,-15.809),(-100.475,-57.861)):
            _plot(g,x0,x1,y0,y1,.023,'grass')
            nx=3 if x1-x0>20 else 2
            ny=5 if y1-y0>40 else 4
            w=(x1-x0)/nx;d=(y1-y0)/ny
            for i in range(nx):
                for j in range(ny):
                    x=x0+w*(i+.5);y=y0+d*(j+.5)
                    if (x+1.937)**2+(y+54.774)**2<53:continue
                    if j%3==0 and i==0 and x1>30:continue
                    kind=r.choice((0,2,2,3,1))
                    _plot(g,x-w*.394,x+w*.394,y-d*.341,y+d*.341,.038,'soil')
                    for k in range(6):
                        xx=x+(k-2.5)*w*.124
                        s=r.uniform(.432,.996)
                        for t in range(5):
                            _tuft(g,r,xx+r.uniform(-.235,.236),y+d*(t-2)*.126+r.uniform(-.17,.18),
                                  .033,s*r.uniform(.684,1.248),kind,15)
                    for k in range(7):
                        _tuft(g,r,x+r.uniform(-w*.318,w*.318),y+r.uniform(-d*.284,d*.284),.034,
                              r.uniform(.473,1.093),kind,28)
                    box(g,'iron',x,y+d*.342,.304,.022,.025,.596)
                    box(g,'paper',x,y+d*.342,.582,.311,.052,.171)
    # Shaded north edge, Asian and New Zealand borders along the west wall.
    for a,b,x in ((-102.96,-58.617,-57.98),(-52.927,-13.937,-57.912),(-47.771,-16.694,53.449)):
        for i in range(round((b-a)*3.66)):
            _tuft(g,r,x+r.uniform(-.36,.371),r.uniform(a,b),-.057,r.uniform(.621,1.417),r.choice((0,2,3)),21)
    _sign(g,35.031,-72.476,0,[('Taxonomic Beds',.079),('Proteales',.104)],1.004,1.262)
    # Deep borders in front of the north garden wall, leaving each path clear.
    for x0,x1 in ((-53.884,-13.513),(-8.295,-3.22),(12.017,38.64),(43.122,50.328)):
        for j in range(round((x1-x0)*1.297)):
            x=x0+j*.768
            _shrub(g,r,x,r.uniform(-11.318,-10.361),.036,r.uniform(.764,1.279),'leaf4')
    for j in range(11):
        x=-50+j*9.446
        if -6<x<2:continue
        sw,s,se=enclosure()[2:5]
        a,b=(sw,s) if x<s[0] else (s,se)
        y=a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
        _ivy(g,r,x,y+.406,4.654,r.uniform(3.963,5.012),r.uniform(1.422,3.804))

def planting(g):
    r=Random(1621)
    f=_Frame(g,*DANBY[:2],GARDEN_YAW)
    for name,fn in [('Garden | Enclosure and three gates',_walls),('Garden | Danby approach',_front),
                    ('Garden | Rose beds',_memorial),('Garden | Fountain and lily pond',_fountain),
                    ('Garden | Taxonomic beds',_walled)]:
        g.part(name)
        if fn in (_walls,_fountain):fn(f)
        else:fn(f,r)
