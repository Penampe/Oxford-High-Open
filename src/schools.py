# SPDX-License-Identifier: GPL-3.0-or-later
"""The Examination Schools. Local x is parallel to the High, y points
towards the High. The three ranges behind the hall enclose the Merton court.
Plan derived from OSM 60860891 and 130877754. Roof sections from EA grids.
"""
from kernel import *

EXCLUDE={60860891,226693037}
HERE=(-277.45,49.6)
A=-.213
def site(x,y,z=0):
    return pt(HERE,A,x,y,z)
def build():
    group=collection('19 / Examination Schools • T G Jackson')
    R=random.Random(1882)
    def section(label,x=0,y=0,a=0):
        return G(group,'Schools • '+label,site(x,y),A+a)
    def B(x,y,z,w,d,h,m='stone'):
        g.box(m,(x,y,z),(w,d,h))
    def rod(p,q,r,m='stone',n=8):
        g.rod(m,p,q,r,None,n)
    def post(x,y,z,h,r,m='stone'):
        g.post(m,x,y,[(z+a*h,r*b) for a,b in
               [(0,1.2),(.026,1.2),(.032,1),(.073,1),(.083,1.12),(.11,.91),(.82,.79),(.84,.98),(.87,.87),(.94,1.24),(.97,1.32),(1,1.32)]],12)
    def orb(x,y,z,r):
        g.post('pale',x,y,[(z-r*cos(j*pi/8),r*sin(j*pi/8)) for j in range(9)],12)
    def course(x,y,w,z,d,h,m='stone'):
        B(x,y+d*.42,z,w,d,h,m)
    def archive(x,y,z,r,w,depth,m='pale',n=24):
        for i in range(n):
            lo=(i+.012)*pi/n;hi=(i+.988)*pi/n
            vs=[(x+size*cos(t),v,z+size*sin(t)) for v in (y,y+depth) for t,size in
                [(lo,r),(lo,r+w),(hi,r+w),(hi,r)]]
            g.mesh(m if i%9 else 'stone',vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    def band(y,w,h,x=0):
        for z,d,t,m in [(.31,.19,.44,'grit'),(.61,.26,.18,'stone'),(.78,.147,.14,'stain'),
                       (4.34,.15,.19,'stone'),(4.55,.23,.16,'pale'),(4.73,.12,.13,'stain'),
                       (h-.68,.15,.13,'stain'),(h-.51,.17,.21,'stone'),(h-.31,.34,.11,'pale'),
                       (h-.18,.41,.18,'stone'),(h+.12,.22,.45,'ashlar'),(h+.43,.31,.15,'grit')]:
            course(x,y,w+.12,z,d,t,m)
        for j in range(round(w/.44)):
            B(x-w/2+(j+.5)*w/round(w/.44),y+.153,h-.47,.18,.154,.22)
    def window(x,y,z,w,h,n=5,bars=2,rich=False):
        # A narrow shadow rebate behind the frame and an individual leaded
        # lattice to each light. Stone dressings stand proud of the masonry.
        B(x,y+.008,z,w+.19,.069,h+.17,'soot')
        pw=w/n
        glazing=R.choice(['glass','glass','glass','glass','lamplit','greenGlass'])
        for i in range(n):
            u=x-w/2+(i+.5)*pw
            B(u,y+.052,z,pw-.052,.033,h,glazing)
            for k in range(1,4):
                B(u+(k-2)*pw/4,y+.075,z,.014,.015,h,'lead')
            if rich:
                for k in range(1,round(h/.312)):
                    B(u,y+.072,z-h/2+h*k/round(h/.312),pw,.012,.018,'zinc')
        for i in range(n+1):
            u=x-w/2+i*pw;wide=i==0 or i==n
            B(u,y+.107,z,.192 if wide else .114,.197,h+.17,'stone')
            B(u,y+.212,z,.087 if wide else .052,.045,h+.14,'pale')
        for k in range(1,bars+1):
            zz=z+h*(k/(bars+1)-.5)
            B(x,y+.128,zz,w+.12,.19,.109)
            B(x,y+.226,zz-.03,w+.14,.045,.037,'pale')
        for j in [-1,1]:
            course(x,y,w+.39,z+j*(h*.5+.068),.285,.146)
            course(x,y,w+.54,z+j*(h*.5+.176),.343,.072,'pale')
        if rich:
            for j in [-1,1]:
                B(x+j*(w*.5+.21),y+.146,z,.077,.145,h+.414,'stain')
                B(x+j*(w*.5+.28),y+.155,z+h*.5-.028,.108,.221,.41)
    def chimney(x,y,z,r=1):
        B(x,y,z+1.28,1.38*r,.83,2.56,'block')
        for dz in (.24,1.27,2.21,2.53): B(x,y,z+dz,1.56*r,.948,.129)
        for k in (-1,0,1):
            g.post('stain',x+.448*r*k,y,[(z+2.59,.171),(z+3.01,.13),(z+3.07,.165),(z+3.15,.163),(z+3.15,.116),(z+2.92,.112)])
    def roof(x,y,w,d,h,rise):
        # Slate ridges and courses, with individual coped verges.
        for side in (-1,1):
            Y=y+side*d/2
            g.face('slate',(x-w/2,Y,h),(x+w/2,Y,h),(x+w/2,y,h+rise),(x-w/2,y,h+rise))
            for i in range(1,24):
                B(x,y+side*d*(1-i/24)/2,h+rise*i/24,w,.052,.043,'lead')
            X=x+side*w/2
            g.face('ashlar',(X,y-d/2,h-.05),(X,y+d/2,h-.05),(X,y,h+rise))
            for j in (-1,1):
                rod((X,y+j*(d/2+.155),h-.09),(X,y,h+rise+.18),.178)
            B(x,Y,h+.037,w,.21,.14,'lead')
        B(x,y,h+rise+.05,w+.39,.29,.221,'grit')
    def crest(x,y,z,w):
        for k in (-1,1):
            X=x+k*(w/2-.13)
            B(X,y,z+.34,.363,.423,.78)
            B(X,y,z+.76,.452,.48,.133,'grit')
            orb(X,y,z+1.038,.217)
        for dz in [.077,.64]:B(x,y,z+dz,w,.311,.153)
        for i in range(round(w/.385)):
            u=x-w/2+(i+.5)*w/round(w/.385)
            g.post('stone',u,y,[(z+t,r) for t,r in [(.14,.097),(.228,.067),(.304,.105),(.352,.107),(.52,.05),(.59,.117)]],8)
    def leafdoor(x,y,w,h,z=.32):
        B(x,y+.06,z+h/2,w,.17,h,'oak')
        for i in range(-8,9):B(x+i*w/17,y+.15,z+h/2,.021,.03,h,'dark')
        for v in [.21,.5,.79]:
            B(x,y+.17,z+h*v,w,.085,.109,'iron')
            for i in (-6,-3,3,6):B(x+i*w/16,y+.222,z+h*v,.047,.04,.046,'gold')
        for j in [-1,1]:
            B(x+j*w*.492,y+.14,z+h*.5,.135,.23,h,'grit')
            orb(x+j*.17,y+.245,z+1.1,.08)
    # The northern entrance hall. Return wings extend 1.7 m towards the kerb.
    g=section('High Street • five bays')
    B(0,-7.05,5.96,39.96,10.58,12.19,'ashlar')
    band(-1.76,21.92,12.02)
    for sign in (-1,1):
        x=sign*15.39
        B(x,-2.69,5.98,9.18,5.38,12.23,'ashlar')
        band(0,9.18,12.02,x)
        for xx,y,w in [(x,0,5.68),(7.12*sign,-1.76,4.93)]:
            window(xx,y,2.54,w,2.72,5,1,True)
            window(xx,y,8.08,w,5.52,5,3,True)
            for j in (-1,1):
                u=xx+j*(w/2+.59)
                B(u,y+.06,6.1,.38,.24,11.88,'ashlar')
                post(u,y+.17,4.82,6.43,.204)
                for z in [1,3.95,4.55,11.32,11.72]:B(u,y+.22,z,.636,.443,.16)
                B(u,y+.18,12.46,.63,.53,.86)
                orb(u,y+.19,13.06,.29)
            for j in range(-2,3):
                B(xx+j*w/5,y+.121,4.94,w/5-.12,.142,.252,'stain')
                B(xx+j*w/5,y+.2,4.94,w/5-.234,.079,.145)
        for u in [10.93,19.79]:
            for j in range(22):
                B(sign*u,.082,.99+j*.484,.559 if j%2 else .726,.235,.445,'stone' if j%3 else 'grit')
            B(sign*u,.12,12.49,.5,.51,.87);orb(sign*u,.145,13.15,.238)
        for u in [10.25,19.71]:
            Y=-1.44 if u<11 else .38
            rod((u*sign,Y,.12),(u*sign,Y,11.86),.069,'iron')
            for i in range(6):B(sign*u,Y,1+i*1.92,.184,.175,.067,'lead')
        crest(x,.035,12.13,8.89)
        crest(sign*7.39,-1.72,12.13,6.52)
    window(0,-1.756,9.39,5.11,3.34,5,2,True)
    roof(0,-7.026,39.96,10.63,12.09,6.22)
    for sign in (-1,1):
        for u in [11.8,18.01]:chimney(sign*u,-4.04,14.89)
    g.done()
    # Venetian arch, deep soffit, paired side openings and relief panels.
    g=section('North porch • carved screen')
    leafdoor(0,-1.72,3.15,3.82,.468)
    for j in range(3):
        B(0,.04+j*.338,.394-.094*j,8.68+.41*j,1.32,.176,'grit')
    for k in (-1,1):
        window(k*2.95,-1.745,2.31,1.3,2.89,2,1)
        for u in (1.85,3.99):
            x=u*k
            B(x,-.65,2.074,.5,2.071,3.45,'ashlar')
            B(x,.414,.77,.84,.8,.68,'grit')
            post(x,.565,1.11,2.72,.314,'pale')
            for h in [1.08,3.72,3.95]:B(x,.51,h,.91,.871,.132)
        B(2.98*k,-.481,4.726,2.516,2.271,1.683,'ashlar')
        B(2.97*k,.738,4.04,2.7,.413,.176,'stone')
        for r,m in ((.56,'grit'),(.46,'pale'),(.345,'stone')):
            rod((2.95*k,.636,4.85),(2.95*k,.857-r/4,4.85),r,m,20)
        for i in range(10):
            a=i*tau/10;orb(2.95*k+.32*cos(a),.822,4.85+.32*sin(a),.097)
    archive(0,-1.69,3.8,1.62,.52,2.21,'grit')
    for y,w,r,m in [(.51,.311,1.644,'stone'),(.74,.096,1.619,'pale'),(.77,.097,1.898,'pale')]:
        archive(0,y,3.8,r,w,.165,m)
    B(0,-.58,5.83,8.44,2.28,.661,'ashlar')
    for z,w,h,m in [(5.67,8.74,.15,'stone'),(6.04,8.98,.166,'pale'),(6.23,8.62,.191,'grit'),(7.43,8.91,.199,'stone'),(7.58,9.24,.124,'pale')]:
        B(0,-.38,z,w,2.63,h,m)
    B(0,-.54,6.823,8.45,2.48,1.04,'ashlar')
    from examination_relief import examinations
    examinations(g)

    crest(0,-1.67,12.16,7.24)
    g.done()
    g=section('Lead cupola and lantern',0,-6.97)
    g.post('lead',0,0,[(17.18,1.413),(18.55,1.357),(18.72,1.594),(18.924,1.306)],8)
    for j in range(8):
        a=tau*j/8;post(1.14*cos(a),1.14*sin(a),18.81,1.49,.131,'lead')
    g.post('lead',0,0,[(20.06,1.227),(20.32,1.514),(20.48,1.23),(20.765,1.15),(21.027,.872),(21.42,.314),(21.75,.159),(21.83,.243),(22.93,.031)],16)
    orb(0,0,21.67,.144);g.done()
    # The observation rooms of the writing schools look into the court.
    for tag,x,y,a,w in [('North range',2.36,-18.22,pi,56.75),('South range',-3.25,-61.53,0,68.32),('West range',-20.46,-39.95,-pi/2,32.0)]:
        g=section(tag,x,y,a)
        B(0,0,6.4,w,11.99,13.037,'ashlar')
        roof(0,0,w+.25,12.04,12.93,6.88)
        for j in (-1,1):
            chimney(j*(w/2-1.91),-3.2,16.76)
        g.done()
        for side in (-1,1):
            g=section(tag+' • '+('court' if side==1 else 'outer'),x,y,a+(pi if side==-1 else 0))
            band(6,w,12.91)
            count=round(w/5.27)
            for i in range(count):
                u=-w/2+w*(i+.5)/count
                if tag=='West range' and abs(u)<4.8:continue
                if tag=='North range' and side<0 and abs(u-2.36)<18:continue
                window(u,6,2.56,3.16,2.34,4,1)
                window(u,6,8.644,3.62,5.91,4,3,True)
                v=u+w/count*.5
                B(v,6.12,6.48,.485,.47,12.95,'ashlar')
                for z in [4.35,5.13,11.9,12.84]:B(v,6.176,z,.78,.57,.213)
                if i%2==0:orb(v,6.15,13.66,.285)
            g.done()
    for tag,X,Y,w in [('East gable N',30.78,-18.22,12.06),('East gable S',30.94,-61.53,11.94)]:
        g=section(tag,X,Y,-pi/2)
        band(0,w,12.9)
        window(0,.048,8.573,6.67,5.91,6,3,True)
        window(0,.048,2.62,6.34,2.39,6,1)
        window(0,.06,14.65,2.26,2.07,3,1)
        for j in (-1,1):
            B(j*5.34,.16,6.61,.667,.633,13.19,'ashlar')
            for k in [4.65,11.82,12.93]:B(j*5.34,.266,k,.87,.732,.24)
            post(j*5.34,.16,13.2,1.337,.263)
            orb(j*5.34,.16,14.7,.26)
        orb(0,0,20.12,.28);g.done()
    g=section('East front • court clock',-11.64,-39.905,-pi/2)
    B(0,-1.42,7.29,9.216,3.09,14.71,'ashlar')
    for i in (-1,1):
        rod((i*4.63,.231,14.45),(0,.231,19.1),.174)
        for u in (2.36,4.23):
            B(i*u,.1,6.86,.7,.51,13.16)
            post(i*u,.457,.61,4.23,.384)
            post(i*u,.436,5.1,7.39,.29)
            B(i*u,.319,12.7,1.01,.957,.36)
            orb(i*u,.45,14.86,.306)
    g.face('ashlar',(-4.6,.161,14.52),(0,.161,19.12),(4.6,.161,14.52))
    roof(0,-2.04,9.2,4.29,14.64,2.13)
    for z in [4.83,5.07,12.99,14.49]:B(0,.298,z,9.82,.83,.236)
    window(0,.137,8.8,3.47,6.01,4,3,True);leafdoor(0,.143,3.29,3.99)
    archive(0,.37,3.11,1.559,.235,.18)
    for r,y,m in [(1.61,.37,'stone'),(1.432,.473,'gold'),(1.35,.526,'dark')]:
        rod((0,.143,15.79),(0,y,15.79),r,m,48)
    for i in range(60):
        a=i*tau/60;t=1.12 if i%5==0 else 1.24
        rod((1.31*sin(a),.546,15.79+1.31*cos(a)),(t*sin(a),.546,15.79+t*cos(a)),.028 if i%5==0 else .011,'gold')
    for t,l in [(-1.18,.743),(.954,1.019)]:rod((0,.574,15.79),(sin(t)*l,.574,15.79+cos(t)*l),.037,'gold')
    g.done()
    # Low court walls and free-standing entrance screen. Positive y to Merton Street.
    g=section('Merton Street • open ironwork',31,-39.92,-pi/2)
    for side in (-1,1):
        for i in range(3):
            x=side*(2.56+6.37*i)
            B(x,0,1.687,.846,.874,3.24,'ashlar')
            for z,w,h in [(.34,1.03,.454),(.777,.97,.184),(2.818,.931,.217),(3.204,1.119,.147),(3.37,.96,.167)]:
                B(x,0,z,w,w,h)
            post(x,0,3.42,.56,.28)
            orb(x,0,4.12,.329)
        B(side*8.93,0,.387,12.79,.55,.562,'grit')
        B(side*8.93,0,.702,12.8,.658,.142)
        for z in [.884,2.297,2.499]:B(side*8.93,0,z,12.77,.086,.083,'iron')
        for i in range(67):
            x=side*(2.7+i*.1886)
            rod((x,0,.726),(x,0,2.655),.023,'iron')
            g.rod('iron',(x,0,2.59),(x,0,2.826),.062,.001,6)
            if i%3==0:orb(x,0,2.37,.056)
        for i in range(13):
            x=side*2.166;y=-i*.169
            rod((x,y,.167),(x,y,2.96+.38*i/12),.025,'iron')
        for z in [.29,1.09,2.8]:
            rod((side*2.17,0,z),(side*2.17,-2.17,z+(.388 if z>2 else 0)),.051,'iron')
    g.done()
    g=section('Quadrangle • walks')
    for i in range(56):
        x=-14.4+(i+.5)*.969
        B(x,-39.98,.028,.971,31.82,.117,'grit')
        if x>31.2:continue
        for j in (-1,1):
            B(x,-39.98+j*12.939,.085,.96,5.909,.081,'walk')
            B(x,-39.98+j*9.978,.129,.959,.141,.112)
            if -9.76<x<24.45:
                B(x,-39.98+j*6.012,.107,.971,7.86,.123,'grass')
                B(x,-39.98+j*2.064,.116,.959,.151,.119)
        B(x,-39.98,.062,.964,4.04,.068,'asphalt')
    for j in (-1,1):
        for k in range(16):
            Y=-39.98+j*(2.14+k*.49)
            for x in [-9.57,24.41]: B(x,Y,.106,.163,.485,.176)
    g.done()
    # The adjoining former hotel is a separate three-gabled corner.
    g=section('Ruskin • separate corner',30.23,0)
    B(0,-5.71,5.7,20.38,11.41,11.595,'limestone')
    band(0,20.47,11.41)
    roof(0,-5.7,20.49,11.38,11.48,3.89)
    for k in (-1,0,1):
        x=6.803*k
        g.face('limestone',(x-3.411,.027,11.07),(x+3.411,.027,11.07),(x,.027,15.318))
        for j in (-1,1):
            rod((x+j*3.41,.144,11.14),(x,.144,15.43),.14)
            g.face('slate',(x+j*3.41,0,11.19),(x,0,15.34),(x,-5.75,15.34),(x+j*3.41,-5.71,11.197))
        window(x,.044,12.475,2.17,1.695,3,1)
        for z in (2.51,6.32,9.41):
            if z==2.51 and k==0:leafdoor(x,0,2.41,3.78)
            else:window(x,.023,z,4.19,2.38,4,1)
        orb(x,.09,15.53,.197)
    g.done()
    g=section('Ruskin • Merton return',40.45,-5.71,-pi/2)
    band(0,11.37,11.41)
    for i in (-1,0,1):
        for z in (2.54,6.17,9.52):window(3.52*i,.025,z,2.209,2.19,3,1)
    window(0,.118,12.91,2.074,1.82,3,1)
    g.done()
