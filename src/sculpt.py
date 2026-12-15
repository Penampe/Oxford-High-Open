# SPDX-License-Identifier: GPL-3.0-or-later
"""Architectural statuary. Carved units face local -Y; height is measured in heads
on a normalized plinth. All surfaces are constructed in place, without scans."""
from math import sin,cos,pi,tau,exp,sqrt
from mathutils import Vector as V

def bell(x):return exp(-x*x)
def pair(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))

def curve(points,k=4):
    """Interpolating section or centre line, clamped end tangents."""
    pts=[points[0],*points,points[-1]]
    result=[]
    for i in range(1,len(pts)-2):
        a,b,c,d=pts[i-1:i+3]
        for j in range(k):
            t=j/k
            result.append(tuple(y+.5*t*((z-x)+t*(2*x-5*y+4*z-w+t*(3*y-3*z+w-x))) for x,y,z,w in zip(a,b,c,d)))
    result.append(points[-1])
    return result

class Carver:
    def __init__(self,g,transform):
        self.g,self.world=g,transform
    def sub(self,fn):
        return Carver(self.g,lambda p:self.world(fn(p)))
    def skin(self,rows,m='carve',loop=True,cap=True,smooth=True,reverse=False):
        n=len(rows[0]);last=(len(rows)-1)*n
        v=[self.world(p) for r in rows for p in r]
        faces=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for i in range(0,last,n) for j in range(n if loop else n-1)]
        if loop and cap:faces.extend([tuple(range(n-1,-1,-1)),tuple(range(last,last+n))])
        if reverse:faces=[tuple(reversed(f)) for f in faces]
        self.g.mesh(m,v,faces,smooth)
    def loft(self,profile,n=24,m='carve',rip=None):
        rows=[]
        for z,w,d,x,y in profile:
            ring=[]
            for j in range(n):
                a=tau*j/n
                t=1+(rip(a,z) if rip else 0)
                ring.append((x+w*cos(a)*t,y+d*sin(a)*t,z))
            rows.append(ring)
        self.skin(rows,m)
    def bead(self,p,r,m='carve',n=10):
        x,y,z=p
        a,b,c=r if isinstance(r,tuple) else (r,r,r)
        self.loft([(z+c*sin(q),a*cos(q),b*cos(q),x,y) for q in [pi*(i/(n//2)-.5)*.981 for i in range(n//2+1)]],n,m)
    def sweep(self,path,r,m='carve',n=8,k=3):
        if not isinstance(r,(list,tuple)):r=[r]*len(path)
        data=curve([(*p,d) for p,d in zip(path,r)],k)
        pts=[V(a[:3]) for a in data]
        rings=[];u=None
        for i,(p,section) in enumerate(zip(pts,data)):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            if t.length<.8:continue
            u=u-t*t.dot(u) if u is not None else t.orthogonal()
            if u.length<.001:u=t.orthogonal()
            u.normalize()
            b=t.cross(u)
            rings.append([tuple(p+(cos(tau*j/n)*u+sin(tau*j/n)*b)*max(.0001,section[3])) for j in range(n)])
        if len(rings)>1:self.skin(rings,m)
    def torc(self,x,y,z,w,d,r,m='carve',n=32):
        path=[(x+w*cos(i*tau/n),y+d*sin(i*tau/n),z) for i in range(n+1)]
        self.sweep(path,r,m,8,1)
    def face(self,man=False,crown=True,beard=False,fine=True):
        """Head from throat to circlet. Local unit = face width."""
        b,t=self.bead,self.sweep
        self.loft([(-1.17,.42,.33,0,.08),(-.65,.32,.33,0,.11),(-.18,.35,.36,0,.09)],26)
        shape=[(-.68,.108,.152,0,-.276),(-.624,.247,.318,0,-.194),
               (-.484,.356 if not man else .398,.421,0,-.081),
               (-.346,.406,.472,0,-.022),(-.15,.463,.509,0,.016),(.015,.492,.515,0,.035),
               (.144,.481,.505,0,.041),(.316,.489,.535,0,.049),(.553,.443,.482,0,.083),
               (.713,.351,.367,0,.082),(.809,.202,.237,0,.095),(.831,.036,.042,0,.099)]
        rows=[]
        for z,w,d,_,y in curve(shape,4 if fine else 2):
            row=[]
            for j in range(60 if fine else 36):
                a=tau*j/(60 if fine else 36)
                x=w*cos(a);u=abs(x)
                socket=bell((u-.201)/.134)*((.11 if man else .087)*bell((z-.053)/.112)-.032*bell((z-.194)/.087))
                cheek=-.063*bell((u-.285)/.134)*bell((z+.119)/.14)
                muzzle=-.055*bell(x/.2)*bell((z+.352)/.173)
                chin=-.045*bell(x/.182)*bell((z+.565)/.096)
                row.append((x,y+d*sin(a)+max(0,-sin(a))**2*(socket+cheek+muzzle+chin),z))
            rows.append(row)
        self.skin(rows)
        self.loft(curve([(-.255,.033,.036,0,-.526),(-.219,.074,.095,0,-.553),
                         (-.152,.08,.133,0,-.544),(-.05,.061,.098,0,-.504),
                         (.115,.059,.062,0,-.459),(.215,.088,.036,0,-.443)],3),16)
        for s in [-1,1]:
            b((s*.08,-.538,-.209),(.055,.06,.045),n=12)
            b((s*.069,-.583,-.235),(.027,.012,.011),'recess')
            b((s*.477,.023,-.036),(.079,.069,.159))
            b((s*.194,-.38,.037),(.133,.072,.056),n=16)
            t([(s*.07,-.464,.033),(s*.179,-.46,.096),(s*.271,-.415,.084),(s*.345,-.352,.042)],[.008,.027,.024,.009])
            t([(s*.076,-.461,.024),(s*.178,-.446,-.003),(s*.261,-.409,-.005),(s*.345,-.352,.042)],[.005,.014,.015,.004])
            t([(s*.072,-.473,.145),(s*.165,-.466,.181),(s*.282,-.401,.195),(s*.402,-.272,.125)],[.018,.04,.034,.006] if man else [.012,.024,.022,.004])
            if fine:
                b((s*.19,-.452,.044),(.025,.008,.029),'recess',12)
                t([(s*.034,-.555,-.243),(s*.036,-.555,-.29),(s*.051,-.541,-.326)],[.008,.014,.007])
                if man:t([(s*.112,-.517,-.202),(s*.177,-.496,-.258),(s*.231,-.445,-.379)],[.011,.015,.004])
        t([(-.172,-.496,-.36),(-.06,-.549,-.337),(0,-.557,-.348),(.054,-.549,-.337),(.17,-.495,-.354)],[.005,.026,.023,.026,.004])
        t([(-.158,-.495,-.362),(0,-.549,-.385),(.153,-.493,-.36)],[.004,.029,.004])
        t([(-.15,-.502,-.36),(0,-.571,-.365),(.15,-.5,-.36)],[.003,.006,.003],'recess',6)
        if beard:
            for s in [-1,1]:
                t([(0,-.572,-.293),(s*.104,-.574,-.301),(s*.208,-.52,-.383),(s*.265,-.441,-.352)],[.025,.049,.029,.004])
            for i in range(-3,4):
                u=.068*i
                t([(u,-.49+.024*abs(i),-.435),(u*.95,-.501,-.61),(.12*u,-.437,-.924+.053*abs(i))],[.036,.059,.016])
        # A deeply undercut hairline, locks part over the brow and turn
        # away from it. The upper courses return round the back of the skull.
        b((0,.259,.19),(.539,.479,.689),n=20)
        for s in [-1,1]:
            for j in range(4):
                t([(s*.029,-.427+.09*j,.47+.079*j),(s*.282,-.37+.062*j,.445+.074*j),
                   (s*.471,-.226+.07*j,.296+.033*j),(s*.517,.131+.11*j,.09)],[.076,.107,.125,.135],n=10)
            for j in range(5 if fine else 3):
                end=(1.39 if man else .85)+.21*sin(7*j+s)
                pts=[]
                for i in range(21):
                    u=i/20;a=4.7*pi*u+j*.42
                    pts.append((s*(.475+.068*cos(a)+.093*u+.061*sin(j*1.62)),j*.146-.173+.077*sin(a)+.095*u,.29-end*u))
                t(pts,[.135-.044*(i/20)**2 for i in range(21)],n=9,k=1)
                if fine:t([(x+s*.053,y-.07,z+.019) for x,y,z in pts],.021,'carve',6,1)
        if crown:
            self.loft([(.493,.535,.571,0,.014),(.586,.565,.59,0,.014),(.695,.551,.597,0,.014),(.728,.579,.609,0,.014)],36)
            for z in [.511,.71]:self.torc(0,.014,z,.548,.601,.032)
            for i in range(12):
                a=tau*i/12
                x,y=.556*sin(a),-.594*cos(a)
                b((x,y,.615),(.051,.054,.057))
                b((x*1.04,y*1.04,.792),(.076,.069,.102))
                if i%2==0:
                    for q in (-1,1):b((x*1.04+q*.091*cos(a),y*1.04+q*.091*sin(a),.829),.056)
                    b((x*1.04,y*1.04,.928),(.048,.057,.101))
            for i in range(4):
                a=tau*i/4
                t([(.52*sin(a),-.55*cos(a),.732),(.423*sin(a),-.449*cos(a),.964),(0,0,1.052)],.039)
            b((0,0,1.098),.085)
            t([(0,0,1.16),(0,0,1.325)],.024)
            t([(-.078,0,1.259),(.078,0,1.259)],.024)

def hand(c,p,s,flex):
    x,y,z=p
    c.bead(p,(.021,.021,.027),n=12)
    for j in range(4):
        d=(j-1.5)*.0091
        h=.036-.004*abs(j-1)
        c.sweep([(x+s*d,y-.006,z),(x+s*d,y-.018,z+.017*flex),(x+s*d*.96,y-.022,z+h*flex),
                 (x+s*d*.83,y-.014,z+(h+.004)*flex)],[.0056,.0059,.0051,.0025],n=7,k=2)
    c.sweep([(x-s*.013,y,z-.008*flex),(x-s*.024,y-.019,z+.006*flex),(x-s*.014,y-.025,z+.016*flex)],[.011,.009,.006])

def regalia(c,who,fine=True):
    """Human modelling dimensions are fractions of the height of the figure."""
    man=who in ('charles1','charles2','james','danby')
    rial=who in ('caroline','mary','anne','james')
    turn={'anne':.16,'mary':-.19,'caroline':-.055,'charles1':-.26,'charles2':.27,'james':.19,'danby':-.09}.get(who,.08)
    bend=.11 if who in ('anne','charles1','caroline') else .043
    def head(p):
        x,y,z=p; y,z=y*cos(bend)-z*sin(bend),y*sin(bend)+z*cos(bend)
        x*=dict(anne=1.105,mary=.93,caroline=1.025,charles2=1.065).get(who,1)
        if who=='mary':z*=1.041
        return (.011+.085*(x*cos(turn)-y*sin(turn)),-.023+.085*(x*sin(turn)+y*cos(turn)),.871+.085*z)
    c.sub(head).face(man,rial,who in ('charles1','danby','jupiter','mathematics','geography'),fine)
    b,t=c.bead,c.sweep
    if who!='danby':
        # One knee bears weight, the other breaks the lower folds.
        for s in [-1,1]:
            x=s*.063
            b((x,-.057 if s==1 else -.087,.025),(.041,.09,.025),n=16)
            if man:
                y=-.028 if s==1 else -.058
                c.loft(curve([(.002,.043,.082,x,y-.031),(.018,.044,.089,x,y-.031),
                              (.033,.041,.073,x,y-.027),(.062,.033,.042,x,y),
                              (.103,.032,.035,x,y+.006),(.166,.046,.048,x+s*.007,y+.009),
                              (.212,.04,.044,x+s*.006,y+.009),(.249,.052,.054,x,y+.01),
                              (.281,.051,.059,x*.95,y+.01),(.36,.058,.061,x,-.018),(.437,.067,.063,x,.004)],3),24)
                for h in (.051,.229,.258):c.torc(x,y+.009,h,.05 if h>.2 else .035,.053 if h>.2 else .047,.0055)
                for h in (.011,.018):c.torc(x,y-.037,h,.043,.089,.004)
                for j in range(5):
                    t([(x+s*.034,y-.01,.224+j*.006),(x+.009,y-.041,.213+j*.004),(x-.026,y-.023,.211+j*.005)],[.001,.004,.002])
                b((x,y-.065,.044),(.028,.024,.011))
    # Continuous, fluted brocade skirt and fitted bodice, drift in the hem.
    levels=[(.022,.209,.146,-.007,0),(.091,.208,.133,-.002,0),(.227,.171,.122,.012,-.012),(.315,.164,.12,.016,-.007),(.433,.131,.108,.012,.002)]
    if man:levels=[(.325,.164,.11,.002,-.008),(.376,.147,.12,.014,-.003),(.437,.129,.097,.012,0)]
    if who=='danby':levels=[(.616,.114,.078,0,0)]
    levels+=([(.54,.101,.071,.012,.001),(.588,.103,.08,.009,0)] if who!='danby' else [])
    levels.extend([(.668,.133,.096,.004,-.004),(.718,.143,.095,0,-.002),(.756,.142,.071,0,.005),
                   (.785,.082,.058,.008,.009),(.806,.037,.041,.009,.008)])
    def ripple(a,z):
        weight=.012 if z>.57 else .073
        return weight*(sin(16*a+2.3*z+.7*sin(4*a))+.48*sin(26*a+z*5.1)+.51*cos(11*a+z))
    c.loft(curve(levels,4),96 if fine else 52,rip=ripple)
    if who=='danby':
        for s in [-1,1]:
            t([(s*.113,.012,.738),(s*.147,.003,.69),(s*.102,.002,.628)],[.049,.045,.032])
        for i in range(3):t([(-.133,-.023,.744-i*.027),(.052,-.092,.657-i*.016),(.124,-.036,.689-i*.027)],.015)
    else:
        # Folded ceremonial train. A double-backed hem and a raised edge.
        surface=[]
        for j in range(26):
            u=j/25
            z=.742-.717*u
            row=[]
            for i in range(81):
                a=-.43+u*.35+(pi+.86-.7*u)*i/80
                r=1+.089*sin(17*a+5*u)+.045*sin(26*a-4*u)
                row.append((cos(a)*(.139+.082*u)*r,sin(a)*(.115+.076*u)*r+.022*u,z+.007*cos(a*9)*u))
            surface.append(row)
        c.skin(surface,loop=False,cap=False,reverse=True)
        for index in (0,-1):t([row[index] for row in surface],.012,n=9,k=1)
        for s in (-1,1):
            arm=(s*.132,-.017,.704)
            elbow=(s*(.181 if who=='caroline' else .16),-.066,.566+s*.014)
            if s==1:
                palm=(.105,-.155,.579 if who!='mary' else .632)
                if who=='caroline':palm=(.061,-.143,.697)
                if man:palm=(.093,-.128,.5 if who=='charles1' else .578)
            else:
                palm=(-.127,-.143,.655 if who!='anne' else .621)
                if who=='mary':palm=(-.062,-.13,.519)
                if man:palm=(-.099,-.122,.623)
                if who=='charles2':palm=(-.064,-.141,.51)
            t([arm,pair(arm,elbow,.42),elbow,pair(elbow,palm,.33),pair(elbow,palm,.81),palm],[.057,.052,.044,.046,.027,.02],n=18)
            for j in range(3):
                q=pair(elbow,palm,.22+j*.084)
                t([pair(elbow,palm,.18+j*.084),q],[.049-j*.003,.049-j*.003],n=16,k=1)
            if not (who=='james' and s==-1):
                hand(c,palm,s,-1 if s==-1 and who=='mary' else 1)
            for j in range(4):
                u=.632+j*.026
                t([(s*.131,-.046,u+.045),(s*.16,-.085,u),(s*.185,-.046,u-.027)],[.004,.009,.002])
        if who in ('mary','anne','geography'):
            z=.648 if who=='anne' else .7 if who=='mary' else .669
            b((.106,-.159,z),.041,n=24)
            c.torc(.106,-.159,z,.041,.041,.0033)
            if who!='geography':
                t([(.106,-.159,z+.038),(.106,-.159,z+.073)],.0035)
                t([(.092,-.159,z+.062),(.12,-.159,z+.062)],.003)
        if who in ('medicine','jupiter'):
            t([(-.179,-.128,.018),(-.118,-.16,.857)],.011)
            if who!='medicine':
                t([(-.118,-.16,.845),(-.119,-.16,.913),(-.164,-.16,.929),(-.189,-.16,.896),(-.165,-.16,.874)],[.012,.016,.014,.011,.006])
            else:
                t([(-.135+.025*cos(j*.7),-.159+.025*sin(j*.7),.575+j*.009) for j in range(31)],.008,k=1)
        if who in ('mathematics','scholar'):
            for s in [-1,1]:t([(-.128,-.167,.687),(-.111+s*.058,-.172,.457)],[.009,.004])
        if who in ('jupiter','religion','abbot','scholar'):
            for v in (-.206,-.17):
                for z in (.54,.658):t([(.029,v,z),(.167,v,z+.023)],.006,k=1)
            c.loft([(.549,.068,.019,.096,-.185),(.669,.068,.019,.096,-.185)],10)
        if who=='apollo':
            for d in (-1,1):
                t([(.097,-.148,.592),(.097+d*.065,-.166,.631),(.097+d*.049,-.16,.767),(.097+d*.08,-.159,.799)],.012)
            t([(.033,-.154,.763),(.165,-.154,.763)],.009)
            for j in range(5):t([(.07+j*.014,-.163,.612),(.056+j*.021,-.162,.761)],.0025)
        if who=='caroline':
            t([(-.095,-.152,.492),(-.184,-.16,.835)],.006)
            b((-.184,-.16,.835),.016)
        # Separate continuous surfaces for the diagonal stole and draped
        # overgown. Sinuous ridges taper to a common clasp above one hip.
        side=-1 if who in ('mary','charles2','apollo') else 1
        long=who in ('mary','religion','jupiter')
        if who not in ('anne','charles2'):
            sash=[]
            for j in range(25):
                v=j/24
                row=[]
                for i in range(37):
                    u=i/36
                    x=side*(-.111+.241*u-.007*cos(v*pi))
                    z=.754-.203*u-.055*sin(pi*u)-(.056 if man else .11)*v
                    y=-.046-.067*sin(pi*u)+.006*sin(v*tau*2.4+u)*sin(pi*u)
                    row.append((x,y,z))
                sash.append(row)
            c.skin(sash,loop=False,cap=False,reverse=side>0)
            for row in [sash[0],sash[-1]]:t(row,.004,k=1)
        drape=[]
        for j in range(41):
            v=j/40
            row=[]
            for i in range(43):
                u=i/42
                bow=sin(pi*u)
                x=side*(u-.5)*(.238+.075*v)
                a=.057 if man else .112 if not long else .224
                z=.559-.03*(1-u)-v*(.071 if man else .169)*(1-.73*u)-bow*(.043+a*v)*(.79+.427*(1-u))
                amp=(.014+.052*v)*bow
                wrinkle=.012*(.74+.26*sin(11*u))*sin((3.6*v+.22*u)*tau+.55*sin(u*5+v))
                y=-.047-.064*bow-amp*bow+wrinkle*(.36+.64*bow)
                row.append((x,y,z))
            drape.append(row)
        c.skin(drape,loop=False,cap=False,reverse=side>0)
        for row in (drape[0],drape[-1]):t(row,.005,k=1)
        # Turn the hem back into the robe.
        edge=drape[-1]
        c.skin([edge,[(x*.68,y+.107,z+.014) for x,y,z in edge]],loop=False,cap=False,reverse=side>0)
        if not man:
            for j in range(4):
                x=side*(.108+j*.012)
                t([(side*.111,-.063,.533),(x,-.089,.422),(x*1.16,-.091,.241),(x*1.36,-.064,.065+.022*j)],[.006,.018,.014,.004])
        if who=='anne':
            for i in range(9):
                a=i*pi/8
                b((.084*cos(a),-.092-.017*sin(a),.675-.07*sin(a)),.007)
            for i in range(2):
                b((0,-.116,.595-i*.021),(.008,.01,.014))
        if not man:
            for i in range(6):
                x=(i-2.5)*.051
                t([(x*.72,-.074,.437-abs(x)*.21),(x*.92,-.112+.16*abs(x),.302),
                   (x-.021,-.125+.19*abs(x),.164),(x*1.22-.025,-.135+.195*abs(x),.044)],[.006,.013,.014,.001])
    # Lace collar with perforated fringe and round brooch.
    for i in range(23):
        a=pi*i/22
        x=.096*cos(a);y=-.01-.081*sin(a);z=.764-(.023 if man else .048)*sin(a)
        t([(x*.63,y*.84,z+.033),(x,y,z),(x*1.095,y-.004,z-.013)],[.006,.009,.003],k=2)
        b((x*1.1,y-.006,z-.014),.0047,n=6)
    for j in range(13):
        a=pi*j/12
        b((.075*cos(a),-.039-.061*sin(a),.747-.063*sin(a)),.006,n=8)
    b((0,-.109,.676),(.017,.008,.022),n=14)

def effigy(front,x,y,z,h,who,flip=False,bust=False):
    factor=-1 if flip else 1
    def local(p):
        u,v,w=p
        if bust:w-=.763
        return front.p((x+factor*u*h,y+factor*v*h,z+w*h))
    c=Carver(front.g,local)
    regalia(c,who,h>1.86)

