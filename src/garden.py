# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Physic Garden, Oxford. Metres, north front toward local +Y.

The buildings are keyed off the centre of Danby Gateway.
See docs/provenance.md and docs/carving.md for sources and assumptions.
"""
from math import pi, cos, sin, sqrt, atan2, hypot
from random import Random

def _box(g,m,x,y,z,w,d,h):
    g.box(m,(x,y,z),(w,d,h))

def _extr(g,m,v,t):
    """CCW profile viewed towards a negative principal axis, extruded by t."""
    n=len(v)
    g.mesh(m,v+[(x+t[0],y+t[1],z+t[2]) for x,y,z in v],
           [tuple(reversed(range(n))),tuple(range(n,n*2))]+
           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

def _relief(g,m,xz,y,d):
    _extr(g,m,[(x,y+d,z) for x,z in xz],(0,-d,0))

class _Frame:
    """Work in local elevation coordinates with +Y pointing outwards."""
    def __init__(self,g,x=0,y=0,a=0):
        self.g,self.x,self.y,self.a=g,x,y,a
        self.c,self.s=cos(a),sin(a)
    def p(self,v):
        x,y,z=v
        return self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y,z
    def box(self,m,p,b,angle=0):
        self.g.box(m,self.p(p),b,self.a+angle)
    def rod(self,m,p,q,r,r2=None,n=8):
        self.g.rod(m,self.p(p),self.p(q),r,r2,n)
    def mesh(self,m,v,f):
        self.g.mesh(m,[self.p(i) for i in v],f)

def _lathe(g,m,x,y,profile,n=16,aspect=1,ripple=0):
    v=[]
    for k,(z,r) in enumerate(profile):
        for j in range(n):
            a=j*pi*2/n
            w=r*(1+ripple*sin(7*a+k*.33))
            v.append((x+w*cos(a),y+aspect*w*sin(a),z))
    f=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    for k in range(len(profile)-1):
        for j in range(n):
            a=k*n+j
            b=k*n+(j+1)%n
            f.append((a,b,b+n,a+n))
    g.mesh(m,v,f)

def _ball(g,m,x,y,z,r,sy=1,sz=1,n=10):
    _lathe(g,m,x,y,[(z+sz*r*sin(a),r*cos(a)) for a in (-1.43,-.93,-.49,0,.49,.93,1.43)],n,sy)

def _arch(g,x,y,z,r,d,t,m='stone',n=23,relief=0):
    # Separate voussoirs with fine mortar lines.
    for i in range(n):
        a=i*pi/n+.0019
        b=(i+1)*pi/n-.0019
        ext=relief if i%2==1 else 0
        _relief(g,m if not ext else 'stain',[(x+s*cos(u),z+s*sin(u)) for s,u in
                ((r,a),(r+t,a),(r+t,b),(r,b))],y,d+ext)

def _archhead(g,x,y,z,r,d,h,m='ashlar',n=28):
    # Solid pack above a through arch. Summits subdivided so no concave n-gons.
    for i in range(n):
        a=pi*i/n
        b=pi*(i+1)/n
        l,q=x+r*cos(b),x+r*cos(a)
        _relief(g,m,[(l,z+r*sin(b)),(q,z+r*sin(a)),(q,h),(l,h)],y,d)

def _pyramid(g,m,x,y,z,r,h,d=1):
    g.mesh(m,[(x-r,y-d*r,z),(x+r,y-d*r,z),(x+r,y+d*r,z),(x-r,y+d*r,z),(x,y,z+h)],
           [(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)])

def _pediment(g,x,y,z,w,h,d):
    _relief(g,'stain',[(x-w/2,z),(x+w/2,z),(x,z+h)],y,d)
    for layer,off,rise,ht,m in ((0,.02,-.09,.105,'stone'),(1,.07,.015,.093,'stone'),(2,.135,.108,.068,'pale'),(3,.145,.177,.025,'lead')):
        for sign in (-1,1):
            a,b=(x-w/2,z),(x,z+h)
            if sign>0: a,b=b,(x+w/2,z)
            _relief(g,m,[(a[0],a[1]+rise),(b[0],b[1]+rise),(b[0],b[1]+rise+ht),(a[0],a[1]+rise+ht)],y-.04,d+off)
    for zz,dd,ww,hh,m in ((-.16,.07,-.12,.21,'stone'),(-.029,.15,.06,.072,'pale')):
        _box(g,m,x,y+d/2+dd/2,z+zz,w+ww,d+dd,hh)

def _rusticate(g,x,y,z,w,h,seed):
    """Rough-cut vermiculation in high relief on rusticated panels."""
    rand=Random(seed)
    nx=max(3,round(w/.060))
    nz=max(3,round(h/.060))
    v=[];f=[]
    for j in range(nz+1):
        for i in range(nx+1):
            a=rand.uniform(-.25,.25) if 0<i<nx else 0
            b=rand.uniform(-.25,.25) if 0<j<nz else 0
            v.append((x+w*((i+a)/nx-.5),y+rand.uniform(0,.057),z+h*((j+b)/nz-.5)))
            if i*j:
                k=len(v)-1
                f.extend(((k,k-1-nx,k-2-nx),(k,k-2-nx,k-1)))
    g.mesh('stain',v,f)

def _statue(g,x,y,z,sign,bust=False):
    from sculpt import effigy
    if bust:
        _lathe(g,'stone',x,y,[(z-.55,.155),(z-.38,.182),(z-.275,.32),(z-.229,.257)],28,.66,.13)
        effigy(g,x,y+.046,z,1.844,'danby',True,True)
    else:
        effigy(g,x,y+.037,z+.011,2.048,'charles1' if sign<0 else 'charles2',True)

def _column(g,x,y,z,h,r,rough=False):
    g.rod('stone',(x,y,z+.12),(x,y,z+h-.21),r,r*.86,24)
    _lathe(g,'stone',x,y,[(z+.026,r*1.21),(z+.08,r*1.25),(z+.134,r*1.19),(z+.15,r*1.04),(z+.201,r*1.06),(z+.215,r)],24)
    _lathe(g,'stone',x,y,[(z+h-.37,r*.89),(z+h-.34,r*.96),(z+h-.31,r*.92),(z+h-.25,r*.93),
        (z+h-.201,r*1.1),(z+h-.157,r*1.17),(z+h-.122,r*1.16)],24)
    for top,wd,ht,m in ((.05,2.66,.1,'pale'),(.108,2.4,.065,'stone'),(h-.096,2.35,.087,'stone'),(h-.032,2.6,.064,'pale')):
        _box(g,m,x,y,z+top,r*wd,r*wd,ht)
    if rough:
        for j in range(6):
            zz=z+.348+j*(h-.85)/5
            r1=r*(1.1-.025*j)
            rr=Random(int((x+15)*100)+j)
            n=48; v=[]; f=[]
            for row in range(8):
                for i in range(n):
                    a=(i+rr.uniform(-.3,.3))*2*pi/n
                    r2=r1*(1.053+rr.uniform(-.1,.11))
                    v.append((x+r2*cos(a),y+r2*sin(a),zz+.315*(row+(rr.uniform(-.26,.26) if row not in (0,7) else 0))/7))
                    if row:
                        a1=row*n+i;b1=row*n+(i+1)%n
                        f.extend(((a1-n,b1-n,b1),(a1-n,b1,a1)))
            f.extend([tuple(reversed(range(n))),tuple(range(7*n,8*n))])
            g.mesh('stain',v,f)

def _gateway_front(g,main):
    # Each front faces +Y. Wall datum is zero.
    for side in (-1,1):
        x=3.03*side
        for z,d,h,w,m in ((.12,.57,.24,3.06,'stain'),(.26,.483,.11,2.98,'stone'),(.624,.39,.63,2.90,'stone'),
              (.99,.475,.105,2.96,'stone'),(1.115,.567,.146,3.05,'stone'),(1.236,.48,.087,2.96,'pale')):
            _box(g,m,x,d/2-.025,z,w,d+.05,h)
        # Semicircular niche over profiled pendant brackets.
        _box(g,'soot',x,.018,4.19,1.025,.08,1.84)
        _relief(g,'soot',[(x+.513*cos(k*pi/16),5.11+.513*sin(k*pi/16)) for k in range(17)],-.01,.067)
        _arch(g,x,.039,5.11,.514,.14,.117,'stone',15)
        for s in (-1,1):
            _box(g,'stone',x+s*.572,.089,4.19,.116,.15,1.862)
        for zz,wd,d,ht in ((2.69,.647,.11,.093),(2.871,.782,.164,.27),(3.023,.875,.233,.098),
                            (3.113,.936,.319,.075),(3.205,1.062,.41,.114)):
            _box(g,'stone',x,d/2,zz,wd,d,ht)
        if main:
            _statue(g,x,.206,3.25,side)
        _box(g,'stone',x,.066,2.028,1.05,.177,.621)
        _rusticate(g,x,.154,2.028,1.024,.594,42+side)
        for xx in (x-.982,x+.982):
            _box(g,'stone',xx,.43,.662,.859,.67,1.268)
            _box(g,'stone',xx,.4,.135,.99,.91,.259)
            _box(g,'stone',xx,.402,1.132,.944,.885,.172)
            _box(g,'pale',xx,.418,1.246,.881,.813,.065)
            _column(g,xx,.362,1.28,4.665,.288,True)
            _box(g,'stone',xx,.303,6.214,.657,.688,.537)
            _box(g,'pale',xx,.34,6.468,.803,.848,.112)
        _pediment(g,x,-.048,6.794,3.37,.659,.778)
        _ball(g,'stone',x,.79,6.985,.136,.74,1.14)
        for j in range(11):
            _box(g,'stone' if j%2==0 else 'stain',side*1.662,.101,.181+.353*j,.383,.219,.344)
            if j%2: _rusticate(g,side*1.662,.208,.181+.353*j,.344,.342,13+j)
    _arch(g,0,.035,3.877,1.47,.134,.365,'stone',15,.074)
    _relief(g,'stain',[(-.226,5.329),(.226,5.329),(.347,5.95),(-.347,5.95)],.152,.166)
    _ball(g,'stone',0,.285,5.712,.197,.574,1.182)
    _box(g,'stone',0,.118,5.982,8.615,.265,.095)
    _box(g,'stone',0,.122,6.432,8.675,.293,.078)
    _box(g,'stone',0,.185,6.533,8.712,.393,.112)
    _box(g,'stone',0,.153,6.682,2.945,.325,.232)
    _pediment(g,0,-.104,6.833,8.864,1.843,.349)
    _box(g,'soot',0,.252,7.235,.889,.059,.85)
    _relief(g,'soot',[(.444*cos(k*pi/16),7.656+.444*sin(k*pi/16)) for k in range(17)],.24,.042)
    _arch(g,0,.261,7.656,.447,.091,.115,'stone',13)
    for side in (-1,1):
        _box(g,'stone',.501*side,.304,7.235,.113,.109,.851)
        x=.977*side
        _ball(g,'stone',x,.266,7.207,.273,.58,1.196,12)
        for j in range(12):
            a=j*pi/6
            _ball(g,'stain',x+.282*cos(a),.384,7.23+.35*sin(a),.067,.84,1.029,8)
    if main: _statue(g,0,.38,7.396,1,True)

def _masonry(g,x0,x1,y,height=4.22):
    w=x1-x0
    x=(x1+x0)/2
    if w<.004: return
    _box(g,'ashlar',x,y,(height-.15)/2,w,.716,height+.15)
    _box(g,'stain',x,y,.115,w,.80,.339)
    _box(g,'stone',x,y,.361,w,.791,.133)
    _box(g,'stone',x,y,height-.106,w,.794,.121)
    _box(g,'stain',x,y,height-.011,w,.961,.083)
    n=max(1,round(w/.846))
    rand=Random(n+19)
    for i in range(n):
        xx=x0+(i+.5)*w/n
        d=w/n-.006 if w/n>.02 else w/n
        dz=height+.023+rand.random()*.014
        _extr(g,rand.choice(('stone','stain','stone')),[(xx-d/2,-.472+y,dz),(xx-d/2,.472+y,dz),
                         (xx-d/2,.13+y,dz+.279),(xx-d/2,-.13+y,dz+.279)],(d,0,0))

def wall(g,length):
    """Garden walls beyond the north frontage."""
    _masonry(g,0,length,0,4.62)
    for i in range(max(0,round(length/8)-1)):
        x=(i+1)*length/round(length/8)
        _box(g,'ashlar',x,0,2.26,.71,1.104,4.656)
        _box(g,'stone',x,0,4.653,.822,1.244,.233)
        _pyramid(g,'stain',x,0,4.766,.403,.206,1.51)

def railing(g,length):
    """High Street frontage rail, z0 at pavement surface."""
    n=max(1,round(length/.145))
    _box(g,'stain',length/2,0,.048,length,.297,.268)
    for i in range(max(1,round(length/1.17))):
        w=length/max(1,round(length/1.17))
        _box(g,'stone',w*(i+.5),0,.229,max(.001,w-.007),.34,.106)
    for z in (.389,1.403,1.543):
        _box(g,'iron',length/2,0,z,length,.058,.031)
    for i in range(n+1):
        x=length*i/n
        big=i%15==0 or i==n
        r=.031 if big else .0115
        h=1.687 if big else 1.606
        _box(g,'iron',x,0,(h+.266)/2,r*2,r*2,h-.266)
        _pyramid(g,'iron',x,0,h,r*1.85,.105 if big else .067)
        if big:
            _box(g,'iron',x,0,h-.036,.099,.099,.072)
            _box(g,'iron',x,0,.34,.093,.093,.14)
            if i%30==0:
                g.rod('iron',(x,-.015,1.368),(x,-.47,.018),.017)

def gate(g):
    g.part('Danby Gateway | stone vault · 1632')
    for s in (-1,1):
        _box(g,'ashlar',s*2.957,0,3.337,2.977,4.97,6.858)
    _archhead(g,0,-2.485,3.877,1.47,4.97,6.766)
    _relief(g,'stone',[(-4.41,6.743),(4.41,6.743),(0,8.614)],-2.41,4.82)
    for side in (-1,1):
        _box(g,'lead',side*2.207,0,7.716,.043,4.97,.042)
        a,b=sorted((0,side*4.422))
        g.mesh('lead',[(a,-2.45,8.661-abs(a)*.421),(b,-2.45,8.661-abs(b)*.421),
                      (b,2.45,8.661-abs(b)*.421),(a,2.45,8.661-abs(a)*.421)],[(0,1,2,3)])
        for y in (-2.45,-1.153,1.153,2.45):
            _box(g,'stone',side*1.425,y,1.945,.113,.266,3.89)
    for y in (-2.45,-1.153,1.153,2.45):
        _arch(g,0,y-.133,3.877,1.369,.266,.117)
    for side in (-1,1):
        g.part('Danby | north, effigies' if side>0 else 'Danby | garden elevation')
        _gateway_front(_Frame(g,0,2.484*side,0 if side>0 else pi),side>0)
    g.part('Danby | iron leaves · eastern postern')
    for s in (-1,1):
        for x in (.045,1.361):
            _box(g,'iron',s*x,2.555,.847,.072,.072,1.586)
            _ball(g,'iron',s*x,2.555,1.669,.066)
            _pyramid(g,'iron',s*x,2.555,1.724,.035,.083)
        for z in (.103,1.387,1.469):
            _box(g,'iron',s*.7,2.555,z,1.308,.069,.04)
        for i in range(1,13):
            _box(g,'iron',s*(.05+.101*i),2.555,.803,.019,.027,1.412)
        for z in (.241,.765,1.246):
            _ball(g,'iron',s*.047,2.555,z,.057,1.5,1.1)
    _masonry(g,-5.842,-4.42,2.02)
    _masonry(g,4.42,7.33,2.02)
    _masonry(g,8.874,23.423,2.02)
    _archhead(g,8.102,1.662,1.963,.772,.716,4.22)
    _arch(g,8.102,2.371,1.963,.772,.176,.265,'stone',13,.065)
    for s in (-1,1):
        for j in range(7):
            _box(g,'stain' if j%2 else 'stone',8.102+s*.891,2.441,.14+j*.281,.245,.189,.277)
    _box(g,'stone',8.102,2.02,4.242,1.548,.955,.157)
    _box(g,'stain',8.102,2.02,4.397,1.553,.561,.185)
    # Small plaque in the wall.
    _box(g,'pale',5.876,2.399,1.98,1.046,.059,.474)
    for x in (5.427,6.324):
        for z in (1.794,2.168):
            _ball(g,'iron',x,2.43,z,.014)
    g.part('Garden | Admissions pavilion')
    _box(g,'oak',14.8,-5.1,1.483,7.2,6.6,3.09)
    _box(g,'lead',14.8,-5.1,3.059,7.622,7.041,.179)
    for f,w in ((_Frame(g,14.8,-1.8),7.2),(_Frame(g,14.8,-8.4,pi),7.2),(_Frame(g,11.2,-5.1,pi/2),6.6),(_Frame(g,18.4,-5.1,-pi/2),6.6)):
        _box(f,'glass',0,.018,1.845,w-.2,.047,1.581)
        for i in range(11):
            _box(f,'oak',(i-5)*(w-.15)/10,.057,1.5,.08,.128,2.932)
        for z in (1.042,2.632):
            _box(f,'oak',0,.061,z,w,.173,.122)

def _sash(g,x,z,w,h,kind='plain',lights=3):
    # z denotes bottom rail. 180 mm deep masonry cheeks, glazing in front of dark interior.
    _box(g,'dark',x,-.231,z+h/2,w+.015,.052,h+.015)
    _box(g,'glass',x,-.169,z+h/2,w,.058,h)
    for s in (-1,1):
        _box(g,'white',x+s*(w/2-.039),-.121,z+h/2,.075,.091,h)
        _box(g,'lead',x+s*(w/2-.071),-.086,z+h/2,.014,.024,h)
        if kind=='scroll':
            _box(g,'stone',x+s*(w/2+.089),.05,z+h/2,.178,.124,h+.11)
            _box(g,'pale',x+s*(w/2+.14),.119,z+h/2,.064,.061,h+.22)
    for i in range(1,lights):
        _box(g,'white',x-w/2+i*w/lights,-.113,z+h/2,.024,.065,h-.072)
    for i in range(1,4 if h<2 else 6):
        _box(g,'white',x,-.106,z+h*i/(4 if h<2 else 6),w-.084,.062,.021)
    for zz in (z+.028,z+h/2,z+h-.028):
        _box(g,'white',x,-.098,zz,w-.068,.09,.064)
    _box(g,'stone',x,.021,z-.064,w+.264,.392,.128)
    _box(g,'stain',x,.069,z-.149,w+.069,.184,.057)
    top=z+h
    if kind=='key':
        _relief(g,'stone',[(x-.146,top),(x+.146,top),(x+.233,top+.343),(x-.233,top+.343)],-.022,.151)
        _relief(g,'stain',[(x-.127,top+.039),(x+.127,top+.039),(x+.176,top+.286),(x-.176,top+.286)],.121,.051)
    if kind=='scroll':
        for s in (-1,1):
            xx=x+s*(w/2+.087)
            _box(g,'stone',xx,.136,top+.106,.127,.234,.275)
            for zz,r in ((top-.046,.073),(top+.17,.108)):
                g.rod('stone',(xx-.082,.235,zz),(xx+.082,.235,zz),r,r,12)
                g.rod('pale',(xx-.092,.235,zz),(xx+.092,.235,zz),r*.61,r*.61,12)
        for zz,ww,d,h0 in ((.064,.286,.156,.127),(.171,.362,.208,.062),(.289,.674,.437,.118),(.39,.79,.474,.09)):
            _box(g,'stone',x,d/2-.014,top+zz,w+ww,d,h0)

def _door(g,x,w,h):
    _box(g,'oak',x,-.125,h/2,w,.116,h)
    for s in (-1,1):
        _box(g,'stone',x+s*(w/2+.087),.051,h/2,.173,.168,h)
        for z in (.434,1.425,2.275):
            _box(g,'dark',x+s*w*.232,-.062,z,w*.369,.024,.593)
            _box(g,'green',x+s*w*.232,-.043,z,w*.333,.052,.525)
    _box(g,'stone',x,.146,h+.081,w+.561,.42,.162)
    _box(g,'stone',x,.067,.046,w+.21,.502,.103)
    _ball(g,'gold',x+.163,.027,.931,.052,1.29)

def _elevation(g,width,height,holes,base='ashlar',rustic=0):
    """Carve wall panels around each window. Input consists of x,sill,width,height,type."""
    levels=sorted(set([-.12,height]+[v for a in holes for v in (a[1],a[1]+a[3])]))
    for z,b in zip(levels,levels[1:]):
        if b-z<.0001: continue
        spans=sorted((x-w/2,x+w/2) for x,s,w,h,*_ in holes if s<=z+.00001 and s+h>=b-.00001)
        start=-width/2
        for l,r in spans+[(width/2,width/2)]:
            if l-start>.001:
                _box(g,base,(start+l)/2,-.181,(z+b)/2,l-start,.362,b-z)
                if rustic>0 and z<rustic:
                    for i in range(int(rustic/.349)+1):
                        a=max(i*.349,z)
                        c=min((i+1)*.349-.016,b,rustic)
                        if c-a>.005:
                            _box(g,'stone',(start+l)/2,.013,(a+c)/2,l-start,.049,c-a)
            start=r
    for x,z,w,h,kind,*lights in holes:
        if kind=='door': _door(g,x,w,h)
        else: _sash(g,x,z,w,h,kind,*lights)

def _courses(g,w,d,x,y,z,mode=0):
    # Continuous string course or stepped eaves cornice.
    seq=([(-.24,.052,.111,'stain'),(-.136,.121,.103,'stone'),(-.04,.171,.09,'stone'),(.024,.192,.049,'pale')]
        if mode==0 else [(-.414,.042,.14,'stone'),(-.305,.133,.08,'pale'),(-.201,.167,.133,'stain'),
             (-.091,.239,.087,'stone'),(-.013,.313,.084,'stone'),(.055,.314,.053,'lead')])
    for off,over,h,m in seq: _box(g,m,x,y,z+off,w+2*over,d+2*over,h)

def _hip(g,x,y,z,w,d,rise,ridge,material='slate'):
    verts=[(x+a*w*.5,y+b*d*.5,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(x-ridge*.5,y,z+rise),(x+ridge*.5,y,z+rise)]
    g.mesh(material,verts,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)])
    for i,j in ((0,4),(1,5),(2,5),(3,4),(4,5)):
        g.rod('lead',verts[i],verts[j],.051,.051,7)

def _stack(g,x,y,h):
    _box(g,'ashlar',x,y,h-1.482,1.286,.721,2.968)
    for z,m,w,d,a in ((-.428,'stone',1.404,.85,.161),(-.229,'stain',1.31,.792,.208),(-.078,'stone',1.507,.911,.156)):
        _box(g,m,x,y,h+z,w,d,a)
    for i in range(-1,2):
        _lathe(g,'brick',x+.399*i,y,[(h,.159),(h+.115,.151),(h+.586,.117),(h+.596,.146),(h+.652,.144)],12)
        g.rod('soot',(x+.399*i,y,h+.651),(x+.399*i,y,h+.655),.109)

def _downpipe(g,x,h):
    g.rod('iron',(x,.126,.206),(x,.126,h-.387),.048,.048,10)
    g.rod('iron',(x,.126,h-.387),(x,.239,h-.215),.048)
    g.rod('iron',(x,.126,.206),(x,.25,.111),.051)
    _box(g,'iron',x,.189,h-.183,.224,.241,.184)
    for i in range(1,int(h/1.49)+1):
        z=i*1.49-.44
        _box(g,'iron',x,.051,z,.196,.098,.048)
        g.rod('iron',(x,.126,z-.027),(x,.126,z+.027),.063)

def lodge(g):
    """Townsend orangery / Underwood Library and Herbarium, eastern building."""
    g.part('Professor’s House | Underwood · High Street')
    w=16.7; d=11.3; north=6.85; south=north-d; cy=north-d/2
    # A recessed central mass behind cut-out exterior walls.
    _box(g,'ashlar',0,cy-.237,4.93,w-.681,d-1.166,10.084)
    columns=(-4.767,-1.589,1.589,4.767)
    for x0,span,xs,dist in ((-6.543,3.614,(-6.477,),north-.473),(0,9.472,(-3.178,0,3.178),north),(6.543,3.614,(6.477,),north-.473)):
        s=_Frame(g,x0,dist)
        holes=[(x-x0,.781,1.284,1.775,'plain') for x in xs]+[(x-x0,4.308,1.437,3.36,'scroll') for x in xs]
        _elevation(s,span,10.132,holes,'ashlar',3.212)
        if x0:
            # Wing wall returns connecting the shallow central projection.
            _box(g,'ashlar',(-4.8 if x0<0 else 4.8),north-.375,4.974,.29,.675,10.146)
    for x in columns:
        _column(g,x,north+.023,3.427,5.095,.348)
        _box(g,'stone',x,north-.026,3.217,.963,.983,.329)
    # The tall order has a deep frieze and projecting cornice.
    for z,h,over,m in ((3.163,.139,.112,'stone'),(3.293,.119,.136,'pale'),(3.392,.095,.052,'stone'),
                        (8.625,.216,.214,'stone'),(8.774,.102,.291,'pale'),(9.062,.474,.184,'stone'),
                        (9.339,.103,.293,'stone'),(9.451,.129,.376,'stone'),(9.555,.08,.438,'lead'),
                        (9.828,.451,.118,'ashlar'),(10.096,.109,.224,'stone')):
        _box(g,m,0,north-.046,z,10.16+2*over,.623+over,h)
    _courses(g,w,d-.473,0,cy-.2365,3.377)
    _courses(g,w,d-.473,0,cy-.2365,9.499,1)
    _box(g,'stone',0,cy-.237,10.106,w+.245,d-.236,.152)
    _box(g,'lead',0,cy-.237,10.203,w+.26,d-.224,.049)
    _hip(g,0,cy-.23,10.2,16.384,10.517,1.49,8.03)
    for s in (-1,1):
        f=_Frame(g,8.35*s,cy-.2365,-s*pi/2)
        _elevation(f,d-.473-.641,10.128,[(x,z,1.27,h,'key') for x in (-3.419,0,3.419)
                      for z,h in ((.779,1.778),(4.315,3.214))],'ashlar',3.21)
        for sy in (-1,1):
            _box(f,'stone',sy*5.202,.003,4.98,.439,.081,10.152)
        _downpipe(f,4.793,9.411)
        _stack(g,5.011*s,cy-.936,12.094)
        _downpipe(_Frame(g,0,north-.473),s*7.846,9.388)
    g.part('Professor’s House | Townsend · garden bay')
    _elevation(_Frame(g,0,south,pi),w,10.111,[(x,z,1.398,h,'key') for x in (-6.645,6.645) for z,h in ((.748,3.189),(5.56,3.042))])
    # Three-sided oriel. Cut each face independently so glazing follows the turn.
    poly=[(-5.162,south),(-3.062,-6.745),(3.062,-6.745),(5.162,south)]
    for k,((x0,y0),(x1,y1)) in enumerate(zip(poly,poly[1:])):
        width=hypot(x1-x0,y1-y0)
        f=_Frame(g,(x0+x1)/2,(y0+y1)/2,atan2(y0-y1,x0-x1))
        xs=(-1.952,0,1.952) if k==1 else (0,)
        _elevation(f,width+.063,10.082,[(x,z,1.224,h,'key') for x in xs for z,h in ((.748,3.189),(5.56,3.042)) if not (k==1 and x==0 and z<2)] +
                   ([(0,0,1.383,3.936,'door')] if k==1 else []))
        for z,h,d0 in ((.271,.228,.121),(4.538,.178,.1),(4.687,.12,.193),(9.22,.155,.129),(9.443,.22,.241),(10.094,.12,.129)):
            _box(f,'stone',0,.042,z,width+.178,d0+.105,h)
    _extr(g,'lead',[(a,b,10.073) for a,b in poly],(0,0,.092))

def daubeny(g):
    """Manley, Daubeny and Vines. Stepped OSM plan in one local frame."""
    # Each block carries its own cornice, sash spacing and eaves height.
    blocks=[
        ('Manley · west',-26.37,-13.496,-7.147,4.466,10.04,4),
        ('Daubeny · central laboratory',-13.496,6.723,-8.307,7.873,10.335,5),
        ('Daubeny · stair',6.723,10.336,-8.208,5.538,9.65,1),
        ('Vines · projecting bay',10.336,15.829,-5.729,7.542,10.92,1),
        ('Vines · east',15.829,26.22,-.773,7.46,10.827,3)]
    for i,(nm,left,right,back,front,ht,nb) in enumerate(blocks):
        g.part('West Block | '+nm)
        w=right-left
        d=front-back
        cx,cy=(left+right)/2,(front+back)/2
        s=_Frame(g,cx,front)
        _box(g,'ashlar',cx,cy,(ht-.08)/2,w-.68,d-.69,ht+.122)
        _courses(g,w,d,cx,cy,4.483)
        _courses(g,w,d,cx,cy,ht-.804,1)
        _box(g,'stone',cx,cy,ht-.024,w+.17,d+.218,.119)
        _box(g,'lead',cx,cy,ht+.05,w+.214,d+.244,.042)
        _hip(g,cx,cy,ht+.065,w-.421,d-.341,1.424 if i==1 else 1.003,w*.564)
        xs=[(j-(nb-1)/2)*w/nb for j in range(nb)]
        if i==3:
            holes=[(0,0,1.175,3.098,'door')]+[(j*.99,.956,.712,1.924,'plain',2) for j in (-1.915,-1.017,1.017,1.915)]
            holes+=[(j*1.211,5.022,.854 if j else 1.472,3.344,'key' if not j else 'plain',2 if j else 3) for j in (-1,0,1)]
            _box(s,'stone',0,.143,4.858,3.967,.529,.167)
            _box(s,'stone',0,.079,8.546,3.933,.343,.133)
        elif i==0:
            holes=[(x+j*.721,z,1.28,h,'plain',2) for x in xs for j in (-1,1) for z,h in ((1.13,2.287),(5.398,2.595))]
        else:
            holes=[(x,z,1.38,h,'key') for x in xs for z,h in ((.784,2.784),(5.614,ht-7.596)) if i!=2 or z>3]
            if i==2: holes.append((0,0,1.388,3.166,'door'))
            for j,x in enumerate(xs):
                _box(s,'stone',x,.063,5.031,1.573,.158,.707)
                _box(s,'stain',x,.15,5.032,1.394,.083,.559)
                _rusticate(s,x,.193,5.032,1.34,.521,5+j)
        _elevation(s,w,ht,holes)
        _downpipe(s,w/2-.209,ht-.83)
        # Garden-side block. Chamfer details on individual sash surrounds.
        rear=_Frame(g,cx,back,pi)
        count=max(1,round(w/3.228))
        xs=[(j-(count-1)/2)*w/count for j in range(count)]
        holes=[(x,z,1.407,h,'key') for x in xs for z,h in ((.747,2.972),(5.468,ht-7.258))]
        _elevation(rear,w,ht,holes)
        _downpipe(rear,w/2-.246,ht-.831)
        for x in xs:
            _box(rear,'stone',x,.082,4.928,1.543,.205,.612)
            _box(rear,'stain',x,.202,4.921,1.352,.063,.44)
        for side in (-1,1):
            f=_Frame(g,cx+w*side/2,cy,-side*pi/2)
            # Only exposed ends need a full set of openings.
            if (i==0 and side<0) or (i==4 and side>0):
                holes=[(x,z,1.228,h,'key') for x in (-d*.289,0,d*.289)
                       for z,h in ((.92,2.599),(5.21,ht-7.171))]
                _elevation(f,d-.686,ht,holes)
                for sy in (-1,1):
                    _box(f,'stone',sy*(d/2-.22),.012,(ht-.04)/2,.45,.083,ht-.023)
                _downpipe(f,d/2-.338,ht-.818)
            else:
                _box(f,'ashlar',0,-.189,ht/2,d-.362,.361,ht)
        if i==4: _stack(g,cx-.876,cy-.93,ht+1.149)

def greenhouse(g):
    """Riverside conservatory: chamfered corners, hip roof, high ventilated ridge."""
    g.part('Glasshouses | The Conservatory')
    foot=[(-7.38,-2.688),(-5.59,-4.642),(6.017,-4.642),(7.39,-2.914),(7.39,4.567),(-7.38,4.567)]
    vent=[(-5.37,-.99),(-5.157,-1.161),(5.222,-1.161),(5.417,-.962),(5.417,1.176),(-5.37,1.176)]
    _extr(g,'ashlar',[(x,y,-.127) for x,y in foot],(0,0,.937))
    _extr(g,'stone',[(1.014*x,1.014*y,.779) for x,y in foot],(0,0,.149))
    _extr(g,'greenGlass',[(x,y,.923) for x,y in foot],(0,0,3.107))
    _extr(g,'greenGlass',[(x,y,5.978) for x,y in vent],(0,0,.914))
    def mix(a,b,t):
        return tuple((1-t)*j+t*k for j,k in zip(a,b))
    for k in range(6):
        p=foot[k]; q=foot[(k+1)%6]
        u=vent[k]; v=vent[(k+1)%6]
        w=hypot(q[0]-p[0],q[1]-p[1])
        n=max(2,round(w/.714))
        for z in (.974,1.791,2.507,3.331,4.026):
            g.rod('white',(*p,z),(*q,z),.044 if z>4 else .023)
        for j in range(n):
            a=mix(p,q,j/n)
            b=mix(u,v,j/n)
            g.rod('white',(*a,.92),(*a,4.039),.038 if j%3==0 else .02)
            g.rod('white',(*a,4.027),(*b,6.003),.029)
            g.rod('white',(*b,5.984),(*b,6.872),.021)
        for j in range(1,5):
            t=j/4
            z=4.03+t*1.96
            g.rod('white',(*mix(p,u,t),z),(*mix(q,v,t),z),.017 if j<4 else .052)
        g.mesh('greenGlass',[(*p,4.03),(*q,4.03),(*v,5.99),(*u,5.99)],[(0,1,2,3)])
        g.rod('white',(*u,6.85),(*v,6.85),.043)
    _hip(g,0,0,6.881,10.842,2.432,.537,9.971,'greenGlass')
    for x in (-7.31,7.31):
        g.rod('lead',(x,4.615,.104),(x,4.615,4.089),.052)
    _box(g,'ashlar',-5.317,5.61,1.62,4.149,3.286,3.396)
    _box(g,'lead',-5.317,5.61,3.368,4.354,3.527,.131)
    for x in (-6.383,-4.251):
        _sash(_Frame(g,0,7.46),x,1.078,1.164,1.706)
