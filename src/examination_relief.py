# SPDX-License-Identifier: GPL-3.0-or-later
"""Viva voce and conferral of degrees, carved in shallow depth.
Historical subject, independent arrangement and ornament."""
from math import sin,cos,pi,tau
from sculpt import Carver,curve
from college import Front,shield

def examinations(g):
    def block(m,x,y,z,w,d,h,r=0):
        g.box(m,(x,y,z),(w,d,h),r)
    def panel(x,y,z,w,h):
        block('stain',x,y,z,w,.071,h)
        for i,(m,u,d,a) in enumerate([('stone',.011,.091,.043),('carve',.048,.092,.031),('pale',.081,.077,.018)]):
            for s in (-1,1):
                block(m,x,y+.031,z+s*(h/2-u),w-2*u+a,d,a)
                block(m,x+s*(w/2-u),y+.031,z,a,d,h-2*u+a)
    # North portal, viewed from the High.
    def doctor(x,y,z,turn,lean,scale,reach,ceremony=False):
        def local(p):
            a,b,h=p
            return (x-scale*(a*cos(turn)-b*sin(turn)),y-.48*scale*(b*cos(turn)+a*sin(turn)),z+scale*h)
        c=Carver(g,local)
        def head(p):
            a,b,h=p
            return (.126*a,.113*(cos(lean)*b-sin(lean)*h)-.033,.658+.125*(sin(lean)*b+cos(lean)*h))
        c.sub(head).face(True,False,False,False)
        c.loft(curve([(.018,.166,.135,0,0),(.206,.156,.135,0,0),
                      (.355,.134,.106,0,.015),(.489,.165,.114,0,.008),
                      (.532,.131,.084,0,0),(.576,.061,.066,0,0)],2),40,
                      rip=lambda a,h:.071*sin(a*19+h*2))
        c.loft([(.693,.084,.096,0,-.023),(.756,.096,.112,0,-.024)],20)
        block('stone',*local((0,-.022,.764)),.303*scale,.114*scale,.028*scale,-.084+turn*.085)
        for s in (-1,1):
            c.sweep([(s*.067,-.059,.553),(s*.044,-.114,.459),(s*.014,-.11,.278)],[.021,.018,.004])
            p=(s*.178,-.163,.351+.029*s)
            end=(s*.089,-.239,.367+(.114 if reach and s==1 else .007))
            if ceremony and s==-1:
                p=(-.251,-.132,.408)
                end=(-.415,-.225,.446)
            c.sweep([(s*.151,0,.492),p,end],[.053,.051,.03],n=10)
            c.bead(end,(.035,.055,.031))
            for k in range(5):
                a=s*(.042+k*.028)
                c.sweep([(a*.9,-.083,.364),(a,-.126,.18),(a*1.22,-.134,.037)],[.003,.009,.004],n=6)
        if not reach and not ceremony:
            c.sweep([(.087,-.253,.365),(.151,-.263,.499)],.005)
    for s in [-1,1]:
        x=2.20*s
        panel(x,.751,6.819,3.096,1.015)
        if s==1:
            # Dais, high seat and attendants framing a bowed graduand.
            for dx,w,z in [(-.114,1.24,6.41),(-.391,.591,6.451)]:
                block('pale',x+dx,.884,z,w,.156,.041)
            for t in [-1,1]:
                u=x-.365+.211*t
                g.post('carve',u,.824,[(6.45,.031),(6.95,.019),(7.09,.036),(7.141,.011)],12)
                doctor(x+1.185*t,.819,6.401,-.495*t,.07,.924,True)
            block('stone',x-.365,.806,7.077,.421,.043,.042)
            doctor(x-.81,.818,6.402,-.33,.081,1.01,True)
            doctor(x+.699,.812,6.402,.712,.096,1.016,True)
            doctor(x-.37,.868,6.464,-.26,.163,.966,False,True)
            doctor(x+.112,.885,6.426,.84,.573,.74,True)
            c=Carver(g,lambda p:(x+p[0],p[1],p[2]))
            c.sweep([(.09,.935,6.48),(.24,.932,6.492),(.387,.924,6.46)],[.055,.058,.023],n=14)
            c.sweep([(.04,.949,6.82),(.168,.954,6.777),(.258,.944,6.658),(.308,.945,6.553)],[.032,.045,.026,.002])
            c.sweep([(-.031,.974,6.857),(.146,.968,6.803)],.018,n=14)
            c.bead((.047,.987,6.828),(.02,.013,.023))
            continue
        for i in range(5):
            u=x+(i-2)*.531
            if i!=2:
                doctor(u,.815,6.41,.51*(2-i),.057*(i%2),.94,i==1)
        for t in [-1,1]:
            u=x+.76*t
            block('stone',u,.916,6.712,1.441,.15,.057)
            block('pale',u,.953,6.684,1.47,.124,.023)
            for j in (-1,1):
                g.post('carve',u+.451*j,.923,[(6.406,.056),(6.461,.041),(6.512,.029),(6.62,.037),(6.68,.064)],10)
                for a in (-1,1):block('carve',u+.317*j+a*.072,.946,6.759,.139,.067,.028,a*.086)
        if s<0:doctor(x,.932,6.41,pi,.043,1.002,False)
    for x in [-4.004,-.491,.491,4.004]:
        for z,w,d,h in [(6.54,.199,.202,.408),(6.868,.138,.161,.48),(7.16,.26,.225,.156),(7.283,.34,.28,.079)]:
            block('pale',x,.827,z,w,d,h)
    panel(0,.763,6.819,.805,1.014)
    shield(Front(g,0,0,pi),0,-.893,6.81,.611,.73)
    # Acanthus fans above the imposts and layered radial foliage on the
    # spandrels. The lobes roll over to self-shadow in oblique light.
    for sign in (-1,1):
        x=2.95*sign
        c=Carver(g,lambda p:(x-p[0],.901-p[1],4.85+p[2]))
        for j in range(12):
            a=tau*j/12
            c.sweep([(.085*cos(a),-.019,.085*sin(a)),(.201*cos(a),-.053,.201*sin(a)),
                     (.28*cos(a+.05),-.011,.28*sin(a+.05)),(.334*cos(a+.11),.004,.334*sin(a+.11))],
                     [.019,.055,.046,.001],n=10)
        c.bead((0,-.047,0),(.119,.064,.119),n=16)
        for u in (1.85,3.99):
            for j in range(11):
                a=pi*j/10
                g.rod('carve',(u*sign+.271*cos(a),.565+.272*sin(a),3.47),
                      (u*sign+.395*cos(a),.565+.398*sin(a),3.687),.038,.067,n=8)

