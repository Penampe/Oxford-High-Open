# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""University College, High Street. Local street elevation faces -Y.
References: Oxford History / High / University College; Oxford College Archives,
univ_today_from_the_high_street.jpg (Radcliffe gate and scroll gable profile).
"""
from math import pi,cos,sin
from college import Front, light, arch, paneldoor, rose, shield, grotesque
from hall import crenels, cornice
from collegework import opening, glazing, carriage, pendant


def _gable(f,x,w,z):
    # Double-curved Oxford gable, with a little hood over the ball finial.
    P=[(0,0),(.032,.15),(.082,.29),(.145,.41),(.247,.55),(.333,.645),(.396,.76),(.426,.887),(.444,.947),(.5,.973)]
    for s in [-1,1]:
        def edge(t):
            a,b=t
            return x+s*w*(.5-a),z+1.99*b
        for p,q in zip(P,P[1:]):
            u,v=edge(p);a,b=edge(q)
            f.poly('ashlar',[(u,z-.082),(a,z-.082),(a,b),(u,v)],-.009,.371)
            f.poly('stone',[(u,v-.085),(a,b-.085),(a,b+.039),(u,v+.039)],-.077,.439)
            f.rod('stain',(u,-.09,v+.03),(a,-.09,b+.03),.034,n=6)
        f.poly('slate',[(x,z+1.71),(x+s*w*.5,z-.052),(x+s*w*.5,z+.034),(x,z+1.811)],.314,4.473)
    f.b('stain',x,.142,z+1.896,.714,.643,.117)
    f.b('stone',x,.145,z+1.985,.667,.613,.088)
    f.rod('stone',(x,-.163,z+2.017),(x,.448,z+2.017),.224,n=12)
    f.egg('pale',x,-.196,z+2.018,.096,.077,.119)


def _sash(f,x,z,w,h,cells=2,hood=False,bars=False):
    # Front light is placed in the opening, behind the face of the label.
    q=f.at(0,-.243)
    light(q,x,z,w,h,cells,True,False,hood,bars)
    for i in range(cells):
        xp=x+w*((i+.5)/cells-.5)
        f.b('paper',xp,-.116,z+h*.491,.016,.017,h-.135)
        for j in (.242,.493,.744):
            f.b('paper',xp,-.119,z+h*j,w/cells-.1,.028,.021)


def _run(f,w,n,oriel=False):
    h=10.835; d=10.988
    f.b('ashlar',w/2,(d+.421)/2,(h-.19)/2,w,d-.421,h+.19)
    for y in [0,d]:
        f.poly('slate',[(0,h),(w,h),(w,h+.14),(0,h+.14)],y-.041,y+.041)
        f.mesh('slate',[(0,y,h),(w,y,h),(w,d/2,h+3.012),(0,d/2,h+3.012)],[(0,1,2,3) if not y else (3,2,1,0)])
    for x in [0,w]:
        f.mesh('ashlar',[(x,0,h),(x,d,h),(x,d/2,h+3.015)],[(0,1,2)])
    f.b('lead',w/2,d/2,h+3.036,w,.144,.126)
    step=w/n
    f.b('limestone',w/2,-.027,.708,w,.117,1.68)
    f.b('stain',w/2,-.076,.112,w,.181,.344)
    f.b('stone',w/2,-.091,.315,w,.199,.079)
    for z in [1.556,4.769,7.874]:
        f.b('stain',w/2,-.082,z,w,.175,.088)
        f.b('stone',w/2,-.098,z+.077,w,.194,.063)
    for i in range(n):
        x=step*(i+.5)
        mid=oriel and i==n//2
        for j,z in enumerate([1.792,4.97,8.056]):
            ht=[2.035,1.852,1.816][j]
            if not mid:
                a,b=[(-.19,4.739),(4.739,7.84),(7.84,h)][j]
                opening(f.at(x,0),step,a,b,z,z+ht,1.25,.421,'ashlar')
                glazing(f.at(x,0),z,ht,1.25,2,False,not j and i%3==1)
            for s in [-1,1]:
                xp=x+s*.828
                f.b('stone',xp,-.096,z+ht-.114,.094,.189,.567)
                f.b('stone',x+s*(step/4+.417),-.096,z+ht-.369,step/2-.828,.193,.096)
                f.b('stain',x+s*(step/4+.417),-.082,z+ht-.424,step/2-.828,.153,.039)
            f.b('pale',x,-.105,z+ht+.185,1.734,.221,.082)
            f.b('stain',x,-.076,z+ht+.095,1.707,.17,.063)
            _sash(f.at(w,d,pi),w-x,z,1.149,ht,2,False)
        if mid:
            _bay(f,x)
        else:
            _gable(f,x,step,h)
        if i%4==3:
            u=x-.481*step
            f.b('ashlar',u,2.41,12.634,1.335,.844,5.53)
            for z,a,m in [(13.011,1.429,'stain'),(13.137,1.478,'stone'),(15.028,1.422,'stain'),(15.277,1.589,'stone'),(15.391,1.466,'stain')]:
                f.b(m,u,2.41,z,a,a*.709,.119)
            for s in [-1,1]:
                f.b('soot',u+s*.307,2.414,15.536,.506,.604,.19)
        if i in [0,n-1] or i%5==2:
            u=(.133 if i==0 else w-.133 if i==n-1 else i*step)
            f.rod('iron',(u,-.188,.124),(u,-.188,h),.047)
            for z in [.487,1.714,3.44,4.996,7.514,10.41]:
                f.rod('iron',(u,-.188,z),(u,-.188,z+.079),.069)
            f.rod('iron',(u,-.188,h-.29),(u,-.188,h),.048,.166)
            f.rod('iron',(u,-.188,.224),(u,-.339,.063),.058)
            f.b('lead',u,-.169,h-.037,.361,.336,.107)
            f.b('iron',u,-.221,.062,.25,.28,.04)
            for j in range(5):
                f.b('dark',u+.042*(j-2),-.233,.085,.021,.196,.009)
    for y in [0,d]:
        f.b('stone',w/2,y,h-.035,w,.381,.147)


def _bay(f,x):
    # Three-storey canted bay at the junction of the two ranges.
    f.b('ashlar',x,-.098,5.61,2.733,1.247,11.392)
    for s in [-1,1]:
        f.poly('stone',[(x+s*1.397,0),(x+s*1.525,0),(x+s*1.525,11.103),(x+s*1.397,11.103)],-.521,.085)
    for z in [1.56,4.776,7.91,10.986]:
        f.b('stone',x,-.514,z,3.051,1.456,.157)
        f.b('stain',x,-.531,z-.127,2.91,1.34,.075)
    for i,z in enumerate([1.811,4.993,8.079]):
        a,b=[(-.15,4.74),(4.74,7.92),(7.92,11.23)][i]
        opening(f.at(x,-1.109),2.733,a,b,z,z+2.095,2.236,.411,'ashlar')
        glazing(f.at(x,-1.109),z,2.095,2.236,4)
    crenels(f.at(x-1.472,-1.096),2.944,11.091,.78)


def _gate(f,H,main):
    top=H-1.415
    for s in [-1,1]:
        f.b('ashlar',s*2.91,5,2.835,2.18,10,5.982)
    f.b('ashlar',0,5,(5.697+top)*.5,8,10,top-5.697)
    arch(f,0,3.646,3.52,1.521,1.219,5.705,large=True)
    if main:
        _gatehall(f)
    else:
        paneldoor(f,0,3.634,1.053,5.111)
        f.b('ashlar',0,5.52,2.783,3.65,8.962,5.839)
    for i in range(4):
        f.b('grit',0,-.794+i*.181,.071+i*.146,4.96-i*.289,2.033-i*.301,.149)
    for s in [-1,1]:
        f.b('stone',s*2.324,-.126,3.153,.153,.248,4.673)
        f.b('stone',s*2.239,-.128,3.076,.116,.166,4.968)
        shield(f,s*1.741,-.213,4.951,.543,.661)
        rose(f,s*2.335,-.217,5.481,.269)
        for j in range(5):
            rose(f,s*(.271+j*.331),-.132,5.374,.126)
    for z in [5.633,10.38,top]:
        cornice(f.at(-4,0),8,z)
    # A projecting square oriel with a central statue flanked by leaded windows.
    for z,w,dep,mat in [(5.642,3.42,.541,'stain'),(5.818,4.093,.731,'stone'),(6.017,4.523,.929,'pale'),(6.187,4.887,1.033,'stone')]:
        f.b(mat,0,-dep*.454,z,w,dep,.183)
    f.b('ashlar',0,-.389,8.198,4.846,.949,3.968)
    for s in [-1,1]:
        _sash(f.at(0,-.871),s*1.712,6.512,.889,3.074,1)
        f.b('stone',s*1.706,-1.022,8.016,1.08,.219,.127)
        _sash(f,s*1.594,11.197,1.461,top-12.648,2,True)
        f.b('stone',s*1.587,-.227,11.14+(top-12.648)*.478,1.509,.188,.115)
    for z in [10.074,10.201,10.32]:
        f.b('stone' if z!=10.201 else 'stain',0,-.458,z,5.163,1.287,.133)
    f.b('soot',0,-.886,8.154,1.842,.113,3.663)
    from sculpt import effigy
    effigy(f,0,-1.217,6.613,2.648,'anne' if main else 'mary')
    for s in [-1,1]:
        f.rod('stone',(s*.981,-1.094,6.315),(s*.981,-1.094,9.486),.131)
        f.rod('stone',(s*.856,-1.143,9.239),(s*.117,-1.143,9.913),.125)
        rose(f,s*.955,-1.105,9.501,.211)
    f.b('stone',0,-1.143,6.474,1.636,.801,.276)
    f.b('stain',0,-.047,12.739,.876,.183,2.31)
    shield(f,0,-.167,12.654,.647,.881)
    for s in [-1,1]:
        f.rod('stone',(s*.58,-.207,13.99),(0,-.207,14.468),.101)
    for q,w in [(f.at(-4,0),8),(f.at(4,0,pi/2),10),(f.at(4,10,pi),8),(f.at(-4,10,-pi/2),10)]:
        crenels(q,w,top,1.356)
        for j in range(4):
            grotesque(q,(j+.5)*w/4,top-.127,j)
    if main:
        # Main Quad elevation. James II above the south arch (NHLE 1369675).
        rear=f.at(0,10,pi)
        for z in [5.673,9.963,top]:
            cornice(rear.at(-4,0),8,z)
        rear.b('stain',0,-.109,7.809,1.788,.223,3.655)
        rear.b('stone',0,-.379,6.157,2.071,.849,.317)
        effigy(rear,0,-.473,6.313,2.697,'james')
        for side in (-1,1):
            _sash(rear,side*2.196,6.381,1.354,3.032,2,True)
            _sash(rear,side*1.716,11.176,1.456,3.338,2,True)
            rear.rod('stone',(side*.921,-.301,6.312),(side*.921,-.301,9.237),.127)
            rear.rod('stone',(side*.967,-.332,9.203),(0,-.332,9.823),.131)
            rose(rear,side*.951,-.373,9.195,.209)
            shield(rear,side*1.755,-.181,4.916,.589,.769)
        shield(rear,0,-.122,13.003,.782,1.091)
        f.rod('white',(0,4.91,top),(0,4.91,H+4.397),.047,.026)
        f.egg('gold',0,4.91,H+4.478,.081,.081,.091)


def _gatehall(f):
    """Open gatehall with a pair of ribbed fan vaults and steps into Main Quad."""
    carriage(f,1.82,1.387,.605,4.957)
    arch(f.at(0,8.76),0,3.646,3.52,1.521,1.24,5.699,large=True)
    f.b('walk',0,5,.214,3.733,10.12,.729)
    for z in (.58,3.207,3.305):
        for side in (-1,1):
            f.b('stone',1.813*side,5,z,.169,9.92,.123)
    for y in [1.392,5,8.606]:
        for side in (-1,1):
            x=side*1.716
            f.rod('stone',(x,y,.58),(x,y,3.338),.126,.109,10)
            f.rod('stone',(x,y,3.307),(x,y,3.453),.194,.221,10)
            for r in (.18,.95,1.63):
                def arc(i):
                    t=i*pi/20
                    return x-side*r*cos(t),y+r*sin(t),3.412+1.635*(r/1.716)**.53
                for start,end in [(0,10),(-10,0)]:
                    if y<2 and start<0 or y>8 and end>0:
                        continue
                    for i in range(start,end):
                        f.rod('stone',arc(i),arc(i+1),.035,n=6)
            for k in range(-3,4):
                if y<2 and k<0 or y>8 and k>0:
                    continue
                a=k*pi/6
                def rib(i):
                    r=1.716*(i/10)**1.8/max(abs(cos(a)),abs(sin(a)))
                    return x-side*r*cos(a),y+r*sin(a),3.412+1.635*(r/1.716)**.53
                for i in range(10):
                    f.rod('pale',rib(i),rib(i+1),.046,n=7)
    for y in [3.216,6.794]:
        pendant(f,y,5.66)
        for side in (-1,1):
            f.b('oak',side*1.809,y,1.819,.113,1.74,2.493)
            f.b('glass',side*1.729,y,2.183,.055,1.553,1.266)
            for j in range(-3,4):
                f.b('oak',side*1.681,y+j*.238,2.183,.074,.033,1.311)
            for j in range(-2,3):
                f.b('oak',side*1.681,y,2.183+j*.297,.057,1.557,.035)
    for i in range(4):
        f.b('grit',0,10.222+.293*i,.248-i*.061,4.26+.38*i,.461,.645-.122*i)


def _quads(f):
    """Main and Radcliffe greens. The court edges follow the existing shells."""
    for x,w,y,l in [(0,12.662,24.167,23.514),(-34.7,10.461,24.039,21.918)]:
        f.b('walk',x,y,-.045,w*2+4,l+4.13,.198)
        for s in (-1,1):
            width=w-1.403
            u=x+s*(1.403+width*.5)
            f.b('grass',u,y,.047,width,l,.062)
            for t in (-1,1):
                f.b('grit',u+t*width*.5,y,.077,.09,l,.056)
                f.b('grit',u,y+l*.5*t,.077,width,.09,.056)


def _shelley(f):
    """The deliberate break between the older ranges and Barry's building."""
    width=13.046
    f.b('ashlar',width/2,.175,1.766,width,.414,3.862)
    for z,w,h,m in [(.179,.66,.44,'stain'),(.484,.706,.162,'stone'),
                    (3.592,.578,.157,'stain'),(3.711,.714,.131,'stone')]:
        f.b(m,width/2,.183,z,width,w,h)
    for x in [.261,width-.261]:
        f.b('stone',x,.126,1.853,.522,.739,3.96)
        f.b('pale',x,.157,3.864,.721,.881,.174)
    f.b('stain',8.887,-.061,2.103,1.058,.142,.897)
    f.b('iron',8.887,-.141,2.103,.962,.039,.814)
    for x in [8.499,9.275]:
        for z in [1.787,2.419]:
            f.rod('gold',(x,-.153,z),(x,-.173,z),.019)
    # A low rotunda behind the boundary, with a lead roof and raised skylight.
    x,y=width/2,6.911
    f.rod('ashlar',(x,y,-.094),(x,y,6.244),5.271,n=12)
    f.rod('stone',(x,y,6.2),(x,y,6.533),5.621,n=12)
    f.rod('stain',(x,y,6.508),(x,y,6.726),5.413,n=12)
    levels=[(6.712,5.439),(6.872,5.482),(7.033,5.31),(7.824,4.771),
            (8.588,3.953),(9.249,2.827),(9.669,1.588),(9.776,1.187)]
    def rib(a,h,r):return x+r*cos(a),y+r*sin(a),h
    for j in range(24):
        a=j*pi/12
        for (h,r),(H,R) in zip(levels,levels[1:]):
            f.mesh('lead',[rib(a,h,r),rib(a+pi/12,h,r),rib(a+pi/12,H,R),
                          rib(a,H,R)],[(0,1,2,3)])
            f.rod('zinc',rib(a,h,r),rib(a,H,R),.039,n=5)
    f.rod('glass',(x,y,9.678),(x,y,10.338),1.217,n=16)
    f.rod('lead',(x,y,10.317),(x,y,10.793),1.394,.131,16)
    for j in range(16):
        a=j*pi/8
        f.rod('stone',rib(a,9.635,1.219),rib(a,10.35,1.219),.049)


def _barry(f):
    """Three-bay 1842 New Building. Heraldic ornament is schematic."""
    w=14.383
    f.b('ashlar',w/2,6.178,5.671,w,11.418,11.732)
    for i in range(3):
        x=(i+.5)*w/3
        q=f.at(x,0)
        for j in range(3):
            a,b=(j*3.871,(j+1)*3.871)
            if i==1:
                opening(q,w/3,a-.172,b-.172,a+1.076,a+3.099,2.045,.479,'ashlar')
                glazing(q,a+1.076,2.023,2.045,3)
                q.b('stone',0,-.127,a+3.291,2.775,.421,.131)
            else:
                q.b('ashlar',0,.269,a+1.789,w/3,.447,3.88)
                p=q.at(0,-1.191)
                opening(p,3.194,a-.167,b-.167,a+1.026,a+3.132,2.523,.497,'ashlar')
                glazing(p,a+1.026,2.106,2.523,4)
                p.b('limestone',0,.891,a+1.776,3.159,.814,3.871)
                for side in (-1,1):
                    r=p.at(side*1.61,.777,side*pi/2)
                    r.b('glass',0,-.039,a+2.079,.739,.114,2.11)
                    r.b('stone',0,-.143,a+2.111,.767,.096,.096)
                    r.b('lead',0,-.149,a+2.079,.044,.069,2.119)
                for z in [a+.866,a+3.396]:
                    p.b('stone',0,.539,z,3.423,1.513,.128)
                for k in (-1,0,1):
                    shield(p,k*.892,-.076,a+.309,.476,.632)
        if i!=1:crenels(q.at(-1.614,-1.177),3.228,11.327,1.131)
    for z in [.157,.61,4.413,8.284,11.376]:
        f.b('stone',w/2,-.074,z,w,.31,.138)
    for i in range(4):
        u=.21+i*(w-.42)/3
        f.b('stone',u,-.084,5.768,.337,.394,11.682)
    for x in [3.099,11.854]:
        f.b('ashlar',x,5.342,13.172,1.591,.903,4.299)
        f.b('stone',x,5.342,15.31,1.826,1.081,.229)
        for i in (-1,0,1):
            f.rod('stain',(x+i*.562,5.342,15.41),(x+i*.562,5.342,16.099),.213,.191)
    crenels(f,w,11.316)
    f.at(0,11.18,-pi/2).poly('slate',[(0,11.49),(10.551,11.49),(5.28,14.246)],0,w)


def univ(g):
    f=Front(g)
    for x,H,label in [(0,17.6,'Anne  ·  Main Quad'),(-34.7,16.9,'Mary  ·  Radcliffe Quad')]:
        g.part('Univ  |  '+label)
        _gate(f.at(x,-1),H,x==0)
    for a,b,n,label in [(-57,-38.7,6,'East'),(-30.7,-4,9,'Middle'),(4,23.7,6,'West')]:
        g.part('Univ  |  '+label+' scroll gables')
        _run(f.at(a,0),b-a,n,a==-30.7)
    g.part('Univ  |  Lawns and central walks')
    _quads(f)
    g.part('Univ  |  Shelley Memorial • wall and dome')
    _shelley(f.at(23.692,0,.044))
    g.part('Univ  |  Barry • New Building')
    _barry(f.at(36.687,.565,.207))
