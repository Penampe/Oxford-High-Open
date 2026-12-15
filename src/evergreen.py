# SPDX-License-Identifier: GPL-3.0-or-later
"""Clipped box in the front court, cushion, twig forks and opposed leaves."""
from kernel import *
def boxwood(g,x,y):
    rng=random.Random(round((x+43)*831+y*4701))
    # The core is entirely within the outer shell of foliage.
    z=.775
    profile=[(z+.483*sin(t*pi/20),.467*cos(t*pi/20)) for t in range(-10,11)]
    g.post('hedge',x,y,profile,28)
    for i in range(11):
        a=i*2.4;t=rng.uniform(.219,.377)
        g.rod('bark',(x,y,.203),(x+t*cos(a),y+t*sin(a),z-.241),.028,.008,n=6)
    centre=V((x,y,z))
    # Fibonacci sampling keeps a constant projected density towards the poles.
    n=4200
    for i in range(n):
        u=(i+.5)*2/n-1
        a=2.399963*i+rng.uniform(-.021,.021)
        s=sqrt(1-u*u)
        normal=V((cos(a)*s,sin(a)*s,u))
        az=V((-sin(a),cos(a),0))
        up=normal.cross(az)
        scale=.511+.012*sin(12*a+3*u)*sin(11*u)+rng.gauss(0,.011)
        p=centre+scale*normal
        angle=rng.uniform(0,pi)
        along=az*cos(angle)+up*sin(angle)
        across=normal.cross(along)
        tone=rng.choice(['leaf4','leaf4','leaf1','hedge','leaf4','leaf1','leaf4','hedge'])
        for sign in (-1,1):
            side=along*sign
            q=p+normal*rng.uniform(.003,.029)+side*rng.uniform(.031,.051)
            d=across*rng.uniform(.012,.020)
            mid=p*.41+q*.59
            g.face(tone,p,mid-d*sign,q,mid+d*sign)

def edges(g):
    rng=random.Random(1722)
    # Slightly frayed lawn margins beside the two stone walks.
    for side in (-1,1):
        for _ in range(6600):
            x=side*(2.285+rng.random()**2*1.86)
            y=rng.uniform(7.661,37.004)
            z=.063
            m=rng.choice(['leaf4','leaf1','leaf1','leaf2','stems'])
            g.face(m,(x-.008,y,z),(x+.009,y,z),(x+rng.uniform(-.014,.012),y+rng.uniform(-.017,.017),z+rng.uniform(.025,.062)))
    for k in range(124):
        x=rng.choice([-1,1])*rng.uniform(1.18,2.12)
        y=rng.uniform(7.84,37)
        a=rng.random()*tau
        o=(x,y,.117)
        g.face(rng.choice(['leaf3','leaf5','oak','stems']),*(pt(o,a,u,v,rng.uniform(0,.009)) for u,v in [(-.078,0),(-.01,-.029),(.063,0),(-.017,.031)]))
