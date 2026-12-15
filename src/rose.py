# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Magdalen Gate House and the beginning of the High, Nos 61–64.

Absolute coordinates follow survey.py. Metric facade proportions follow the
historical descriptions. See docs/provenance.md for the source register.
"""
from math import pi, atan2, hypot, sin, cos
from random import Random
from survey import ways
from garden import (_Frame,_box as B,_elevation,_sash,_lathe,_downpipe,
                    _stack,_hip,_pediment,_ball,_arch,_relief,_pyramid)

ROSE_IDS=(100355568,100355569,100355573,100355580)

class _Foot(_Frame):
    def p(self,t):
        x,y,z=super().p(t)
        return x,y,z+.14
    def part(self,name): self.g.part(name)

def _type(g,m,text,x,y,z,h):
    a=pi
    p=(x,y,z)
    while isinstance(g,_Frame):
        p=g.p(p);a+=g.a;g=g.g
    if hasattr(g,'text'): g.text(m,text,p,h,a)

def _arc(g,m,x,y,z,rx,rz,r=.018,start=0,end=pi,n=18):
    def p(j):
        a=start+(end-start)*j/n
        return (x+rx*cos(a),y,z+rz*sin(a))
    for j in range(n):g.rod(m,p(j),p(j+1),r,r,6)

def _bands(g,w,z,style=0):
    if style==0: seq=((-0.093,.1,.092,'stone'),(.035,.156,.177,'stone'),(.14,.18,.034,'pale'))
    elif style==1: seq=((-0.197,.127,.11,'stain'),(-.101,.216,.085,'stone'),(-.019,.285,.101,'stone'),(.063,.325,.069,'lead'))
    elif style==2: seq=((-0.106,.113,.099,'iron'),(0,.188,.126,'iron'),(.086,.229,.043,'lead'))
    else: seq=((-0.061,.13,.18,'stain'),(.084,.19,.098,'stone'))
    for dz,d,h,m in seq: B(g,m,0,d/2-.016,z+dz,w,d+.036,h)

def _brick_flues(g,x,y,h,n=4):
    w=n*.342+.199
    B(g,'brick',x,y,h-1.41,w,.759,2.908)
    for zz,ww,hh,m in ((-.183,.136,.107,'brick'),(-.038,.167,.184,'brick'),(.083,.197,.084,'stone')):
        B(g,m,x,y,h+zz,w+ww,.759+ww,hh)
    for k in range(n):
        a=x+.342*(k-(n-1)/2)
        _lathe(g,'tile',a,y,[(h+.103,.153),(h+.227,.156),(h+.786,.123),(h+.844,.148),(h+.924,.141)],12)
        g.rod('soot',(a,y,h+.923),(a,y,h+.931),.115,.115,12)

def _lamp(g,x,z):
    # Curved cast-iron bracket supporting a pendant lantern.
    B(g,'iron',x,.114,z-.262,.129,.193,.734)
    g.rod('iron',(x,.143,z),(x,.971,z),.038)
    g.rod('iron',(x,.143,z-.471),(x,.826,z),.025)
    g.rod('iron',(x,.936,z),(x,.936,z-.201),.04)
    _lathe(g,'iron',x,.936,[(z-.431,.37),(z-.402,.371),(z-.374,.211),(z-.238,.15),(z-.17,.064)],18)
    _lathe(g,'warm',x,.936,[(z-.609,.101),(z-.551,.211),(z-.435,.264)],18)

def _paneldoor(g,x,h,w,colour,num='',fan=0):
    # Positive X points left when seen from the High.
    B(g,'dark',x,.034,h/2,w+.254,.126,h+.092)
    B(g,colour,x,.116,h/2,w,.097,h)
    for s in (-1,1):
        for fraction,height in ((.257,.383),(.672,.305),(.918,.079)):
            B(g,'iron' if colour!='white' else 'stucco',x+s*w*.232,.171,h*fraction,w*.363,.041,height*h)
            B(g,colour,x+s*w*.232,.191,h*fraction,w*.299,.054,height*h-.058)
        B(g,'stone' if fan else 'white',x+s*(w/2+.09),.119,h/2,.151,.229,h+.061)
    B(g,'gold',x,.221,h*.38,w*.311,.072,.067)
    B(g,'iron',x,.267,h*.38,w*.235,.026,.016)
    _ball(g,'gold',x+w*.411,.249,h*.537,.042)
    for zz,wd,dd in ((.05,.454,.537),(.156,.283,.411)):
        B(g,'grit',x,.162,zz,w+wd,dd,.102)
    if num:_type(g,'dark' if colour=='white' else 'gold',num,x,.234,h*.818,.094)
    if fan:
        rz=min(.818,fan*.81)
        B(g,'stone',x,.119,h+.061,fan*2+.176,.25,.121)
        _relief(g,'glass',[(x+fan*cos(a*pi/30),h+.103+rz*sin(a*pi/30)) for a in range(31)],.028,.135)
        _arc(g,'white',x,.184,h+.104,fan,rz,.039)
        _arc(g,'white',x,.199,h+.104,fan*.371,rz*.372,.023)
        n=8 if fan>.85 else 5
        for j in range(1,n):
            a=pi*j/n
            g.rod('white',(x+.367*fan*cos(a),.19,h+.103+.367*rz*sin(a)),
                  (x+fan*cos(a),.192,h+.103+rz*sin(a)),.017,.015,6)
        if fan>.85:
            for j in range(n):
                a=pi*(j+.5)/n
                _arc(g,'white',x+.807*fan*cos(a),.192,h+.103+.82*rz*sin(a),.117,.112,.012,0,pi,8)

def _grille(g,x,z,w,h):
    B(g,'dark',x,.034,z,w,.042,h)
    for i in range(9): B(g,'iron',x+w*(i-4)/9,.094,z,.018,.093,h+.036)
    for s in (-1,1):B(g,'iron',x,.093,z+s*h*.417,w+.019,.056,.027)

def _drapes(g,holes,seed):
    """Fine folds seen through selected domestic sashes."""
    rand=Random(seed)
    for x,z,w,h,*_ in holes:
        if rand.random()<.48 or w<.8:continue
        for s in (-1,1):
            width=rand.uniform(.12,.382)*w
            for j in range(7):
                xx=x+s*(w/2-.042-width*((j+.5)/7))
                B(g,'lead' if j%2 else 'greenGlass',xx,-.138,z+h/2,width/7,.003,h-.092)

def _balcony(g,w,z,d,tall):
    B(g,'iron',0,d/2,z,w,d,.084)
    n=round(w/(.219 if tall else .271))
    h=.987 if tall else .427
    for i in range(n+1):
        x=w*(i/n-.5)
        B(g,'iron',x,d,z+h*.5,.021,.021,h)
        if tall:
            if i<n:
                for k in (-1,1):
                    g.rod('iron',(x,d,z+.483+k*.483),(x+w/n,d,z+.483+k*.339),.011)
            _ball(g,'iron',x,d,z+.534,.027,n=6)
        else:
            _pyramid(g,'iron',x,d,z+h,.039,.059)
            if i<n:_arc(g,'iron',x+w/(2*n),d,z+.237,w/(2*n),.131,.011,pi,2*pi,9)
    for a in (.083,.89 if tall else .319,h):
        B(g,'iron',0,d,z+a,w,.043,.033)
        for s in (-1,1):B(g,'iron',s*w/2,d/2,z+a,.028,d,.029)
    n=int(w/.75)
    for i in range(n):
        x=((i+.5)/n-.5)*w
        B(g,'iron',x,.084,z-.17,.072,.127,.409)
        g.rod('iron',(x,.106,z-.31),(x,d-.041,z-.033),.033)

def _outline(g,x,z,w,h,m='white'):
    for s in (-1,1):
        B(g,m,x+s*(w*.5+.039),.044,z+h*.5,.081,.115,h+.112)
        B(g,m,x,.044,z+h*(s+1)*.5+s*.029,w+.17,.1,.064)

def _terrace(g,no,w,depth,ht):
    g.g.part('High Street | No. %d'%no)
    B(g,'ashlar',0,-depth/2-.065,(ht-.139)/2,w-.05,depth-.59,ht+.042)
    for s in (-1,1):
        B(g,'ashlar',s*(w/2-.085),-depth/2-.062,(ht-.153)/2,.166,depth-.587,ht+.027)
    _hip(g,0,-depth/2,ht-.364,w-.426,depth-.613,1.683,w*.656)
    # Three different plot rhythms and heights. The windows have actual reveals.
    if no==62:
        holes=[(x,1.06,1.472,1.91,'plain',4) for x in (-w*.265,w*.274)]
        holes+=[(x,3.906,1.135 if x>=0 else 1.437,2.143,'plain') for x in (-w*.281,0,w*.281)]
        holes+=[(x,z,1.061,h,'plain') for x in (-w*.281,w*.281) for z,h in ((7.216,1.657),(10.26,1.468))]
        _elevation(g,w,ht,holes,'white')
        for x,z,ww,h,*_ in holes:
            _outline(g,x,z,ww,h)
            if 3<z<6:
                B(g,'pale',x,.095,z+h+.198,ww+.402,.266,.159)
                B(g,'stone',x,.178,z+h+.311,ww+.572,.389,.081)
        _outline(g,0,7.216,1.061,1.657)
        B(g,'iron',0,.055,.132,w,.142,.314)
        _bands(g,w,3.407,2);_bands(g,w,9.458,2);_bands(g,w,12.179,2)
        _balcony(g,w-.178,3.843,.596,False)
        _paneldoor(g,.608,2.481,.94,'dark','62')
        B(g,'glass',.608,.029,2.791,.943,.111,.542)
        _outline(g,.608,2.536,.943,.514)
        _relief(g,'glass',[(-.326+.192*cos(a*pi/4+pi/8),2.367+.351*sin(a*pi/4+pi/8)) for a in range(8)],.016,.049)
        B(g,'white',-.326,.077,2.367,.388,.052,.04)
        _grille(g,w*.269,.121,.911,.206)
        _lamp(g,w/2+.077,10.25)
        B(g,'grit',0,.023,ht-.213,w,.091,.454)
    elif no==63:
        holes=[(x,z,1.091,h,'key') for x in (-w*.202,w*.202) for z,h in ((4.871,2.633),(8.785,1.847),(11.891,1.738))]
        holes+=[(.967+x,1.771,a,2.144,'plain',l) for x,a,l in ((-.93,.417,1),(0,1.287,3),(.93,.417,1))]
        _elevation(g,w,ht,holes,'ashlar',4.465)
        for z in (4.581,8.035,11.13):_bands(g,w,z)
        _bands(g,w,14.088,1)
        B(g,'stucco',0,.014,ht-.268,w,.062,.539)
        _paneldoor(g,-1.657,3.041,.939,'green','63',.521)
        _arch(g,-1.657,.044,3.126,.591,.096,.238,'stone',9,.031)
        for x in (-.046,.968,1.982):_outline(g,x,.957,.325 if x!=.968 else 1.278,.523,'stone')
        B(g,'stain',0,.041,.321,w,.141,.69)
        _balcony(g,w-.161,4.705,.659,True)
        _brick_flues(g,w/2-.457,-2.391,15.351)
    else:
        holes=[(x,1.41,1.121,2.399,'plain') for x in (-w*.264,0)]
        holes+=[(x,z,1.087,h,'plain') for x in (-w*.281,0,w*.281) for z,h in ((5.468,2.313),(9.778,1.191))]
        _elevation(g,w,ht,holes,'limestone')
        _paneldoor(g,w*.293,2.714,1.254,'white','64',1.093)
        for s in (-1,1): B(g,'stain',w*.293+s*.874,.061,1.411,.284,.225,2.781)
        for z in (4.629,11.451):_bands(g,w,z)
        _bands(g,w,11.843,1)
        for x in (-w*.281,0,w*.281):
            for s in (-1,1):
                B(g,'pale',x+s*.751,.036,6.799,.16,.119,3.994)
            B(g,'stone',x,.061,8.742,1.644,.19,.156)
            B(g,'stone',x,.043,8.054,1.494,.141,.112)
            if x==0:_arc(g,'stain',0,.122,8.129,.561,.281,.045)
        for i in range(4):
            x=(i-1.5)*w*.261
            _arc(g,'stone',x,.13,8.482,.172,.229,.038,0,2*pi)
            for k in range(14):
                g.rod('stain',(x,.127,8.482),(x+.145*cos(k*pi/7),.124,8.482+.221*sin(k*pi/7)),.012)
        for x in (-w*.264,0): _grille(g,x,.28,1.016,.483)
        _downpipe(g,-w/2+.18,11.683)
        _lamp(g,-w/2+.312,11.085)
    _drapes(g,holes,no)
    B(g,'lead',0,-depth*.5,ht+.027,w+.046,depth+.102,.061)
    rear=_Frame(g,0,-depth,pi)
    n=max(2,round(w/2.771))
    holes=[(w*((j+.5)/n-.5),z,1.081,1.815,'key') for j in range(n) for z in (1.086,4.719,8.177,11.231) if z<ht-2.2]
    _elevation(rear,w,ht,holes,'brick')
    _downpipe(rear,w/2-.228,ht)

def _quoin(g,x,s,h):
    for k in range(int(h/.417)):
        w=.467 if k%2==0 else .7
        B(g,'stone',x-s*w/2,.043,.198+k*.417,w,.122,.393)

def _gatehouse(g):
    g.part('61 High Street | Magdalen Gate House')
    # x=0 and y=0 are the corner overlooking both streets.
    w=11.593;d=14.947;h=14.249
    B(g,'ashlar',-w/2,-d/2,h/2,w-.669,d-.673,h)
    n=_Frame(g,-w/2,0)
    e=_Frame(g,0,-d/2,-pi/2)
    B(n,'ashlar',0,-.203,h/2,w,.401,h)
    B(n,'stain',0,.012,.746,w,.064,1.53)
    rng=Random(61)
    # The blocked High Street elevation is darker and has conspicuous repairs.
    for i in range(80):
        x=rng.uniform(-w/2+.41,w/2-.41);z=.469+rng.randrange(1,35)*.383
        B(n,rng.choice(('stain','stone','grit','soot','stone')),x,.016,z,rng.uniform(.281,.704),.044+rng.random()*.014,.366)
    for xx in (-3.483,0,3.483):
        if xx<=0:_grille(n,xx,.69,1.592,.884)
        else:B(n,'soot',xx,.057,.691,1.582,.061,.855)
        for z,ht in ((2.108,2.827),(6.306,2.885),(11.203,1.783)):
            _outline(n,xx,z,1.577,ht,'stone')
            B(n,'block',xx,.049,z+ht*.5,1.579,.033,ht)
            B(n,'stone',xx,.138,z-.068,1.718,.26,.131)
    _downpipe(n,-.982,13.927)
    B(n,'iron',4.408,.131,1.421,2.343,.11,.389)
    _type(n,'white','H I G H   S T R E E T',4.408,.192,1.421,.181)
    holes=[(x,z,1.332,ht,'plain') for x in (-5.554,-2.777,0,2.777,5.554) for z,ht in ((2.097,2.803),(6.297,2.949),(11.044,1.975)) if x!=0 or z>4]
    _elevation(e,d-.011,h,holes,'ashlar')
    _drapes(e,holes,61)
    for x,z,ww,ht,*_ in holes:
        if 5<z<9:
            B(e,'white',x,.052,z+ht-.108,ww+.054,.171,.229)
            for j in range(13):
                _relief(e,'white',[(x-.683+j*.105,z+ht-.212),(x-.631+j*.105,z+ht-.327),(x-.578+j*.105,z+ht-.212)],.019,.115)
            B(e,'iron',x,.109,z+.649,ww,.031,.023)
            for j in range(13):B(e,'iron',x+(j-6)*.101,.108,z+.326,.011,.021,.637)
    _paneldoor(e,0,3.887,1.437,'dark','61',.871)
    for x in (-.923,.923):
        B(e,'stone',x,.113,2.392,.207,.33,4.751)
        B(e,'stain',x,.121,4.827,.313,.411,.117)
    for z in (5.036,9.646):B(e,'stone',0,.137,z,2.463,.515,.152)
    for j in range(6):
        B(e,'stone',0,.52+.261*j,.501-.091*j,2.161,.295,1.117-.169*j)
    for f,width in ((e,d),(n,w)):
        for z in (1.579,5.656,10.217):_bands(f,width,z)
        _bands(f,width+.316,13.981,1)
        for s in (-1,1):_quoin(f,s*width/2,s,13.89)
    _pediment(e,0,-.063,14.107,9.824,2.421,.218)
    _relief(e,'ashlar',[(-4.86,14.115),(4.86,14.115),(0,16.516)],-4.461,4.415)
    for sign in (-1,1):
        a,b=sorted((0,4.94*sign))
        e.mesh('slate',[(a,-4.467,16.674-abs(a)*.4929),(b,-4.467,16.674-abs(b)*.4929),
                        (b,-.017,16.674-abs(b)*.4929),(a,-.017,16.674-abs(a)*.4929)],[(0,1,2,3)])
    e.rod('dark',(0,.159,14.993),(0,.191,14.993),.492,.492,32)
    _arc(e,'pale',0,.219,14.993,.487,.487,.072,0,2*pi,32)
    _arc(e,'stain',0,.207,14.993,.401,.401,.031,0,2*pi,32)
    B(e,'iron',0,.21,14.993,.051,.033,.796)
    B(e,'iron',0,.21,14.993,.796,.033,.051)
    _downpipe(e,4.693,13.848)
    _downpipe(e,-6.763,13.848)
    _hip(g,-w/2,-d/2,14.241,w-.235,d-.434,2.023,w*.354)
    B(g,'ashlar',-w/2,-d+.151,h*.5,w-.012,.364,h)
    B(g,'ashlar',-w+.185,-d/2,h*.5,.363,d-.409,h)
    for y in (-2.531,-11.66):_stack(g,-8.746,y,16.284)
    # No 1 Rose Lane, set back and one storey lower in apparent height.
    g.part('1 Rose Lane | south extension')
    x=-7.411;y=-21.844;w=9.512;d=13.798;h=10.773
    B(g,'ashlar',x,y,h/2,w-.724,d-.682,h)
    B(g,'ashlar',x-w/2+.158,y,h/2,.377,d-.491,h)
    for a,b,angle,width,k in ((x+w/2,y,-pi/2,d,4),(x,y-d/2,pi,w,3)):
        f=_Frame(g,a,b,angle)
        holes=[(width*((j+.5)/k-.5),z,1.136,ht,'key') for j in range(k) for z,ht in ((.988,2.045),(4.495,2.181),(7.942,1.563)) if z>2 or j!=1]
        _elevation(f,width,h,holes)
        _paneldoor(f,width*(1.5/k-.5),2.633,1.086,'green','1',.594)
        for z in (3.486,7.101):_bands(f,width,z)
        _bands(f,width,10.534,1)
        _downpipe(f,-width/2+.274,10.347)
    _hip(g,x,y,h,w,d,1.631,w*.612)
    _stack(g,x+.721,y-2.997,12.471)

def _bounds(g):
    g.part('Magdalen Gate House | ashlar garden boundary')
    def segment(p,q):
        x,y=p;u,v=q
        d=hypot(u-x,v-y)
        f=_Frame(g,(x+u)/2,(y+v)/2,atan2(v-y,u-x))
        B(f,'ashlar',0,0,.961,d,.423,2.149)
        B(f,'stain',0,0,.153,d,.504,.427)
        B(f,'stone',0,0,2.043,d,.547,.147)
        B(f,'stain',0,0,2.139,d,.503,.059)
        return f
    segment((0,0),(3.804,-.598));segment((5.168,-.815),(10.534,-1.626))
    segment((10.534,-1.626),(7.391,-21.072));segment((6.799,-24.612),(2.393,-51.531))
    for a,b in ((3.759,-.59),(5.206,-.82),(10.534,-1.626),(7.391,-21.072),(6.799,-24.612)):
        g.box('ashlar',(a,b,1.116),(.49,.551,2.388),-.155)
        g.box('stone',(a,b,2.323),(.571,.63,.126),-.155)
        _pyramid(g,'stain',a,b,2.379,.289,.202,1.088)
    f=_Frame(g,4.478,-.687,-.154)
    B(f,'stone',0,0,.021,1.037,.739,.206)
    for j in range(9):
        B(f,'iron',(j-4)*.115,0,1.111,.021,.018,1.921)
        _pyramid(f,'iron',(j-4)*.115,0,2.049,.046,.146)
    for z in (.224,1.683,1.872):B(f,'iron',0,0,z,.968,.044,.044)
    B(f,'white',5.922,.304,1.769,.954,.037,.216)
    _type(f,'iron','ROSE LANE',5.922,.329,1.769,.148)

def rose(g):
    p=ways[100355568][0]
    # Local axes fix both adjoining street elevations with one transformation.
    origin=p[2];a=atan2(p[2][1]-p[3][1],p[2][0]-p[3][0])
    r=_Foot(g,*origin,a)
    _gatehouse(r)
    _bounds(r)
    west=ways[100355569][0][0]
    inner=p[3]
    row=_Foot(g,*inner,atan2(inner[1]-west[1],inner[0]-west[0]))
    width=hypot(inner[0]-west[0],inner[1]-west[1])
    # 62–64 are attached. OSM's interior division is not the visible party wall.
    for no,left,right,depth,ht in ((62,0,8.856,14.865,12.873),(63,8.856,14.564,14.1,14.689),(64,14.564,width,14.5,12.366)):
        _terrace(_Frame(row,-(left+right)/2,0),no,right-left,depth,ht)
    row.part('High Street | rear garden wings')
    for x,y,w,d,h in ((-34.169,-17.689,4.776,7.597,8.94),(-26.284,-19.362,4.208,12.052,9.931),(-19.164,-18.545,3.947,8.634,9.773)):
        B(r,'brick',x,y+.146,h/2,w,d-.319,h)
        _hip(r,x,y,h,w+.156,d+.193,1.712,w*.586)
        _elevation(_Frame(r,x,y-d/2,pi),w,h,[(q,z,.974,1.584,'plain') for q in (-.969,.969) for z in (.89,3.634,6.68)],'brick')
        _brick_flues(r,x-.636,y,h+1.92,2)
