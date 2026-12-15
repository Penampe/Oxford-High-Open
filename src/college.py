# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""The High | Porters' Lodge, Chaplain's Quad & the Bodley and Garner Gate.
Metres. Both runs use a tower-side origin on the street, increasing x to the east.
"""
from math import sin,cos,pi,sqrt
from random import Random


class Front:
    """Local x follows the facade, y looks into the wall, z points skyward."""
    def __init__(self,g,x=0,y=0,r=0):
        self.g,self.x,self.y,self.r = g,x,y,r
        self.ca,self.sa=cos(r),sin(r)

    def p(self,q):
        x,y,z=q
        return self.x+self.ca*x-self.sa*y, self.y+self.sa*x+self.ca*y,z

    def at(self,x,y,r=0):
        u,v,_=self.p((x,y,0))
        return Front(self.g,u,v,self.r+r)

    def b(self,m,x,y,z,w,d,h,r=0):
        if min(w,d,h)>1e-5:
            self.g.box(m,self.p((x,y,z)),(w,d,h),self.r+r)

    def rod(self,m,a,b,rad,r2=None,n=8):
        self.g.rod(m,self.p(a),self.p(b),rad,r2,n)

    def mesh(self,m,v,f):
        self.g.mesh(m,[self.p(q) for q in v],f)

    def poly(self,m,points,y0,y1):
        # Counterclockwise in x-z is a south-facing face.
        count=len(points)
        if sum(u*w-v*t for (u,v),(t,w) in zip(points,points[1:]+points[:1]))<0:
            points=points[::-1]
        verts=[(x,y,z) for y in [y0,y1] for x,z in points]
        faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
        faces+=[(j,j+count,count+(j+1)%count,(j+1)%count) for j in range(count)]
        self.mesh(m,verts,faces)

    def loft(self,m,x,y,levels,n=8):
        # Each row is z, rx, ry, [offset in x], [offset in y].
        v=[]; faces=[]
        for i,row in enumerate(levels):
            z,rx,ry,ox,oy=(list(row)+[0,0])[:5]
            for j in range(n):
                a=2*pi*(j+.5)/n
                v.append((x+ox+rx*cos(a),y+oy+ry*sin(a),z))
                if i:
                    p=(i-1)*n+j; q=(i-1)*n+(j+1)%n
                    faces.append((p,q,q+n,p+n))
        faces+=[tuple(reversed(range(n))), tuple(range(len(v)-n,len(v)))]
        self.mesh(m,v,faces)

    def egg(self,m,x,y,z,rx,ry,rz,n=8):
        self.loft(m,x,y,[(z+t*rz,rx*rr,ry*rr) for t,rr in [(-.96,.35),(-.52,.89),(.18,1),(.75,.68),(.97,.3)]],n)


def cusp(f,x,y,z,w,h,rad,material='stone'):
    # The cusped heads above the paired leaded lights.
    path=[(-.50,0),(-.45,.27),(-.34,.38),(-.22,.34),(-.27,.54),(-.20,.78),(0,1)]
    for s in [-1,1]:
        p=[(x+s*w*i,y,z+j*h) for i,j in path]
        for a,b in zip(p,p[1:]):
            f.rod(material,a,b,rad,n=5)


def light(f,x,z,w,h,cells=2,close=True,warm=False,hood=True,bars=False):
    """Recessed pair with splayed reveals, inner glazing bars and a label mould."""
    head=z+h
    f.b('dark',x,.217,z+.5*h,w+.012,.035,h+.014)
    f.b('stain',x,.09,z+h-.036,w,.21,.078)
    f.b('stone',x,.035,z-.026,w+.28,.36,.115)
    f.b('stain',x,-.019,z-.103,w+.20,.18,.048)
    f.b('stone',x,.066,head+.061,w+.24,.255,.125)
    for s in [-1,1]:
        u=x+s*(w*.5+.048)
        f.b('stone',u,.084,z+h*.5,.107,.292,h+.07)
        f.b('stain',u-.069*s,.134,z+h*.5,.042,.13,h)
        f.b('pale',u-.022*s,-.062,z+h*.5,.047,.024,h)
    if hood:
        f.b('stain',x,-.039,head+.138,w+.46,.17,.078)
        f.b('stone',x,-.071,head+.197,w+.51,.215,.071)
        for s in [-1,1]:
            xp=x+s*(w*.5+.158)
            f.b('stone',xp,-.05,head-.167,.076,.15,.727)
            f.b('stain',xp,-.091,head-.485,.114,.116,.134)
            f.b('stone',xp+s*.077,-.084,head-.542,.193,.154,.096)
    for j in range(1,cells):
        xp=x-w*.5+j*w/cells
        f.b('stone',xp,.071,z+h*.5,.112,.238,h)
        f.b('pale',xp,-.043,z+h*.5,.057,.046,h)
    for j in range(cells):
        xp=x+w*((j+.5)/cells-.5)
        span=w/cells-.081
        f.b('warm' if warm else 'glass',xp,.18,z+h*.5,span,.027,h-.09)
        for s in [-1,1]:
            f.b('iron',xp+s*span*.47,.132,z+h*.48,.027,.041,h*.92)
        if close:
            cusp(f,xp,.014,head-.25,span+.005,.198,.033)
            for sign in [-1,1]:
                f.poly('stone',[(xp+sign*span*.5,head-.24),(xp+sign*span*.5,head),(xp,head),(xp,head-.05),(xp+sign*span*.31,head-.156)],.036,.102)
        for i in range(1,3 if close else 2):
            f.b('lead',xp+span*(i/3-.5) if close else xp,.141,z+h*.5,.012,.015,h-.13)
        for i in range(1,6 if close else 4):
            f.b('lead',xp,.137,z+h*i/(6 if close else 4),span,.026,.016 if i%2 else .029)
        if bars:
            for i in [-1,0,1]:
                f.rod('iron',(xp+span*i*.31,-.073,z),(xp+span*i*.31,-.073,head),.014,n=6)
            for i in [.31,.7]:
                f.b('iron',xp,-.082,z+h*i,span+.07,.031,.028)


def arch(f,x,w,z,rise,d,top,stone='ashlar',large=False):
    """A genuine passage, with the springers and label formed as separate ribs."""
    a=w*.5
    def arc(t,r):
        return (a+r)*cos(t*pi*.5),(rise+r)*(.69*sin(t*pi*.5)+.31*t)
    for s in (-1,1):
        def pt(t,r):
            u,v=arc(t,r)
            return x+s*u,z+v
        for j in range(12):
            u,v=pt(j/12,0); p,q=pt((j+1)/12,0)
            f.poly(stone,[(u,v),(p,q),(p,top),(u,top)],0,d)
        for base in [0,d]:
            sign=-1 if base==0 else 1
            bands=[(0,.064,.086,'stone'),(.065,.093,.051,'stain'),(.094,.172,.123,'pale')]
            if large:
                bands.extend([(.173,.214,.084,'stain'),(.215,.269,.168,'stone'),(.27,.354,.205,'pale')])
            for lo,hi,offset,m in bands:
                front=base+sign*offset
                back=base-sign*.092
                mid=(lo+hi)*.5
                f.b(m,x+s*(a+mid),(front+back)*.5,z*.5,hi-lo,abs(front-back),z)
                for j in range(12):
                    t0=j/12+.0008
                    t1=(j+1)/12-.0008
                    f.poly(m,[pt(t0,lo),pt(t1,lo),pt(t1,hi),pt(t0,hi)],min(front,back),max(front,back))


def paneldoor(f,x,w,y,h):
    """Oak ledged paired door with nailheads."""
    f.b('oak',x,y,h*.5,w,.16,h)
    board=w/16
    for i in range(16):
        u=x-w*.5+board*(i+.5)
        f.b('oak',u,y-.099,h*.5,board-.012,.038,h)
        f.b('oak',u-board*.33,y-.126,h*.51,.018,.028,h*.95)
    for i in [0,2,4,6,8,10,12,14,16]:
        u=x-w*.5+i*board
        f.b('oak',u,y-.127,h*.5,.064,.066,h)
    for j in [.072,.321,.622,.872]:
        for s in [-1,1]:
            f.b('oak',x+.25*s*w,y-.141,h*j,.488*w,.088,.117)
        for k in range(16):
            u=x+(k-7.5)*board
            f.rod('iron',(u,y-.183,h*j),(u,y-.197,h*j),.021,.015,6)
    for s in [-1,1]:
        u=x+s*.142
        f.b('iron',u,y-.17,1.19,.114,.077,.185)
        path=[(u+.049*cos(i*pi/6),y-.222,1.16+.072*sin(i*pi/6)) for i in range(13)]
        for a,b in zip(path,path[1:]):
            f.rod('iron',a,b,.011,n=6)


def grotesque(f,x,z,index):
    """Projecting drain head, with shell brow, jaw and individual ears."""
    rng=Random(1864+index)
    m=rng.choice(['stone','stain','stain','stone'])
    snout=rng.uniform(.052,.126)
    f.b('stain',x,-.153,z,.242,.346,.252)
    f.egg(m,x,-.353,z+.026,.165,.128,.183)
    f.egg(m,x,-.413,z-.023,.121,snout,.098)
    f.egg('stain',x,-.412,z-.152,.101,.088,.064)
    f.egg('soot',x,-.468,z-.101,.075,.046,.034)
    for s in [-1,1]:
        f.rod(m,(x+s*.115,-.326,z+.045),(x+s*rng.uniform(.15,.22),-.34,z+rng.uniform(.11,.247)),.065,.017,5)
        f.egg('soot',x+s*.081,-.457,z+.06,.039,.022,.032,6)
        f.rod(m,(x+s*.031,-.481,z+.087),(x+s*.144,-.441,z+.128),.034,.027,5)


def downpipe(f,x):
    f.rod('iron',(x,-.178,.18),(x,-.178,6.98),.057,n=10)
    f.rod('iron',(x,-.178,.21),(x,-.37,.049),.066,n=10)
    for z in [.37,1.73,3.52,4.62,6.24]:
        f.rod('lead',(x,-.178,z),(x,-.178,z+.081),.074,n=10)
        f.b('iron',x,-.089,z,.24,.14,.052)
    f.loft('iron',x,-.169,[(6.83,.068,.068),(7.02,.117,.108),(7.27,.185,.156),(7.31,.231,.19),(7.36,.23,.176)],6)
    f.b('lead',x,-.165,7.34,.424,.324,.072)


def courses(f,length,holes=()):
    for z,d,h,m in [(.215,.074,.43,'stain'),(.454,.094,.069,'stone'),(.514,.061,.056,'stone'),(3.55,.118,.087,'stain'),(3.635,.175,.094,'stone'),(3.709,.126,.071,'pale'),(6.24,.096,.087,'stone'),(7.299,.109,.125,'stain'),(7.408,.195,.098,'stone'),(7.512,.219,.111,'pale')]:
        a=0
        for stop,w in (sorted(holes) if z<1 else [])+[(length,0)]:
            end=stop-w*.5
            f.b(m,(a+end)*.5,.027-d*.5,z,end-a,d+.054,h)
            a=stop+w*.5


def parapet(f,length,count):
    spacing=length/count
    f.b('ashlar',length*.5,.126,7.994,length,.298,.891)
    f.b('stain',length*.5,.12,8.45,length,.336,.064)
    f.b('stone',length*.5,.126,8.512,length,.364,.074)
    for i in range(count+1):
        w=spacing*.47*(.62 if i in [0,count] else 1)
        x=max(.5*w,min(length-.5*w,i*spacing))
        f.b('ashlar',x,.118,8.961,w,.302,.963)
        f.b('stain',x,.11,9.387,w+.052,.374,.055)
        f.b('stone',x,.111,9.452,w+.084,.38,.087)


def gable_roof(f,length,depth,spring=7.53,rise=4.12):
    """Continuous roof with true ridge and a tiled soffit at each rake."""
    g=f.at(0,depth,-pi*.5)
    x=depth*.5
    g.poly('stain',[(0,spring-.15),(depth,spring-.15),(x,spring+rise-.018)],0,length)
    for sign in [-1,1]:
        u=x*(1+sign)
        g.poly('slate',[(x,spring+rise-.114),(u,spring-.117),(u,spring+.13),(x,spring+rise+.132)],-.023,length+.023)
    f.rod('lead',(0,x,spring+rise+.123),(length,x,spring+rise+.123),.092,n=10)


def dormer(f,x,b=8.24):
    y=.756
    f.b('oak',x,y+.872,b+.602,1.274,1.734,1.27)
    f.poly('oak',[(x-.635,b+1.21),(x+.635,b+1.21),(x,b+1.97)],y,y+2.178)
    f.b('glass',x,y-.017,b+.634,1.088,.055,1.074)
    for u in [-.536,-.27,0,.27,.536]:
        f.b('lead' if u else 'oak',x+u,y-.059,b+.634,.028 if u else .069,.069,1.064)
    for v in [.414,.641,.874]:
        f.b('lead',x,y-.054,b+v,1.072,.041,.024)
    f.b('stone',x,y-.028,b+.112,1.23,.13,.095)
    for s in [-1,1]:
        f.poly('slate',[(x,b+1.908),(x+s*.78,b+1.118),(x+s*.78,b+1.232),(x,b+2.043)],y-.138,y+2.12)
        f.poly('stain',[(x,b+1.875),(x+s*.773,b+1.097),(x+s*.773,b+1.193),(x,b+1.999)],y-.18,y+.019)
        f.rod('lead',(x,y-.151,b+2.033),(x+s*.777,y-.151,b+1.234),.031,n=6)
    f.rod('lead',(x,y-.151,b+2.04),(x,y+2.1,b+2.04),.047,n=6)


def flues(f,x,cy,height,count):
    width=count*.419+.22
    f.b('ashlar',x,cy,11.098,width,.854,2.066)
    f.b('lead',x,cy,11.67,width+.166,1.008,.153)
    f.b('stain',x,cy,11.94,width+.046,.962,.137)
    for j in range(count):
        u=x+(j-(count-1)/2)*.424
        for z1,z2,r,m in [(11.97,12.094,.266,'stone'),(12.094,height-.304,.218,'stone'),(height-.305,height-.209,.232,'stain'),(height-.208,height-.128,.251,'stone'),(height-.127,height-.052,.233,'stain'),(height-.054,height,.186,'soot')]:
            f.rod(m,(u,cy,z1),(u,cy,z2),r,n=8)
        f.rod('dark',(u,cy,height),(u,cy,height+.028),.124,n=8)


def cleft(f,x,z,w,h,kind):
    if kind=='open':
        # Sheltered passage through the porter's lodge, opening into the quadrangle.
        arch(f,x,w,1.97,.429,.515,h)
        for s in [-1,1]:
            f.b('stone',x+s*(w*.5+.21),-.091,2.709,.095,.171,.898)
            f.b('stain',x+s*(w*.5+.29),-.101,2.313,.19,.192,.079)
            f.egg('stone',x+s*(w*.5+.31),-.23,2.327,.085,.092,.123)
        f.b('stone',x,-.095,3.157,w+.58,.204,.093)
        for i in [-1,0,1]:
            p=x+.316*i
            f.b('stain',p,-.019,2.817,.307,.073,.371)
            cusp(f,p,-.084,2.788,.282,.18,.022,'pale')
            if i:
                shield(f,p,-.098,2.71,.198,.229)
            else:
                f.b('stone',p,-.114,2.792,.159,.096,.142)
    elif kind=='blind':
        arch(f,x,w,1.848,.504,.351,h)
        paneldoor(f,x,w,.29,2.399)
        f.b('stone',x,-.086,2.969,w+.504,.186,.113)
        for s in [-1,1]:
            f.b('stone',x+s*(w*.5+.176),-.072,2.451,.086,.133,.985)
            f.b('stain',x+s*(w*.5+.228),-.084,1.967,.192,.149,.091)


def skin(f,length,centres,door=-1,blind=-1,facade=True,rich=True,west=False,alt=0):
    """Break the masonry skin around the actual window voids."""
    openings=[]
    for row,(low,high) in enumerate([(1.248,2.91),(3.899,5.991)]):
        a=0
        sill=-.25 if row==0 else 3.40
        head=3.40 if row==0 else 7.58
        for j,x in enumerate(centres):
            kind=('open' if j==door else 'blind' if j==blind else '') if row==0 else ''
            w=(1.212 if j!=door else 1.294) if rich else 1.146
            z=low+(.05 if not rich else 0)
            if west:
                w=2.062
            left=x-w*.5
            f.b('ashlar',(a+left)*.5,.164,(head+sill)*.5,left-a,.328,head-sill)
            if kind:
                cleft(f,x,0,w,head,kind)
                openings.append((x,w+.304))
            else:
                f.b('ashlar',x,.164,(sill+z)*.5,w,.328,z-sill)
                f.b('ashlar',x,.164,(high+head)*.5,w,.328,head-high)
                light(f,x,z,w,high-z,3 if west else 2,rich,(j+7*row+alt) in (2,16) and not west,True,facade and not row and j%4!=1)
            a=x+w*.5
        f.b('ashlar',(a+length)*.5,.164,(head+sill)*.5,length-a,.328,head-sill)
    courses(f,length,openings)
    if facade:
        for j in range(round(length/1.65)):
            grotesque(f,(j+.5)*length/round(length/1.65),7.471,j+alt)


def wall_end(f,width):
    """Open the west gable above the gate with a two-light attic window."""
    x=width*.5
    f.b('ashlar',x,.101,7.909,width,.324,.723)
    for s in [-1,1]:
        f.poly('ashlar',[(x+s*.59,8.221),(x+s*x,8.221),(x+s*(x-.619),8.558),(x+s*.59,11.13)],-.06,.24)
        f.poly('stone',[(x,11.734),(x+s*(x-.605),8.41),(x+s*(x-.401),8.43),(x,11.949)],-.094,.325)
        f.rod('stain',(x,-.054,11.954),(x+s*(x-.413),-.054,8.46),.071,n=6)
        f.b('stone',x+s*(x-.274),.096,8.429,.588,.389,.147)
    f.poly('ashlar',[(x-.59,9.976),(x+.59,9.976),(x+.59,11.151),(x,11.798),(x-.59,11.151)],-.06,.266)
    light(f.at(0,-.091),x,8.217,1.179,1.79)
    f.b('stain',x,-.098,10.696,.471,.078,1.024)
    from niches import gate as study
    study(f,x,-.215,10.244,.882,0)
    cross(f,x,.084,11.839)


def cross(f,x,y,z):
    f.b('stone',x,y,z+.231,.094,.121,.562)
    f.b('stone',x,y,z+.344,.366,.121,.094)
    for u,v in [(x-.183,z+.344),(x+.183,z+.344),(x,z+.512)]:
        f.egg('stone',u,y,v,.084,.068,.085)


def west_range(g,length):
    f=Front(g,-length)
    depth=7.91
    count=12
    centers=[2.149+(length-4.06)*i/(count-1) for i in range(count)]
    x=centers[0]
    g.part('01 · Porters’ Lodge | through passage')
    # Passage sides, ceiling of the tunnel and back walls of the window recesses.
    for a,b in [(.321,x-.783),(x+.783,length)]:
        f.b('ashlar',(a+b)*.5,depth*.5,3.675,b-a,depth-.642,7.84)
    f.b('ashlar',x,depth*.5,5.207,1.58,depth-.64,4.721)
    f.b('stain',x,depth*.5,-.054,1.576,depth,.098)
    for j in range(18):
        f.b('stone' if j%5 else 'stain',x,(j+.5)*depth/18,.003,1.55,depth/18-.009,.021)
    for j in range(1,4):
        y=depth*j/4
        f.b('oak',x,y,2.783,1.582,.112,.182)
        f.b('lead',x,y,2.645,.346,.274,.113)
        f.b('warm',x,y,2.555,.258,.192,.102)
        if j==2:
            f.b('oak',x+.771,y,1.444,.12,2.241,1.343)
            f.b('glass',x+.702,y,1.449,.036,2.089,1.216)
            for u in [-1,0,1]:
                f.b('oak',x+.677,y+u*.72,1.45,.062,.066,1.227)
            f.b('oak',x+.658,y,.785,.336,2.229,.09)
    g.part('02 · High Street | lodge and west range')
    skin(f,length,centers,0,8)
    for i in (0,2,5,8,10):
        downpipe(f,(centers[i]+centers[i+1])*.5)
    g.part('03 · St John’s & Chaplain’s | quad elevation')
    q=f.at(length,depth,pi)
    skin(q,length,[length-c for c in reversed(centers)],count-1,3,False,False,alt=5)
    for i in [2,6,10]:
        downpipe(q,length-(centers[i]+centers[i+1])*.5)
    end=f.at(-.012,depth-.011,-pi*.5)
    skin(end,depth-.022,[4.02],facade=True,rich=True,west=True,alt=18)
    g.part('04 · Western range | stone slates and chimney groups')
    gable_roof(f.at(.219,0),length-.219,depth)
    wall_end(end,depth-.022)
    parapet(f,length,25)
    parapet(q,length,25)
    for j in range(10):
        p=([1.5,3.5,6.5,8.5,11.5,13.5,16.5,18.5,21.5,23.5][j])*length/25
        dormer(f,p)
        dormer(q,length-p)
    for i,h,n in [(1,14.282,3),(3,14.139,4),(6,14.608,4),(9,14.214,2)]:
        flues(f,(centers[i]+centers[i+1])*.5,depth*.5,h,n)


def east(g):
    """L-shaped eastern range in front of the Cherwell and the Old Kitchen."""
    f=Front(g)
    g.part('11 · Chaplain’s III | High Street and riverfront')
    depth=7.31
    w=13
    length=26
    # First run with an end gable facing the river.
    f.b('ashlar',w*.5,depth*.5,3.666,w-.632,depth-.622,7.816)
    skin(f,w,[2.12,6.03,10.37],alt=33)
    downpipe(f,4.111)
    downpipe(f,8.212)
    back=f.at(w-depth,depth,pi)
    skin(back,w-depth,[2.921],facade=False,rich=False)
    gable_roof(f,w-.239,depth,7.53,4.12)
    parapet(f,w,9)
    parapet(back,w-depth,4)
    for i in range(3):
        dormer(f,w*(i+.5)/3,8.291)
    flues(f,4.389,depth*.5,14.269,3)
    g.part('12 · Chaplain’s III | gable to Cherwell')
    e=f.at(w,0,pi*.5)
    end=e.at(.011,-.012)
    skin(end,depth-.011,[2.06,5.36],alt=61)
    wall_end(end,depth-.011)
    # Return leg.
    g.part('13 · Chaplain’s III | northern return')
    run=length-depth
    r=e.at(depth,0)
    b=r.at(run,depth,pi)
    r.b('ashlar',run*.5,depth*.5,3.66,run+.043,depth-.636,7.794)
    skin(r,run,[1.82,5.43,9.234,12.919,16.71],facade=True,rich=True,alt=43)
    skin(b,run,[1.96,5.602,9.19,12.915,16.73],blind=2,facade=False,rich=False,alt=2)
    for side in [b,r]:
        downpipe(side,3.514)
        downpipe(side,14.714)
        parapet(side,run,12)
    gable_roof(r.at(-depth*.5,0),run+depth*.5,depth,7.53,4.08)
    for i in range(4):
        dormer(b,run*(i+.5)/4)
        dormer(r,run*(i+.5)/4)
    for x,c in [(3.54,3),(14.714,2)]:
        flues(r,x,depth*.5,14.18,c)


def shield(f,x,y,z,w,h):
    # A blank escutcheon with a raised lipped edge and a lattice of buds.
    # Its invented plant is shared with the scholar's upper niche.
    from sculpt import Carver,curve
    from niches import blossom,leaf
    c=Carver(f.g,f.p)
    left=curve([(-.491,.504),(-.475,.216),(-.429,-.031),(-.304,-.239),(0,-.509)],5)
    profile=left+[(-u,v) for u,v in left[-2::-1]]
    profile.extend([(.491*(1-i/6),.504-.022*sin(pi*i/12)) for i in range(1,12)])
    def ring(scale,dy):
        return [(x+w*u*scale,y+dy,z+h*v*scale) for u,v in profile]
    c.skin([ring(1,.045),ring(1,-.007),ring(.955,-.022),ring(.886,-.028),
            ring(.846,-.015),ring(.821,-.016),ring(.652,-.031),ring(.327,-.042),
            ring(.045,-.044)],'stone')
    rim=ring(.908,-.027)
    c.sweep(rim+[rim[0]],w*.023,'pale',8,1)
    for s in (-1,1):
        for i in (0,1):
            t=h*(.03+.182*i)
            leaf(c,(x,y-.041,z+t-.116*h),(x+s*w*(.146+.038*i),y-.062,z+t-.029*h),
                 (x+s*w*(.245+.059*i),y-.047,z+t+.091*h),w*.064,'pale',False)
    c.sweep([(x,y-.041,z-.363*h),(x,y-.049,z-.093*h),
             (x,y-.061,z+.278*h)],[.008,.011,.008],'pale',8,5)
    blossom(c,(x,y-.068,z+h*.238),.19*w,5)

def rose(f,x,y,z,r):
    from sculpt import Carver
    from niches import blossom
    c=Carver(f.g,f.p)
    c.bead((x,y,z),(.78*r,.236*r,.78*r),'stone',16)
    blossom(c,(x,y-r*.146,z),r*1.071,5)


def niche(f,x,y,z,s,role):
    f.b('stain',x,y,z+.609*s,.535*s,.112,1.281*s)
    f.b('soot',x,y-.068,z+.587*s,.453*s,.046,1.161*s)
    from niches import gate as study
    names={-1:'Reader and codex',0:'Oxlip',1:'Dial maker'}
    f.g.part('Bodley • '+names[role])
    study(f,x,y-.19,z,s,role)
    f.g.part('Bodley • niche surround')
    for side in [-1,1]:
        u=x+.263*s*side
        f.b('pale',u,y-.122,z+.594*s,.056*s,.249,1.174*s)
        if role:
            path=[(.332,1.152),(.18,1.284),(.091,1.422),(0,1.642)]
            for k,((a,b),(c,d)) in enumerate(zip(path,path[1:])):
                p=(x+s*side*a,y-.239,z+s*b)
                q=(x+s*side*c,y-.239,z+s*d)
                f.rod('stone',p,q,s*.043,n=6)
                rose(f,p[0]+side*.032,p[1],p[2]+.056,.072*s)
    cusp(f,x,y-.256,z+1.046*s,.507*s,.323*s,.032*s,'pale')
    if role:
        f.rod('stone',(x,y-.226,z+s*1.41),(x,y-.226,z+s*2.014),s*.045,s*.024,6)
        for h,r in [(1.73,.111),(1.946,.078)]:
            rose(f,x,y-.245,z+s*h,r*s)
    else:
        for i in range(-2,3):
            u=x+i*.118*s
            f.b('stone',u,y-.178,z+s*1.21,s*.087,.213,.313*s)
            rose(f,u,y-.288,z+s*1.233,s*.078)


def gate(g,left):
    """1885 Bodley & Garner gateway with paired oak leaves and high-level shields."""
    g.part('05 · Bodley & Garner | gate leaves, label and buttresses')
    f=Front(g,left+3.1)
    arch(f,0,3.558,2.924,1.059,1.181,4.688,large=True)
    paneldoor(f,0,3.579,.814,4.178)
    for sign in [-1,1]:
        f.b('ashlar',sign*2.435,.59,2.291,1.322,1.18,4.851)
        f.b('stone',sign*2.716,-.136,2.803,.746,.323,4.128)
        f.b('stain',sign*2.716,-.221,.357,.826,.321,.784)
        f.b('stone',sign*2.716,-.219,.799,.934,.482,.155)
        f.b('stone',sign*2.716,-.189,.927,.837,.394,.115)
        f.b('stain',sign*2.716,.381,4.868,.801,1.491,.09)
        f.b('stone',sign*2.716,.403,4.954,.821,1.558,.095)
        f.b('pale',sign*2.217,-.138,3.963,.094,.235,.956)
        shield(f,sign*2.217,-.289,3.428,.228,.335)
        rose(f,sign*1.722,-.104,4.113,.219)
        niche(f,sign*2.713,-.299,2.587,.979,sign)
    f.b('stain',0,-.067,4.488,4.592,.338,.102)
    f.b('stone',0,-.107,4.578,4.681,.392,.107)
    # Seven relief panels step symmetrically to the central canopy.
    g.part('06 · Gate canopy | niches and abstract shields')
    for j in range(-3,4):
        x=j*.651
        top=[6.332,5.742,5.344,5.721][abs(j)]
        for width,y,d,z,h,m in [(.655,.521,1.211,(top+4.588)/2,top-4.588,'stone'),(.708,.501,1.283,top-.021,.078,'stain'),(.733,.481,1.342,top+.057,.074,'pale')]:
            f.b(m,x,y,z,width,d,h)
        if j:
            f.b('stain',x,-.097,(top+4.608)/2,.511,.039,top-4.738)
            for sign in [-1,1]:
                f.b('pale',x+sign*.269,-.116,(top+4.617)/2,.044,.065,top-4.641)
            cusp(f,x,-.154,top-.412,.468,.306,.028)
            short=abs(j)==2
            shield(f,x,-.178,4.912 if short else 4.986,.339 if short else .387,.363 if short else .494)
            if not short:
                rose(f,x,-.141,top-.348,.162)
        else:
            niche(f,0,-.098,4.698,1.107,0)
    g.part('07 · Gate railings | visitors’ noticeboard')
    f.b('ashlar',4.495,.314,.433,2.821,.574,1.084)
    f.b('stone',4.495,.313,1.044,2.821,.657,.153)
    for i in range(21):
        x=3.092+i*.141
        f.rod('iron',(x,.221,1.107),(x,.221,3.284),.019,n=7)
        f.rod('iron',(x,.221,3.284),(x,.221,3.44),.041,.004,6)
        if i%3==0:
            for s in [-1,1]:
                f.rod('iron',(x,.217,2.973),(x+s*.099,.217,3.141),.011,n=6)
                f.rod('iron',(x+s*.099,.217,3.141),(x,.217,3.228),.011,n=6)
    for z in [1.269,2.929,3.034]:
        f.b('iron',4.495,.221,z,2.839,.053,.052)
    f.b('iron',4.509,.122,1.899,1.326,.13,.996)
    f.b('oak',4.509,.043,1.887,1.192,.048,.872)
    f.b('pale',4.398,.015,1.861,.448,.017,.608)
    f.b('stone',4.81,.013,1.89,.273,.013,.432)
    for j in range(9):
        f.b('stain',4.367,-.001,2.07-j*.049,.303,.009,.011)


def college(g,length=52):
    """Street range through the western pier, including a 2.8-m railing gap."""
    west_range(g,length-9)
    gate(g,-length)
