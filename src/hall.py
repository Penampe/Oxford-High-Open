# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Perpendicular ranges and the group along Holywell Mill Stream."""
from math import pi,sin,cos,atan2,dist,sqrt
from college import Front,cusp,light,downpipe,gable_roof,grotesque,cross
from survey import ways

def frame(g,id,i,j):
    p=ways[id][0]
    x,y=p[i];u,v=p[j]
    return Front(g,x,y,atan2(v-y,u-x)),dist(p[i],p[j])

def mass(f,w,d,z,bot=-.15,m='ashlar'):
    f.b(m,w/2,d/2,(z+bot)/2,w,d,z-bot)

def cornice(f,w,z):
    for mat,d,h,off in [('stain',.174,.129,-.161),('stone',.242,.123,-.047),('pale',.196,.065,.042)]:
        f.b(mat,w/2,-d*.33,z+off,w,d,h)

def crenels(f,w,z,spacing=1.32):
    cornice(f,w,z)
    f.b('ashlar',w/2,.133,z+.367,w,.348,.727)
    f.b('stone',w/2,.137,z+.741,w,.39,.097)
    n=round(w/spacing)
    for i in range(n):
        u=(i+.5)*w/n
        f.b('ashlar',u,.123,z+1.044,w/n*.59,.364,.593)
        f.b('stain',u,.123,z+1.326,w/n*.62,.421,.046)
        f.b('stone',u,.123,z+1.395,w/n*.67,.448,.111)

def spire(f,x,y,z,r,h,tall=False):
    n=8 if tall else 4
    # Crocket stones climb the arrises, ending in a fleuron.
    for lo,hi,rr,m in [(-.27,.084,1.08,'stone'),(.084,.142,1.26,'stain'),(.142,.21,1.21,'pale')]:
        f.rod(m,(x,y,z+lo),(x,y,z+hi),r*rr,n=n)
    f.rod('stone',(x,y,z+.19),(x,y,z+h),r,.043,n)
    for i in range(n):
        a=i*pi*2/n
        def p(t,s=0):
            rr=r*(1-t)+.031+s
            return x+rr*cos(a),y+rr*sin(a),z+.182+(h-.19)*t
        f.rod('pale',p(.014),p(.953),.045 if tall else .028,.018,5)
        for k in range(8 if tall else 5):
            t=(k+.71)/(8 if tall else 5)
            rr=r*(.126 if tall else .254)*(1-.59*t)
            f.rod('stain' if k%3==0 else 'stone',p(t,-.009),p(t+.043,rr*1.514),rr,rr*.634,5)
    f.rod('stain',(x,y,z+h-.156),(x,y,z+h+.126),.077,.044,6)
    f.egg('stone',x,y,z+h-.028,.131,.129,.117,6)
    if tall:
        f.rod('iron',(x,y,z+h),(x,y,z+h+1.321),.019,.012)
        f.b('gold',x+.148,y,z+h+1.133,.306,.026,.16)
        f.egg('gold',x,y,z+h+1.384,.063,.058,.063)

def turret(f,x,y,h,r):
    f.rod('ashlar',(x,y,-.23),(x,y,h),r,n=8)
    for level in (1.04,5.233,13.835,h-.4):
        f.rod('stain',(x,y,level-.116),(x,y,level),r*1.042,n=8)
        f.rod('stone',(x,y,level),(x,y,level+.114),r*1.088,n=8)
    for i in range(8):
        a=i*pi/4
        u=x+r*.972*cos(a);v=y+r*.972*sin(a)
        f.rod('stone',(u,v,1.08),(u,v,h),.065,n=6)
        if i%2==0:
            f.b('dark',x+r*cos(a),y+r*sin(a),7.21+.67*i,.092,.184,.801,a)
    spire(f,x,y,h,r*1.048,5.78,True)

def tracery(f,x,z,w,h,bays=3):
    a=w/2; spring=z+h-a*1.217
    def arch(u):
        return spring+a*(sqrt(max(0,4-(1+abs(u/a))**2))*.702)
    # Two-centred pointed arch, glazed below a pierced upper register.
    f.poly('glass',[(x-a,z),(x+a,z)]+[(x+a*i/20,arch(a*i/20)) for i in range(20,-21,-1)],-.063,.062)
    for s in (-1,1):
        for dr,d,m in [(.01,.088,'stain'),(.107,.134,'stone'),(.225,.173,'pale')]:
            def p(i):
                u=a*sin(pi*i/32)
                return x+s*(u+dr*i/16),-d,arch(u)+dr*(1-i/16)
            for j in range(16):
                f.rod(m,p(j),p(j+1),.083 if dr<.2 else .064,n=6)
            f.b(m,x+s*(a+dr),-d,(spring+z)/2,.161,.184,spring-z)
        f.b('stone',x+s*(a+.268),-.167,spring,.294,.281,.158)
    f.b('stone',x,-.165,z,w+.614,.44,.172)
    f.b('stain',x,-.078,z-.156,w+.546,.304,.131)
    for i in range(1,bays*2):
        u=w*(i/(bays*2)-.5)
        hh=arch(u)-z
        f.b('stone' if i%2==0 else 'lead',x+u,-.108,z+hh/2,.117 if i%2==0 else .019,.146 if i%2==0 else .04,hh)
    for j in range(1,12):
        f.b('stone' if j==6 else 'lead',x,-.107,z+(spring-z)*j/12,w,.088 if j==6 else .032,.094 if j==6 else .022)
    for i in range(bays):
        u=x-a+w*(i+.5)/bays
        cusp(f,u,-.155,spring-.581,w/bays,.771,.052)
        if 0<i<bays-1:
            cusp(f,u,-.155,spring+.193,w/bays,.75,.05)
        for s in [-1,1]:
            f.b('stone',u+s*w/bays*.254,-.117,spring+.261,.046,.096,.899)

def buttress(f,x,h,short=False):
    for z0,z1,d,w in [(-.154,1.38,1.176,1.124),(1.364,5.12,.976,.944),(5.11,11.406,.81,.808),(11.4,h+.34,.584,.63)]:
        f.b('ashlar',x,-d*.39,(z0+z1)/2,w,d,z1-z0)
        f.b('stain',x,-d*.39,z1-.17,w+.053,d+.064,.098)
        f.b('stone',x,-d*.39,z1-.049,w+.137,d+.123,.126)
    spire(f,x,-.214,h+.324,.4,2.864 if short else 3.511)

def upper(f,w,z,div,chapel=False):
    step=w/div
    crenels(f,w,z)
    cornice(f,w,4.298)
    for i in range(div):
        u=step*(i+.5)
        if chapel:
            tracery(f,u,4.814,step*.672,z-5.826,4)
        else:
            tracery(f,u,6.73,step*.57,z-7.963,3)
            light(f.at(0,-.246),u,1.228,1.456,2.061,2,False)
        buttress(f,u-step/2,z)
        grotesque(f,u+.521,z-.155,i)
    buttress(f,w-.013,z)

def hall_and_chapel(g):
    f,w=frame(g,77881439,0,4)
    d=11.05
    g.part('21 · Great Hall | raised on the undercroft')
    mass(f,w,d,14.251)
    upper(f,w,14.211,5)
    upper(f.at(w,d,pi),w,14.211,5)
    east=f.at(w,0,pi/2)
    crenels(east,d,14.211)
    tracery(east,5.5,7.304,3.36,5.98,3)
    gable_roof(f,w,d,14.291,2.364)
    turret(f,w-.038,.075,16.034,1.204)
    turret(f,w-.052,d-.156,15.587,.854)
    g.part('22 · Chapel | choir and antechapel')
    c=f.at(-20.884,0)
    mass(c,20.889,d,14.974)
    gable_roof(c,20.987,d,14.934,2.618)
    for q in [c,c.at(20.884,d,pi)]:
        upper(q,20.884,14.942,4,True)
    t=f.at(-20.61,-6.62,pi/2)
    deep=13.462; length=23.112
    mass(t,length,deep,15.074)
    gable_roof(t,length,deep,15.071,2.61)
    for q in [t.at(length,deep,pi),t]:
        if q==t:
            crenels(t,length,15.1)
            for i in [3.14,20.33]:
                tracery(t,i,4.98,3.29,8.808,4)
        else:
            upper(q,length,15.054,3,True)
    for q in (t.at(0,deep,-pi/2),t.at(length,0,pi/2)):
        tracery(q,deep*.5,4.76,7.521,9.411,7)
        crenels(q,deep,15.029)
        for i in (1.08,deep-1.08):
            buttress(q,i,15.133)
        for s in (-1,1):
            q.poly('ashlar',[(deep*.5,14.958),(deep*.5+s*deep*.5,14.958),(deep*.5,17.828)],-.131,.361)
            q.rod('pale',(deep*.5,-.22,17.827),(deep*.5+s*deep*.5,-.22,15.351),.123,n=6)
    turret(t,.06,deep,16.89,1.52)
    turret(t,length,deep,16.634,1.194)
    spire(t,0,deep*.5,17.721,.391,2.674)


def rack(f,x,y,z,w=.8):
    for dz in [-.38,-.108]:
        f.b('stain',x,y,z+dz,w+.213,.849,.081)
    f.b('stone',x,y,z-.053,w+.15,.736,.094)
    f.b('soot',x,y,z+.014,w,.634,.071)

def kitchen(g):
    f,w=frame(g,77881441,3,2)
    d=13.173
    g.part('25 · Old Kitchen | blocked lancets, oculus & iron stair')
    mass(f,w,d,6.229,-4.51)
    gable_roof(f,w,d,6.22,5.017)
    north=f.at(w,0,pi/2)
    for i in (3.893,9.166):
        north.poly('stain',[(i-.674,.97),(i+.674,.97),(i+.674,4.53),(i+.496,4.966),(i,5.438),(i-.496,4.966),(i-.674,4.53)],-.049,.05)
        north.poly('stone',[(i-.59,1.012),(i+.59,1.012),(i+.59,4.491),(i+.356,4.94),(i,5.289),(i-.366,4.94),(i-.59,4.491)],-.059,.046)
        if i>6:
            light(north.at(0,-.312),i,1.067,.951,1.328,2,False,False,False)
    north.poly('ashlar',[(0,6.131),(d,6.131),(d*.5,11.451)],-.109,.156)
    for side in [0,d]:
        north.rod('pale',(side,-.089,6.196),(d*.5,-.089,11.491),.118,n=6)
    for r,y,m in [(.817,-.209,'stain'),(.743,-.243,'stone')]:
        north.rod(m,(d*.5,.012,8.031),(d*.5,y,8.031),r,n=24)
    for x in [4.106,9.424]:
        north.b('stone',x,.611,9.944,.97,1.224,2.342)
        rack(north,x,.611,11.194)
    for i in range(23):
        x=.172+i*.211
        z=4.473-.191*i
        north.b('iron',x,-.59,z,.253,1.091,.058)
        if i%2==0:
            north.rod('iron',(x,-1.121,z),(x,-1.121,z+.917),.019,n=5)
    for y in [-.063,-1.12]:
        for z,r in [(4.389,.085),(5.391,.031)]:
            north.rod('iron',(.08,y,z),(4.862,y,z-4.289),r,n=6)
    for x in (.166,d-.149):
        north.rod('iron',(x,-.169,.04),(x,-.169,6.274),.056,n=8)
    for j in range(3):
        light(f.at(0,-.242),w*(j+.5)/3,1.419,1.635,1.739,3)

def gothicks(g):
    g.part('26 · The Gothicks | river windows and stepped north gable')
    f,w=frame(g,297556575,0,4)
    d=4.719
    mass(f,w,d,3.784,-4.5)
    gable_roof(f,w,d,3.751,.87)
    crenels(f,w,3.712,1.016)
    q=f.at(w,d,pi)
    crenels(q,w,3.712,1.016)
    for i in range(9):
        light(f.at(0,-.241),.845+i*1.614,1.517,.787,1.144,1,False)
    for x in [1.232,5.19,11.461]:
        q.b('oak',x,-.059,1.239,1.106,.171,2.527)
        q.b('pale',x,-.118,2.521,1.318,.247,.129)
    for x in [.169,7.521,w-.16]:
        f.rod('iron',(x,-.134,.17),(x,-.134,3.938),.068,n=8)
        f.rod('iron',(x,-.134,3.738),(x,-.134,4.085),.064,.167,8)
    north=f.at(w,0,pi/2)
    crenels(north,d,3.751,1.016)
    for u,extra in [(.221,0),(d*.5,.773),(d-.221,0)]:
        north.b('ashlar',u,.083,4.412+extra/2,.537,.644,1.583+extra)
        spire(north,u,.012,5.191+extra,.361,2.012)
    f.b('stone',.473,d-.381,5.126,.716,.742,3.158)
    rack(f,.473,d-.381,6.734)

def oriel(q):
    q.b('oak',4.97,-.157,1.73,1.471,.402,3.42)
    q.b('stone',4.97,-.127,3.398,2.46,.596,.34)
    for z,h,w,d,m in [(3.721,.49,2.68,1.311,'stain'),(4.006,.119,3.086,1.591,'stone'),(4.148,.127,3.322,1.708,'pale'),(6.627,.307,3.397,1.838,'stone'),(9.222,.329,3.42,1.876,'stone'),(9.47,.22,3.573,1.92,'stain'),(9.655,.164,3.66,2.016,'pale')]:
        q.b(m,4.97,-d*.46,z,w,d,h)
    q.b('ashlar',4.97,-.746,6.621,3.293,1.721,4.82)
    for z in [4.237,6.786]:
        light(q.at(0,-1.837),4.97,z,2.876,2.21,4)
        for side in [q.at(3.097,0,-pi/2),q.at(6.843,-1.664,pi/2)]:
            light(side,.804,z,.94,2.21,2)

def commoners(g):
    f,w=frame(g,297556577,6,7)
    g.part('23 · Gentleman Commoners | three gables and oriel')
    # Low kitchen and service court sit forward of the 1630s gables.
    mass(f,w,22.08,3.837,-4.549)
    mass(f.at(0,21.634),6.989,1.39,4.223)
    crenels(f,w,3.77)
    for i in range(5):
        light(f.at(0,-.241),2.161+i*3.927,1.19,1.941,1.694,3)
    q=f.at(w,0,pi/2)
    crenels(q,21.963,3.779)
    for i in range(5):
        light(q.at(0,-.241),2.213+i*4.373,1.331,2.048,1.577,3)
    # Ventilated attic and roof terrace above the kitchen.
    f.b('lead',w*.5,11.741,3.803,w-.42,20.548,.214)
    r=f.at(1.939,1.717,pi/2)
    mass(r,19.924,1.693,5.069,3.715)
    gable_roof(r,19.916,1.69,5.067,1.621)
    for x in [2.141,9.102,15.19]:
        r.poly('lead',[(x-1.04,5.07),(x+1.04,5.07),(x,6.816)],-.136,1.47)
        for j in range(11):
            r.b('iron',x,-.17,5.238+j*.123,1.691-.14*j,.13,.076)
        r.b('stone',x,-.205,5.807,.079,.154,1.401)
    # Windows are divided and cusped. Separate smaller gables intersect the main roof.
    s=f.at(6.128,21.979,-.037)
    high=10.366;wide=14.832;deep=10.91
    mass(s,wide,deep,high,-.149)
    cornice(s,wide,7.592)
    gable_roof(s,wide,deep,10.251,2.764)
    for face in [s,s.at(wide,deep,pi)]:
        for j in range(3):
            x=(j+.5)*wide/3
            for z,h,n,span in [(5.22,1.899,3,2.281),(8.523,1.826,2,1.623)]:
                light(face.at(0,-.281),x,z,span,h,n)
            face.poly('ashlar',[(x-wide/6,10.192),(x+wide/6,10.192),(x,13.239)],-.084,4.934)
            for sign in [-1,1]:
                u=x+sign*wide/6
                face.poly('slate',[(x,13.14),(u,10.174),(u,10.359),(x,13.328)],-.137,4.964)
                face.rod('stone',(x,-.184,13.321),(u,-.184,10.33),.094,n=6)
            cross(face,x,.042,13.219)
        for x in (wide/3,wide*2/3):
            face.rod('iron',(x,-.17,3.889),(x,-.17,10.209),.059)
            face.rod('iron',(x,-.17,9.906),(x,-.17,10.259),.06,.229)
    for x in [1.28,5.052,10.063,13.635]:
        s.b('ashlar',x,deep*.5,12.16,1.168,.957,3.891)
        rack(s,x,deep*.5,14.093,1.158)
        for j in (-1,1):
            u=x+.273*j
            s.rod('stone',(u,deep*.5,14.116),(u,deep*.5,15.801),.283,n=8)
            s.rod('stain',(u,deep*.5,15.801),(u,deep*.5,15.929),.327,n=8)
    end=s.at(wide,0,pi/2)
    oriel(end)
    light(end.at(0,-.279),deep*.5,10.402,1.874,1.492,2)
    end.poly('ashlar',[(.0,10.343),(deep,10.343),(deep*.5,13.224)],-.095,.158)
    for u in [0,deep]:
        end.rod('stone',(u,-.146,10.343),(deep*.5,-.146,13.292),.102)
    # Southern fireplace and service passage, between Hall and Old Kitchen.
    mass(f.at(5.196,22.637),3.404,10.123,8.451)
    f.b('stain',8.123,29.467,10.637,1.766,1.935,6.07)
    rack(f,8.123,29.467,13.664,1.979)

def terrace(g):
    g.part('27 · Riverside terrace | slabs, railings and trestles')
    f,w=frame(g,297556577,7,0)
    length=w+9.573
    q=f.at(.037,-3.745)
    mass(q,length,4.512,.009,-4.668,'stain')
    q.b('ashlar',length/2,-.123,-1.927,length,.341,4.037)
    q.b('stone',length/2,-.099,.056,length,.447,.163)
    for j in range(6):
        q.b('stone' if j%4 else 'ashlar',length/2,.454+.602*j,.019,length,.596,.048)
    for i in range(26):
        x=.194+i*1.588
        q.rod('iron',(x,0,.045),(x,0,1.195),.041)
        for z in (1.152,.951,.177):
            q.b('iron',x+.794,0,z,1.599,.063,.051)
        for j in range(1,10):
            u=x+j*.159
            q.rod('iron',(u,0,.18),(u,0,1.128),.015,n=6)
    for i in range(6):
        x=1.79+i*3.44
        for j in range(-2,3):
            q.b('oak',x,2.042+j*.145,.823,2.268,.138,.064)
        for s in (-1,1):
            q.b('oak',x,2.042+.735*s,.49,2.24,.307,.057)
            for j in [-1,1]:
                u=x+s*.784
                q.rod('oak',(u,2.042+j*.755,.061),(u,2.042+j*.159,.797),.081,n=5)
            q.b('oak',x+s*.784,2.042,.399,.124,1.781,.119)

def hall(g):
    hall_and_chapel(g)
    commoners(g)
    kitchen(g)
    gothicks(g)
    terrace(g)
