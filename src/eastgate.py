# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""The western bend of the High. Local axes face out towards each street."""
from math import pi, cos, sin, atan2, dist
from random import Random
from college import Front, gable_roof, paneldoor, arch
from swithun import Elevation
from survey import ways

HOTEL_IDS=(204275571,100355576,100355561,100355563,100355567)


def label(f,body,x,y,z,h,m='white'):
    g=f.g.g
    if hasattr(g,'text'):
        g.text(m,body,f.g.p(f.p((x,y,z))),h,f.r)


def align(geo,i,a,b):
    pts=ways[i][0]
    p,q=pts[a],pts[b]
    return Front(geo,*p,atan2(q[1]-p[1],q[0]-p[0])),dist(p,q)


def pipe(f,x,z,m='iron'):
    f.rod(m,(x,-.132,.13),(x,-.132,z),.054,n=8)
    f.rod(m,(x,-.132,.153),(x,-.283,.051),.062,n=8)
    for i in range(round(z/2.9)):
        zz=.516+i*2.775
        f.b(m,x,-.06,zz,.22,.146,.059)
        f.rod(m,(x,-.132,zz),(x,-.132,zz+.102),.068,n=8)


def lantern(f,x,z,side=.394):
    f.b('iron',x,-.08,z-.277,.137,.183,.529)
    f.rod('iron',(x,-.101,z-.469),(x,-side,z-.152),.022)
    f.rod('iron',(x,-side,z-.152),(x,-side,z+.06),.028)
    f.loft('iron',x,-side,[(z,.118,.118),(z+.048,.145,.145)],4)
    f.loft('lantern',x,-side,[(z+.047,.121,.121),(z+.413,.191,.191)],4)
    for k in (-1,1):
        for j in (-1,1):
            f.rod('iron',(x+.086*k,-side+.086*j,z+.036),
                  (x+.133*k,-side+.133*j,z+.431),.012,n=5)
    f.loft('iron',x,-side,[(z+.402,.237,.237),(z+.445,.237,.237),
             (z+.56,.072,.072),(z+.64,.043,.043),(z+.709,.018,.018)],4)


def crown(f,L,z,m='stone',dental=False):
    for dx,depth,h,mat in ((-.236,.085,.19,m),(-.097,.153,.072,'stain'),
                      (.01,.251,.105,m),(.103,.298,.073,'lead')):
        f.b(mat,L/2,-depth*.5,z+dx,L+.058,depth+.018,h)
    if dental:
        n=round(L/.407)
        for i in range(n):
            f.b(m,(i+.5)*L/n,-.131,z-.203,.118,.21,.179)


def stack(f,x,y,z,n=3):
    w=.343*n+.22
    f.b('brick',x,y,z-1.91,w,.673,3.891)
    for off,h,dx,m in ((-.192,.136,.139,'brick'),(-.036,.181,.173,'brick'),(.113,.106,.232,'stain')):
        f.b(m,x,y,z+off,w+dx,.755+dx,h)
    for i in range(n):
        u=x+(i-(n-1)/2)*.343
        d=(.081,0,.291)[i%3]
        f.loft('tile',u,y,[(z+.173,.157,.157),(z+.304,.143,.143),
            (z+.776+d,.116,.116),(z+.826+d,.143,.143),(z+.919+d,.137,.137)],10)
        f.rod('soot',(u,y,z+.909+d),(u,y,z+.924+d),.102)


def sash(f,x,z,w,h,n=1,trim='white',mesh=False,lit=False,hood=False):
    """Recessed glass with sash boxes and meeting rails. Fine lead cames at hotel."""
    f.b('dark',x,.143,z+h/2,w,.041,h)
    f.b('glass' if not lit else 'amber',x,.108,z+h/2,w-.022,.022,h-.052)
    for side in (-1,1):
        a=x+(w+.124)*side*.5
        f.b('stone',a,.05,z+h*.5,.13,.214,h+.018)
        f.b('stain',a-side*.066,.104,z+h*.5,.036,.117,h)
    for j in range(n+1):
        u=x+w*(j/n-.5)
        f.b(trim,u,.026,z+h*.5,.071 if j in (0,n) else .076,.12,h+.058)
    for off in [0,.511*h,h]:
        f.b(trim,x,.025,z+off,w+.055,.123,.063)
    f.b('stone',x,-.053,z-.092,w+.307,.336,.111)
    f.b('stain',x,-.022,z-.155,w+.254,.211,.046)
    f.b(trim,x,.022,z+h+.061,w+.16,.164,.049)
    if hood:
        f.b('stone',x,-.029,z+h+.143,w+.338,.259,.117)
        f.b('stain',x,-.052,z+h+.226,w+.407,.334,.077)
    for i in range(n):
        k=max(2,round(w/n/(.151 if mesh else .373)))
        for j in range(1,k):
            f.b('lead' if mesh else trim,x+w*((i+j/k)/n-.5),.071,z+h*.5,
                .011 if mesh else .021,.023,h-.046)
    count=round(h/.181) if mesh else (6 if h>1.54 else 4)
    for j in range(1,count):
        if j*2==count:continue
        f.b('lead' if mesh else trim,x,.063,z+h*j/count,w-.05,.026,.014 if mesh else .022)
    # Thin linen curtains set just behind the glass line, unevenly gathered.
    if not lit and abs(round(9*x+3*z))%5<2:
        for side in (-1,1):
            for i in range(3):
                f.b('grit' if i%2 else 'zinc',x+side*(w*.45-.041*i),.088,z+h*.5,.047,.008,h-.084)


def cut_face(f,L,base,top,holes,m):
    """Subdivide the masonry at every reveal; no floating window cards."""
    cuts=sorted({base,top}|{z for x,b,w,h,*rest in holes for z in (b,h+b)})
    for za,zb in zip(cuts,cuts[1:]):
        used=[(x-w/2,x+w/2) for x,b,w,h,*r in holes if b<(za+zb)/2<b+h]
        a=0
        for x,q in sorted(used)+[(L,L)]:
            f.b(m,(x+a)/2,.128,(za+zb)/2,x-a,.256,zb-za)
            a=q
    for hole in holes:
        sash(f,*hole)


def hip(f,L,D,z,h,depth=2.81):
    """Stone slate roof with ridge running parallel to the main frontage."""
    p=[(-.16,-.168,z),(L+.16,-.168,z),(L+.16,D+.168,z),(-.16,D+.168,z),
       (depth,D/2,z+h),(L-depth,D/2,z+h)]
    f.mesh('slate',p,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)])
    for i,j in [(0,4),(1,5),(2,5),(3,4),(4,5)]:
        f.rod('lead',p[i],p[j],.064,n=7)


def bow(f,u,w,z,levels,m='stucco'):
    """Canted returns and raised breakfront panels on Warren's hotel."""
    d=.734
    w2=w-.716
    f.b(m,u,-.183,z+levels*1.577,w2,.463,levels*3.156)
    for v in [(0,-d,w2,0),(-w*.5,0,dist((0,0),(.358,d)),atan2(-d,.358)),
               (w2*.5,-d,dist((0,0),(.358,d)),atan2(d,.358))]:
        a,b,width,angle=v
        t=f.at(u+a-(w2*.5 if not angle else 0),b,angle)
        for i in range(levels):
            base=z+3.151*i
            t.b(m,width/2,.079,base+.574,width+.055,.216,1.151)
            t.b('grit',width/2,.027,base+.952,width+.033,.059,.068)
            t.b('pale',width/2,.017,base+.29,width+.045,.082,.073)
            sash(t,width*.5,base+1.136,width-.153,1.956,4 if not angle else 1,
                 'white' if m=='stucco' else 'stone',True)
            t.b(m,width/2,.079,base+3.175,width+.129,.266,.14)
    f.b('stain',u,-.21,z-.069,w+.045,1.12,.156)
    f.b(m,u,-.152,z-.208,w-.089,.906,.14)
    h=z+levels*3.151+.122
    f.mesh('slate',[(u-w/2,0,h),(u-w2/2,-d,h),(u+w2/2,-d,h),(u+w/2,0,h),
                    (u-w2*.359,.119,h+.302),(u+w2*.359,.119,h+.302)],
                   [(0,1,4),(1,2,5,4),(2,3,5)])


def dormer(f,x,z):
    """Segmental lead hooded dormer."""
    a=f.at(x,.749)
    a.b('lead',0,1.147,z+.849,1.548,1.821,1.718)
    sash(a,0,z+.144,1.291,1.539,2,'white',True)
    for m,r,y in [('stucco',.753,-.093),('lead',.795,-.059)]:
        pts=[(r*cos(i*pi/16),z+1.698+r*.5*sin(i*pi/16)) for i in range(17)]
        a.poly(m,pts,y,2.581)
        for (u,v),(p,q) in zip(pts,pts[1:]):
            a.rod(m,(u,y,v),(p,y,q),.03,n=6)


def shop(f,L,m,sign,seed,awning=False,lanterns=False,front='stone',H=3.616):
    rng=Random(seed)
    f.b(front,L*.5,.244,H/2,L,.234,H+.04)
    f.b(m,L*.5,-.066,.167,L,.371,.454)
    f.b(m,L*.5,-.077,H-.29,L,.263,.553)
    f.b('iron',L*.5,-.086,H+.041,L+.091,.397,.095)
    f.b('stain',L*.5,-.051,H+.127,L+.067,.392,.091)
    label(f,sign,L*.5,-.219,H-.286,min(.331,1.31*L/max(1,len(sign))),
          'gold' if sign in ('STATIONERY','GAMES') else 'white')
    center_door=L>4.51
    door=L/2 if center_door else L-.787
    for a,b in [(0,door-.604),(door+.604,L)]:
        w=b-a
        if w<.6:continue
        n=max(1,round(w/1.489))
        f.b('glass',a+w/2,.045,(H-.233)*.5,w,.091,H-.946)
        f.b('dark',a+w/2,.041,H-.879,w,.118,.429)
        for i in range(n+1):
            f.b(m,a+w*i/n,-.048,(H-.303)/2,.104,.193,H-.467)
        for h in [H-1.073,H-.606,.451]:
            f.b(m,a+w/2,-.051,h,w,.214,.079)
        for base in ([.485,.887,1.337] if seed in [17,57] or seed<3 else [.485]):
            f.b('oak',a+w/2,-.039,base,w,.105,.047)
            for i in range(round(5*w)):
                x=a+.114+i*.193+rng.uniform(-.026,.026)
                if x>b-.144:continue
                y=-rng.uniform(.021,.044)
                h=rng.uniform(.136,.317)
                mat=rng.choice(('claret','grit','paper','oak','amber','blue'))
                if seed in (17,0,1,2):
                    f.b(mat,x,y,base+h*.5,.166,.047,h)
                    f.b('paper',x,y-.029,base+h*.61,.115,.011,.056)
                    f.b('white',x,y-.031,base+h*.8,.109,.012,.009)
                else:
                    f.loft(mat,x,y,[(base,.053,.04),(base+.72*h,.052,.04),
                                 (base+.86*h,.028,.022),(base+h,.027,.022)],6)
                    f.rod('gold',(x,y,base+h-.014),(x,y,base+h+.019),.027,n=6)
        if seed in (17,57,58,18):
            for i in range(max(1,round(w/.167))):
                u=a+.083+.166*i
                f.rod('amber',(u,-.067,H-1.166),(u,-.093,H-1.166),.019,n=6)
            if w>1.181:
                u=a+.364
                f.b('paper',u,-.049,1.976,.439,.021,.591)
                f.b('claret',u,-.07,2.149,.401,.024,.113)
                for j in range(6):f.b('grit',u,-.069,2.009-j*.048,.293,.012,.011)
        if lanterns:
            for i in range(n):
                u=a+w*(i+.5)/n
                f.loft('red',u,-.13,[(2.239,.095,.095),(2.361,.165,.166),
                     (2.584,.165,.166),(2.719,.082,.082)],9)
                f.rod('iron',(u,-.13,2.699),(u,-.13,H-.419),.014)
                for k in [2.281,2.666]:
                    f.rod('iron',(u,-.13,k),(u,-.13,k+.033),.141)
    f.b(m,door,.029,1.406,1.223,.156,2.895)
    f.b('glass',door,-.069,1.692,.939,.054,1.644)
    f.b('gold',door+.397,-.152,1.289,.031,.087,.398)
    f.b('iron',door,-.072,H-.775,1.064,.071,.292)
    f.b(m,door,-.091,.518,.862,.061,.364)
    f.b('iron',door,-.093,1.934,.356,.044,.149)
    label(f,'OPEN',door,-.125,1.931,.081)
    f.b('grit',door,-.134,.062,1.234,.57,.126)
    for u in [.097,L-.097,door-.59,door+.59]:
        f.b(m,u,-.054,(H-.492)/2,.176,.314,H-.333)
        f.b(m,u,-.104,.198,.257,.366,.476)
    if awning:
        t=f.at(0,0,-pi/2)
        t.poly(m,[(.109,H-.515),(1.176,H-1.025),(1.176,H-1.107),(.109,H-.596)],0,L)
        f.b(m,L/2,-1.172,H-1.179,L,.055,.204)
        label(f,sign,L/2,-1.208,H-1.177,.135)


def southern_shops(g,geo):
    f,L=align(geo,100355576,-2,0)
    pens=L*.557
    g.part('69–70 The High | stationer')
    f.b('grit',pens*.5,5.691,4.661,pens,10.883,9.464)
    holes=[((i+.5)*pens/6,z,.951,h,1,'white') for i in range(6) for z,h in [(4.187,1.646),(6.731,1.531)]]
    cut_face(f,pens,3.584,9.493,holes,'grit')
    for i in range(3):shop(f.at(pens*i/3,0),pens/3,'iron','STATIONERY',i)
    crown(f,pens,8.846,'grit')
    hip(f,pens,10.788,9.296,2.42)
    for x in [.714,pens-.661]:stack(f,x,5.076,12.661)
    lantern(f,pens-.326,8.114,.657)
    g.part('71–72 The High | games and barber')
    f=f.at(pens,0)
    L-=pens
    f.b('grit',L*.5,5.438,6.066,L,10.37,12.273)
    holes=[(x*L,z,1.974,h,3,'white',False,False,i!=2)
          for x in [.258,.745] for i,(z,h) in enumerate([(4.238,2.074),(7.62,1.624),(10.414,1.191)])]
    cut_face(f,L,3.572,12.131,holes,'grit')
    shop(f,L*.51,'red','GAMES',17)
    shop(f.at(L*.51,0),L*.49,'white','',18)
    f.b('iron',L*.752,-.217,3.325,3.869,.072,.411)
    label(f,'BARBER',L*.752,-.262,3.33,.206)
    for j in range(13):
        m=('red','white','blue','white')[j%4]
        f.rod(m,(L-.416,-.287,2+j*.082),(L-.416,-.287,2.082+j*.082),.059)
    crown(f,L,12.133,'white',True)
    hip(f,L,10.654,12.05,2.686)
    for x in [.691,L-.731]:stack(f,x,3.069,14.69)
    pipe(f,.123,12.026)


def northern_shops(g,geo):
    g.part('57 High Street | Café')
    f,L=align(geo,100355567,0,3)
    f.b('stone',L/2,6.251,6.685,L,12.0,13.55)
    cut_face(f,L,3.611,13.491,[(L/2,z,2.046,1.867,3,'white') for z in [4.242,7.544,10.727]],'ashlar')
    shop(f,L,'iron','CAFÉ',57,True)
    for z in (6.489,9.83):f.b('stone',L/2,-.041,z,L,.176,.179)
    crown(f,L,13.455)
    hip(f,L,12.079,13.426,1.839,2.231)
    stack(f,.91,3.711,15.693)
    g.part('58–60 High Street | Longwall House')
    a=ways[100355563][0][4]
    b=ways[100355561][0][0]
    L=dist(a,b)
    f=Front(geo,*a,atan2(b[1]-a[1],b[0]-a[0]))
    side,sideL=align(geo,100355561,7,6)
    corner,cornerL=align(geo,100355561,0,7)
    # One continuous Georgian upper storey over the blue door and shopfronts.
    W=L-3.382
    heights=((4.212,2.358),(7.734,1.278),(10.419,1.498))
    pts=[(x,z,1.162,h,1,'white',False,False,k==0)
           for x in [(i+.5)*W/5 for i in range(5)]+[L-1.742]
           for k,(z,h) in enumerate(heights)]
    cut_face(f,L,3.661,12.611,pts,'ashlar')
    f.b('ashlar',L/2,6.376,6.16,L,12.217,12.612)
    f.b('limestone',W/2+2.616,16.218,5.96,12.136,8.147,12.169)
    side.b('limestone',sideL/2,1.651,6.183,sideL,2.74,12.635)
    for t,w in ((f,L),(corner,cornerL),(side,sideL)):
        crown(t,w,3.981)
        crown(t,w,9.937)
        crown(t,w,12.593)
        if t is side:
            cut_face(t,w,3.821,12.583,[(w*(i+.5)/6,z,1.128,h,1,'white',False,False,k==0)
                     for i in range(6) for k,(z,h) in enumerate(heights)],'ashlar')
            for i in range(10):
                t.b('stone',w/2,.128,.164+i*.39,w,.339,.374)
            for u in [1.481,5.884,12.044]:
                sash(t.at(0,-.249),u,1.04,1.48,1.915,1,'white')
            pipe(side,.148,12.56)
        elif t is corner:
            t.b('ashlar',w/2,.149,8.236,w,.301,8.711)
            for z,h in heights:sash(t.at(0,-.172),w/2,z,1.22,h,1)
            shop(t,w,'iron','NOODLES',60,lanterns=True)
    shop(f,W/2-1.014,'iron','',58,False)
    door=W*.5
    for sign in (-1,1):
        f.b('stone',door+sign*.871,.011,1.811,.338,.576,3.699)
    f.b('stone',door,.066,3.697,2.147,.632,.321)
    arch(f,door,1.381,2.654,.778,.547,3.591,'stone')
    f.b('blue',door,.176,1.344,1.405,.151,2.688)
    for s in (-1,1):
        for z in [.592,1.541,2.268]:
            f.b('blue',door+s*.339,.037,z,.466,.128,.419 if z>2 else .66)
        f.egg('gold',door+s*.114,-.032,1.353,.044,.058,.046)
    f.b('glass',door,.169,3.001,1.393,.066,.719)
    for j in range(1,8):
        f.rod('white',(door,.089,2.665),(door+.79*cos(j*pi/8),.089,2.665+.803*sin(j*pi/8)),.017)
    for i in range(3):
        f.b('stone',door,-.332+.118*i,.062+.098*i,1.617,.488-.067*i,.112)
    shop(f.at(door+1.01,0),L-door-1.01,'iron','NOODLES',59,lanterns=True)
    pipe(f,L-.141,12.601)
    f.mesh('slate',[(0,0,12.556),(L,0,12.556),(17.542,3.271,12.556),
          (15.969,20.694,12.556),(2.251,20.171,12.556),(0,12.319,12.556),
          (3.581,8.796,14.696),(13.615,8.796,14.696)],
          [(0,1,7,6),(1,2,7),(2,3,7),(3,4,6,7),(4,5,6),(5,0,6)])
    for x in [1.24,L-.617]:stack(f,x,4.712,14.773,4)


def hotel(g,geo):
    g.part('73 High Street | City Hotel')
    f,L=align(geo,204275571,6,7)
    s,D=align(geo,204275571,0,1)
    link,M=align(geo,204275571,7,0)
    link.b('stucco',M/2,.253,5.201,M,.531,10.533)
    # Two full-height oriels, central oval sign and brick stacks to High Street.
    f.b('stucco',5.003,9.191,5.132,10.097,17.68,10.453)
    f.b('ashlar',L/2,.142,1.885,L,.288,3.898)
    f.b('stucco',L/2,.133,7.084,L,.268,6.681)
    front=f.at(0,-.203)
    for u in [1.884,7.093]:
        bow(f,u,3.336,3.941,2)
    sash(front,4.519,8.282,.924,1.698,2,'white',True)
    for u,w,n in [(3.064,1.324,2),(6.97,2.928,4)]:
        sash(front,u,1.235,w,1.917,n,'iron',True)
        front.b('soot',u,-.019,.274,w*.671,.044,.378)
        for i in range(8):
            front.b('iron',u+(i-3.5)*w*.081,-.079,.273,.021,.022,.377)
    front.b('iron',1.054,-.035,1.47,1.349,.111,2.974)
    front.b('glass',1.054,-.097,1.502,1.106,.042,2.617)
    front.b('iron',1.058,-.354,3.318,1.58,.835,.421)
    label(front,'HOTEL',1.057,-.782,3.32,.205)
    pipe(f,5.113,10.387,'grit')
    front.b('iron',4.51,-.112,6.357,.78,.151,1.036)
    label(front,'73',4.51,-.198,6.357,.407,'gold')
    for u in [2.028,4.531,8.859]:lantern(f,u,2.599)
    crown(f,L,10.472,'white',True)
    hip(s,D,10.143,10.294,3.56,4.516)
    for x in [1.855,4.273]:dormer(f,x,10.586)
    stack(f,5.735,.863,14.447,2)
    stack(f,.526,3.477,14.626,3)
    g.part('City Inn | Merton Street')
    for start,end,m in [(0,18.63,'stucco'),(18.63,D,'ashlar')]:
        w=end-start
        t=s.at(start,0)
        if start>0:t.b('ashlar',w/2,5.265,5.117,w,9.985,10.486)
        t.b('limestone',w/2,.121,1.804,w,.245,3.887)
        crown(t,w,3.835,'grit')
        n=6 if start==0 else 10
        pitch=w/n
        holes=[]
        for i in range(n):
            u=(i+.5)*pitch
            if i in ([0,3,5] if start==0 else [1,4,7]):
                level=2 if i in [3,5] else 1
                bow(t,u,2.688,3.917,level,m)
                if level==2:continue
            else:
                holes.append((u,4.827,1.617,2.069,2,'stone' if start else 'white',True))
            holes.append((u,8.095,1.597,1.687,2,'stone' if start else 'white',True))
        cut_face(t,w,3.816,10.44,holes,m)
        crown(t,w,10.413,'stone' if start else 'white',True)
        for i in range(n):
            u=(i+.5)*pitch
            if i in ([0,2,4] if not start else [0,1,3,7]):
                t.b('oak',u,-.054,1.56,1.529,.152,3.128)
                t.b('glass',u,-.144,1.804,1.218,.039,2.047)
                for side in (-1,1):
                    t.b('stone',u+.845*side,-.073,1.571,.192,.233,3.174)
                t.b('stone',u,-.297,.094,1.786,.772,.186)
                if start and i==3:
                    t.b('claret',u,-.815,3.537,2.431,1.751,.429)
                    label(t,'City Hotel',u,-1.706,3.537,.206)
                    for side in (-1,1):lantern(t,u+side*1.193,2.611)
            else:
                sash(t.at(0,-.208),u,1.223,1.884,1.887,3,'stone',True)
            if i%2==0:
                dormer(t,u,10.608)
                pipe(t,i*pitch+.144,10.367,'stone' if start else 'white')
            if i%3==1:
                stack(t,u,4.112,14.998,4)
        for x in [w*.317,w*.633]:
            lantern(t,x,3.93,.736)
    label(s,'City Inn',1.205,-.061,8.338,.481,'gold')
    label(s,'Hotel',1.208,-.061,7.814,.462,'gold')
    g.part('City Inn | rear range')
    rear=s.at(D,10.213,pi)
    for j in range(17):
        x=(j+.5)*D/17
        for z in [1.199,4.726,8.087]:
            sash(rear,x,z,1.326,1.753,1,'stone')


def eastgate(g):
    geo=Elevation(g)
    southern_shops(g,geo)
    northern_shops(g,geo)
    hotel(g,geo)
