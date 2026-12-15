# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""St Swithun's and Longwall. OSM-derived plan with the street to local -Y.
The 1880s range faces High Street, then returns behind the former School Room.
"""
from math import pi, sin, cos, atan2, dist, sqrt
from random import Random
from college import Front, arch, paneldoor, cusp, light, gable_roof, grotesque
from survey import ways


class Elevation:
    """Translate just this group from its sill datum to the road datum."""
    def __init__(self,g):
        self.g=g
    def p(self,p):
        return p[0],p[1],p[2]+.14
    def box(self,m,p,s,angle=0):
        self.g.box(m,self.p(p),s,angle)
    def rod(self,m,p,q,r1,r2=None,n=8):
        self.g.rod(m,self.p(p),self.p(q),r1,r2,n)
    def mesh(self,m,v,f):
        self.g.mesh(m,[self.p(p) for p in v],f)


def weather(f,x,z):
    """Cast hopper and the collar joints on each rainwater pipe."""
    f.rod('iron',(x,-.182,.26),(x,-.182,z-.17),.057)
    f.rod('iron',(x,-.182,.29),(x,-.397,.081),.06)
    for i in range(int(z/2)+1):
        h=.52+i*1.81
        f.rod('lead',(x,-.182,h),(x,-.182,h+.084),.072)
        f.b('iron',x,-.077,h,.208,.209,.042)
    f.loft('iron',x,-.185,[(z-.33,.065,.072),(z-.23,.13,.132),
            (z,.187,.164),(z+.056,.223,.197),(z+.143,.225,.194)],8)
    f.b('lead',x,-.18,z+.14,.469,.349,.052)


def chimney(f,x,y,n,top):
    """Clustered octagonal flues with pale caps and occasional clay pots."""
    w=n*.511
    f.b('ashlar',x,y,13.762,w+.1,1.08,3.57)
    for z,h,ex,m in [(14.21,.124,.14,'lead'),(14.322,.156,.088,'stain'),
                     (15.481,.095,.146,'stone'),(15.592,.088,.237,'stain')]:
        f.b(m,x,y,z,w+ex,1.092+ex,h)
    for k in range(n):
        u=x+(k-(n-1)*.5)*.515
        for side in (-1,1):
            v=y+side*.255
            f.loft('stone',u,v,[(15.632,.266,.266),(15.808,.276,.276),
                (15.87,.254,.254),(top-.415,.254,.254),(top-.352,.281,.281),
                (top-.271,.281,.281),(top-.179,.306,.306),(top-.068,.302,.302)])
            f.rod('stain',(u,v,top-.089),(u,v,top+.02),.28)
            f.rod('soot',(u,v,top-.011),(u,v,top+.061),.192)
            if (k+int(2*x)+side)%5==0:
                f.rod('stain',(u,v,top),(u,v,top+.299),.153,.129)
                f.rod('soot',(u,v,top+.216),(u,v,top+.311),.152)


def rake(f,x,z,w,rise,depth,full=False):
    """Coped stone gable with separate lead flashing and a roll on the ridge."""
    f.poly('ashlar',[(x-w/2,z-.03),(x+w/2,z-.03),(x,z+rise)],-.03 if full else .012,depth)
    for side in (-1,1):
        a=x+w*.5*side
        f.poly('slate',[(a,z-.077),(x,z+rise-.099),(x,z+rise+.057),(a,z+.073)],.068,depth+.03)
        for m,lo,hi,dy in (('stain',-.139,-.062,.11),('stone',-.061,.101,.13),('grit',.103,.148,.162)):
            f.poly(m,[(a,z+lo),(x,z+rise+lo),(x,z+rise+hi),(a,z+hi)],-dy,.165)
    f.rod('lead',(x,.161,z+rise+.062),(x,depth,z+rise+.062),.069)
    f.loft('stone',x,0,[(z+rise-.086,.113,.11),(z+rise+.142,.138,.138),
            (z+rise+.19,.188,.188),(z+rise+.296,.131,.131),(z+rise+.473,.033,.033)])
    if full:
        f.b('dark',x,-.001,z+rise-.98,.124,.037,.564)
        f.b('stone',x,-.045,z+rise-.651,.266,.132,.094)


def baywindow(f,x):
    """Two-storey oriel, including oblique returns and a projecting corbel."""
    profile=[(-1.371,.051),(-.847,-.879),(.847,-.879),(1.371,.051)]
    f.loft('stone',x,.0,[(3.487,.598,.14),(3.621,.829,.341),
                  (3.819,1.379,.806),(3.988,1.467,1.0),(4.081,1.462,1.0)],8)
    # The backing stops behind all three glazed facets.
    f.b('ashlar',x,-.203,7.843,1.522,.81,7.814)
    for i,(a,b) in enumerate(zip(profile,profile[1:])):
        t=f.at(x+a[0],a[1],atan2(b[1]-a[1],b[0]-a[0]))
        w=dist(a,b)
        for y,z,d,h,m in ((.046,4.032,.278,.157,'stain'),(.054,4.138,.334,.084,'stone'),
                          (.149,4.528,.31,.698,'ashlar'),(.138,7.44,.305,1.112,'ashlar'),
                          (.058,7.863,.253,.173,'stone'),(.144,8.34,.31,.812,'ashlar'),
                          (.164,11.01,.339,.974,'ashlar'),(.064,11.573,.336,.205,'stain'),
                          (.037,11.685,.444,.103,'stone')):
            t.b(m,w*.5,y,z,w+.054,d,h)
        for side in (-1,1):
            t.b('stone',w*(1+side)/2,.072,7.924,.193,.32,7.569)
            t.rod('pale',(w*(1+side)/2,-.073,4.18),(w*(1+side)/2,-.073,11.49),.046)
        for z,h in [(4.844,2.114),(8.67,1.932)]:
            light(t,w*.5,z,w-.227,h,2 if i==1 else 1,False,hood=False)
        for j in range(4 if i==1 else 2):
            u=w*(j+.5)/(4 if i==1 else 2)
            t.b('stain',u,.011,11.252,.304,.066,.39)
            cusp(t,u,-.025,11.169,.287,.203,.026)
            t.egg('stone',u,-.051,11.16,.062,.051,.072,5)
    f.b('lead',x,-.348,11.721,1.87,1.178,.069)


def facade(f,L,count,front=False,doors=(),oriels=(),gable=True):
    """Cut real window recesses into the stone envelope on both sides."""
    pitch=L/count
    for j in range(count):
        u=(j+.5)*pitch
        bay=j in oriels
        for level,(lo,hi,b,h) in enumerate([(-.17,4.08,1.038,2.036),
                                            (4.08,7.923,4.975,2.008),
                                            (7.923,10.745,8.572,1.883)]):
            door=level==0 and j in doors
            if bay and level>0:
                f.b('ashlar',u,.193,(lo+hi)*.5,pitch,.386,hi-lo)
                continue
            w=(1.526 if door else 1.764 if front else 1.516)
            for s in (-1,1):
                f.b('ashlar',u+s*(pitch+w)*.25,.196,(lo+hi)*.5,(pitch-w)/2,.392,hi-lo)
            if door:
                arch(f,u,w,2.402,.671,.514,hi)
                paneldoor(f,u,w,.309,3.088)
                f.b('stone',u,-.059,3.392,2.05,.203,.086)
                f.b('stone',u,-.244,.058,2.072,.656,.193)
            else:
                f.b('ashlar',u,.196,(b+lo)*.5,w,.392,b-lo)
                f.b('ashlar',u,.196,(b+h+hi)*.5,w,.392,hi-b-h)
                light(f,u,b,w,h,3 if front else 2,close=False,
                      warm=(j*11+level*7+count)%59==2,hood=front)
                if front and level==1:
                    for z in [7.208,7.29]:
                        f.b('stone',u,-.183,z,w+.518,.22,.071)
                    f.b('stain',u,-.128,6.155,w,.09,.12)
        if gable:
            rake(f,u,10.741,pitch-.071,3.246 if front else 3.09,3.583)
        if bay:
            baywindow(f,u)
        if front and j>0:
            weather(f,pitch*j,10.295)
            grotesque(f,pitch*j,7.868,91+j)
    for z,h,d,m in ((.185,.481,.083,'stain'),(.479,.122,.107,'stone'),
                    (3.958,.086,.113,'stain'),(4.041,.095,.157,'stone'),
                    (7.773,.069,.127,'stain'),(7.864,.137,.172,'stone'),(7.957,.046,.197,'grit')):
        x=0
        for u in (sorted((i+.5)*pitch for i in doors) if z<1 else [])+[L+1]:
            f.b(m,(x+u-1)/2,-d*.5,z,u-1-x,d+.022,h)
            x=u+1


def wing(g,f,L,D,N,main=False,skip=0):
    g.part('St Swithun | High Street · realigned bays' if main else 'St Swithun | Longwall return')
    f.b('ashlar',L/2,D/2,5.34,L-.72,D-.72,10.8)
    facade(f,L,N,main,doors=(0,11) if main else (),oriels=(0,5,11) if main else ())
    g.part('St Swithun | court elevation '+('south' if main else 'west'))
    back=f.at(L,D,pi)
    facade(back,L-skip,round((L-skip)/4.29),doors=(1,4,7,10))
    if skip:
        f.b('ashlar',skip/2,D-.236,5.44,skip,.48,10.8)
    g.part('St Swithun | stacks · '+('south' if main else 'west'))
    gable_roof(f,L,D,10.713,4.306)
    for side in ([f.at(0,D,-pi/2),f.at(L,0,pi/2)] if main else [f.at(L,0,pi/2)]):
        facade(side,D,2,gable=False)
        rake(side,D/2,10.74,D,4.354,.304,True)
        weather(side,D/2,8.152)
    for j in range(1,N,2):
        chimney(f,L*j/N,D*.5,3 if j%4==1 else 4,18.012+.168*(j%3))


def wall(f,L,stone_piers=True):
    for z,d,h,m in ((.366,.529,1.036,'block'),(.906,.614,.088,'stain'),
                    (.975,.702,.071,'stone'),(1.047,.729,.076,'grit')):
        f.b(m,L*.5,0,z,L+.096,d,h)
    if stone_piers:
        n=max(1,round(L/6.27))
        for i in range(n):
            pier(f,i*L/n)


def pier(f,x):
    for z,w,h,m in ((.626,.862,1.44,'ashlar'),(1.347,.907,.105,'stain'),
                    (1.443,.98,.084,'stone'),(1.508,1.02,.058,'grit')):
        f.b(m,x,0,z,w,w,h)
    f.loft('stain',x,0,[(1.528,.718,.718),(1.891,.291,.291),
           (1.935,.288,.288),(1.981,.256,.256)],4)


def lawn(g,path,z=.023):
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1]))<0:
        path=path[::-1]
    g.mesh('grass',[(x,y,z) for x,y in path],[tuple(range(len(path)))])


def shrub(f,rng,x,y,r,h):
    """Irregular clipped yew and young shoots along the forecourt."""
    f.rod('bark',(x,y,0),(x,y,h*.61),r*.133,.03)
    for i in range(12):
        a=rng.uniform(-pi,pi)
        b=rng.uniform(.19,.69)*r
        u,v=x+b*cos(a),y+b*sin(a)
        z=(.35+.42*rng.random())*h
        f.egg('hedge',u,v,z,.296*r,.302*r,.191*h,7)
        f.rod('bark',(x,y,.21),(u,v,z),.041,.016,5)
        for j in range(112):
            a=rng.uniform(-pi,pi)
            q=rng.uniform(-1,1)
            off=rng.uniform(.31,.52)*r*sqrt(1-q*q)
            c,s=cos(a),sin(a)
            w,t=u+c*off,v+s*off
            high=z+.258*h*q
            size=rng.uniform(.105,.22)
            if j%6==0:
                f.rod('hedge',(u,v,z),(w,t,high),.026,.008,4)
            leaf=[(w,t,high),(w-s*.041+c*.059,t+.041*c+.059*s,high+.05),
                 (w+c*size,t+s*size,high+rng.uniform(-.064,.132)),
                 (w+s*.041+c*.059,t-.041*c+.059*s,high+.025)]
            f.mesh(rng.choice(('leaf1','leaf1','leaf4','hedge','leaf2')),leaf,[(2,1,0),(0,3,2)])


def curtain(f,L,N,z=0):
    """Embattled rail of the old school and its covered side gate."""
    pitch=L/N
    for i in range(N):
        u=(i+.5)*pitch
        f.b('limestone',u,.136,z+.412,pitch*.559,.414,.826)
        f.b('stain',u,.135,z+.822,pitch*.605,.499,.073)
        f.b('grit',u,.134,z+.881,pitch*.619,.532,.062)
    f.b('stain',L*.5,.137,z+.01,L,.493,.067)


def school_side(f,L):
    """Five transomed bays with three cusped lights in each row."""
    w=L/5
    for i in range(5):
        u=(i+.5)*w
        light(f,u,1.78,2.183,3.99,3,close=True,hood=False)
        light(f,u,5.955,2.183,3.26,3,close=True,hood=False)
        f.b('stone',u,-.024,5.863,2.387,.372,.16)
        f.b('stain',u,-.106,9.432,2.539,.306,.123)
        f.b('stone',u,-.101,9.561,2.621,.312,.123)
        f.b('limestone',u,.246,.741,2.182,.492,1.82)
        f.b('limestone',u,.247,10.717,2.182,.494,2.768)
        for side in (-1,1):
            f.b('limestone',u+side*(w+2.183)*.25,.247,5.981,(w-2.183)/2,.494,12.248)
        for d in (-.26,.26):
            grotesque(f,u+d*w,11.016,122+i)
    for z,d,h,m in ((.389,.73,1.147,'block'),(1.01,.794,.112,'stain'),
             (1.098,.843,.104,'stone'),(10.981,.583,.141,'stain'),
             (11.107,.634,.122,'stone'),(11.209,.686,.093,'grit')):
        f.b(m,L/2,.182,z,L+.103,d,h)
    for i in range(6):
        u=i*w
        high=i in (1,4)
        cap=12.99 if high else 9.27
        sw=1.136 if high else .672
        f.b('limestone',u,-.212,cap*.5,sw,.974,cap)
        f.b('ashlar',u,-.231,2.291,sw+.137,1.273,4.721)
        f.b('stone',u,-.269,4.636,sw+.217,1.37,.154)
        for z,d in ((4.72,.926),(cap,.759)):
            f.at(u-sw*.54,0,-pi/2).poly('stain',[(-.278,z),(-.278,z+.73),
                  (d,z+.181),(d,z-.05)],0,sw*1.08)
        if high:
            f.b('stain',u,-.17,12.965,sw+.225,1.401,.168)
            f.loft('limestone',u,-.155,[(13.011,.769,.779),(13.692,.548,.548),
                    (13.819,.451,.451),(14.034,.422,.422),(18.219,.422,.422)])
            f.loft('stain',u,-.155,[(18.181,.449,.449),(18.351,.548,.548),
                    (18.514,.574,.574),(18.731,.565,.565)])
            for k in range(8):
                a=pi*k/4
                f.b('stone',u+.461*cos(a),-.155+.461*sin(a),18.797,.195,.168,.208,a)
    curtain(f,L,15,12.177)


def west_window(f,L):
    """The great window above the corner at Longwall Street."""
    u=L/2
    for side in (-1,1):
        f.b('limestone',u+(L+5.94)*side*.25,.231,5.683,(L-5.94)*.5,.462,11.582)
    f.b('limestone',u,.208,1.09,6,.418,2.428)
    arch(f,u,5.94,8.649,2.512,.429,11.48,'limestone',True)
    f.b('glass',u,.389,6.724,5.933,.035,8.862)
    for i in range(7):
        x=u+(i-3)*.955
        z=8.63+2.45*(1-abs(i-3)/3)**.63
        f.b('stone',x,.113,(z+2.195)*.5,.136,.359,z-2.195)
        f.b('pale',x,-.091,(z+2.195)*.5,.066,.06,z-2.195)
        if i<6:
            for zz in (5.87,8.65):
                cusp(f,x+.478,.106,zz-.53,.852,.464,.044)
            for j in range(1,5):
                f.b('lead',x+.955*j/5,.319,5.424,.021,.021,6.255)
            for j in range(13):
                f.b('lead',x+.478,.312,2.633+j*.455,.931,.018,.021)
    f.b('stone',u,-.015,5.868,6.064,.344,.172)
    f.b('stain',u,-.045,2.237,6.39,.453,.157)
    rake(f,u,11.456,L,4.828,.412,True)


def library(g,f,L,D):
    g.part('Longwall | 1849–51 School Room')
    f.b('limestone',L/2,D/2,5.547,L-.93,D-.911,11.449)
    gable_roof(f,L,D,11.442,4.748)
    for t in (f,f.at(L,D,pi)):
        school_side(t,L)
        # Project the parapet above the eaves of the steep roof.
        t.b('limestone',L/2,.134,11.711,L,.31,.974)
    for t in (f.at(0,D,-pi/2),f.at(L,0,pi/2)):
        west_window(t,D)


def swithun(g):
    """Place both perpendicular wings, School Room and the frontage walls."""
    rng=Random(1884)
    geo=Elevation(g)
    def pts(i):
        return ways[i][0]
    def align(a,b):
        return Front(geo,*a,atan2(b[1]-a[1],b[0]-a[0]))
    a,b=pts(935388257)[0],pts(297913645)[2]
    f=align(a,b)
    L=dist(a,b)
    wing(g,f,L,8.877,12,True,9.905)
    v=pts(297913649)[2]
    end=pts(297913654)[2]
    wing(g,align(v,end),dist(v,end),9.447,12)
    g.part('St Swithun | forecourt')
    west=pts(935388243)
    gate=pts(935388267)
    link=pts(935388248)
    lawn(geo,west+[a,pts(935388242)[0]])
    librarywall=pts(935388247)
    lawn(geo,link+[librarywall[0],librarywall[1],librarywall[2]])
    g.part('St Swithun | C19 plinth and piers')
    for path in (west,gate,link):
        for p,q in zip(path,path[1:]):
            t=align(p,q)
            wall(t,dist(p,q))
    # Low garden divider to St John's Quad and service lane side walls.
    for p,q in ((west[0],pts(935388242)[0]),(west[-1],a),(link[0],librarywall[-1])):
        wall(align(p,q),dist(p,q),False)
    lane=f.at(-6.696,-8.18)
    lane.b('walk',3.356,4.723,.011,6.69,9.712,.14)
    gatewall=f.at(-6.72,1.17)
    for x,w,spring,rise in ((2.685,3.303,2.372,1.211),(5.431,.996,1.99,.642)):
        arch(gatewall,x,w,spring,rise,.704,4.34,'limestone',True)
        paneldoor(gatewall,x,w,.362,spring+rise+.005)
    for u,v in ((-.084,1.034),(4.336,4.933),(5.929,6.75)):
        gatewall.b('limestone',(u+v)*.5,.353,2.094,v-u,.706,4.493)
    gatewall.b('stain',3.36,.318,4.377,6.76,.94,.177)
    curtain(gatewall.at(0,.211),6.72,9,4.46)
    # Slight curve in the wall follows the surveyed High Street corner.
    g.part('Longwall | crenellated stone curtain')
    path=pts(931601609)[:5]
    for p,q in zip(path,path[1:]):
        t=align(p,q)
        w=dist(p,q)
        t.b('block',w*.5,0,1.241,w+.071,.713,2.787)
        t.b('stain',w*.5,0,2.712,w+.089,.866,.16)
        t.b('ashlar',w*.5,0,3.164,w+.075,.624,.797)
        count=max(1,round(w/2.466))
        for i in range(count):
            t.b('ashlar',w*(i+.5)/count,0,3.846,w*.659/count,.617,.625)
            t.b('grit',w*(i+.5)/count,0,4.186,w*.663/count,.669,.074)
    pier(align(path[0],path[1]),0)
    lib=align(librarywall[1],librarywall[2])
    library(g,lib,dist(librarywall[1],librarywall[2]),dist(librarywall[1],librarywall[0]))
    g.part('St Swithun | clipped shrubs')
    for u,v,r,h in [(2.2,-2.48,1,1.48),(6.53,-1.781,.944,2.217),
                    (14.662,-2.054,1.113,1.732),(22.26,-1.942,.872,1.594),
                    (31.5,-2.312,.972,1.86),(39.661,-1.989,1.183,1.32),
                    (43,-8.788,1.469,2.989),(-10.151,-.971,1.051,2.392),
                    (-14,-1.415,.842,1.126),(-26.472,-.999,1.372,2.866),
                    (-28.991,-1.011,1.563,2.194)]:
        shrub(f,rng,u,v,r,h)
