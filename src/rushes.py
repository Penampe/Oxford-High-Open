# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Banks of the Cherwell. Banks follow the clipped OpenStreetMap river polygons.

The garden retains its masonry edge. On the islands a skirt of root-bound earth
gives way to a wet shelf of stones and rushes. Linked botanical meshes keep the
cost of editing a whole river reach low.

Photographs consulted for the overgrown wall, bank profiles, canopy and cover:
https://thames.me.uk/s02410_files/image005.jpg
https://www.geograph.org.uk/photo/3611966
https://www.photohound.co/images/41003m.jpg
Specific species, roots and water marks are artistic approximations.
"""
from math import atan2, sin, cos, dist, hypot, tau, pi, ceil, sqrt
from random import Random
from kernel import G, inst, pt, ways, M
from crossing import A, B

W=-4.54


def point(origin,angle,rise,off=0):
    return origin[0]+cos(angle)*off,origin[1]+sin(angle)*off,origin[2]+rise


def limit(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def ovate(g,m,p,a,L,bend=0,ratio=.39):
    """Folded lanceolate or ovate leaf along a single midrib."""
    q=pt(p,a,L*.41,0,L*(.11+bend*.42))
    s=pt(p,a,L,0,bend*L)
    g.mesh(m,[p,pt(q,a,0,-ratio*L,-.09*L),s,pt(q,a,0,ratio*L,-.059*L),q],
             [(0,1,2,4),(2,3,0,4)])


def spray(g,R,p,v,scale,depth,tone):
    """Branchlets bend under the weight of small leaves at the tip."""
    u=R.uniform
    for k in range(3):
        a=v+.253*sin(k*1.9)
        q=point(p,a,scale*((.237 if depth else .07)-.138*k+u(-.073,.11)),scale*u(.229,.411))
        r=(.011,.026,.051)[depth]*scale
        g.rod('bark' if depth else 'stems',p,q,r,r*.64,5)
        if depth:
            for sign in (-1,1):
                if depth==2 and k==0 and sign==1:continue
                spray(g,R,q,a+u(.41,1.068)*sign,scale*u(.491,.798),depth-1,tone)
        else:
            for j in range(7):
                t=u(.088,1.0)
                base=tuple(c+(d-c)*t for c,d in zip(p,q))
                size=u(.083,.172)
                shade=R.choice((tone,tone,tone,'leaf4','leaf1','leaf2'))
                ovate(g,shade,base,a+(-1 if j%2 else 1)*u(.24,1.471),size,
                      u(-.82,.524),u(.229,.391))
        p=q


def scrub(g,R):
    """A cluster of riverine dogwood, loosely arched and woody beneath."""
    u=R.uniform
    tone=R.choice(('leaf1','leaf4','leaf4','leaf1','leaf2'))
    for i in range(6):
        a=i*tau/6+u(-.39,.39)
        p=point((0,0,-.188),a,0,u(.047,.41))
        q=point(p,a,u(.631,1.438),u(.159,.746))
        g.rod('bark',p,q,.039,.021,6)
        spray(g,R,q,a,u(.747,1.436),2,tone)


def tuft(g,R,reed=False):
    """Reedmace and sedge. Only the tallest spikes carry a seed head."""
    u=R.uniform
    for i in range(6):
        p=(u(-.39,.39),u(-.32,.32),-.148)
        h=u(.63,1.49) if reed else u(.28,.613)
        for j in range(9):
            a=(j+i*.184)*2.399+u(-.37,.37)
            t=u(.568,1.02)
            height=h*t
            reach=u(.071,.674)*(.62 if reed else .94)
            w=u(.007,.023)
            points=[]
            for y in (0,.38,.76):
                r=w*(1.17-.721*y)
                z=height*y*(1.241-.308*y)
                for sign in [1,-1]:
                    points.append(pt(p,a,reach*y*y,r*sign,z))
            points.append(pt(p,a,reach,0,height*(.945-reach*.325)))
            m=R.choice(('leaf1','leaf4','stems','leaf2','leaf1','leaf1','stems'))
            g.mesh(m,points,[(0,1,3,2),(2,3,5,4),(4,5,6)])
        if reed and i%2==0:
            a=u(0,tau)
            q=point(p,a,h*1.113,u(.041,.24))
            g.rod('stems',p,q,.011,.005,4)
            if R.random()<.6:
                tip=point(q,a,.139,.012)
                g.rod('soot',q,tip,.018,.014,6)
                g.rod('stems',tip,point(tip,a,.069,.009),.004,.001,4)
            else:
                for j in range(6):
                    q1=point(q,a+j*2.29,.116+j*.012,.062-j*.008)
                    g.rod(R.choice(('stain','stems','leaf3')),q,q1,.009,.003,4)


def vines(g,R):
    """Trailing ivy along an approximately vertical wall. +Y is water."""
    u=R.uniform
    for i in range(17):
        a=R.uniform(-.846,.846)
        p=(a,-.1,.038)
        n=R.randint(4,14)
        tone=R.choice(('leaf4','leaf1','leaf1','leaf2','stems'))
        for j in range(n):
            q=(p[0]+u(-.065,.065),.119+.049*sin(a*18+j*.771),p[2]-u(.046,.11))
            g.rod('hedge',p,q,.005,.004,4)
            for k in range(4):
                m=R.choice((tone,tone,'leaf4','leaf1','stems'))
                ovate(g,m,q,pi*.5+u(-1.643,1.643),u(.061,.145),u(-1.109,.32),.47)
            p=q


def stone(g,R,x,y,z,r,h,m,a):
    """Partially submerged, moss-capped stones with non-planar tops."""
    # Crown, shoulder and rough broken edge are shaped around the same axes.
    # Use a separate random stream so a texture change never moves a plant.
    jitter=Random(round(13e5*x+19e3*y))
    v=[];f=[]
    n=10
    d0=jitter.uniform(-.75,.75)
    w=jitter.uniform(.563,.975)
    offsets=[jitter.uniform(.793,1.067) for j in range(n)]
    for i,(dx,dy) in enumerate(((.527,-1.224),(.962,-.362),(.997,.075),(.853,.536),(.567,.785),(.18,.892))):
        for j in range(n):
            d=j*tau/n+.08*sin(i*1.21)+d0
            c=dx*offsets[j]*jitter.uniform(.932,1.079)
            v.append(pt((x,y,z-.122*h),a,r*c*cos(d),r*w*c*sin(d),
                      h*.86*(dy+.214*c*cos(d)+jitter.uniform(-.085,.085))))
            if i:
                p,q=n*(i-1)+j,n*(i-1)+(j+1)%n
                f.append((p,q,q+n,p+n))
    f.append(tuple(range(5*n,6*n)))
    g.mesh('silt' if m in ('soot','stain','bark') else 'waterworn',v,f,True)
    if jitter.random()<.54:
        for j in range(n):
            u,t=v[4*n+j],v[4*n+(j+1)%n]
            if jitter.random()>.61:continue
            for k in range(3):
                l=jitter.uniform(0,1)
                b=tuple(e+l*(s-e) for e,s in zip(u,t))
                ovate(g,jitter.choice(('leaf4','hedge','stems')),b,jitter.uniform(0,tau),r*.172,.246,.5)


def root_fan(g,p,a,size):
    R=Random(round(18e4*p[0]+38e4*p[1]))
    for i in range(5):
        q=p
        for k in range(5):
            scale=R.uniform(.81,1.27)*size
            r=(.068-.0111*k)*size
            t=pt(q,a,scale*(R.uniform(-.19,.19)+.107*(i-2)),scale*R.uniform(.161,.38),
                 scale*(-.029-.074*k+R.uniform(-.057,.057)))
            g.rod('bark',q,t,r,r*.78,6)
            if k>1:
                for sign in (-1,1):
                    b=pt(q,a,R.uniform(.053,.144)*sign,.15,-R.uniform(.14,.327))
                    g.rod('bark',q,b,r*.57,.006,5)
            q=t


def path_points(path,step):
    """Preserve all surveyed vertices, resampling the intervening chords."""
    out=[]
    for p,q in zip(path,path[1:]):
        length=dist(p,q)
        if length<.03:continue
        n=max(1,ceil(length/step))
        out.extend(tuple(x+(y-x)*j/n for x,y in zip(p,q)) for j in range(n))
    out.append(path[-1])
    return out


class River:
    def __init__(self,g):
        self.g=g
        self.R=Random(1772)
        self.prototypes={}

    def plant(self,kind,p,a,scale):
        """Reuse each specimen. The first placement also holds its source mesh."""
        var=self.R.randrange(5)
        key=(kind,var)
        if key not in self.prototypes:
            g=G(self.g.c,kind+' | '+str(var+1))
            R=Random((46+var)*37+len(kind))
            if kind=='Dogwood':scrub(g,R)
            elif kind=='Ivy':vines(g,R)
            else:tuft(g,R,kind=='Reedmace')
            o=g.done()
            self.prototypes[key]=o
            o.location=p;o.rotation_euler.z=a;o.scale=scale
        else:
            o=inst(self.prototypes[key],p,a,scale)
        self.g.objects.append(o)

    def wall(self,path,title):
        """West side stays vertical, with mortar-capped blocks and two tide marks."""
        g,R=self.g,self.R
        u=R.uniform
        g.part(title)
        for p,q in zip(path,path[1:]):
            L=dist(p,q)
            a=atan2(q[1]-p[1],q[0]-p[0])
            n=max(1,ceil(L/1.33))
            for i in range(n):
                x=(i+.5)*L/n
                for y,z,w,h,m in ((.016,-.116,.341,.222,'buff'),(.037,-.24,.272,.061,'stain'),
                                  (.019,-4.449,.052,.296,'soot'),(.031,-4.271,.04,.078,'hedge')):
                    g.box(m,pt(p,a,x,y,z+u(-.006,.006)),(L/n-.003,w,h),a)
                if R.random()<.925:
                    self.plant('Ivy',pt(p,a,x,.028,-.029),a,(u(.59,1.102),1.081,u(.521,1.872)))
                if R.random()<.42:
                    self.plant('Sedge',pt(p,a,x,-.216,-.07),a,(1.319,.75,.557))
                # Loose clusters of russet plane leaves caught at the waterline.
                for j in range(9):
                    pos=pt(p,a,x+u(-.41,.41),u(.121,.92),W+.007)
                    ovate(g,R.choice(('leaf2','leaf3','oak','leaf5','stems')),
                          pos,u(0,tau),u(.041,.122),0,.456)
                if R.random()<.161:
                    for j in range(5):
                        X=pt(p,a,x+u(-.422,.422),u(.06,.326),W-.011)
                        r=u(.089,.33)
                        stone(g,R,*X,r,.7*r,'stain',a)

    def shore(self,path,z,title,orientation=1,near=0):
        g,R=self.g,self.R
        u=R.uniform
        g.part(title)
        samples=path_points(path,[1.41,.651,.36][near])
        prev=None
        for i,p in enumerate(samples):
            x,y=p
            before=samples[max(0,i-1)]
            after=samples[min(len(samples)-1,i+1)]
            a=atan2(after[1]-before[1],after[0]-before[0])
            if orientation<0:a+=pi
            # Keep the spans unobstructed even where the mapped edge crosses
            # beneath the deck. Leave room for the punt racks and launch.
            dx=(x-B[0])*cos(A)+(y-B[1])*sin(A)
            dy=-(x-B[0])*sin(A)+(y-B[1])*cos(A)
            deck=limit((abs(dy)-8.475)/3.621)
            boats=limit((dx-9.104)/5.326) if 7<dy<24.53 else 1.
            envelope=min(deck,boats)
            d=limit((dist(p,(-25,-132))-.938)/4)
            sample=limit((dist(p,(-4.671,-73.539))-2.21)/3.99)
            envelope*=min(.764+.236*d,.074+.926*sample)
            pulse=.542+.211*sin(x*.671+y*.313)+.137*cos(y*.988)+.105*sin(x*.302-y*.121)
            length=(z-W)*(.746+.619*pulse)*envelope+.13
            row=[]
            for depth,t,jitter in [(-1.37,.017,0),(-.494,-.047,.043),(.061,-.097,.077),
                                    (.338,.044,.058),(.561,.283,.092),(.82,.667,.103),
                                    (1.115,.966,.077),(1.291,1.387,0)]:
                lateral=depth if depth<0 else length*depth+u(-.036,.051)
                h=z-t*(z-W)+(u(-jitter,jitter) if jitter else 0)
                if depth==-1.37:h=z-.147
                elif depth<0:h=z+.046+u(.009,.061)
                elif depth<.1:h=z+u(.048,.152)
                row.append(pt(p,a,u(-.046,.046),lateral,h))
            if prev is not None:
                for j,m in enumerate(('grass','grass','soil','soil','silt','silt','silt')):
                    tri=[(0,1,2),(2,3,0)] if orientation==1 else [(2,1,0),(0,3,2)]
                    g.mesh(m,[prev[j],row[j],row[j+1],prev[j+1]],tri,True)
            prev=row
            if min(deck,sample,boats)<.13:continue
            if near==2 and deck>.64:
                # Reed and bramble clumps follow the lower shelf. Alternating
                # their root levels avoids a manufactured line of grass.
                state=R.getstate()
                self.plant('Sedge',row[3 if i%3 else 4],a+.133*i,(1.17,1.01,u(.91,1.47)))
                if i%2==1:
                    self.plant('Ivy',row[3],a,(.493,1.66,u(.361,.726)))
                if d<.76:
                    self.plant('Reedmace',pt(row[6],a,0,.086,-.071),a,(1.13,.941,u(.47,.897)))
                    self.plant('Sedge',row[1],a,(1.486,1.576,u(.86,1.913)))
                R.setstate(state)
            if d<.13:
                self.plant('Sedge',row[5],a,(.906,.634,.824))
                continue
            if R.random()<(.19,.71,1)[near]*deck:
                r=u(.193,.556)
                m=R.choice(('buff','stain','grit','soot','bark'))
                X=row[6]
                stone(g,R,*X,r,u(.68,1.169)*r,m,a)
            if near==2:
                for j in range(3):
                    r=u(.064,.219)
                    slot=R.choice((3,4,5,6))
                    X=pt(row[slot],a,u(-.141,.141),u(-.073,.016),-.028)
                    stone(g,R,*X,r,.85*r,R.choice(('stain','grit','soot','bark')),a)
                if sin(x*9.492+y*.813)>.88:
                    root_fan(g,pt(p,a,0,-.315,z+.063),a,.957)
                for j in range(5):
                    spread=1.381+1.103*sin(.809*y+.383*x)
                    X=pt(p,a,u(-.514,.514),length+u(.362,spread+.948),W+.005)
                    ovate(g,R.choice(('leaf6','leaf3','oak','stems','leaf5')),X,u(0,tau),u(.045,.15),0,.494)
            if deck<.72 or min(d,sample,boats)<.5:continue
            if R.random()<(.26,.53,.81)[near]*(.349+pulse):
                X=pt(row[6],a,0,.13,-.09)
                self.plant('Reedmace',X,a+u(-.79,.79),(u(.84,1.63),u(.72,1.26),u(.61,1.18)))
            if R.random()<(.341,.821,1.0)[near]:
                slot=R.choice([2,3,4,5])
                X=pt(row[slot],a,0,0,-.025)
                self.plant('Sedge',X,u(0,tau),(u(1.16,1.765),1.412,u(.925,2.39)))
            if near==2:
                self.plant('Sedge',pt(p,a,0,u(-1.19,-.396),z+.056),u(0,tau),(1.63,1.27,u(1,1.93)))
            if R.random()<(.23,.31,.264)[near]*(.41+pulse*1.394):
                s=u(.695,1.345)
                X=pt(p,a,u(-.124,.124),-u(.42,1.964),z)
                self.plant('Dogwood',X,u(0,tau),(s,s*.916,s*u(.689,1.492)))


def rushes(g):
    import rain
    if hasattr(rain,'basepath'):
        if 'silt' not in M:
            rain.shade('silt',(.327,.305,.206),'rock',.84,r=.271,age=True)
            rain.shade('waterworn',(.696,.623,.508),'rock',.82,r=.302,age=True)
    else:
        M['silt']=M['soil']
        M['waterworn']=M['buff']
    bank=River(g)
    garden=ways[176982921][0]
    bank.wall(garden[44:52],'Botanic Garden | moss-covered retaining wall')
    bank.wall(garden[24:35],'Magdalen | weathered mill race')
    east=ways[849784498][0]
    bank.shore(east[:20],-.053,'The Plain | river slope',near=1)
    north=ways[176768213][0]
    bank.shore(north[104:-1]+north[:9],-3.23,'Island | opposite the punt stage',near=1)
    bank.shore(north[8:23],-3.23,'Island | mill stream')
    school=ways[46671729][0]
    bank.shore(school[3:15],-3.56,'School fields | river side',near=1)
    bank.shore(school[14:31],-3.56,'School fields | south')
    bank.shore(school[30:39],-3.56,'School fields | sedge bank',near=2)
    bank.shore(school[38:45],-3.56,'School fields | upper Cherwell')
    bank.shore(school[134:145],-3.56,'School fields | northern cut')
    bank.shore(ways[95658269][0][15:28],-3.15,'Milham Ford | meadow',-1)
    # The upstream island carries a thicket just behind the lip of the
    # channel. It is visible from the water through the arches on the west.
    u=bank.R.uniform
    for x,y in [(-.22,-69.9),(1.42,-70.69),(3.25,-68.981),(5.38,-71.43),
                (8.61,-72.44),(.89,-64.001),(3.89,-62.333),(6.43,-64.47),
                (9.65,-65.312),(11.51,-68.75),(13.667,-69.94)]:
        bank.plant('Dogwood',(x,y,-3.245),u(0,tau),(1.31,1.467,u(1.35,2.08)))
        bank.plant('Dogwood',(x-.38,y-.42,-3.245),u(0,tau),(.836,1.15,u(.44,.89)))
