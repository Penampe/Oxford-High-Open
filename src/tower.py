# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""The Great Tower of Magdalen. Base on z=0, 8.25 m square, street to -Y.

Stonework uses the project's mesh collector. All lancets have actual recessed
reveals, including the blocked lights on the High Street elevation.
"""
from math import sin, cos, pi, sqrt, hypot
from random import Random


def tower(g):
    rng = Random(1492)
    R = 4.125
    die = 3.50
    sides = ('High Street', 'Cherwell', 'Quadrangle', 'Chapel')
    stone, cut, aged, pale = 'ashlar', 'stone', 'stain', 'pale'
    # A square core, recessed nearly two feet behind the finished faces.
    g.part('Great Tower | core and courses')
    g.box(stone,(0,0,15.60),(die*2,die*2,31.90))

    def drum(x,y,rings,n=8,a=pi/8,m=cut):
        """Profile turned on a polygonal plan, from foot to head."""
        v = [(x+r*cos(a+k*2*pi/n),y+r*sin(a+k*2*pi/n),z)
             for z,r in rings for k in range(n)]
        faces=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
        for j in range(len(rings)-1):
            for k in range(n):
                i,ii=j*n+k,j*n+(k+1)%n
                faces.append((i,ii,ii+n,i+n))
        g.mesh(m,v,faces)

    def cap(z, levels, m=cut):
        drum(0,0,[(z+dz,(R+ex)*sqrt(2.)) for dz,ex in levels],4,pi/4,m)

    cap(0,[(-.35,.28),(.31,.28),(.37,.26),(.44,.22),(.57,.20),(.69,.13)],aged)
    cap(.67,[(0,.14),(.09,.19),(.13,.21),(.2,.21),(.25,.16),(.36,.04)],cut)
    for z in (4.38,10.88,17.38,23.88,31.76,33.24):
        cap(z,[(-.14,-.01),(-.11,.075),(-.07,.079),(-.035,.18),(.035,.18),(.11,.0)],aged)
        cap(z,[(.02,.158),(.06,.17),(.09,.12),(.14,-.002)],cut)
    cap(31.82,[(-.035,.14),(.01,.22),(.14,.29),(.19,.29),(.25,.24)])
    cap(33.18,[(-.035,.23),(.03,.29),(.19,.34),(.26,.34),(.36,.24)])
    g.box('lead',(0,0,33.55),(8.42,8.42,.08))

    # All elevation coordinates use u along the wall and d measured out
    # from the tower axis. Abstracting these also permits the pinnacle details
    # to be rotated onto their smaller diagonal and octagonal faces.
    def frame(a,x=0,y=0):
        nonlocal ang,ox,oy,c,s
        ang,ox,oy,c,s = a,x,y,cos(a),sin(a)

    ang,ox,oy,c,s=0.,0.,0.,1.,0.
    def p(u,d,z):
        return (ox+u*c+d*s,oy+u*s-d*c,z)

    def box(m,u,d,z,w,t,h):
        g.box(m,p(u,d,z),(w,t,h),ang)

    def tube(m,start,end,r,r2=None,n=6):
        g.rod(m,p(*start),p(*end),r,r2,n)

    def blade(m,u,d,z0,z1,w,t):
        box(m,u,d,(z1+z0)*.5,w,t,z1-z0)

    def solid(m,path,d0,d1):
        """Extrude an elevation profile; orient it towards the viewer."""
        n = len(path)
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1])) < 0:
            path=path[::-1]
        v=[p(u,d,z) for d in (d0,d1) for u,z in path]
        f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        g.mesh(m,v,f)

    def mould(m,path,d,r,loop=False,n=6):
        """Continuous polygonal section following a planar centreline."""
        verts,faces=[],[]
        count=len(path)
        for i,(u,z) in enumerate(path):
            a,b=path[(i-1)%count] if i or loop else path[0],path[(i+1)%count] if loop or i<count-1 else path[-1]
            du,dz=b[0]-a[0],b[1]-a[1]
            norm=r/hypot(du,dz)
            for k in range(n):
                t=2*pi*k/n
                verts.append(p(u-dz*norm*cos(t),d+r*sin(t),z+du*norm*cos(t)))
        for j in range(count if loop else count-1):
            for k in range(n):
                i,ii=j*n+k,j*n+(k+1)%n
                faces.append((i,ii,(ii+n)%len(verts),(i+n)%len(verts)))
        if not loop:
            faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
        g.mesh(m,verts,faces)

    def arch(u,z,r,h,n=8):
        """Two circular arcs with vertical tangents at their springers."""
        t=(h*h-r*r)/(2*r)
        line=[]
        for i in range(-n,n+1):
            dx=r*(1-cos(pi*i/(2*n)))
            line.append((u+(dx if i>0 else -dx),z+sqrt(max(0,(t+r)**2-(t+dx)**2))))
        return line

    def clover(u,d,z,r,b,m=cut):
        line=[]
        for i in range(32):
            a=i*pi/16
            rr=r*(.81+.19*cos(4*a))
            line.append((u+rr*cos(a),z+rr*sin(a)))
        mould(m,line,d,b,True,5)

    def foil(u,d,z,w,h,b,m=cut):
        # Cusps are integral to each little trefoiled lancet.
        path=[(-1,0),(-1,.31),(-.93,.47),(-.78,.56),(-.57,.55),
              (-.66,.67),(-.6,.79),(-.39,.90),(0,1)]
        path=path+[(-x,y) for x,y in path[-2::-1]]
        mould(m,[(u+w*x,z+h*y) for x,y in path],d,b,n=5)

    # The taller openings contain a blind stone screen at the foot, pierced
    # louvres above and six subdivided lights gathered into three heads.
    def tracery(u,z,r,h,large):
        D=R-.23
        n=3 if large else 2
        w=r*2/n
        H=.54 if large else .37
        y0=z-4.07 if large else z-2.11
        top=arch(u,z,r,h,12)
        def height(x):
            off=(h*h-r*r)/(2*r)
            return z+sqrt(max(0,(off+r)**2-(off+abs(x-u))**2))
        outline=[(u-r,y0)]+top+[(u+r,y0)]
        solid('dark',outline,die-.04,die+.028)
        mould(aged,outline,D-.10,.075)
        mould(cut,outline,D,.05)
        # Close-set, mitred timber sound boards set well inside the surround.
        b0=y0+2.59 if large else y0+.59
        count=5 if large else 10
        for i in range(count):
            dz=(z-b0)/count
            zz=b0+i*dz
            verts=[p(u+x*r*.993,d,q) for x in (-1,1) for d,q in
                  ((D-.184,zz+dz*.63),(D-.044,zz+.006),(D-.044,zz+.038),(D-.184,zz+dz*.63+.032))]
            g.mesh('lead',verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
        for j in range(n+1):
            x=u-r+j*w
            z1=height(x)
            blade(cut,x,D-.037,y0,z1,.095 if large else .073,.16)
            tube(pale,(x,D+.04,y0),(x,D+.04,z1),.025)
        for j in range(n):
            x=u-r+(j+.5)*w
            blade(cut,x,D-.105,y0,b0,w-.06,.096)
            # Paired blind panels with shallow lozenges and decorated caps.
            for zz in ([b0-.51,b0-1.60] if large else [b0-.30]):
                if large:
                    blade(aged,x,D-.05,zz-.72,zz-.016,.069,.02)
                clover(x,D-.036,zz,w*.235,.026,pale)
                if large:
                    mould(aged,arch(x,zz+.02,w*.37,.23,5),D-.048,.027)
                    foil(x,D-.023,zz+.02,w*.37,.23,.022)
            foil(x,D,z-.44,w*.446,H,.052 if large else .039)
            mould(cut,arch(x,z-.44,w*.46,H+.076,6),D-.005,.05 if large else .036)
            for side in (-1,1):
                a=x+side*w*.242
                tz=min(height(a)-.063,height(a+side*.205*w)+.078)
                foil(a,D,tz-.21,w*.244,.211,.025,pale)
                if large and tz>z+.54:
                    foil(a,D,z+.22,w*.244,.20,.023)
                if large:
                    clover(a,D,z+.123,w*.121,.021,pale)
            tube(cut,(x,D,z+H-.378),(x,D,height(x)),.039)
        box(cut,u,D-.035,b0,2*r,.148,.089)
        box(pale,u,D-.007,b0+.063,2*r,.121,.034)

    def bay(a,b,z0,z1,u,floor,spring,r,rise,kind):
        # Build wall either side of the opening and the spandrel above.
        d=(R+die)/2
        for l,h in ((a,u-r),(u+r,b)):
            blade(stone,(l+h)*.5,d,z0,z1,h-l,R-die)
        blade(stone,u,d,z0,floor,2*r,R-die)
        top=arch(u,spring,r,rise,12)
        solid(stone,top+[(u+r,z1),(u-r,z1)],die,R)
        surround=[(u-r,floor)]+top+[(u+r,floor)]
        mould(aged,surround,R-.105,.079)
        mould(cut,surround,R-.022,.059)
        mould(cut,arch(u,spring,r+.10,rise+.11,12),R+.046,.079)
        mould(pale,arch(u,spring,r+.133,rise+.159,12),R+.109,.031)
        for side in (-1,1):
            x=u+side*(r+.095)
            box(cut,x,R+.064,spring-.019,.172,.168,.14)
            box(aged,x,R+.084,spring-.102,.115,.12,.046)
        if kind=='blind':
            solid(stone,surround,die-.01,R-.24)
            mould(aged,surround,R-.20,.039)
        elif kind=='door':
            solid('oak',surround,die-.01,R-.25)
            for i in range(10):
                x=u-r+(i+.5)*2*r/10
                blade('oak',x,R-.23,floor,spring+rise*(1-abs(x-u)/r)**.62,2*r/10-.01,.054)
            for zz in (floor+.46,spring-.30):
                box('iron',u,R-.189,zz,2*r-.03,.033,.068)
                for i in range(-3,4):
                    tube('iron',(u+i*.18,R-.19,zz),(u+i*.18,R-.146,zz),.016)
            tube('gold',(u+.45,R-.21,floor+1.12),(u+.45,R-.109,floor+1.12),.053)
        else:
            tracery(u,spring,r-.02,rise-.02,kind=='belfry')
        box(aged,u,R-.12,floor-.05,r*2+.32,.52,.112)
        box(cut,u,R-.11,floor+.004,r*2+.26,.47,.047)

    for face in range(4):
        frame(face*pi/2)
        g.part('Great Tower | '+sides[face]+' | shaft')
        if face==2:
            bay(-R,R,-.30,4.38,0,.049,2.02,.72,.72,'door')
        else:
            blade(stone,0,(R+die)/2,-.31,4.38,2*R,R-die)
        for j,z in enumerate((4.38,10.88,17.38)):
            if (face!=0 and j==0) or face==2:
                blade(stone,0,(R+die)/2,z,z+6.5,2*R,R-die)
            else:
                bay(-R,R,z,z+6.5,0,z+.31,z+2.42,.77,.99,'blind' if face==0 else 'sound')
        g.part('Great Tower | '+sides[face]+' | sound openings')
        for side in (-1,1):
            u=side*1.67
            bay(min(side*R,0),max(side*R,0),23.88,31.76,u,24.58,28.65,1.10,1.42,'belfry')
            # Broad sloped lead cap beneath each belfry opening
            v=[p(u+dx,d,z) for d,z in ((R-.04,24.59),(R+.33,24.03),(R-.04,24.03))
               for dx in (-1.29,1.29)]
            g.mesh('stain',v,[(0,2,3,1),(0,1,5,4),(4,5,3,2),(4,2,0),(1,3,5)])
            for j in (1,2,3,4):
                x=u-1.29+j*.516
                tube('lead',(x,R-.013,24.59),(x,R+.35,24.04),.014)
        # Centre buttress between belfry windows, carried up into the niche.
        blade(stone,0,R+.117,23.94,31.89,.57,.44)
        for x in (-.26,.26):
            tube(cut,(x,R+.34,24.01),(x,R+.34,31.82),.073)
        for zz in (28.65,31.76):
            box(aged,0,R+.171,zz-.058,.77,.56,.111)
            box(cut,0,R+.185,zz+.034,.735,.58,.088)
        for x in (-3.23,3.23):
            box(aged,x,R+.011,28.62,.74,.27,.104)
            box(cut,x,R+.025,28.69,.72,.27,.073)

    def drip(u,z,d,w):
        """Projecting stone head with a throat and paired ears."""
        tube(aged,(u,d,z),(u,d+w*1.10,z-.16*w),w*.53,w*.32,7)
        tube(cut,(u,d+.74*w,z),(u,d+w*1.44,z+.125*w),w*.54,w*.35,7)
        for sign in (-1,1):
            x=u+sign*w*.26
            tube(cut,(x,d+.91*w,z),(x+sign*w*.20,d+1.08*w,z+.54*w),.13*w,.039*w)
            tube(aged,(x,d+1.17*w,z+.15*w),(x,d+1.36*w,z+.15*w),.096*w)
        box('soot',u,d+1.44*w,z+.044*w,w*.38,.026,.134*w)

    def figure(u,d,z,face):
        """Stone saints under the four canopies, with fluted drapery."""
        x,y,_=p(u,d,z)
        drum(x,y,[(z,.237),(z+.07,.225),(z+.70,.14),(z+.96,.20),
                  (z+1.09,.25),(z+1.15,.12),(z+1.24,.09)],9,m=cut)
        drum(x,y,[(z+1.15,.078),(z+1.22,.118),(z+1.35,.14),
                  (z+1.43,.103),(z+1.46,.035)],8,m=pale)
        for k in range(-2,3):
            tube(pale,(u+k*.081,d+.164-.019*abs(k),z+.026),
                 (u+k*.047,d+.114,z+.78),.039,.019)
        for side in (-1,1):
            arm=(u+side*.206,d+.081,z+1.054)
            elbow=(u+side*.184,d+.155,z+.822)
            tube(cut,arm,elbow,.095,.074)
            tube(pale,elbow,(u+side*.057,d+.227,z+.96+side*.04),.081,.052)
        if face in (0,2):
            tube(cut,(u+.18,d+.25,z+.03),(u+.18,d+.25,z+1.27),.021)
            box(cut,u+.18,d+.25,z+1.18,.134,.046,.041)
        else:
            box(pale,u,d+.217,z+.927,.236,.074,.203)

    def spire(x,y,a,z0,z1,r,scale=1.0,flag=False):
        # Crocket stones along the hips soften the otherwise straight profile.
        h=z1-z0
        drum(x,y,[(z0-.08*scale,r*.89),(z0,r*1.04),(z0+.136*scale,r*1.04),
                  (z0+.224*scale,r*.94),(z1-.52*scale,.129*scale),
                  (z1-.48*scale,.164*scale),(z1-.36*scale,.125*scale)],8,a+pi/8,cut)
        for k in range(8):
            frame(a+k*pi/4+pi/8,x,y)
            tube(cut,(0,r*.947,z0+.18*scale),(0,.131*scale,z1-.44*scale),.037*scale)
            for j in range(7):
                t=(j+.39)/7.5
                z=z0+.22*scale+t*(h-.73*scale)
                d=r*.94*(1-t)+.135*scale*t
                s0=(1.04-.30*t)*scale*rng.uniform(.91,1.04)
                tube(cut,(0,d-.045*scale,z),(0,d+.164*s0,z+.084*s0),.064*s0,.109*s0,5)
                tube(cut,(0,d+.164*s0,z+.084*s0),(0,d+.17*s0,z+.221*s0),.109*s0,.036*s0,5)
                if k%2==0:
                    tube(pale,(0,d+.14*s0,z+.09*s0),(.125*s0,d+.17*s0,z+.17*s0),.045*s0,.022*s0,5)
        drum(x,y,[(z1-.44*scale,.12*scale),(z1-.37*scale,.22*scale),
                  (z1-.28*scale,.225*scale),(z1-.235*scale,.116*scale),
                  (z1-.14*scale,.16*scale),(z1,.055*scale)],8,m=cut)
        frame(.41,x,y)
        tube('iron',(0,0,z1-.08),(0,0,z1+.72*scale),.027,.018)
        if flag:
            # Small openwork weather vane in gilded metal on each corner.
            tube('gold',(0,0,z1+.662),(0,0,z1+.766),.056,.022)
            for side in (-1,1):
                tube('gold',(0,0,z1+.40),(side*.35,0,z1+.40),.024)
                solid('gold',[(side*x,z1+.4+v) for x,v in
                    ((.07,-.056),(.155,-.116),(.32,-.122),(.277,0),
                     (.32,.127),(.161,.11),(.08,.047))],-.014,.014)
                tube('gold',(side*.35,0,z1+.30),(side*.35,0,z1+.509),.025)
                for t in (-.105,.105):
                    tube('gold',(side*.293,0,z1+.40+t),(side*.4,0,z1+.40+t),.018)
            tube('gold',(0,0,z1+.312),(0,0,z1+.499),.074,.074,8)
        else:
            tube('iron',(-.132*scale,0,z1+.49*scale),(.132*scale,0,z1+.49*scale),.017)

    for face in range(4):
        frame(face*pi/2)
        g.part('Great Tower | '+sides[face]+' | frieze and openwork')
        blade(stone,0,R-.152,31.77,33.28,R*2,.77)
        # Carved quatrefoil frieze under the openwork battlement.
        for sign in (-1,1):
            mid=sign*2.01
            box(aged,mid,R+.251,32.585,3.22,.095,.971)
            for i in range(6):
                x=sign*(.676+i*.532)
                for j in (0,1):
                    zz=32.35+j*.463
                    clover(x,R+.331,zz,.222,.046,pale)
                    box(cut,x,R+.318,zz,.086,.072,.086)
                blade(cut,x+sign*.266,R+.325,32.075,33.068,.052,.076)
            for z in (32.11,32.575,33.028):
                box(cut,mid,R+.32,z,3.25,.095,.061)
            for i in range(3):
                drip(sign*(.728+i*1.079),33.22,R+.245,.203)
                drip(sign*(1.248+i*1.07),31.824,R+.152,.157)

            # Six pierced lancets in each half of the parapet. Battlement
            # blocks, with through-quatrefoils above, in alternating pairs.
            box(cut,mid,R+.04,33.609,3.26,.425,.136)
            for i in range(7):
                x=sign*(.39+i*.54)
                blade(cut,x,R+.08,33.64,34.73,.091,.24)
                if i==6:
                    continue
                u=x+sign*.27
                v=arch(u,34.284,.263,.37,6)
                solid(cut,v+[(u+.263,34.784),(u-.263,34.784)],R-.048,R+.193)
                mould(pale,v,R+.21,.042)
                foil(u,R+.156,34.197,.229,.357,.035)
            box(cut,mid,R+.079,34.82,3.345,.377,.14)
            box(aged,mid,R+.073,34.918,3.35,.372,.061)
            for i in (0,1):
                x=sign*(1.13+i*1.71)
                for j in (-1,1):
                    blade(cut,x+j*.387,R+.054,34.931,35.506,.238,.34)
                clover(x,R+.158,35.203,.291,.061,cut)
                clover(x,R-.06,35.203,.291,.061,cut)
                box(cut,x,R+.048,35.52,1.075,.392,.097)
                box(pale,x,R+.052,35.594,1.119,.419,.055)

        blade(stone,0,R+.14,31.82,35.66,.802,.51)
        box(cut,0,R+.215,33.486,1.08,.735,.18)
        box(aged,0,R+.405,34.437,.699,.075,1.665)
        for sign in (-1,1):
            tube(cut,(sign*.377,R+.51,33.565),(sign*.377,R+.51,35.422),.086)
        figure(0,R+.519,33.615,face)
        foil(0,R+.652,34.976,.399,.473,.061)
        box(cut,0,R+.287,35.52,1.03,.921,.158)
        x,y,_=p(0,R+.108,35.65)
        drum(x,y,[(35.587,.599),(35.71,.599),(35.84,.451),(38.33,.451),
                  (38.46,.551),(38.548,.551)],8,pi/8,cut)
        for k in range(8):
            frame(k*pi/4,x,y)
            foil(0,.423,37.93,.146,.304,.031)
            tube(cut,(.147,.42,35.789),(.147,.42,38.33),.027)
        spire(x,y,0,38.56,42.397,.546,.793)

    for face in range(4):
        frame(face*pi/2)
        x,y,_=p(R-.133,R-.133,0)
        g.part('Great Tower | angle turret '+str(face+1))
        # Weathering courses wrap around the chamfered corner turrets.
        drum(x,y,[(-.35,1.213),(.49,1.213),(.67,1.156),(.79,1.17),(.97,1.043),
                  (4.38,1.043),(4.49,.987),(10.88,.987),(10.99,.954),
                  (17.38,.954),(17.49,.939),(23.88,.939),(23.99,.887),
                  (28.65,.887),(28.77,.836),(31.835,.836)],8,pi/8,stone)
        for z,r in ((.71,1.19),(4.38,1.043),(10.88,.987),(17.38,.954),
                    (23.88,.939),(28.65,.887),(31.76,.836),(33.24,.903)):
            drum(x,y,[(z-.141,r-.027),(z-.075,r+.072),(z-.022,r+.078),
                      (z-.018,r+.117),(z+.054,r+.118),(z+.15,r-.029)],8,pi/8,aged)
        drum(x,y,[(31.83,.867),(31.988,.931),(33.297,.931),(33.434,.877),
                  (33.56,.747),(39.055,.747),(39.179,.81),(39.28,.861),
                  (39.429,.861)],8,pi/8,cut)
        for k in range(8):
            frame(k*pi/4,x,y)
            box(aged,0,.86,32.586,.649,.05,.938)
            for zz in (32.355,32.814):
                clover(0,.909,zz,.241,.053,pale)
            blade(cut,.326,.854,32.0,33.128,.062,.072)
            if not k%2:
                drip(0,33.287,.869,.236)
                drip(0,39.20,.751,.19)
            tube(cut,(.28,.69,33.45),(.28,.69,39.116),.054)
            for bottom in (33.52,36.28):
                for sign in (-1,1):
                    tube(pale,(sign*.223,.691,bottom),(sign*.223,.691,bottom+2.064),.023)
                mould(cut,arch(0,bottom+2.064,.228,.472,5),.694,.035)
                foil(0,.698,bottom+1.985,.19,.44,.026)
        spire(x,y,0,39.411,43.891,.828,1.0,True)
