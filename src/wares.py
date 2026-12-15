# SPDX-License-Identifier: GPL-3.0-or-later
"""Loose stock, cabinet fronts and shop signs designed for the covered aisles.

Products are made from geometry. No image files, commercial names, municipal
devices or scanned labels are used. Each bay has a separate random stream.
"""
from math import sin,cos,pi,tau
from random import Random

# Two runs down the third avenue, south to north. Alternative patterns on
# the other aisles are built by covered.py with a lower level of detail.
WEST = ('FRUIT & VEG','SECONDHAND BOOKS','THE TEA ROOM','BREAD','FLOWERS','FRUIT & VEG','PRESERVES')
EAST = ('BAKERY','FLOWERS','PRESERVES','BOOKBINDING','SECONDHAND BOOKS','BAKERY','TEA & SPICES')
PALETTE = ('claret','green','blue','oak','sage','umber','teal')
SPINES = ('blue','claret','green','paper','umber','teal','oak','dark','sage')

def display(g,x,y,d,idx,pitch,lighting):
    title=(WEST if d==1 else EAST)[idx]
    m=PALETTE[(idx+3*d)%len(PALETTE)]
    rng=Random(1741+idx*7+d)
    half=pitch*.5
    g.part(f'Avenue 3 • {title.title()} {idx+1}'+(' W' if d>0 else ' E'))
    def p(u,v,z):return (x+d*u,y+v,z)
    def box(mat,u,v,z,a,b,c):g.box(mat,p(u,v,z),(a,b,c))
    def turned(mat,u,v,z,profile,n=12):
        xx,yy,_=p(u,v,z)
        g.post(mat,xx,yy,[(z+h,max(.0005,r)) for h,r in profile],n)
    def band(mat,u,v,z,r,h,n=10):
        turned(mat,u,v,z,[(0,r),(.88*h,r),(h,r*.89),(h,.0005)],n)
    def caption(mat,word,u,v,z,h):g.text(mat,word,p(u,v,z),h,d*pi/2)
    def oval(mat,u,v,z,a,b,c,rot=0,n=9):
        vs=[];fs=[]
        for j,t in enumerate((-.987,-.78,-.4,.095,.54,.86,.991)):
            scale=(1-t*t)**.5
            for i in range(n):
                q=tau*i/n
                i0=scale*cos(q)*a
                i1=scale*sin(q)*b
                vs.append(p(u+i0*cos(rot)-i1*sin(rot),v+i0*sin(rot)+i1*cos(rot),z+c*t))
                if j:
                    a0=(j-1)*n+i;a1=(j-1)*n+(i+1)%n
                    fs.append((a0,a1,a1+n,a0+n) if d>0 else (a0+n,a1+n,a1,a0))
        fs.extend([tuple(reversed(range(n))),tuple(range(6*n,7*n))] if d>0 else
                  [tuple(range(n)),tuple(reversed(range(6*n,7*n)))])
        g.mesh(mat,vs,fs,True)
    def blade(mat,a,b,w):
        i,j,k=a;u,v,t=b
        g.face(mat,p(*a),p((i+u)/2+w,(j+v)/2-w,(k+t)/2+.026),
               p(*b),p((i+u)/2-w,(j+v)/2+w,(k+t)/2+.017))
    def book(v,z,span):
        start=v-span/2+.03
        stop=v+span/2-.015
        while start+.048<stop:
            w=min(rng.uniform(.031,.072),stop-start)
            h=rng.uniform(.172,.351);dep=rng.uniform(.167,.227)
            cover=rng.choice(SPINES)
            centre=start+w/2
            box('vellum',.18+dep/2,centre,z+h*.5,dep,w-.005,h-.018)
            for side in (-1,1):
                box(cover,.184+dep/2,centre+side*(w*.5-.002),z+h/2,dep+.008,.004,h)
            band(cover,.182+dep,centre,z,w/2,h,7)
            for off in (.034,h-.031,h-.044):
                box('gilt',.18+dep+w*.5,centre,z+off,.006,w*.76,.003)
            if rng.random()<.42:box('paper',.181+dep+w*.5,centre,z+h*.65,.007,w*.67,.042)
            start+=w+.002
    def bottle(v,z,j):
        # Glass preserves, swing-top bottles, printed bands and crimped lids.
        h=rng.uniform(.221,.314) if j%3 else .163
        r=.055 if h>.2 else .076
        u=.338+rng.uniform(-.018,.014)
        paint=rng.choice(('teal','cider','greenGlass','claret','glaze'))
        turned(paint,u,v,z,[(0,r*.89),(.012,r),(.65*h,r),(.72*h,.91*r),
               (.8*h,r*.47),(.96*h,r*.47),(.99*h,r*.56),(h,r*.56),(h,0)])
        band('gilt' if j%2 else 'paper',u,v,z+h,r*.56,.021)
        band('vellum' if j%4 else 'sage',u,v,z+.045,r*1.015,h*.29)
        box('umber',u+r*1.024,v,z+.041+h*.155,.006,r,.011)
    def arrangement(v,z,large=False):
        s=1.44 if large else 1
        u=.464 if large else .312
        turned('zinc',u,v,z,[(0,.064*s),(.147*s,.091*s),(.15*s,.099*s),(.16*s,.099*s),
               (.161*s,.088*s),(.1*s,.08*s)],11)
        for j in range(9 if large else 6):
            a=j*2.388+rng.uniform(-.19,.19)
            dx=cos(a)*(.11 if j else .022)*s
            dy=sin(a)*.11*s
            top=z+rng.uniform(.244,.348)*s
            bud=(u+dx,v+dy,top)
            g.rod('green',p(u,v,z+.091*s),p(*bud),.0039*s,n=5)
            blade('leaf4',(u+dx*.49,v+dy*.49,z+.151*s),(u+dx*1.51,v+dy*1.41,top-.028),.012*s)
            color=rng.choice(('red','saffron','shell','paper','white','rosebud'))
            for h in range(5):
                q=h*tau/5+a
                oval(color,bud[0]+.021*s*cos(q),bud[1]+.021*s*sin(q),top,
                     .025*s,.017*s,.023*s,q,6)
            oval('saffron',*bud[:2],top+.016*s,.017*s,.017*s,.018*s,n=6)
    def box_of_goods(v,z,w,j,bread=False):
        u=.485
        box('oak',u,v,z,.49,w,.042)
        for side in (-1,1):
            for t in (.041,.104):
                box('cane',u+side*.237,v,z+t,.022,w,.049)
                box('cane',u,v+side*(w-.019)*.5,z+t,.45,.022,.053)
            for h in (-1,1):box('oak',u+side*.209,v+h*(w-.069)*.5,z+.077,.039,.046,.16)
        if bread:
            for k in range(4):
                cx,cy=u+rng.uniform(-.018,.018),v+(k-1.5)*w*.223
                oval('crust' if k%2 else 'cane',cx,cy,z+.109,.196,w*.11,.102,.08,12)
                for l in (-1,0,1):
                    oval('crumb',cx+l*.081,cy,z+.208-.011*abs(l),.012,.058,.005,.35,7)
        else:
            fruit=['apple','saffron','pippin','plum','cider'][j%5]
            for row in range(3):
                for k in range(5):
                    for level in range(2):
                        if level and (row==2 or k==4 or rng.random()<.14):continue
                        uu=u+(row-1+.46*level)*.137+rng.uniform(-.01,.01)
                        vv=v+(k-2+.47*level)*w*.176+rng.uniform(-.009,.01)
                        h=z+.09+.102*level
                        r=rng.uniform(.055,.069)
                        oval(fruit,uu,vv,h,r,r*.93,r*1.046,0,8)
                        if level and k%2==0:blade('leaf4',(uu,vv,h+r*.9),(uu+.047,vv-.023,h+r+.017),.006)
        box('dark',.746,v,z+.086,.014,.211,.097)
        box('vellum',.754,v,z+.093,.005,.125,.008)
        box('vellum',.754,v,z+.07,.005,.069,.006)
    def tray(v,z,span):
        for j in range(4):
            cy=v+(j-1.5)*span/4
            h=.094+rng.uniform(-.01,.016)
            oval('crust' if j%3 else 'crumb',.31,cy,z+.059,.097,.083,h*.64,.12,n=10)
            for k in (-1,0,1):
                oval('vellum',.32,cy+k*.042,z+.113-.011*abs(k),.048,.007,.005,.34,7)
    def shop_door(v):
        # A transom, brass push plate, rails, two fielded kick panels and panes.
        w=pitch/4-.085
        box('soot',.24,v,1.213,.152,w,2.164)
        for t in (-1,1):
            box(m,.341,v+t*(w/2-.045),1.204,.137,.088,2.146)
            box('gilt',.413,v+t*(w/2-.086),1.51,.014,.014,1.263)
            box('oak',.327,v+t*w*.201,.513,.08,w*.387,.51)
            box(m,.378,v+t*w*.201,.521,.027,w*.324,.425)
        box('lamplit',.329,v,1.51,.019,w-.183,1.242)
        for h in (.204,.811,2.167):
            box(m,.366,v,h,.111,w,.129)
            box('gilt',.425,v,h+.034,.014,w-.027,.009)
        for h in (1.319,1.811):
            box(m,.364,v,h,.046,w-.121,.031)
        for t in (-1,1):box(m,.369,v+t*w*.138,1.51,.047,.036,1.282)
        box('gilt',.426,v+w*.457,1.207,.021,.057,.418)
        g.rod('gilt',p(.488,v+w*.457,1.119),p(.488,v+w*.457,1.311),.018,n=9)
        for h in (1.119,1.311):
            g.rod('gilt',p(.414,v+w*.457,h),p(.487,v+w*.457,h),.018,n=9)
        box('grit',.349,v,.156,.459,w,.08)
        for t in (-1,1):g.rod('iron',p(.408,v,1.719),p(.433,v+t*.167,1.53),.004,n=4)
        box('dark',.435,v,1.446,.021,.37,.164)
        caption('vellum','OPEN',.45,v,1.445,.095)
    def tea_service(v,z,j):
        u=.321
        for t in (-1,0,1):
            y0=v+t*.297
            hue=rng.choice(('glaze','vellum','greenGlass','blue','cider'))
            if j%2==1:
                for k in range(4 if t==0 else 7):
                    turned('glaze' if k%3 else hue,u,y0,z+k*.023,
                           [(0,.058),(.007,.063),(.026,.113),(.037,.124),
                            (.042,.123),(.035,.096),(.013,.064),(.013,0)],16)
                continue
            turned(hue,u,y0,z,[(0,.041),(.006,.047),(.015,.044),(.027,.071),
                   (.062,.081),(.111,.076),(.119,.077),(.117,.067),(.076,.06),(.068,0)],16)
            band('gilt',u,y0,z+.103,.077,.008,16)
            for k in range(8):
                def point(i):return p(u,y0+.073+.043*sin(pi*i/8),z+.071+.039*cos(pi*i/8))
                g.rod(hue,point(k),point(k+1),.008,n=6)
    def hanging_baskets():
        for step,v in enumerate((-1.716,1.217)):
            height=2.051+.205*step
            u=.859
            box('iron',.6,v,2.804,.817,.027,.044)
            for i in range(3):
                a=i*tau/3
                g.rod('iron',p(u,v,2.809),p(u+.214*cos(a),v+.214*sin(a),height),.006,n=5)
            for i in range(7):
                band('cane' if i%2 else 'oak',u,v,height-.123+i*.018,.146+.011*i,.019,16)
            for k in range(19):
                a=k*2.399
                reach=rng.uniform(.106,.285)
                top=height+rng.uniform(-.086,.177)
                tip=(u+reach*cos(a),v+reach*sin(a),top)
                blade('leaf4' if k%3 else 'green',(u,v,height-.031),tip,.036)
                if k%2==0:
                    colour=rng.choice(('shell','rosebud','paper','red','saffron'))
                    for i in range(4):
                        q=tau*i/4
                        oval(colour,tip[0]+.023*cos(q),tip[1]+.023*sin(q),top,
                             .027,.021,.029,q,6)
    def menu(v):
        u=.76
        for t in (-1,1):
            for j in (-1,1):
                g.rod('cane',p(u+.163*j,v+.221*t,.145),p(u,v+.221*t,1.122),.022,n=5)
        box('cane',u+.042,v,.709,.054,.514,.722)
        box('soot',u+.079,v,.711,.029,.451,.661)
        for k,line in enumerate(('T E A','&','S C O N E S')):
            caption('vellum',line,u+.098,v,.919-k*.122,.068 if k!=1 else .085)
        for k,w in enumerate((.326,.232,.176)):box('paper',u+.101,v,.576-.041*k,.003,w,.005)
    # Recessed, timber-lined cabinets. A transom lamp grazes the stock.
    door=(3 if idx%2==0 else 0) if title not in ('FRUIT & VEG','BREAD') else -1
    sill=0 if door==3 else 3
    box(m,.056,0,1.674,.16,pitch-.036,3.072)
    box('oak',.15,0,1.603,.038,pitch-.152,2.078)
    box('paper' if idx%2 else 'sage',.176,0,1.589,.018,pitch-.205,1.903)
    box(m,.202,0,2.963,.229,pitch-.025,.445)
    caption('vellum',title,.322,0,2.957,.244 if len(title)<12 else .208)
    for z in (.289,.636,2.272,2.664,3.194):
        box(m,.244,0,z,.269,pitch-.02,.088)
        box('gilt',.384,0,z+.028,.011,pitch-.073,.011)
    for j in range(5):
        v=(j-2)*pitch/4
        box(m,.303,v,1.474,.274,.083,2.321)
        box('oak',.449,v,1.439,.025,.036,1.621)
        for z in (.661,2.206):
            box('gilt',.371,v,z,.149,.111,.038)
    for j in range(4):
        v=(j-1.5)*pitch/4
        box('lamplit',.236,v,2.481,.077,pitch/4-.098,.304)
        for i in (-1,0,1):
            box(m,.311,v+pitch*.063*i,2.474,.073,.017,.307)
        if j==door:
            shop_door(v)
            continue
        box('oak',.355,v,.461,.131,pitch/4-.175,.24)
        box(m,.425,v,.46,.024,pitch/4-.216,.185)
        for level in range(4):
            z=.719+.39*level
            span=pitch/4-.096
            box('oak',.319,v,z,.287,span,.052)
            box('cane',.463,v,z+.012,.019,span,.021)
            off=z+.028
            if title.startswith(('BOOK','SECOND')):book(v,off,span)
            elif title.startswith(('THE TEA','TEA &')):tea_service(v,off,level)
            elif title=='FLOWERS':
                for t in (-1,0,1):arrangement(v+t*.323,off)
            elif title in ('BREAD','BAKERY'):tray(v,off,span)
            else:
                for k in range(5):bottle(v+span*(k-2)*.186,off,k+level*5)
    box('warm',.423,0,2.236,.043,pitch-.33,.038)
    for v in (-1.13,1.13):
        lighting(g,x+d*.827,y+v,2.062,23 if title=='FLOWERS' else 16)
    if title=='FLOWERS':hanging_baskets()
    if title.startswith(('THE TEA','TEA &')):menu((sill-1.5)*pitch/4)
    if title in ('FRUIT & VEG','FLOWERS','BREAD','BAKERY'):
        num=4 if door<0 else 3
        centre=0 if door<0 else (.546 if door==0 else -.546)
        box('oak',.469,centre,.493,.618,num*.809+.054,.683)
        for j in range(num):
            v=centre+(j-(num-1)*.5)*.809
            box(m,.787,v,.487,.044,.762,.528)
            box('gilt',.815,v,.699,.018,.182,.025)
            if title=='FLOWERS':
                for t in (-.222,.22):arrangement(v+t,.84,True)
            else:box_of_goods(v,.846,.79,j+idx,title!='FRUIT & VEG')
        for z in (.192,.823):box('cane',.78,centre,z,.104,num*.809+.063,.042)
    if (idx+int(d>0))%3==0:
        # Stripes cut to a scalloped valance, aged brass rings and brackets.
        for k in range(17):
            v=(k-8)*pitch/17
            w=pitch/34
            mat=m if k%2 else 'vellum'
            g.face(mat,p(.12,v-w,3.547),p(.12,v+w,3.547),p(.961,v+w,3.077),p(.961,v-w,3.077))
            for j in range(7):
                def edge(t):
                    a=pi*t/7
                    return p(.959,v-w*cos(a),2.986-.111*sin(a))
                g.face(mat,edge(j),edge(j+1),p(.961,v-w*cos(pi*(j+1)/7),3.083),
                       p(.961,v-w*cos(pi*j/7),3.083))
        box('iron',.94,0,3.089,.033,pitch,.034)
    else:
        box('iron',.69,-half+.214,3.708,1.293,.045,.041)
        for u in (.604,1.168):
            g.rod('gilt',p(u,-half+.214,3.71),p(u,-half+.214,3.433),.013,n=8)
        v=-half+.214
        box('gilt',.886,v,3.278,.938,.055,.44)
        box(m,.886,v,3.278,.884,.065,.395)
        for side in (-1,1):
            g.text('vellum',title,p(.886,v+side*.037,3.278),min(.132,1.264/len(title)),pi if side>0 else 0)
    g.part('05 • Stalls beyond the junction')
