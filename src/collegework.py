# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Masonry reveals, sashes and gate fittings shared by the two colleges."""
from math import pi, sin, cos
from random import Random
from kernel import M


def opening(f, width, z0, z1, sill, head, span, depth, material):
    """One unbroken pier pair and spandrels around an empty rectangular hole."""
    for side in (-1, 1):
        f.b(material,side*(width+span)/4,depth/2,(z0+z1)/2,
            (width-span)/2,depth,z1-z0)
    for za,zb in ((z0,sill),(head,z1)):
        f.b(material,0,depth/2,(za+zb)/2,span,depth,zb-za)


def glazing(f, sill, h, w, lights=1, classic=False, guard=False):
    """True glazing setback, splayed lower jambs, timber or masonry divisions."""
    # Keep each window in one lighting state, independent of the city-wide
    # material assignment. Vary the glass gently from one bay to the next.
    rng = Random(round(f.x*100)*173 + round(f.y*100)*11 + round(sill*50))
    if 'Crown glass' not in M:
        M['Crown glass'] = M['glass'].copy()
        M['Crown glass'].name = 'Crown glass'
    glass = 'lamplit' if rng.random() < .108 else 'Crown glass'
    frame = 'white' if classic else 'stone'
    mid = sill+h/2
    for s in (-1,1):
        f.b('stone',s*(w+.13)/2,.081,mid,.156,.338,h+.14)
        f.b('pale',s*(w+.04)/2,-.075,mid,.041,.065,h+.046)
        f.b('stain',s*(w-.036)/2,.173,mid,.048,.17,h)
        # Narrow beds in the surrounding jamb stones.
        n = max(4,round(h/.38))
        for i in range(n):
            f.b(rng.choice(['stone']*6+['pale']),s*(w+.173)/2,-.079,
                sill+h*(i+.5)/n,.118,.044+rng.random()*.012,h/n-.008)
        f.b('stone',0,.037,mid+s*(h+.116)/2,w+.358,.362,.124)
    f.b('stain',0,-.041,sill-.106,w+.365,.265,.042)
    f.b('pale',0,-.037,sill-.029,w+.444,.469,.06)
    f.b('stain',0,.071,sill+h-.008,w,.327,.045)
    f.b('dark',0,.367,mid,w,.045,h)
    for j in range(lights):
        u = w*((j+.5)/lights-.5)
        span = w/lights-.075
        # A few millimetres of skew in the reflectors prevents a single broad
        # mirror highlight being shared across an entire range of windows.
        f.b(glass,u,.263,mid,span+.022,.027,h-.022,rng.uniform(-.019,.019))
        for s in (-1,1):
            f.b(frame if classic else 'lead',u+s*span/2,.226,mid,.04,.087,h)
            f.b(frame if classic else 'lead',u,.217,mid+s*(h-.046)/2,span,.073,.049)
        rows,cols = (5,4) if classic else (6, 3 if span>.63 else 2)
        for k in range(1,cols):
            f.b(frame if classic else 'lead',u+span*(k/cols-.5),.205,mid,
                .024 if classic else .015,.035,h-.039)
        for k in range(1,rows):
            f.b(frame if classic else 'lead',u,.205,sill+h*k/rows,span,.041,
                .029 if classic or k%2==1 else .018)
        if classic:
            f.b(frame,u,.168,sill+h*.60,span,.064,.068)
        if guard:
            for k in (-1,0,1):
                f.b('iron',u+k*span*.32,.102,mid,.021,.022,h)
            for k in (-1,1):
                f.b('iron',u,.083,mid+k*h*.22,span+.107,.039,.026)
    for j in range(1,lights):
        u = w*(j/lights-.5)
        f.b('stone',u,.084,mid,.112,.295,h)
        f.b('pale',u,-.073,mid,.052,.058,h)


def carriage(f,half,hinge,sill,head,classic=False):
    """Heavy gates left open on their pivots, hinges, lock plates and pull rings."""
    for sign in (-1,1):
        p = f.at(sign*(half-.073),hinge,sign*(-1.17 if classic else -1.25))
        u = -sign*(half-.07)/2
        h = head-sill
        for j in range(9):
            x = -sign*(j+.5)*(half-.07)/9
            p.b('oak',x,0,sill+h/2,(half-.07)/9-.006,.108,h-.023)
        for j in range(3):
            x = -sign*(.049+j*(half-.166)/2)
            p.b('oak',x,-.067,sill+h/2,.1,.071,h)
        if classic:
            for j in range(3):
                for i in (-1,1):
                    x = u+i*(half-.166)/4
                    z = sill+(j+.5)*h/3
                    p.b('dark',x,-.063,z,(half-.336)/2,.025,h/3-.12)
                    p.b('oak',x,-.086,z,(half-.465)/2,.041,h/3-.19)
                    for side in (-1,1):
                        p.b('oak',x+side*(half-.401)/4,-.105,z,.042,.045,h/3-.122)
                        p.b('oak',x,-.105,z+side*(h/6-.086),(half-.371)/2,.046,.042)
        for zz in (.05,.33,.66,.954):
            z = sill+h*zz
            p.b('oak',u,-.092,z,half-.07,.063,.112)
            p.b('iron',u,.087,z,half-.16,.052,.066)
            for j in range(8):
                x = -sign*(j+.5)*(half-.07)/8
                p.rod('iron',(x,-.127,z),(x,-.148,z),.018,.012,6)
        x = -sign*(half-.247)
        z = sill+1.127
        p.b('iron',x,-.123,z,.178,.054,.312)
        p.rod('gold',(x,-.13,z),(x,-.232,z),.054,.042,12)
        def ring(k):
            return (x+.076*cos(k*pi/9),-.213,z-.099+.109*sin(k*pi/9))
        for k in range(18):
            p.rod('gold',ring(k),ring(k+1),.013,n=6)


def pendant(f, y, z):
    f.rod('iron',(0,y,z),(0,y,z-.48),.019)
    f.loft('iron',0,y,[(z-.52,.33,.33),(z-.47,.32,.32),(z-.34,.058,.058)],4)
    f.loft('warm',0,y,[(z-.965,.191,.191),(z-.52,.264,.264)],4)
    for x in (-1,1):
        for s in (-1,1):
            f.rod('iron',(.136*x,y+.136*s,z-.986),(.193*x,y+.193*s,z-.501),.019)
    f.loft('iron',0,y,[(z-1.083,.02,.02),(z-.98,.23,.23),(z-.95,.23,.23)],4)

