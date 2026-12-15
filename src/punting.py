# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Old Horse Ford, Magdalen Bridge. Local y measures distance upstream."""
from crossing import B,A,bridgepoint
from kernel import ways,pt
from college import Front
from math import sin,cos,pi,atan2,hypot
from random import Random

W=-4.54

def label(f,x,y,z,text,size,m='white'):
    f.g.text(m,text,f.p((x,y,z)),size,f.r)

def notch(ps):
    # The 3-D bank goes around, not over, the sloping slipway.
    return ps[:37]+[bridgepoint(x,y)[:2] for x,y in [(-10.11,19.49),(-33.2,18.58),(-33.2,15.2),(-17.5,15.8),(-17.5,9.51),(-.25,9.51),(-.25,8.5)]]+ps[42:]

def slab(f,pts,bot,mat='stain'):
    v=[(x,y,bot) for x,y,z in pts]+pts
    n=len(pts)
    f.mesh(mat,v,[tuple(range(n,2*n)),tuple(reversed(range(n)))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])

def ring(f,x,y,z,r,mat='iron',flat=False):
    for i in range(24):
        def p(j):
            a=j*pi/12
            return x+cos(a)*r,y+(r*sin(a) if flat else 0),z+(0 if flat else r*sin(a))
        f.rod(mat if mat!='red' or i%6>1 else 'white',p(i),p(i+1),r*.177,n=7)

def retaining(f):
    f.g.part('31 · Old Horse Ford | descending slipway')
    # OSM 2987963. Flat landing at foot with separate right-of-way down the bank.
    top=.005;lo=-3.812
    slab(f,[(-33.21,15.192,top),(-17.5,15.79,lo),(-17.5,19.207,lo),(-33.21,18.59,top)],-5.15,'walk')
    slab(f,[(-17.509,9.501,lo),(-.226,9.501,lo),(-.226,11.838,lo),(-4.21,14.187,lo),(-10.091,16.202,lo),(-10.095,19.504,lo),(-17.509,19.202,lo)],-5.464,'stain')
    for s in [-1,1]:
        y0=16.89+s*1.692
        for j in range(12):
            x=-33.19+1.429*j
            z=max(lo,top-.243*(x+33.2))
            y=y0+.039*(x+33.2)-.129*s
            f.rod('iron',(x,y,z),(x,y,z+.976),.031)
            if j:
                for dz in [.527,.963]:
                    f.rod('iron',(p[0],p[1],p[2]+dz),(x,y,z+dz),.028)
            p=(x,y,z)
    for j in range(19):
        x=-33.17+1.251*j
        y=18.64+.0394*(x+33.2)
        f.b('stone',x,y,.107,1.246,.371,.304,.0394)
        for k in range(9):
            u=x+(k-4)*.138
            f.rod('iron',(u,y,.23),(u,y,1.105),.017,n=6)
            f.rod('iron',(u,y,1.099),(u,y,1.204),.036,.005,5)
        f.b('iron',x,y,.948,1.252,.065,.062,.0394)
    # Capped wall and rail separating street level from the lower yard.
    for j in range(14):
        x=-16.87+j*1.232
        f.b('block',x,9.526,.462,1.238,.524,1.062)
        f.b('stone',x,9.531,1.015,1.228,.633,.118)
    for x in [-17.43,-.284]:
        f.b('ashlar',x,9.521,.661,.68,.68,1.465)
        f.b('stone',x,9.513,1.405,.815,.811,.128)
        f.rod('stone',(x,9.513,1.461),(x,9.513,1.697),.311,.204,12)
        f.egg('stone',x,9.513,1.869,.235,.235,.241,12)
    # A timber sign at road height, visible from both approaches.
    q=f.at(-6.94,9.274)
    for x in [-1.032,1.032]:
        q.b('iron',x,0,1.89,.062,.062,1.796)
    q.b('green',0,0,2.314,2.375,.124,.72)
    for x in [-1.148,1.148]:
        q.b('gold',x,-.066,2.314,.021,.027,.671)
    for z in [2,2.628]:
        q.b('gold',0,-.068,z,2.302,.027,.021)
    label(q,0,-.073,2.457,'RIVER',.174)
    label(q,0,-.074,2.207,'PUNT HIRE',.202)
    rear=q.at(0,0,pi)
    for z in [2,2.628]:
        rear.b('gold',0,-.068,z,2.302,.027,.021)
    label(rear,0,-.073,2.457,'RIVER',.174)
    label(rear,0,-.074,2.207,'PUNT HIRE',.202)

def hut(f):
    f.g.part('32 · Boathouse | timber boarding and ticket window')
    # Low timber building at 993452213. The lean-to follows the retaining wall.
    q=f.at(-10.074,14.181,pi-.199)
    z=-3.809
    q.b('green',2.995,2.034,z+1.253,5.965,4.014,2.506)
    for side,n in [(q,43),(q.at(0,4.01,-pi/2),29)]:
        for i in range(n):
            x=(i+.5)*.139
            side.b('green' if i%8 else 'iron',x,-.002,z+1.218,.135,.056,2.432)
            side.b('green',x+.064,-.037,z+1.218,.021,.051,2.403)
    roof=q.at(0,4.021,-pi/2)
    roof.poly('green',[(0,z+2.41),(0,z+3.669),(4.112,z+2.41)],-.077,6.102)
    roof.poly('green',[(-.112,z+3.657),(4.262,z+2.348),(4.262,z+2.449),(-.112,z+3.761)],-.168,6.187)
    for j in range(33):
        q.rod('green',(-.129+j*.196,-.243,z+2.447),(-.129+j*.196,4.166,z+3.773),.033,n=6)
    for side,x,w in [(q,1.64,2.326),(roof,2.337,2.587)]:
        side.b('white',x,-.098,z+1.436,w,.101,1.379)
        side.b('glass',x,-.163,z+1.448,w-.126,.087,1.24)
        for i in range(4):
            side.b('white',x+(i-1.5)*(w-.136)/3,-.207,z+1.444,.054,.054,1.293)
        side.b('white',x,-.213,z+1.786,w,.083,.057)
        side.b('oak',x,-.206,z+.812,w+.126,.484,.086)
        side.b('green',x,-.132,z+2.32,w+.492,.142,.398)
        label(side,x,-.207,z+2.319,'BOATHOUSE',.138)
    q.b('white',3.773,-.073,z+1.03,1.174,.072,2.149)
    q.b('oak',3.773,-.129,z+.992,1.062,.062,2.03)
    q.b('glass',3.773,-.162,z+1.497,.94,.044,.893)
    ring(q,5.134,-.173,z+1.449,.381,'red')
    # Lean-to kiosk below the parapet. Its triangular roof line appears in river photographs.
    t=f.at(-1.124,11.964,pi)
    t.b('green',3.85,.953,z+1.036,7.61,1.882,2.146)
    end=t.at(0,1.92,-pi/2)
    end.poly('green',[(0,z+2.019),(0,z+2.998),(2.11,z+2.019)],-.059,7.74)
    end.poly('green',[(-.096,z+3.03),(2.27,z+1.949),(2.27,z+2.058),(-.096,z+3.139)],-.144,7.819)
    for i in range(40):
        t.rod('green',(i*.198,-.349,z+2.046),(i*.198,2.008,z+3.132),.022,n=6)
    for x in [.958,3.226,5.471]:
        t.b('white',x,-.058,z+1.23,1.486,.13,1.23)
        t.b('dark',x,-.132,z+1.206,1.349,.049,1.093)
        t.b('oak',x,-.202,z+.649,1.615,.433,.084)
    t.b('green',3.318,-.371,z+1.946,6.73,.101,.291)
    label(t,3.318,-.43,z+1.947,'BOATS   ON   THE   RIVER',.227)
    for x in [.958,3.226,5.471]:
        t.b('iron',x,-.169,z+1.321,.043,.032,1.036)
        t.b('iron',x,-.169,z+1.493,1.381,.031,.038)
        t.b('amber',x,-.161,z+1.616,1.265,.011,.022)
    for y in [1.47,.219]:
        end.b('white',y,-.136,z+1.044,.076,.088,2.092)
    ring(end,.898,-.144,z+1.338,.344,'red')
    t.b('paper',4.302,-.064,z+1.179,.433,.088,.818)
    for j in range(8):
        t.b('green',4.287,-.115,z+1.478-j*.074,.271,.018,.015)
    # Bundles of tipped aluminium poles on a rack by the first arch.
    for i in range(14):
        x=-.08+i*.081
        for a,b,mat,r in ((0,4.137,'zinc',.023),(4.137,4.297,'claret',.024),(4.297,4.72,'green',.024)):
            def p(z0):
                return x-.128*z0+.013*sin(i)*z0,10.51+.103*cos(i)-.24*z0,z+z0
            f.rod(mat,p(a),p(b),r,n=8)
    f.b('oak',.531,10.477,-4.227,1.534,1.451,.799)
    f.b('green',.531,10.477,-3.783,1.637,1.547,.148)
    f.b('iron',.531,10.494,-2.983,1.392,.068,.073)
    for i in range(2):
        for j in range(6):
            f.b('claret' if (i+j)%4 else 'red',.155+.697*i,10.67,-3.639+j*.087,.679,.781,.083,.008*i+j*.024)
    # Recessed cast-iron gate in the landward arch, behind the stage.
    for i in range(24):
        x=1.224+i*.174
        h=-3.72+2.0*(max(.012,1-((x-3.2)/2.2)**2)**.5)
        f.rod('iron',(x,7.694,-4.557),(x,7.694,h),.024,n=6)
    for z1 in [-4.282,-3.44,-3.042]:
        f.b('iron',3.2,7.683,z1,4.174,.068,.074)

def stage(f):
    f.g.part('33 · Floating stage | boardwalk and mooring rings')
    # Boardwalk centreline from OSM 293751524. Three risers link to the shore.
    line=[(-10.268,16.132),(-8.45,16.89),(-3.8,15.25),(.33,12.88),(2.39,11.25),(4.38,8.49)]
    deck=-4.29
    for ii,(a,b) in enumerate(zip(line,line[1:])):
        w=hypot(b[0]-a[0],b[1]-a[1])
        q=f.at(*a,atan2(b[1]-a[1],b[0]-a[0]))
        q.b('soot',w*.5,0,deck-.192,w+.512,1.792,.321)
        count=round(w/.164)
        for i in range(count):
            x=(i+.5)*w/count
            q.b('stain' if i%7 else 'oak',x,0,deck-.035+.003*ii,w/count-.005,1.786,.066)
            for y in [-.767,.767]:
                q.rod('iron',(x,y,deck-.019),(x,y,deck+.002),.009,n=6)
        q.b('oak',w*.5,.91,deck-.076,w+.54,.082,.113)
        for i in range(2):
            x=(i+.07)*w/2
            q.rod('soot',(x,.819,-5.69),(x,.819,deck+.095),.061,n=10)
            ring(q,x,.823,deck+.112,.061,'iron')
        for i in range(3):
            q.b('grit',w*.5,-.997-i*.293,-4.569+i*.169+ii*.002,w+.763,.322,.866)
    # Price board turned to the descending visitors.
    a=f.at(-7.999,15.41,pi+.161)
    a.b('white',0,0,-2.932,.802,.061,1.624)
    a.b('green',0,-.039,-2.376,.777,.012,.022)
    for j,txt in enumerate(('RIVER','BOATHOUSE','PUNT  HIRE','ROWING  BOATS','PEDALOS','LIFE JACKETS','PLEASE ASK AT DESK')):
        label(a,0,-.037,[-2.221,-2.315,-2.579,-2.776,-2.983,-3.192,-3.489][j],txt,.073 if j<2 else .056,'green')
    for x in [-.267,.267]:
        a.b('oak',x,0,-3.756,.043,.086,.952)
    for i in range(6):
        x=-3.32+i*.408
        y=13.534-i*.23
        f.b('oak',x,y,-3.667,.401,.439,.325,-.476)
        for j in range(4):
            f.rod('paper',(x,y,-3.51+.082*j),(x,y,-3.49+.082*j),.199,n=18)
            f.rod('stone',(x,y,-3.49+.082*j),(x,y,-3.395+.082*j),.127,.111,18)
            f.rod('claret',(x,y,-3.487+.082*j),(x,y,-3.458+.082*j),.129,.125,18)

def punt(f,x,y,angle,index,clr,length=6.63):
    q=f.at(x,y,angle)
    q.g.part('Punt %02d · brass trim and upholstery'%index)
    w=.489
    z=W
    q.b('oak',length*.5,0,z-.038,length-.168,w*2-.052,.126)
    for j in range(11):
        q.b('oak' if j%5 else 'soot',length*.5,(j-5)*.081,z+.028,length-.231,.075,.029)
    for sign in [-1,1]:
        for i in range(16):
            def point(k,h,rail=0):
                t=k/16;rise=.063*(2*t-1)**6
                return t*length,sign*(w-.063*(2*t-1)**4+rail),z+h+rise
            v=[point(j,h,r) for r in [-.025,.012] for j,h in [(i,-.129),(i+1,-.129),(i+1,.251),(i,.251)]]
            q.mesh(clr,v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7),(1,5,6,2),(0,3,7,4)])
            q.rod('oak',point(i,.261),point(i+1,.261),.029,n=7)
            q.rod('stain',point(i,.214,.011),point(i+1,.214,.011),.01,n=6)
        q.b(clr,length*.5+sign*(length*.5-.011),0,z+.104,.043,.857,.378)
        for i in range(10):
            u=.56+i*(length-1.12)/9
            q.b('oak',u,sign*(w-.063),z+.158,.039,.051,.223)
            q.rod('gold',(u,sign*(w+.003),z+.197),(u,sign*(w+.022),z+.197),.011,n=6)
    for j in range(16):
        x0=.173+j*(length-.346)/15
        q.b('stain',x0,0,z+.067,.053,.863,.055)
    for x0,size in [(.282,.574),(length-.612,1.243)]:
        for i in range(6):
            q.b('oak' if i%3 or index%3 else 'stain',x0,(i-2.5)*.143,z+.31,size,.139,.041)
        for s in (-1,1):
            q.b('stems',x0,s*.436,z+.321,size,.033,.043)
            for u in [-1,1]:
                q.rod('gold',(x0+u*size*.416,s*.369,z+.324),(x0+u*size*.416,s*.369,z+.337),.011,n=6)
    ring(q,.197,0,z+.354,.064,'iron',True)
    for s in [-1,1]:
        x0=length*.45+s*1.165
        q.b('oak',x0,0,z+.18,.532,.901,.155)
        q.b('red' if index%2 else 'claret',x0,0,z+.274,.479,.86,.073)
        q.b('oak',x0+s*.267,0,z+.397,.072,.871,.422)
        q.b('claret' if index%3 else 'red',x0+s*.222,0,z+.416,.072,.849,.346)
        for j in range(4):
            for k in (-.068,.068):
                u=x0+.176*s
                q.rod('red',(u,(j-1.5)*.192,z+.416+k),(u-.014*s,(j-1.5)*.192,z+.416+k),.019,n=6)
        q.b('stain',x0+s*.263,0,z+.614,.079,.921,.043)
        for j in range(9):
            q.b('stems',x0+s*.307,(j-4)*.098,z+.428,.018,.082,.326)
            for h in [.322,.546]:
                q.rod('gold',(x0+s*.314,(j-4)*.098,z+h),(x0+s*.324,(j-4)*.098,z+h),.009,n=6)
    for j in range(12):
        q.b('paper',length*.45+(j-5.5)*.129,0,z+.123,.071,.803,.035)
    number=q.at(length-.025,0,pi/2)
    label(number,0,-.061,z+.168,str(index),.118)
    label(q.at(length*.5+1.54,-.508),0,0,z+.139,'M B   •   '+str(index),.061,'paper')
    q.rod('zinc',(.5,-.422,z+.337),(length-1.37,-.422,z+.337),.019,n=8)
    q.rod('green',(length-1.37,-.422,z+.337),(length-1.12,-.422,z+.337),.022,n=8)
    q.rod('paper',(.143,.017,z+.356),(-.314,.02,z+.257),.014,n=6)

def punting(g):
    f=Front(g,*B,A)
    retaining(f)
    hut(f)
    stage(f)
    for j,(x,y,a,c) in enumerate([(-5.34,16.91,1.084,'green'),(-4.21,16.52,1.105,'oak'),(-3.14,16.14,1.091,'claret'),(-2.041,15.511,1.052,'green'),(-1.041,14.941,1.044,'oak'),(-.006,14.341,1.015,'green'),(1.146,13.562,.971,'oak'),(2.181,12.724,.81,'claret'),(3.341,11.999,.581,'green'),(4.108,10.948,.434,'oak'),(4.923,9.818,.28,'blue')]):
        punt(f,x,y,a,42+j,c)
