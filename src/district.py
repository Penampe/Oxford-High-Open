# SPDX-License-Identifier: GPL-3.0-or-later
"""Local replacements, keeping the original random sequence for neighbouring plots."""
from kernel import *
import schools,stmary,westcolleges,covered,oriel
from crossing import street

buildings=(schools,stmary,westcolleges,covered,oriel)
replaced=set().union(*(part.EXCLUDE for part in buildings))

def build(scene):
    # Only the old urban fabric generator names its shells this way.
    for ob in list(scene.objects):
        if ob.type!='MESH' or not ob.users_collection[0].name.startswith(('08 ','09 ')):continue
        tag=ob.name.rsplit('•',1)[-1].strip()
        if tag.isdecimal() and int(tag) in replaced:
            old=ob.data
            bpy.data.objects.remove(ob,do_unlink=True)
            if old.users==0:bpy.data.meshes.remove(old)
    known={o.as_pointer() for o in scene.objects}
    for part in buildings:
        part.build()
    shops()
    for ob in scene.objects:
        if ob.as_pointer() not in known:ob['dedicated']=True

# Real plot widths. The trades, displays and paint scheme are fictional.
def shops():
    group=collection('17 / South side • Alfred Street to Carfax')
    rows=[
        (957897998,2,1,'PAPER'),(958295427,1,2,'STUDIO'),(957897999,7,8,'GALLERY'),
        (957898000,1,5,'WINES'),(957898002,3,4,'BOOKS'),(957898003,4,5,'TAILOR'),
        (957898004,10,11,'OUTFITTERS'),(957903941,3,4,'CAFÉ'),(957903942,8,9,'PRINTS'),
        (958295425,0,1,'TEA'),(957903926,3,4,'BAKERY'),(957903925,16,13,'DRAPERS'),
        (957903925,13,12,'HATS'),(957951020,1,3,'OPTICIAN'),(957951018,7,8,'JEWELLER'),
        (957951015,2,0,'MUSIC'),(957951010,0,1,'INK'),(957951009,0,1,'CLOTHING'),
        (957951008,0,2,'BOOKSELLER'),(957951000,2,1,'CLOTH'),(957951001,1,0,'TEA'),
        (957951002,1,0,'LINEN'),(485840550,1,0,'GIFTS'),(958295421,6,5,'COFFEE')]
    R=random.Random(1790)
    for i,(number,one,two,name) in enumerate(rows):
        ps=ways[number][0];a,b=ps[one],ps[two];w,t=line(a,b)
        g=G(group,name+' • '+str(number),pt(a,t,w/2,-.367,.134),t)
        def box(m,x,y,z,l,d,h):g.box(m,(x,y,z),(l,d,h))
        paint=['blue','green','oak','claret','dark','green','lead','claret','oak'][i%9]
        h=R.uniform(3.09,3.44)
        box('dark',0,.193,h*.5,w-.036,.191,h)
        box(paint,0,-.057,h-.241,w-.031,.32,.49)
        for z,d,r in [(h-.52,.43,.082),(h+.046,.571,.101),(h+.184,.61,.073)]:
            box('grit' if z>h+.1 else paint,0,-.088,z,w-.019,d,r)
        g.text('gold' if i%4 else 'paper',name,(0,-.225,h-.24),min(.326,w/(len(name)*.936)))
        u=w/2-.745 if i%3==0 or w<4 else (-w/2+.763 if i%3==1 else .13)
        box('oak',u,.034,1.297,1.184,.15,2.587)
        box('glass',u,-.042,1.631,.91,.066,1.681)
        for z in [.204,.743,1.971,2.396]:
            box(paint,u,-.09,z,1.052,.056,.084)
        box('gold',u-.389,-.115,1.1,.038,.069,.264)
        # Recessed frames, kicked brass plates and a letterbox with screw caps.
        for side in (-1,1):
            box('oak',u+side*.467,-.083,1.312,.063,.069,2.33)
            for z in [.271,.665,2.034]:
                box('gold' if i%2==0 else 'oak',u+side*.221,-.12,z,.405,.041,.025)
        box('gold',u,-.116,.116,.933,.024,.108)
        box('gold',u,-.119,.68,.342,.04,.092)
        box('dark',u,-.141,.688,.284,.021,.026)
        for k in [-1,1]:
            for z in [.68,1.204,.994]:
                x=u+k*.148 if z==.68 else u-.389
                g.rod('gold',(x,-.091,z),(x,-.163,z),.015,n=10)
        if i%4 in (0,1):
            for k in range(7):
                a=pi*(k+.5)/7
                g.rod('gold',(u,-.087,2.036),(u+.435*cos(a),-.087,2.036+.299*sin(a)),.009)
        # Cast rainwater head, swan neck and saddle clips along the party line.
        if w>3.51 and i%3==1:
            xx=w*.5-.066
            g.post('iron',xx,-.338,[(.062,.059),(.31,.058),(.34,.048),(h-.515,.048),
                    (h-.481,.063),(h-.412,.053),(h+.194,.054),(h+.287,.104),(h+.41,.134),(h+.456,.141)],14)
            for z in [.328,1.714,h-.424,h+.408]:
                box('iron',xx,-.26,z,.136,.261,.048)
                g.post('iron',xx,-.338,[(z-.026,.067),(z+.026,.067)],14)
        for x in (-w/2+.106,w/2-.106,u-.604,u+.604):
            box(paint,x,-.132,(h-.51)*.5,.177,.321,h-.53)
            for z in [.18,.42,h-.706,h-.583]:
                box('gold' if abs(z-.42)<.01 else paint,x,-.168,z,.257,.384,.069)
        for l,r in [(-w/2+.223,u-.715),(u+.715,w/2-.223)]:
            if r-l<.21:continue
            v=(l+r)/2;span=r-l
            box('lamplit' if i%3 else 'greenGlass',v,.043,1.54,span,.065,h-1.104)
            box(paint,v,-.108,.237,span,.359,.473)
            for z in [.459,1.187,1.827]:
                box('oak',v,-.134,z,span,.234,.045)
                n=int(span*R.uniform(3.5,7))
                for j in range(n):
                    hh=R.uniform(.131,.446)
                    x=l+span*(j+.5)/n
                    if i%5==3:
                        g.post(R.choice(['green','oak','dark']),x,-.145,[(z+.029,.052),(z+hh*.7,.056),(z+hh*.84,.022),(z+hh,.022)],7)
                    else:box(R.choice(['claret','oak','green','lead','paper','dark','gold']),x,-.156,z+.021+hh/2,.8*span/n,.102,hh)
            N=max(1,round(span/.814))
            for k in range(N+1):box(paint,l+k*span/N,-.266,1.537,.047,.052,h-1.061)
            box(paint,v,-.276,2.102,span,.066,.063)
            for j in range(N):
                middle=l+(j+.5)*span/N
                if i%3==0:
                    for d in [-1,1]:
                        g.rod('gold',(middle,-.263,2.145),(middle+d*.384*span/N,-.263,h-.562),.009)
                if i%5 in (0,2) and j%2==0 and span/N>.387:
                    # A tilted, unbranded print set on a folding easel.
                    x=middle
                    for d in (-1,1):
                        g.rod('oak',(x+d*.139,-.21,1.208),(x,-.036,1.667),.013)
                    box('oak',x,-.209,1.453,.338,.046,.429)
                    box('paper',x,-.237,1.453,.297,.012,.385)
                    box('stain',x,-.248,1.488,.231,.009,.214)
                    box('blue' if j%4 else 'green',x,-.254,1.525,.227,.007,.137)
                    box('paper',x-.048,-.261,1.477,.046,.012,.109)
                    for d in [-1,1]:
                        g.rod('paper',(x-.048+d*.021,-.261,1.523),(x-.048,-.261,1.585),.007)
                    box('grit',x,-.253,1.328,.143,.006,.012)
            box('warm',v,-.094,h-.639,span*.841,.043,.039)
        if i in (2,7,10,14,19,22):
            x=-w/2+.365
            box('iron',x,-.685,h+.345,.066,1.361,.076)
            g.rod('iron',(x,0,h+.824),(x,-1.23,h+.315),.026)
            for y in (-.594,-1.211):
                for j in range(5):
                    a=h+.058+.061*j
                    def link(t):
                        return (x+.023*sin(t)*(j%2),y+.023*sin(t)*(1-j%2),a+.047*cos(t))
                    for k in range(10):g.rod('iron',link(k*tau/10),link((k+1)*tau/10),.006,n=6)
            # Wrought scrolls nest beneath the diagonal brace.
            for j in range(3):
                def curl(t):
                    r=(.133-.028*j)*(1-.802*t)
                    return (x,-.352-j*.271+r*cos(t*2.78*pi),h+.52-j*.048+r*sin(t*2.78*pi))
                for k in range(23):g.rod('iron',curl(k/23),curl((k+1)/23),.012,n=6)
            g.rod('gold',(x,-1.343,h+.345),(x,-1.483,h+.345),.055,.008,n=12)
            box(paint,x,-.912,h-.206,.112,.857,.572)
            for j in (-1,1):
                for d in (-1,1):
                    box('gold',x+j*.06,-.916,h-.206+d*.239,.009,.772,.014)
                    box('gold',x+j*.06,-.916+d*.383,h-.206,.009,.014,.487)
                g.text('gold',name,(x+.063*j,-.912,h-.206),min(.141,1.13/len(name)),j*pi/2)
        g.done()
