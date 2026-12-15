# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Oxford roadsters and commuters. Local X is forwards, wheel line Y=0.

Seed controls frame type, finish, accessories, pedal phase and steering.
Intended for linked duplicates in a cycle stand or positioned against a wall.
"""
from math import pi, sin, cos, sqrt, hypot, dist, atan2
from random import Random
from garden import _Frame, _box as B, _ball

TAU=pi*2

def _blend(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))

def _line(g,m,points,r,n=6):
    for a,b in zip(points,points[1:]):
        if dist(a,b)>1.e-6:g.rod(m,a,b,r,r,n)

def _bezier(g,m,curve,r,samples=10,n=6):
    def point(t):
        p=curve
        while len(p)>1:p=[_blend(a,b,t) for a,b in zip(p,p[1:])]
        return p[0]
    _line(g,m,[point(i/samples) for i in range(samples+1)],r,n)

def _axle(g,m,x,z,a,b,r,n=12):
    g.rod(m,(x,a,z),(x,b,z),r,r,n)

def _revolve(g,m,x,z,y,section,n=56,start=0,end=TAU,closed=True):
    """Rotate a cross-section around a wheel hub. Section entries are (radius, lateral)."""
    loop=abs(end-start-TAU)<.00001
    v=[]; f=[];L=len(section)
    for j in range(n if loop else n+1):
        a=start+(end-start)*j/n
        v.extend([(x+r*cos(a),y+dy,z+r*sin(a)) for r,dy in section])
    for j in range(n):
        a=j*L;b=((j+1)%n if loop else j+1)*L
        for k in range(L if closed else L-1):
            l=(k+1)%L
            f.append((a+k,a+l,b+l,b+k))
    if not loop and closed:
        f.extend((tuple(reversed(range(L))),tuple(range(n*L,n*L+L))))
    g.mesh(m,v,f)

def _wire(g,x,z,y,r,rw,m='zinc',n=48):
    _revolve(g,m,x,z,y,[(r+rw*cos(j*TAU/5),rw*sin(j*TAU/5)) for j in range(5)],n)

def _wheel(g,z,front,rng,rich,paint,mud):
    # 700C city wheels. Straight stainless spokes, alternating flange side and dish.
    rad=z; rim=rad-.034
    _revolve(g,'dark',0,z,0,[(rad-.018+.018*cos(j*TAU/10),.0185*sin(j*TAU/10)) for j in range(10)])
    _revolve(g,'zinc' if rich else 'lead',0,z,0,[(rim+.001,-.011),(rim+.001,.011),(rim-.010,.011),
             (rim-.021,.0039),(rim-.021,-.0039),(rim-.010,-.011)])
    for s in (-1,1):
        _revolve(g,'grit',0,z,s*.0176,[(rim+.011,-.0004),(rim+.014,.0001)],48,closed=False)
        _axle(g,'zinc',0,z,s*.03,s*.036,.027)
        _axle(g,'iron',0,z,s*.036,s*.067,.009)
        _axle(g,'zinc',0,z,s*.066,s*.072,.012,6)
    _axle(g,'zinc',0,z,-.034,.034,.015)
    count=36 if rich else 32
    off=rng.random()*TAU
    for k in range(count):
        a=k*TAU/count+off
        b=a+(.676 if k%4<2 else -.676)
        s=1 if k%2 else -1
        p=(.023*cos(b),s*.031,z+.023*sin(b))
        q=((rim-.017)*cos(a),0,z+(rim-.017)*sin(a))
        g.rod('zinc',p,q,.00115,.00115,4)
        if k%2==0:g.rod('iron',_blend(p,q,.947),q,.00186,.00186,4)
        if k==0:
            g.rod('dark',_blend(p,q,.881),q,.0029,.0029,6)
        if k==count//2 and rich:
            g.box('yellow',(.193*cos(a),0,z+.193*sin(a)),(.013,.012,.052),0)
    if mud:
        a=.782 if front else .289
        b=3.759 if front else 3.884
        mr=rad+.017
        _revolve(g,'lead' if rich else paint,0,z,0,[(mr-.016,-.026),(mr-.004,-.022),(mr,-.012),
             (mr,.012),(mr-.004,.022),(mr-.016,.026)],34,a,b,False)
        for s in (-1,1):
            for t in (2.927,3.522):
                g.rod('zinc',(0,s*.054,z),(mr*cos(t),s*.026,z+mr*sin(t)),.0026,.0026,5)
        if not front:
            B(g,'red',-mr,.0,z+.046,.024,.049,.037)
    # Rim brakes on both sides of the fork.
    for s in (-1,1):
        B(g,'dark',-.009,s*.0166,z+rim-.006,.048,.009,.012)
        _line(g,'zinc',[(-.023,s*.019,z+rim),(-.028,s*.043,z+rim+.031),
                       (-.026,s*.029,z+rim+.064),(-.025,0,z+rim+.071)],.004)
    _axle(g,'iron',-.025,z+rim+.071,-.012,.012,.007)

def _saddle(g,x,z,colour):
    # Lofted saddle, shallow waist, tapered nose, steel rails and clamps.
    n=10;v=[];f=[]
    profile=[(-.132,.04,.014),(-.113,.074,.011),(-.071,.083,.007),(-.022,.062,0),
             (.02,.035,-.004),(.093,.026,.001),(.136,.018,.003),(.144,.009,.002)]
    for i,(xx,w,dz) in enumerate(profile):
        for j in range(n):
            a=j*TAU/n
            v.append((x+xx,w*cos(a),z+dz+.018*sin(a)-.006*cos(a)**2))
        if i:
            for j in range(n):
                a=i*n+j;b=i*n+(j+1)%n
                f.append((a-n,b-n,b,a))
    f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    g.mesh(colour,v,f)
    for s in (-1,1):
        _line(g,'zinc',[(x-.108,s*.054,z+.006),(x-.077,s*.021,z-.054),(x+.032,s*.02,z-.055),(x+.108,s*.013,z-.014)],.0047)
        if colour=='oak':
            for j in range(3):_ball(g,'zinc',x-.111+.019*j,s*.063,z+.016,.0039,n=6)

def _gears(g,x,z,back,hub,phase,rich):
    # Right-side transmission. Segmented chain, front spider and rear cluster.
    y=-.071
    _axle(g,'iron',x,z,-.094,.091,.024)
    _axle(g,'zinc',x,z,-.075,.073,.017)
    for k in range(4 if not rich else 1):
        _axle(g,'iron' if k%2 else 'lead',back,hub,-.067+.004*k,-.064+.004*k,.042+.006*k,19)
    _revolve(g,'iron',x,z,y,[(.083,-.0035),(.083,.0035),(.073,.0035),(.073,-.0035)],34)
    for i in range(5):
        t=i*TAU/5+phase
        g.rod('zinc',(x,y,z),(x+.078*cos(t),y,z+.078*sin(t)),.009,.0063,6)
    slope=atan2(z-hub,x-back)
    for s in (-1,1):
        a=s*pi/2+slope-s*.087
        p=(back+.042*cos(a),y,hub+.042*sin(a))
        q=(x+.084*cos(a),y,z+.084*sin(a))
        for yoo in (-.002,.002):
            g.rod('lead',(p[0],y+yoo,p[2]),(q[0],y+yoo,q[2]),.0032,.0032,4)
        for i in range(18):
            u,v,w=_blend(p,q,(i+.5)/18)
            _axle(g,'iron',u,w,v-.005,v+.005,.0034,5)
    if rich:
        _revolve(g,'lead',x,z,y-.008,[(.098,-.007),(.098,.015),(.094,.015),(.094,-.007)],22,-.34,pi+.024)
    for s in (-1,1):
        dx=.165*s*cos(phase);dz=.165*s*sin(phase)
        g.rod('zinc',(x,.089*s,z),(x+dx,s*.096,z+dz),.014,.009,7)
        _axle(g,'zinc',x+dx,z+dz,s*.091,s*.209,.006,6)
        B(g,'dark',x+dx,s*.159,z+dz,.081,.098,.018)
        for k in (-1,1):
            B(g,'yellow',x+dx+k*.042,s*.159,z+dz,.004,.065,.011)

def _basket(g):
    for z,w,d in ((.742,.237,.28),(.904,.286,.37),(.952,.307,.388)):
        corners=[(.133+a*w/2,b*d/2,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]
        _line(g,'iron',corners,.004 if z>.944 else .0028)
    for side in (-1,1):
        for i in range(14):
            u=i/13-.5
            g.rod('iron',(.133+.237*u,side*.14,.742),(.133+.307*u,side*.194,.952),.00165,.00165,4)
            g.rod('iron',(.133+.1185*side,u*.28,.742),(.133+.1535*side,u*.388,.952),.00165,.00165,4)
        g.rod('lead',(0,side*.056,.345),(.186,side*.10,.741),.005)
        g.rod('iron',(-.219,0,.885),(-.016,side*.074,.918),.005)
    for i in range(8):
        g.rod('iron',(.014,.033*(i-3.5),.742),(.251,.033*(i-3.5),.742),.003)

def _carrier(g,x,z,bag):
    for s in (-1,1):
        p=(x-.184,s*.066,.737);q=(x+.204,s*.066,.737)
        _line(g,'iron',[p,(x-.012,s*.075,z+.018),q,p],.006)
        g.rod('iron',q,(x+.303,s*.02,.684),.005)
        g.rod('iron',(x+.067,s*.078,.737),(x+.063,s*.075,z+.098),.004)
    for i in range(6):
        _axle(g,'lead',x-.184+i*.0776,.737,-.066,.066,.004)
    B(g,'red',x-.188,0,.708,.017,.064,.039)
    if bag:
        s=1 if bag%2 else -1
        y=s*.152
        B(g,'dark',x-.009,y,.588,.295,.143,.293)
        B(g,'green' if bag%3 else 'claret',x-.009,y,.677,.311,.157,.159)
        B(g,'iron',x-.009,y,.713,.321,.164,.036)
        B(g,'grit',x-.009,s*.232,.63,.251,.006,.029)
        for k in (-1,1):
            B(g,'dark',x-.009+k*.102,y,.664,.021,.171,.177)
            B(g,'zinc',x-.009+k*.102,s*.242,.613,.032,.013,.026)

def bicycle(g,seed=0):
    rng=Random(seed+107)
    step=(seed%3==1)
    rich=seed%3!=2
    mud=seed%5!=3
    paint=('claret','green','iron','blue','copper','lead','dark','red','zinc','green','iron','blue')[seed%12]
    leather='oak' if rich and seed%4<2 else 'dark'
    z=rng.uniform(.338,.352)
    rear=-rng.uniform(.509,.548)
    front=-rear
    bb=rear+.424
    bz=.291
    crank=(bb,0,bz)
    shoulder=(front-.142,0,.708)
    head=(front-.192,0,.867 if rich else .82)
    seat=(bb-.139,0,rng.uniform(.725,.793))
    hub=(rear,0,z)
    turn=rng.uniform(-.094,.094)
    fg=_Frame(g,front,0,turn)
    _wheel(_Frame(g,rear,0),z,False,rng,rich,paint,mud)
    _wheel(fg,z,True,rng,rich,paint,mud)
    # Main triangle and low step-through variant.
    g.rod(paint,crank,seat,.018,.016,10)
    g.rod(paint,crank,shoulder,.023 if step else .019,.0175,10)
    g.rod(paint,shoulder,head,.023,.023,12)
    if step:
        _bezier(g,paint,[_blend(crank,seat,.359),(.12,0,.486),(.253,0,.651),_blend(shoulder,head,.672)],.016,10,8)
    else:
        g.rod(paint,seat,_blend(shoulder,head,.868),.016,.015,10)
    for t in (.54,.58,.621):
        g.rod('zinc' if t!=.58 else 'white',_blend(crank,shoulder,t),_blend(crank,shoulder,t+.017),.022 if not step else .024)
    for side in (-1,1):
        p=(rear,side*.064,z)
        # Chain stays and seat stays bow out around the rear tyre.
        _line(g,paint,[p,(rear+.296,side*.044,.321),(bb,side*.017,bz)],.009)
        _line(g,paint,[p,(bb-.204,side*.044,seat[2]-.087),(seat[0],side*.011,seat[2])],.0079)
        fcp=_blend(shoulder,head,.004)
        _bezier(g,paint,[fg.p((0,side*.052,z)),(front-.052,side*.057,z+.059),(front-.099,side*.045,.647),
                        (fcp[0],side*.018,fcp[2])],.0117,8,8)
    # Ball races, chrome quill, seatpost and seat binder.
    for t in (0,.927):
        g.rod('zinc',_blend(shoulder,head,t),_blend(shoulder,head,t+.075),.026,.026,12)
    _axle(g,'iron',seat[0],seat[2],-.026,.026,.014,8)
    saddle=_blend(crank,seat,rng.uniform(1.178,1.318))
    g.rod('zinc',seat,saddle,.013,.013,10)
    _saddle(g,saddle[0],saddle[2]+.053,leather)
    _gears(g,bb,bz,rear,z,rng.uniform(-pi,pi),rich)
    # Adjustable swept bars. Rubber grips, brake lever pivots and cable loops.
    stem=_blend(shoulder,head,1.689 if rich else 1.356)
    g.rod('zinc',head,stem,.012,.012,10)
    bar=(stem[0]+.104,0,stem[2]+.032)
    g.rod('zinc',stem,bar,.015)
    _axle(g,'iron',bar[0],bar[2],-.028,.028,.021)
    for s in (-1,1):
        bx=bar[0]
        bz=bar[2]
        p=(bx-.039 if rich else bx,s*.181,bz+.077 if rich else bz+.019)
        q=(p[0]-(.099 if rich else .017),s*.282,p[2]+.013)
        _bezier(g,'zinc',[bar,(bx,s*.149,bz),(bx+.014,s*.142,p[2]),p],.0114,7,8)
        g.rod(leather,p,q,.016,.018,10)
        g.rod('iron',_blend(p,q,.051),_blend(p,q,.117),.018)
        lever=(p[0]+.057,p[1],p[2]-.028)
        _line(g,'lead',[p,lever,(q[0]+.061,q[1]*.957,q[2]-.036)],.0047)
        if s==1:
            _bezier(g,'dark',[lever,(p[0]+.212,.135,p[2]-.07),(front+.053,-.062,.831),(front-.018,0,z*2+.023)],.0021,13,5)
        else:
            _bezier(g,'dark',[lever,(front+.063,-.142,p[2]-.23),(head[0],-.051,.783),_blend(shoulder,crank,.126)],.0021,13,5)
            _line(g,'dark',[_blend(shoulder,crank,.126),(seat[0],-.026,seat[2]-.014),(rear-.021,0,z*2+.015)],.0021,5)
    bell=(bar[0]-.02 if rich else bar[0],.151,bar[2]+(.096 if rich else .053))
    g.rod('iron',(bar[0]-.039 if rich else bar[0],.181,bar[2]+(.077 if rich else .019)),bell,.007)
    _ball(g,'zinc',*bell,.024,1,.73,10)
    if rich or seed%7==0:
        _carrier(g,rear,z,seed if seed%5==1 else 0)
    if seed%4==1:
        _basket(fg)
        g.rod('iron',fg.p((-.219,0,.885)),head,.007)
    else:
        g.rod('iron',(front-.129,0,.705),(front-.048,0,.769),.007)
        g.rod('iron',(front-.071,0,.764),(front+.017,0,.766),.024,.037,12)
        g.rod('white',(front+.016,0,.766),(front+.021,0,.766),.032,.03,12)
    _ball(g,'red',saddle[0]-.063,0,saddle[2]-.022,.018,1.3,.72,8)
    g.rod('iron',(saddle[0],0,saddle[2]-.022),(saddle[0]-.058,0,saddle[2]-.022),.009)
    # A small U-lock clipped to the frame or a folding kickstand.
    if seed%2:
        u=_blend(crank,seat,.592)
        B(g,'dark',u[0]+.014,.022,u[2],.062,.052,.031)
        _revolve(g,'dark',u[0]+.078,.499,.042,[(.064,-.008),(.064,.008),(.051,.008),(.051,-.008)],12,pi,TAU)
        for x in (u[0]+.02,u[0]+.136):B(g,'dark',x,.042,.575,.014,.014,.158)
        B(g,'yellow' if seed%3 else 'iron',u[0]+.078,.042,.65,.173,.032,.027)
    else:
        g.rod('iron',(bb-.129,.048,.317),(bb-.228,.209,.007),.006)
        B(g,'dark',bb-.228,.209,.011,.051,.026,.017)
