# SPDX-License-Identifier: GPL-3.0-or-later
"""Limestone carving for the 1637 portal of St Mary the Virgin.

Independent study of a crowned mother and a clothed child with an orb.
The two urns and foliate bosses are procedural inventions from niches.py.
"""
from math import cos, sin, pi, tau, exp
from mathutils import Vector as V, Euler


def interp(path,t):
    u=min(len(path)-1.00001,t*(len(path)-1))
    i=int(u)
    a,b,c,d=path[max(i-1,0)],path[i],path[i+1],path[min(i+2,len(path)-1)]
    t=u-i
    return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))


class Carve:
    """Local frame. Negative y faces the High."""
    def __init__(self,g,frame):
        self.g=g
        self.frame=frame

    def at(self,p,scale,rx=0,ry=0,rz=0):
        R=Euler((rx,ry,rz)).to_matrix()
        p=V(p)
        return Carve(self.g,lambda q:self.frame(p+(R@V(q))*scale))

    def surface(self,rows,material='stone',closed=True,caps=False,reverse=False):
        n=len(rows[0])
        faces=[]
        for k in range(0,n*(len(rows)-1),n):
            for j in range(n if closed else n-1):
                a,b=k+j,k+(j+1)%n
                faces.append((a,b,b+n,a+n))
        if caps:
            faces.extend([tuple(reversed(range(n))),tuple(range(n*(len(rows)-1),n*len(rows)))])
        if reverse:faces=[f[::-1] for f in faces]
        self.g.mesh(material,[tuple(self.frame(p)) for row in rows for p in row],faces,True)

    def lathe(self,rings,n=20,m='stone',fold=None):
        rows=[]
        for z,x,y,w,d in rings:
            row=[]
            for i in range(n):
                a=tau*i/n
                r=fold(a,z) if fold else 1
                row.append((x+r*w*sin(a),y-r*d*cos(a),z))
            rows.append(row)
        self.surface(rows,m,caps=True)

    def bead(self,p,w,d,h,m='stone',n=10):
        x,y,z=p
        self.lathe([(z+h*sin(a),x,y,w*cos(a),d*cos(a)) for a in
                    [-1.52,-1,-.48,0,.48,1,1.52]],n,m)

    def cord(self,path,r,m='stone',n=7,res=3):
        values=[V(p) for p in path]
        N=(len(path)-1)*res
        if isinstance(r,(int,float)):r=[r]*len(path)
        prev=None
        rows=[]
        for i in range(N+1):
            t=i/N
            c=interp(values,t)
            tangent=(interp(values,min(1,t+.003))-interp(values,max(0,t-.003))).normalized()
            if prev is None:u=tangent.orthogonal().normalized()
            else:u=(prev-tangent*prev.dot(tangent)).normalized()
            prev=u
            v=tangent.cross(u)
            radius=max(.0002,interp(r,t))
            rows.append([c+(u*cos(j*tau/n)+v*sin(j*tau/n))*radius for j in range(n)])
        self.surface(rows,m,caps=True)


def head(c,young=False,detail=True):
    """Unit is the face radius. Recesses below the brows and around lips."""
    def contours(a,z):
        f=max(cos(a),0)
        x=sin(a)
        return 1+f*(.065*exp(-((z+.23)/.29)**2)-
                     .12*exp(-((z-.08)/.17)**2)*exp(-((abs(x)-.38)/.25)**2))
    cheek=.066 if young else 0
    c.lathe([(-1.11,0,-.385,.12,.27),(-1.05,0,-.298,.387,.49),
             (-.84,0,-.171,.616+cheek,.701),(-.56,0,-.061,.77+cheek,.828),
             (-.31,0,0,.87+cheek,.96),(-.13,0,.035,.90+cheek*.37,.974),
             (.065,0,.077,.912,1.03),(.195,0,.079,.94,1.109),
             (.38,0,.075,.966,1.101),(.67,0,.106,.971,1.03),
             (.936,0,.123,.82,.873),(1.143,0,.12,.534,.556),
             (1.205,0,.12,.21,.225)],28 if detail else 16,'pale',contours)
    nose=.736 if young else 1
    c.lathe([(-.41*nose,0,-1.023,.056,.059),(-.35*nose,0,-1.082,.158,.136),
             (-.27*nose,0,-1.114,.125,.164),(.006,0,-1.011,.082,.106),
             (.27,0,-.961,.172,.103)],10,'pale')
    for s in (-1,1):
        c.bead((s*.129,-1.032,-.346*nose),.074,.107,.059,'pale',8)
        c.bead((s*.873,-.012,-.113),.134,.213,.308,'pale',8)
        c.bead((s*.374,-.833,.051),.214,.088,.114,'pale')
        c.cord([(s*x,y,z) for x,y,z in [(.135,-.96,.034),(.304,-.936,.111),
                (.462,-.87,.132),(.648,-.688,.066)]],[.018,.054,.046,.022],'stone')
        c.cord([(s*x,y,z) for x,y,z in [(.094,-1.018,.296),(.314,-1.002,.336),
                (.50,-.896,.319),(.744,-.647,.20)]],[.042,.056,.055,.023],'pale')
        if detail:
            c.cord([(s*.171,-.954,.012),(s*.369,-.919,-.03),(s*.606,-.752,.037)],
                   [.022,.042,.019],'pale')
            c.bead((s*.362,-.922,.049),.051,.022,.066,'stone',8)
    lip=.072 if young else 0.
    c.cord([(-.285,-.858,-.531+lip),(-.112,-.938,-.552+lip),(0,-.936,-.578+lip),
            (.112,-.938,-.552+lip),(.285,-.858,-.531+lip)],
           [.016,.047,.035,.047,.016],'pale')
    c.cord([(-.265,-.871,-.578+lip),(0,-.921,-.641+lip),(.265,-.871,-.578+lip)],
           [.014,.056,.014],'pale')
    # Hair parted into locks, following the brow, or short curls.
    if young:
        c.bead((0,.173,.676),1.03,1.136,.773,'stone',14)
        for i in range(15):
            a=tau*i/15
            z=.496+.094*cos(i*2.6)+.152*cos(a)
            c.bead((.88*sin(a),.069-.984*cos(a),z),.231,.217,.251,'stone',8)
    else:
        for s in (-1,1):
            for j in range(3):
                c.cord([(s*x,y+j*.157,z-j*.16) for x,y,z in
                        [(0,-.89,.863),(.06+.04*j,-.983,.812),(.48,-.884,.678),
                         (.844,-.593,.315),(.966,-.473,-.325),(1.084,-.49,-1.091),
                         (.932,-.685,-1.51)]],[.049,.122,.119,.14,.162,.179,.091])


def coronet(c):
    c.lathe([(.68,0,.073,1.06,1.16),(.738,0,.073,1.152,1.24),
             (.828,0,.073,1.093,1.155),(1.063,0,.073,1.142,1.206),
             (1.143,0,.073,1.216,1.293),(1.18,0,.073,1.17,1.246)],32)
    for i in range(10):
        a=tau*i/10
        p=c.at((1.099*sin(a),.073-1.169*cos(a),1.07),1,rz=a)
        p.bead((0,0,-.126),.118,.102,.123,'pale',8)
        if i%2:
            p.bead((0,0,.226),.119,.107,.148,'stone',8)
        else:
            for side in (-1,1):
                p.cord([(0,0,.046),(.154*side,-.049,.297),(.263*side,-.106,.363),
                        (.31*side,-.133,.26)],[.095,.074,.108,.026],'stone',6)
            p.lathe([(.104,0,0,.082,.068),(.368,0,-.052,.134,.121),
                     (.605,0,-.129,.016,.021)],8,'pale')


def hem(c):
    def folds(a,z):
        t=a+.24*z+.093*sin(a*3+7*z)
        r=sin(12*t)+.46*sin(17*t-.55)+.32*cos(24*t)
        return 1+(.101-.078*z)*r
    c.lathe([(.027,0,.005,.173,.138),(.044,0,0,.187,.143),(.065,0,0,.179,.138),
             (.104,-.003,0,.167,.127),(.176,-.009,.011,.159,.125),
             (.247,-.012,.01,.144,.128),(.327,-.014,.008,.14,.117),
             (.402,-.012,0,.136,.117),(.485,-.011,.001,.128,.104),
             (.563,-.012,.006,.098,.081),(.627,-.009,.002,.105,.097),
             (.696,-.02,-.001,.125,.107),(.728,-.022,.002,.135,.098),
             (.755,-.027,.006,.135,.089),(.788,-.03,.009,.063,.056),
             (.806,-.028,-.003,.049,.041)],68,'stone',folds)
    c.cord([(-.028,.004,.761),(-.024,-.008,.831),(-.02,-.014,.873)],
           [.067,.046,.062],'pale',12)
    for side in (-1,1):
        p=c.at((side*.074,-.109,.041),1,rz=.186*side)
        p.bead((0,0,0),.032,.064,.018,'stone',12)
        c.cord([(side*.099,-.023,.765),(.134*side,-.069,.546),
                (.154*side,-.059,.364),(.151*side,-.085,.159),
                (.18*side,-.071,.056)],[.027,.039,.031,.037,.015])


def fingers(c,p,side=1):
    q=c.at(p,1)
    q.bead((0,0,0),.039,.019,.024,'pale')
    for j in range(4):
        z=(j-1.5)*.011
        q.cord([(0,-.011,z),(side*.021,-.016,z+.003),
                (side*(.046-abs(j-1.6)*.005),.012,z+.012)],
               [.008,.007,.005],'pale',6)
    q.cord([(-side*.017,-.006,.006),(-side*.011,-.018,.031),
            (side*.015,-.009,.042)],[.015,.01,.007],'pale')


def mantle(c):
    """Continuous folded stone mantle with a double selvage."""
    upper=[(-.13,.024,.626),(-.161,-.086,.564),(-.11,-.138,.441),
           (-.014,-.145,.383),(.091,-.154,.428),(.164,-.112,.548),(.15,-.011,.62)]
    lower=[(-.117,.051,.413),(-.181,-.089,.265),(-.102,-.114,.126),
           (-.024,-.134,.178),(.078,-.102,.31),(.14,-.07,.427),(.155,-.019,.499)]
    rows=[]
    for i in range(46):
        t=i/45
        path=[V(p).lerp(V(q),t) for p,q in zip(upper,lower)]
        row=[]
        for j in range(41):
            u=j/40
            p=interp(path,u)
            a=9*pi*t+1.31*sin(8*u+3*t)+.76*sin(5*t-10*u)
            ridge=(sin(a)+.24*sin(2*a)+.25*cos(11*u+1.33))
            p.y-=.015*ridge+.031
            p.z+=.005*sin(a)
            row.append(p)
        rows.append(row)
    back=[[p+V((-.162*p.x,.042,0)) for p in row] for row in rows]
    c.surface(rows,closed=False,reverse=True)
    c.surface(back,closed=False)
    for i in (0,-1):
        c.surface([rows[i],back[i]],closed=False,reverse=i==0)
        c.surface([[r[i] for r in rows],[r[i] for r in back]],closed=False,reverse=i==-1)
    for i in (0,2,-1):
        c.cord(rows[i],.008 if i==0 else .004,'pale',6,1)


def madonna(c):
    hem(c)
    face=c.at((-.029,-.03,.871),.061,.139,.126,.224)
    head(face)
    # Veil fans from behind the crown onto the shoulders.
    for side in (-1,1):
        for k in range(5):
            a=.28*k
            face.cord([(side*.841*cos(a),sin(a),.95),
                       (side*1.101*cos(a),1.176*sin(a)-.118,.49),
                       (side*1.214*cos(a),1.183*sin(a)-.177,-.714),
                       (side*1.58*cos(a),1.294*sin(a)-.159,-1.425),
                       (side*2.196*cos(a),1.502*sin(a)-.149,-2.342)],
                      [.214,.234,.252,.328,.515],'stone',8)
    coronet(face)
    for j in range(2):
        c.cord([(-.123,.019,.774),(-.095,-.059,.757),(-.028,-.111,.71-j*.011),
                (.048,-.081,.741),(.092,-.031,.769)],.007,'pale')
    c.bead((-.029,-.116,.716),.018,.011,.02,'pale')
    mantle(c)
    for k in range(3):
        c.cord([(-.102,-.026,.746),(-.161-.014*k,-.051,.666),
                (-.173-.009*k,-.09,.539),(-.136,-.166,.576+.007*k)],
               [.055,.043,.043,.029])
        c.cord([(.08,-.015,.744),(.156+.013*k,-.031,.648),
                (.193+.007*k,-.109,.503),(.165,-.192,.501),
                (.131,-.21,.507)],[.054,.039,.04,.033,.025])
    # Infant seated in the crook of Mary's left arm. A long tunic and sash.
    child=c.at((.122,-.138,.703),1,rx=.06,ry=.055,rz=-.198)
    child.cord([(0,-.017,-.018),(0,-.024,.023)],[.031,.026],'pale')
    head(child.at((.003,-.033,.063),.05,.05,-.074,-.084),True)
    child.lathe([(-.193,-.042,-.081,.088,.068),(-.17,-.038,-.078,.086,.071),
                 (-.109,-.018,-.053,.084,.063),(-.072,-.004,-.034,.061,.053),
                 (-.026,0,-.022,.071,.054),(.004,0,-.018,.051,.048)],32,
                'stone',lambda a,z:1+.121*sin(9*a+12*z))
    for j in range(2):
        x=-.076+.066*j
        child.cord([(x,-.091,-.171),(x-.02,-.108,-.207),
                    (x-.026,-.127,-.217)],[.019,.017,.011],'pale',8)
        child.bead((x-.03,-.135,-.218),.018,.026,.012,'pale')
    for k in range(-2,3):
        child.cord([(-.042+.037*k,-.148+.008*k*k,-.188),
                    (-.031+.032*k,-.127+.007*k*k,-.142),
                    (-.004+.021*k,-.083+.004*k*k,-.079)],
                   [.009,.007,.004],'stone')
    for j in range(3):
        child.cord([(-.056,-.058,-.073+j*.006),(-.004,-.09,-.079+j*.006),
                    (.061,-.053,-.068+j*.006)],.006,'pale')
    child.cord([(-.051,-.024,-.022),(-.087,-.057,-.059),(-.099,-.106,-.015)],
               [.031,.023,.019])
    child.bead((-.097,-.109,.001),.014,.012,.021,'pale')
    for j in range(4):
        child.cord([(-.107+j*.007,-.111,.008),(-.108+j*.007,-.115,.014),
                    (-.108+j*.008,-.116,.035 if j<2 else .016)],
                   [.005,.004,.003],'pale',5)
    child.cord([(.054,-.029,-.025),(.083,-.061,-.087),(.063,-.111,-.081)],
               [.033,.025,.016])
    child.bead((.062,-.113,-.079),.026,.023,.014,'pale')
    child.bead((.058,-.117,-.044),.036,.036,.036,'stone',16)
    child.cord([(.058,-.117,-.011),(.058,-.117,.019)],.004,'pale')
    child.cord([(.047,-.117,.009),(.069,-.117,.009)],.0039,'pale')
    child.cord([(.058+.036*sin(t*tau/20),-.117+.036*cos(t*tau/20),-.044) for t in range(21)],
               .003,'pale',5,1)
    fingers(c,(.109,-.222,.493),-1)
    # A short lily stem, held in the opposite hand.
    c.cord([(-.132,-.179,.476),(-.133,-.192,.619),(-.166,-.148,.794)],.007)
    for side in (-1,1):
        c.cord([(-.138,-.189,.639),(-.151+side*.023,-.185,.691),
                (-.15+side*.052,-.17,.733)],[.008,.015,.001],'stone',7)
    for k in range(6):
        a=k*tau/6
        c.cord([(-.16,-.15,.766),(-.164+.019*cos(a),-.15+.016*sin(a),.804),
                (-.164+.034*cos(a),-.15+.031*sin(a),.828+.012*(k%2))],
               [.011,.012,.004],'pale',7)
    fingers(c,(-.149,-.191,.585))


def portal(f):
    """High Street side. Keep all parts in the porch's common grade frame."""
    c=Carve(f.g,lambda p:f.p(*p))
    from niches import church
    for side in (-1,1):
        f.g.part('Porch • Wheat and rosettes '+('west' if side<0 else 'east'))
        church(f,side)
        f.g.part('Porch • Carved scrolls')
        for level in (5.948,7.044):
            u=.765*side
            for i in range(5):
                dx=.113*sin((i-2)*.614)
                c.cord([(u+dx,-1.388,level),(u+dx*1.25,-1.454,level+.078),
                        (u+dx*1.51,-1.455,level+.122)],[.036,.044,.015])
        # Coiled ends to the broken pediment, each cut as one stone roll.
        vine=[]
        for j in range(27):
            a=1.09+j*.292
            r=.432-.0146*j
            vine.append((side*(1.304+r*cos(a)),-1.849+.064*j/26,6.272+r*sin(a)))
        c.cord(vine,[.081-.0013*j for j in range(27)],'stone',8,2)
        for i in range(7):
            a=i*pi/3.5
            c.cord([(side*1.276,-1.879,6.301),
                    (side*1.276+cos(a)*.088,-1.914,6.301+sin(a)*.088),
                    (side*1.276+cos(a)*.134,-1.872,6.301+sin(a)*.134)],
                   [.017,.041,.014],'pale')
        c.bead((side*1.276,-1.918,6.301),.056,.051,.054)

    f.g.part('Porch • Madonna and scalloped shell')
    # Scalloped shell hood behind the crown. Quarter-round ribs spring
    # from a central boss and fan outward across the dark archivolt.
    for i in range(15):
        a=(i+.5)*pi/15
        p=[(.596*t*cos(a),-1.288-.128*t*t,7.113+.556*t*sin(a))
           for t in (.08,.23,.52,.818,.963,1)]
        c.cord(p,[.009,.021,.043,.058,.068,.025],'stone',8,2)
    # The bracket reaches out beyond the existing straight sill.
    p=c.at((0,-1.618,5.974),1)
    p.lathe([(-.554,0,0,.081,.101),(-.432,0,0,.168,.216),
             (-.26,0,0,.29,.323),(-.208,0,0,.305,.35),
             (-.127,0,0,.372,.389),(-.076,0,0,.427,.427),
             (-.041,0,0,.375,.377),(0,0,0,.39,.39)],10)
    for j in range(7):
        a=(j-3)*.483
        p.cord([(sin(a)*r,-cos(a)*r,z) for r,z in
                [(.127,-.488),(.216,-.388),(.321,-.282),(.369,-.178)]],
               [.022,.042,.039,.025],'pale')
    p.bead((0,0,-.557),.087,.087,.088,'pale')
    madonna(p.at((-.009,.019,-.04),1.676))
