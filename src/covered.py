# SPDX-License-Identifier: GPL-3.0-or-later
"""Oxford Covered Market, surveyed thresholds and an interpreted arcade.

The south face follows the four OSM footways where they meet way 3663178.
The Oxford City Council 2013 heritage assessment, figures 11 and 14, informs
the High Street elevations, low entrances and back-to-back stall arrangement.
Upper floors, signs, merchandise, northern shell and trusses are artistic.
"""
from math import cos, sin, pi, tau, atan2
from random import Random
from kernel import G, bpy, pt, ways

EXCLUDE={3663178,311136307,1278860864,1278861296,1278861923,960775796}
GROUP='23 / The Covered Market'
DOORS=tuple(ways[i][0][0] for i in (126102203,126102208,126102211,115215160))
O=DOORS[0]
A=atan2(DOORS[3][1]-O[1],DOORS[3][0]-O[0])
AXES=tuple((x-O[0])*cos(A)+(y-O[1])*sin(A) for x,y in DOORS)

def local(x,y,z=0):
    return pt(O,A,x,y,z)

def build():
    g=G(GROUP,'01 • New Parade | upper storeys',O,A)
    rng=Random(1774)
    def box(m,x,y,z,w,d,h):
        g.box(m,(x,y,z),(w,d,h))
    def post(m,x,y,z,t,r):
        g.rod(m,(x,y,z),(x,y,t),r,n=10)
    def text(m,title,x,y,z,size,angle=0):
        g.text(m,title,(x,y,z),size,angle)
    def slab(m,p,q,d,w):
        x,y,z=p; u,v,t=q
        a=atan2(t-z,u-x)
        dx=-sin(a)*w/2;dz=cos(a)*w/2
        g.mesh(m,[(xx+s*dx,yy+k*d/2,zz+s*dz)
                  for k in (-1,1) for (xx,yy,zz),s in [(p,-1),(q,-1),(q,1),(p,1)]],
               [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    def pediment(x,y,z,w,h,large=False):
        g.face('pale',(x-w/2,y,z),(x+w/2,y,z),(x,y,z+h))
        for s in (-1,1):
            for k in range(3):
                thick=(.13 if large else .058)*(1 if k!=1 else .75)
                yy=y-.062-.054*k
                zz=z+k*thick*1.1
                slab(('stain','stone','pale')[k],(x+s*(w*.5+.045),yy,zz),(x,yy,zz+h),.19,.98*thick)
        box('grit',x,y-.09,z-.066,w+.23,.32,.132)
        box('pale',x,y-.12,z+.008,w+.3,.385,.067)
        if large:
            for j in range(48):
                dx=(j-23.5)*w/49
                box('pale',x+dx,y-.064,z+.06+(1-abs(2*dx/w))*h,.106,.125,.092)
    def sash(x,z,w,h,y=0,cols=3,rows=4,kind='white',lit=False):
        # Painted boxed sashes set behind a projecting surround.
        box('soot',x,y-.025,z,w+.09,.058,h+.12)
        box('lamplit' if lit else 'glass',x,y-.069,z,w,.044,h)
        for d in [-1,1]:
            box(kind,x+d*(w*.5-.036),y-.108,z,.083,.097,h+.05)
            box(kind,x,y-.11,z+d*(h*.5-.036),w,.092,.079)
        for i in range(1,cols):
            box(kind,x+w*(i/cols-.5),y-.107,z,.023,.04,h)
        for j in range(1,rows):
            box(kind,x,y-.117,z+h*(j/rows-.5),w,.05,.068 if j==rows//2 else .023)
        box('pale',x,y-.104,z-h/2-.063,w+.31,.255,.116)
        box('stain',x,y-.061,z+h/2+.063,w+.2,.136,.106)
    def triple(x,z,y,w=1):
        for s in [-1,0,1]:
            sash(x+s*1.09*w,z, (.72 if s else 1.27)*w,2.06,y,2 if s else 3,4)
        for k in [-1.59,-.722,.722,1.59]:
            box('stone',x+k*w,y-.128,z,.146,.212,2.22)
            box('pale',x+k*w,y-.191,z+1.042,.23,.26,.126)
            box('grit',x+k*w,y-.17,z-1.04,.208,.24,.121)
        box('pale',x,y-.165,z-1.119,3.53*w,.355,.124)
        box('stone',x,y-.127,z+1.17,3.6*w,.24,.201)
        pediment(x,y-.192,z+1.36,3.67*w,.496)
    def parapet(x,w,z,y,mat='limestone'):
        for dz,h,d,m in [(-.55,.086,.24,'grit'),(-.423,.181,.335,'stone'),
                         (-.282,.077,.41,'stain'),(-.196,.133,.491,'pale'),
                         (-.094,.08,.51,'lead'),(.22,.544,.246,mat),
                         (.539,.103,.308,'stone'),(.624,.072,.389,'lead')]:
            box(m,x,y-.045,z+dz,w,d,h)
        n=round(w/.259)
        for j in range(n):
            box('pale',x+(j+.5-n*.5)*w/n,y-.196,z-.363,.104,.15,.171)
    def pipe(x,y,z):
        post('iron',x,y,.14,z,.054)
        g.post('lead',x,y,[(z-.23,.061),(z-.13,.071),(z-.058,.169),(z,.169)],8)
        for j in range(round(z/1.99)):
            box('iron',x,y+.06,.68+1.95*j,.146,.22,.051)
    def ridge(x,w,h,d):
        # Two pitches with lead roll, chimney stacks, flaunching and pots.
        for a,b in ((.1,1),(.1+d,-1)):
            g.face('slate',(x-b*w/2,a,h),(x+b*w/2,a,h),(x+b*w/2,a+b*d/2,h+2.04),(x-b*w/2,a+b*d/2,h+2.04))
        box('lead',x,.1+d/2,h+2.045,w,.183,.117)
        for s in [-1,1]:
            g.face('grit',(x+s*w/2,.1,h),(x+s*w/2,.1+d,h),(x+s*w/2,.1+d/2,h+2.04))
        stack=x-w*.46
        box('brick',stack,5.4,h+1.35,.719,1.69,3.32)
        box('stone',stack,5.4,h+2.87,.933,1.88,.135)
        for j in [-.55,0,.55]:
            g.post('stain',stack,j+5.4,[(h+3,.19),(h+3.57,.127),(h+3.61,.151),(h+3.685,.15),(h+3.68,.111),(h+3.2,.111)])
    # Central classical group. Tall first-floor openings, three tripartite
    # window heads and a projecting three-window pavilion over Avenue 3.
    box('limestone',26.36,5.31,6.92,26.455,10.56,6.7)
    for x in (16,31.58,37.95):
        triple(x,5.58,-.21 if x==31.58 else -.028)
    for x in (19.66,22.61,25.56,28.43,34.69):
        sash(x,5.62,1.27,2.18,-.217 if 27<x<36 else -.028,lit=x in (22.61,34.69))
    box('ashlar',31.58,-.043,6.963,9.46,.32,6.74)
    for i,x in enumerate((14.85,17.1,19.68,22.62,25.55,28.43,31.58,34.69,36.94,38.81)):
        sash(x,8.723,1.25,1.46,-.22 if 27<x<36 else -.034,rows=4,lit=i in (3,7))
    for x,y,w in [(19.99,0,13.74),(31.58,-.205,9.46),(38.02,0,3.4)]:
        parapet(x,w,10.46,y)
        box('grit',x,y-.093,3.82,w,.257,.17)
        box('pale',x,y-.103,3.938,w,.34,.112)
    pediment(31.58,-.347,10.26,9.48,1.34,True)
    for i in range(4):
        g.rod(('stone','stain','grit','soot')[i],(31.58,-.36-i*.03,10.916),(31.58,-.39-i*.03,10.916),.368-i*.05,n=36)
    for x in [13.26,26.99,36.174]:
        for i in range(13):
            box('stone',x,-.207,4.2+.453*i,.31 if i%2 else .44,.103,.436)
    ridge(26.46,26.67,10.13,10.6)
    # Western addition over Avenue 1. Two superimposed bays modelled
    # independently of the later, flat-fronted no. 12.
    box('stucco',2.955,6.51,8.041,9.23,13,8.96)
    for x in [.664,5.23]:
        box('white',x,-.221,6.57,3.21,.45,5.72)
        for i in [-1,0,1]:
            sash(x+i*.97,5.99,.868,1.61,-.471,cols=2)
            box('stain',x+i*.97,-.396,4.443,.767,.215,.526)
        for z in [3.881,4.898,7.12]:
            box('white',x,-.316,z,3.46,.702,.116)
        triple(x,8.58,-.46,.98)
        for s in [-1,1]:
            slab('pale',(x+s*.99,-.382,6.83),(x+s*1.24,-.382,7.195),.73,.159)
            sash(x+s*.88,11.532,1.068,1.404,-.023,lit=(s==-1 and x<2))
    parapet(2.955,9.23,12.943,0,'stucco')
    ridge(2.955,9.23,12.5,13)
    box('white',10.344,5.846,7.33,5.632,11.7,7.5)
    for z in [5.775,9.031]:
        for i in range(-1,2):
            sash(10.345+1.555*i,z,1.044,2.23,-.046,lit=i==1 and z<6)
        box('white',10.345,-.15,z-1.3,5.862,.42,.173)
    parapet(10.345,5.64,11.225,0,'white')
    ridge(10.345,5.64,10.839,11.7)
    # Taller bookends mark the step in building heights at nos. 9 and 16.
    for x,w,depth,mat in [(-4.61,6.12,14.4,'ashlar'),(44.06,8.946,11.13,'stucco')]:
        box(mat,x,depth/2,8.739,w,depth,10.36)
        n=3 if x<0 else 4
        for i in range(n):
            for j,z in enumerate([5.49,8.64,11.784]):
                sash(x+(i+.5-n*.5)*w/n,z,1.211,2.142-.177*j,-.024,lit=rng.random()<.16)
        for z in (3.913,7.17,12.986):
            box('grit',x,-.068,z,w,.229,.101)
        parapet(x,w,14.16,0,mat)
        ridge(x,w,13.779,depth)
    box('brick',-4.27,25.16,6.838,5.8,21.78,13.979)
    box('slate',-4.27,25.16,13.95,5.87,21.9,.19)
    for x in [-1.58,7.411,13.07,26.82,36.33,39.67,48.32]:
        pipe(x,-.28,12.77 if x<9 else 10.29)

    # The street level is pierced throughout. No hidden shell or image plane
    # behind these openings, including the narrow eastern one.
    g.part('02 • High Street | shop fronts')
    spans=[(-7.64,-1.42,'claret','COFFEE'),(1.42,7.52,'green','OUTFITTER'),
           (7.52,13.26,'claret','SHOES'),(13.26,14.86,'green','12'),
           (17.18,23.28,'green','TEA MERCHANT'),(23.28,30.35,'blue','TRAVEL'),
           (32.78,38.13,'dark','LEATHER'),(38.13,42.64,'oak','TAILOR'),
           (44.84,48.58,'claret','GIFTS')]
    for k,(a,b,m,title) in enumerate(spans):
        x=(a+b)/2;w=b-a
        box('block',x,6.31,1.77,w,10.41,3.65)
        box(m,x,-.117,3.373,w,.35,.64)
        box(m,x,-.142,.344,w,.341,.435)
        for h,d in [(3.052,.488),(3.701,.59),(.562,.451)]:
            box(m,x,-.126,h,w+.035,d,.096)
            box('gold',x,-.128-d/2,h-.009,w,.018,.02)
        text('white' if k%3 else 'gold',title,x,-.302,3.36,min(.399,1.39*w/len(title)))
        for side in [-1,1]:
            box(m,x+side*(w/2-.137),-.082,1.808,.263,.36,3.47)
            for j in [-.057,0,.057]:
                box('oak',x+side*(w/2-.137)+j,-.271,1.791,.022,.027,2.38)
            box(m,x+side*(w/2-.137),-.125,2.89,.331,.473,.236)
            box('stone',x+side*(w/2-.137),-.108,.274,.347,.443,.28)
            box('grit',x+side*(w/2-.087),.558,1.65,.176,1.142,3.265)
        door=a+.874
        box(m,door,.69,1.644,1.218,.107,2.887)
        box('glass',door,.625,1.864,.923,.064,1.985)
        post('gold',door+.315,.562,1.073,1.403,.021)
        box('grit',door,.054,.183,1.26,1.318,.088)
        if w<2:continue
        left=a+1.46;right=b-.231;cw=right-left;cx=(right+left)/2
        box(m,left,.011,1.59,.147,.274,2.956)
        box('oak',cx,.288,.466,cw,.874,.21)
        box('lamplit',cx,.966,1.735,cw,.068,2.497)
        box(m,cx,.127,2.601,cw,.156,.083)
        for j in range(1,round(cw/.69)):
            box(m,left+j*cw/round(cw/.69),.054,1.796,.043,.128,2.49)
        for shelf in range(3):
            z=.601+.479*shelf
            box('oak',cx,.651,z,cw,.53,.045)
            for j in range(round(cw/.233)):
                hh=rng.uniform(.162,.388)
                colour=rng.choice(('green','claret','paper','gold','dark','brick','oak','stain'))
                xx=left+(j+.5)*cw/round(cw/.233)
                box(colour,xx,.537,z+hh/2+.025,.182,.219,hh)
                box('paper',xx,.42,z+.073,.088,.014,.039)
        for j in range(3):
            box('warm',left+cw*(j+.5)/3,.55,2.917,.514,.191,.039)
        box('dark',x,.493,3.172,w,1.375,.135)
    passages(g,box,post,text)
    arcade(g,box,post,text,slab,rng)
    g.done()

def passages(g,box,post,text):
    g.part('03 • Avenues 1–4 | entrances from the High')
    for i,(x,w) in enumerate(zip(AXES,[2.82,2.34,2.4,2.17]),1):
        # An unfolded grille against each return, with brass hinge collars
        # and arrow tips. Keep both faces clear for a walking camera.
        m='white' if i==1 else 'green'
        box(m,x,-.113,3.376,w+.18,.42,.644)
        box('grit',x,-.118,3.74,w+.26,.53,.096)
        box('gold',x,-.216,3.081,w+.128,.245,.043)
        text('dark' if i==1 else 'white','M A R K E T',x,-.337,3.393,.329 if i==1 else .276)
        for d in (-1,1):
            u=x+d*(w/2-.055)
            box('stone',u,6.868,1.811,.162,13.77,3.582)
            box(m,u,-.122,1.69,.189,.273,3.147)
            box('stone',u,-.081,.387,.229,.373,.5)
            box('gold',u,-.238,2.944,.217,.123,.063)
            for z in [.425,1.14,2.153]:
                box('iron',u-d*.094,.808,z,.057,1.38,.047)
            for j in range(12):
                y=.183+j*.111
                post('iron',u-d*.096,y,.227,2.29,.017)
                g.rod('gold',(u-d*.096,y,2.202),(u-d*.096,y,2.371),.044,.002,5)
            for j in range(7):
                y=2.263+j*1.744
                box('grit',u-d*.089,y,1.356,.059,1.632,2.39)
                box('stucco',u-d*.113,y,1.414,.041,1.576,2.117)
                box(m,u-d*.143,y,.65,.046,1.63,.89)
                box('gold',u-d*.168,y,1.104,.041,1.655,.034)
                if j%2==0:
                    box('dark',u-d*.152,y,1.813,.078,.919,1.092)
                    box('paper',u-d*.193,y,1.818,.013,.847,1.015)
                    for n in range(3+j%3):
                        box(('green','brick','claret','oak')[n%4],u-d*.205,y,1.535+n*.097,.014,.433+n*.041,.038)
            box('oak',u-d*.165,6.88,2.623,.143,13.54,.147)
        box('stucco',x,6.91,3.414,w,13.845,.541)
        box('grit',x,6.96,.068,w,14.06,.151)
        for k in range(28):
            for l in [-1,0,1]:
                box('grit' if (k+l)%4 else 'stain',x+l*w/3,.225+k*.5,.149,w/3-.008,.49,.021)
        for j in range(5):
            y=1.72+j*2.725
            box('white',x,y,3.029,w,.137,.229)
            box('dark',x,y,2.906,.784,.457,.127)
            box('lantern',x,y,2.838,.697,.336,.028)
            if j in (0,3):
                lighting(g,x,y,2.805,37)
        box('green',x,3.224,2.71,w-.242,.102,.438)
        text('white','AVENUE '+str(i),x,3.166,2.711,.202)
        # A small cloth pennant, rolled off its bracket. Independent
        # lettering rather than a reproduction of the municipal graphic.
        pole=x+w*.5-.041
        g.rod('iron',(pole,-.064,4.492),(pole,-1.566,4.492),.029)
        g.rod('iron',(pole,-.09,4.077),(pole,-1.257,4.492),.022)
        post('gold',pole,-1.556,4.436,4.552,.045)
        for j in range(7):
            y=-.434-j*.144
            t=sin(j*1.31)*.023
            g.face('blue',(pole,y,4.483),(pole,y-.144,4.483),
                   (pole+sin((j+1)*1.31)*.023,y-.144,3.049),(pole+t,y,3.049))
        for d in [-1,1]:
            for j,body in enumerate(['COVERED','MARKET',str(i)]):
                text('white',body,pole+d*.033,-.926,4.037-j*.323,.48 if j==2 else .171,d*pi/2)

def lighting(g,x,y,z,watts):
    lamp=bpy.data.lights.new('Market • pendant','POINT')
    lamp.energy=watts
    lamp.color=(1,.785,.568) if z>3 else (1,.657,.377)
    lamp.shadow_soft_size=.31
    lamp.use_custom_distance=True
    lamp.cutoff_distance=8.2
    ob=bpy.data.objects.new('Market • pendant',lamp)
    ob.location=local(x,y,z)
    g.c.objects.link(ob)

def arcade(g,box,post,text,slab,rng):
    # The first numbered walk slews east beyond the frontage, retaining
    # its connection with the westward 1839 addition.
    g.part('04 • Transverse passages and market paving')
    for j in range(46):
        y=14.777+1.988*j
        a=-1.22 if y<52 else 1.24
        b=47.85 if y<77 else 49.26
        for k in range(10):
            x=a+(b-a)*(k+.5)/10
            box('grit',x,y,.03,(b-a)/10,2,.235)
    for y in [19.75,57.5,82.5]:
        for j in range(69):
            for k in range(-2,3):
                box('walk' if j%5 else 'stain',1.39+.663*j,y+k*.58,.15,.652,.566,.032)
    avenues=[4.8,16.57,29.86,42.67]
    for k,x in enumerate(avenues):
        for j in range(105):
            for t in [-1,0,1]:
                box('walk' if t==0 else 'stain',x+t*.94,22+j*.68,.148,.928,.674,.024)
        for j in range(8):
            y=20+j*10.35
            # Each visible pendant also illuminates the lettering and goods
            # below it. The shop windows otherwise leave the shelves in silhouette.
            lighting(g,x,y,3.62,184 if j<5 else 138)
            post('iron',x,y,4.137,5.746,.024)
            g.post('green',x,y,[(4.049,.33),(4.27,.091),(4.38,.065),(4.44,0)],12)
            post('lantern',x,y,3.966,4.118,.154)
    # Central Avenue and the east-west connections have open sightlines.
    # The stalls face out to the footways, with occasional produce trays.
    g.part('05 • Back-to-back stalls | provisions and flowers')
    trades=['GREENGROCER','FLOWERS','SHOES','BAKERY','BOOKSHOP','BUTCHER','TEAS','DAIRY','CAFE','PRINTS']
    paints=['green','claret','blue','white','dark','oak']
    for k,(left,right) in enumerate([(-1.21,2.66),(6.94,14.41),(18.79,27.65),(32.06,40.44),(44.87,47.53)]):
        for j,(a,b,n) in enumerate([(22,54.27,7),(60.44,79.77,4),(85.18,93.12+k*2.65,3)]):
            if k==0 and j>0:continue
            pitch=(b-a)/n
            xc=(left+right)/2
            box('stucco',xc,(a+b)/2,2.143,right-left,b-a,4.017)
            for d in [-1,1]:
                y=a if d<0 else b
                box('green',xc,y,2.976,right-left,.207,.42)
                box('lamplit',xc,y+d*.027,1.677,right-left-.41,.092,1.77)
                for v in range(6):
                    box('green',left+(v+.5)*(right-left)/6,y+d*.096,1.675,.075,.134,1.854)
                box('grit',xc,y+d*.083,.714,right-left,.309,.134)
                if d<0:
                    text('white',trades[(j*2+k)%10],xc,y-.11,2.973,.23)
            for idx in range(n):
                y=a+pitch*(idx+.5)
                for d in [-1,1]:
                    if (k==0 and d<0) or (k==4 and d>0):continue
                    x=left if d<0 else right
                    m=rng.choice(paints)
                    if j==0 and (k,d) in ((2,1),(3,-1)):
                        from wares import display
                        rng.random()  # Keep stock on distant aisles stable.
                        display(g,x,y,d,idx,pitch,lighting)
                        continue
                    box(m,x+d*.05,y,1.712,.172,pitch-.044,3.112)
                    box('lamplit' if rng.random()<.61 else 'glass',x+d*.154,y,1.63,.083,pitch-.231,2.011)
                    box(m,x+d*.089,y,2.972,.344,pitch-.04,.45)
                    for t in [0,.25,.5,.75,1]:
                        box(m,x+d*.195,y+pitch*(t-.5),1.622,.143,.082,2.18)
                    for z in [.624,2.29,3.184]:
                        box(m,x+d*.191,y,z,.227,pitch,.088)
                    box('warm',x+d*.2,y,2.717,.137,pitch-.32,.036)
                    # Recessed shelving, tins, jars, wooden crates and
                    # shutters under the roof lanterns. Keep the walk free.
                    if j<=1:
                        goods=Random(10000*j+97*k+7*idx+d)
                        for level in range(3):
                            z=.715+.478*level
                            box('oak',x+d*.263,y,z,.188,pitch-.17,.056)
                            count=goods.randint(6,12)
                            for item in range(count):
                                if goods.random()<.2:continue
                                cy=y+(pitch-.43)*((item+.5)/count-.5)
                                ht=goods.uniform(.16,.363)
                                paint=goods.choice(['green','paper','gold','claret','oak','stain','blue'])
                                if (idx+k+level)%3:
                                    box(paint,x+d*.283,cy,z+.03+ht/2,.121,.17,ht)
                                    box('paper',x+d*.351,cy,z+.057+ht/2,.012,.106,.066)
                                else:
                                    post(paint,x+d*.281,cy,z+.029,z+ht,.083)
                                    post('gold',x+d*.281,cy,z+ht,z+ht+.038,.074)
                        if idx%2==0:
                            box(m,x+d*.441,y,3.253,.985,pitch-.021,.081)
                            for l in range(14):
                                box(m if l%2 else 'paper',x+d*.91,y+(l-6.5)*(pitch-.021)/14,3.13,.053,(pitch-.021)/14,.215)
                        if idx%3==1:
                            box('iron',x+d*.667,y,3.822,1.302,.072,.061)
                            box(m,x+d*.978,y,3.477,.772,.075,.539)
                            text('paper' if m!='white' else 'green',trades[(idx*3+k*2+2*d)%10],x+d*.978,y-.043,3.477,.133)
                    if j==0:
                        text('white' if m!='white' else 'green',trades[(idx*3+k*2+2*d)%10],x+d*.273,y,2.969,.227,d*pi/2)
                    if j==0 and (k+idx)%3==1:
                        box('oak',x+d*.50,y,.59,.655,2.549,.842)
                        for t in range(9):
                            for l in range(2):
                                xx=x+d*(.417+.22*l)
                                yy=y+(t-4)*.26
                                post('leaf6' if t<4 else 'red',xx,yy,.975,1.133,.099)
    g.part('06 • Ironwork | trussed lanterns, clerestories and slate')
    # Separately pitched, open-sided roof lanterns admit overcast skylight.
    for k,x in enumerate(avenues):
        y0=13.595;y1=93.42+k*3.274
        h=7.65+.237*k
        w=[5.69,6.69,6.7,6.03][k]
        depth=y1-y0;mid=(y0+y1)/2
        for d in (-1,1):
            x0=x+d*w;x1=x+d*1.22
            slab('slate',(x0,mid,4.996),(x1,mid,h-1.477),depth,.118)
            slab('claret',(x0,mid,4.91),(x1,mid,h-1.588),depth,.109)
            slab('lead',(x+d*1.319,mid,h-.34),(x,mid,h),depth,.095)
            box('white',x1,mid,h-1.563,.145,depth,.186)
            box('white',x1,mid,h-.35,.168,depth,.17)
            box('lead',x0,mid,5.02,.266,depth,.203)
        box('zinc',x,mid,h+.04,.122,depth,.078)
        count=round(depth/3.85)
        for j in range(count+1):
            y=y0+j*depth/count
            box('white',x,y,4.844,2*w,.129,.126)
            box('white',x,y,5.593,.074,.121,1.55)
            for d in (-1,1):
                edge=x+d*w
                slab('white',(edge,y,4.802),(x,y,h-1.34),.158,.143)
                slab('white',(x,y,4.865),(x+d*w*.546,y,h-2.304),.072,.078)
                for t in (0,.25,.5,.75):
                    if j==count and t:continue
                    box('white',x+d*1.22,y+t*depth/count,h-.973,.086,.066,1.239)
                if 21.8<y<54.21 or 60.5<y<79.7 or 85.2<y<94:
                    u=x+d*1.822
                    post('green',u,y,.137,1.026,.103)
                    post('white',u,y,1,4.915,.073)
                    for z,r in [(1,.123),(4.437,.108),(4.693,.151)]:
                        post('white',u,y,z,z+.122,r)
                    slab('white',(u,y,4.043),(x+d*.978,y,4.867),.069,.065)
        for u in [x-w,x+w]:
            post('iron',u,y1,.138,5,.079)
    # Suspended clock at the central crossing, raised above eye height.
    g.part('Market • Double-faced dial and ogee hanger')
    x=avenues[2];y=55.624;z=3.947
    # Paired scrolls return to the transverse tie. This is an invented dial.
    for s in (-1,1):
        points=[(x+s*(.193+.154*cos(a)),y+.086,z+.933+.154*sin(a)) for a in
                [(-.5+t/17*1.79)*pi for t in range(18)]]
        points.extend([(x+s*.035,y+.086,z+1.044),(x+s*.071,y+.086,z+1.221)])
        for a,b in zip(points,points[1:]):g.rod('green',a,b,.018,n=7)
    for h,r in [(.72,.085),(.935,.061),(1.11,.089)]:
        post('gold',x,y+.079,z+h,z+h+.061,r)
    g.rod('green',(x,y,z),(x,y+.194,z),.735,n=48)
    g.rod('gold',(x,y-.031,z),(x,y,z),.682,n=48)
    g.rod('white',(x,y-.06,z),(x,y-.03,z),.621,n=48)
    post('iron',x,y+.081,z+.682,5.18,.042)
    for side in [-1,1]:
        if side==1:
            g.rod('gold',(x,y+.191,z),(x,y+.225,z),.682,n=48)
            g.rod('white',(x,y+.224,z),(x,y+.255,z),.621,n=48)
        front=y+(.255 if side==1 else -.06)
        for rr,w,m in [(.61,.007,'gold'),(.515,.003,'umber'),(.329,.005,'gilt')]:
            for segment in range(72):
                a=tau*segment/72
                b=tau*(segment+1)/72
                g.rod(m,(x+rr*sin(a),front+side*.006,z+rr*cos(a)),
                        (x+rr*sin(b),front+side*.006,z+rr*cos(b)),w,n=6)
        for i in range(60):
            a=i*pi/30
            start=.518 if i%5==0 else .561
            g.rod('dark',(x+start*sin(a),front+side*.009,z+start*cos(a)),
                  (x+.59*sin(a),front+side*.009,z+.59*cos(a)),.013 if i%5==0 else .005,n=6)
            if i%5==0:
                text('dark',str(i//5 or 12),x-side*.441*sin(a),front+side*.014,z+.441*cos(a),.114,0 if side==-1 else pi)
        for a,r,d in [(-.986,.308,.024),(.733,.472,.016)]:
            g.rod('dark',(x+side*.081*sin(a),front+side*.038,z-.081*cos(a)),
                  (x-side*r*sin(a),front+side*.038,z+r*cos(a)),d)
        g.rod('gold',(x,front+side*.026,z),(x,front+side*.08,z),.049,n=14)
    # Interior colour comes from individual objects, with clear space
    # around the crossing and the market clock.
    g.part('07 • Florists and hanging decorations')
    for x,y in [(7.67,21.423),(14.224,53.022),(26.851,21.42),(20.01,54.79),(39.389,54.79)]:
        box('green',x,y,.578,1.348,.712,.848)
        for z in (.315,.729,.954):
            box('oak',x,y,z,1.398,.761,.062)
        for j in range(3):
            u=x+(j-1)*.433
            g.post('zinc',u,y,[(1.009,.129),(1.249,.171),(1.254,.181),(1.269,.182),(1.278,.165),(1.061,.137)])
            for n in range(9):
                a=n*2.399
                dx=cos(a)*.169;dy=sin(a)*.169
                h=rng.uniform(1.449,1.739)
                bud=(u+dx,y+dy,h)
                g.rod('green',(u+dx*.2,y+dy*.2,1.209),bud,.009,n=5)
                g.face('leaf2',(u+dx*.5,y+dy*.5,h-.2),(u+dx+dy*.29,y+dy-dx*.29,h-.12),
                       (u+dx*1.45,y+dy*1.45,h-.077),(u+dx-dy*.29,y+dy+dx*.29,h-.12))
                colour=rng.choice(('red','claret','leaf6','white','paper'))
                g.post(colour,u+dx,y+dy,[(h-.026,0),(h,.046),(h+.07,.072),(h+.074,0)],6)
    for i,x in enumerate(avenues):
        for j,y in enumerate([26.4,34.6,42.8,67.2,76.3]):
            def P(t):
                return (x-2.169+t*4.338,y+.638*t,4.751-.403*4*t*(1-t))
            for k in range(11):
                p,q=P(k/11),P((k+1)/11)
                g.rod('green',p,q,.009,n=4)
                u,v,z=P((k+.5)/11)
                g.face(('claret','white','green','gold','blue','brick')[(i+j+k)%6],
                       p,q,(u+.081,v-.049,z-.325))
