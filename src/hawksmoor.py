# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
"""Queen's South Range. Local x east; courtyard to the north.
Sources: Historic England 1183496, Oxford University Access Guide, Oxford History.
The figure and enrichments are sculptural approximations, not a cast."""
from kernel import *
from college import Front
from collegework import opening, glazing, carriage, pendant

def south(g):
 R=random.Random(1735)
 f=Front(g)
 def box(x,y,z,w,d,h,m='stone'):
  g.box(m,(x,y,z),(w,d,h))
 def bead(x,y,z,r,h,m='pale',n=18):
  g.rod(m,(x,y,z),(x,y,z+h),r,n=n)
 def pipe(x,y,z,profile,m='stone',n=16):
  g.post(m,x,y,[(z+h,r) for h,r in profile],n)
 def mould(x,y,z,w,levels):
  for h,d,m in levels:
   box(x,y,z+h*.5,w,d,h,m);z+=h
 def stone(x,y,z,r,w,N,depth):
  # individually cut voussoirs with a projecting keystone
  for i in range(N):
   a=i*pi/N+.003;b=(i+1)*pi/N-.003
   key=i==N//2;rr=r+w+(.16 if key else 0)
   out=y-R.uniform(0,.023)-(.09 if key else 0)
   v=[(x+u*cos(t),Y,z+u*sin(t)) for Y in (out,y+depth) for t,u in ((a,r),(a,rr),(b,rr),(b,r))]
   g.mesh('pale' if key else R.choice(['stone','stone','stone','pale']),v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
  for r0,rad in [(r,.035),(r+w,.042)]:
   for i in range(36):
    def p(j):return (x+r0*cos(j*pi/36),y-.038,z+r0*sin(j*pi/36))
    g.rod('stone',p(i),p(i+1),rad)
 def classical(x,y,z,h,r,banded=False):
  # base, shaft, necking, echinus and abacus
  m='pale' if not banded else 'stone'
  box(x,y,z+.09,2.87*r,2.87*r,.18,m)
  pipe(x,y,z,[(.15,r*1.38),(.21,r*1.38),(.26,r*1.18),(.29,r*1.31),(.34,r*1.28),(.39,r),(.43,r),(h-.6,r*.83),(h-.56,r*.98),(h-.502,r*.99),(h-.47,r*.88),(h-.31,r*.93),(h-.23,r*1.24),(h-.17,r*1.27),(h-.153,r*1.37),(h-.112,r*1.35)],m,24)
  box(x,y,z+h-.07,2.85*r,2.85*r,.15,m)
  if banded:
   for k in range(7):
    zz=z+.63+k*.81
    box(x,y,zz,2.19*r,2.18*r,.342,'stone')
    box(x,y,zz+.155,2.28*r,2.28*r,.048,'pale')

 g.part('00  |  End pavilions • deep sash reveals')
 for s in (-1,1):
  x=s*28
  box(x,21.723,7.04,12,42.566,14.62,'limestone')
  for j in (-1,0,1):
   u=x+4*j
   for k,(a,b,z,h) in enumerate([(-.267,4.87,1.123,2.878),(4.87,9.991,5.806,3.052),(9.991,14.356,10.897,2.381)]):
    opening(f.at(u,0),4,a,b,z,z+h,1.798,.451,'limestone')
    glazing(f.at(u,0),z,h,1.798,classic=True)
    box(u,-.078,z+h+.188,2.398,.41,.091,'stain')
    box(u,-.096,z+h+.273,2.513,.476,.119,'stone')
    if k==1:
     for t in (-1,1):
      f.poly('stone',[(u+1.291*t,9.127),(u,9.586),(u,9.733),(u+1.291*t,9.273)],-.38,.1)
      box(u+t*.923,-.206,8.951,.142,.399,.33)
   for jn in range(8):
    u0=u+(jn-3.5)*.483
    box(u0,-.182,14.039,.251,.392,.244)
  for t in (-1,1):
   for i in range(31):
    w=.682 if i%2 else .929
    box(x+t*(6.04-w/2),-.038,.269+i*.442,w,.368,.43,'stone')
   u=x+t*5.077
   g.rod('iron',(u,-.313,.072),(u,-.313,14.429),.053)
   for z in [.287,1.796,4.291,7.197,10.361,13.738]:
    box(u,-.186,z,.196,.266,.048,'lead')
    g.rod('lead',(u,-.313,z),(u,-.313,z+.081),.073)
   for j in range(10):
    # Recessed windows on the long exterior wall facing the lane.
    if t!=s:continue
    y=3.63+j*4.1
    q=f.at(x+t*6,y,t*pi/2)
    for z in (1.38,6.154,10.745):
     q.b('glass',0,-.031,z+1.24,1.843,.082,2.462)
     for si in (-1,1):
      q.b('stone',si*.94,-.081,z+1.24,.152,.195,2.542)
      q.b('stone',0,-.102,z+1.24+si*1.262,2.19,.362,.137)
     for k in (-1,0,1):q.b('white',k*.457,-.092,z+1.24,.031,.047,2.442)
     for k in range(1,5):q.b('white',0,-.095,z+k*.493,1.796,.047,.029)
  mould(x,.087,-.217,12.35,[(.557,1,'block'),(.121,1.12,'stone'),(.212,1,'stone')])
  for z in [4.703,9.943,13.681,14.171]:
   mould(x,.077,z,12.238,[(.077,.63,'stain'),(.164,.88,'stone'),(.079,.995,'pale')])
  box(x,21.661,14.49,12.147,42.553,.289,'stone')
  for t in (-1,1):
   X=x+t*6.039
   g.face('slate',(X,.27,14.61),(X,42.934,14.61),(x,42.934,17.018),(x,.27,17.018))
   for y in (6.01,17.215,29.161,39.25):
    u=x+t*4.737
    box(u,y,16.264,.734,1.891,3.741,'limestone')
    box(u,y,18.142,.89,2.109,.211)
    for k in (-1,0,1):
     pipe(u,y+.554*k,18.245,[(0,.204),(.568,.176),(.594,.224),(.717,.223),(.724,.141),(.659,.141)],'stain',10)
     bead(u,y+.554*k,18.87,.141,.028,'soot',10)
  box(x,.092,15.714,3,.429,2.148,'ashlar')
  for y in (.16,42.993):
   g.face('limestone',(x-6,y,14.376),(x+6,y,14.376),(x,y,17.045))
 g.part('01  |  Screen • coursed stone and niches')
 for side in (-1,1):
  # Solid rear wall and stepped blind niches under a balustraded screen.
  mid=side*13.34
  box(mid,1.82,3.285,18.02,2.8,7.235,'limestone')
  for k in range(5):
   x=side*(6.12+k*3.59)
   # Hand-set infill recessed behind arch and impost. Every course is
   # individually bounded by the intrados rather than a flat arch silhouette.
   for row in range(12):
    low=1.255+row*.369
    high=min(5.668,low+.359)
    u0=1.125 if low<4.55 else sqrt(1.125**2-(low-4.55)**2)
    u1=1.125 if high<4.55 else sqrt(1.125**2-(high-4.55)**2)
    cuts=[-1.178]+([-.74,.055,.804] if row%2 else [-.409,.418])+[1.178]
    for a,b in zip(cuts,cuts[1:]):
     l=max(a,-u0);r=min(b,u0)
     if r-l<.02:continue
     top=(max(min(l,u1),-u1),max(min(r,u1),-u1))
     f.poly(R.choice(['stone']*12+['stain','pale']),[(x+l+.004,low),(x+r-.004,low),(x+top[1]-.004,high),(x+top[0]+.004,high)],R.uniform(.312,.329),.454)
   stone(x,-.14,4.55,1.108,.294,13,.6)
   for j in (-1,1):
    box(x+1.252*j,.141,2.85,.284,.56,3.41)
    box(x+1.252*j,-.03,4.48,.42,.49,.175,'pale')
   box(x,.08,1.11,2.59,.86,.26)
   box(x,.084,1.265,2.68,.93,.073,'pale')
   for j in range(11):
    box(x+side*1.694,.088,.91+j*.486,.66,.693,.46,R.choice(['stone','stone','pale']))
   box(x+side*1.694,.074,5.992,.83,.894,.21,'pale')
  mould(mid,1.29,-.291,18.13,[(.741,3.46,'block'),(.17,3.67,'stone'),(.11,3.59,'pale'),(.41,3.25,'ashlar')])
  mould(mid,1.29,5.98,18.39,[(.16,3.46,'stone'),(.09,3.56,'pale'),(.4,3.34,'stone'),(.09,3.6,'pale'),(.122,3.88,'stone'),(.11,4.07,'pale'),(.102,3.83,'stone')])
  for k in range(6):
   u=side*(4.326+3.59*k)
   box(u,0,7.391,.558,.66,.921)
   box(u,0,7.728,.68,.8,.133,'pale')
   if k==5:continue
   for n in range(7):
    X=u+side*(.489+n*.435)
    pipe(X,0,6.98,[(0,.164),(.095,.164),(.118,.106),(.16,.099),(.21,.132),(.26,.14),(.32,.125),(.445,.076),(.511,.08),(.55,.114),(.59,.12),(.658,.145)],'pale',10)
  for rail in [0,2.25]:
   box(mid,rail,7.686,18.29,.488,.144)
   box(mid,rail,7.807,18.29,.604,.11,'pale')
   if rail:box(mid,rail,7.322,18.29,.28,.669,'stone')
  for k in range(57):box(side*(4.61+.311*k),-.443,6.611,.176,.256,.17,'pale')
 g.part('02  |  Gate • arch and oak')
 carriage(f,2.026,-.024,.502,3.957,True)
 box(0,1.724,.196,4.231,4.982,.599,'walk')
 for i in range(3):
  box(0,4.346+.371*i,.18-i*.054,4.381+.204*i,.49,.523-.126*i,'grit')
 pendant(f,1.742,6.117)
 for side in (-1,1):
  box(side*3.274,1.164,3.54,2.386,4.26,7.08,'limestone')
  for j in range(15):
   box(side*3.33,-1.032,.22+j*.432,2.29,.231,.416,'stone')
  for x in (2.63,3.948):classical(x*side,-1.424,.38,5.92,.426,True)
  box(side*3.26,-1.436,.012,2.534,1.29,.73,'block')
  box(side*3.26,-1.436,.401,2.603,1.41,.127)
  for x in [2.072,2.223]:
   bead(side*x,-1.14,.17,.094,3.942,'pale')
  for j in range(24):
   def crown(i):
    return (side*2.081*cos(i*pi/48),4.03+2.081*sin(i*pi/48))
   u,v=crown(j)
   X,Z=crown(j+1)
   f.poly('ashlar',[(u,v),(X,Z),(X,6.61),(u,6.61)],-.971,3.297)
  if side>0:
   for k in range(4):
    box(0,-2.12+.476*k,.049+k*.062,4.45,.791,.138+k*.124,'grit')
    box(0,-2.506+.476*k,.093+k*.124,4.453,.086,.063,'stone')
  box(side*1.973,-.144,2.181,.18,.14,3.65,'oak')
  box(side*3.29,-1.19,2.37,.411,.12,.581,'iron')
  box(side*3.29,-1.263,2.37,.365,.039,.517,'gold')
 stone(0,-1.362,4.03,2.031,.382,17,4.44)
 for j in range(32):
  def rim(i,r=2.064,y=.04):return (r*cos(i*pi/32),y,4.03+r*sin(i*pi/32))
  for r in (.462,1.697,1.973):g.rod('iron',rim(j,r,-.099),rim(j+1,r,-.099),.036)
  if j%2==0:g.rod('iron',(0,-.087,4.03),rim(j,2.042,-.087),.027)
 box(0,-.053,4.021,4.18,.241,.181,'oak')
 mould(0,.943,6.354,9.293,[(.189,5.92,'stone'),(.112,6.11,'pale'),(.457,5.76,'stone'),(.21,6,'pale'),(.106,6.31,'stone'),(.172,6.439,'pale'),(.144,6.51,'stone')])
 for k in range(30):box((k-14.5)*.308,-2.147,7.112,.165,.326,.179,'pale')
 g.part('03  |  Portland stone • paired orders')
 for z,r,h,m in [(7.526,3.937,.147,'stone'),(7.661,4.022,.11,'pale'),(7.77,3.866,.288,'stone'),(8.058,3.977,.109,'pale')]:
  bead(0,1,z,r,h,m,64)
 for k in range(4):
  for s in (-1,1):
   a=pi*.25+k*pi*.5+s*.181
   classical(3.084*cos(a),1+3.084*sin(a),8.145,4.093,.264)
 pipe(0,1,12.223,[(0,0),(0,3.718),(.122,3.74),(.133,3.598),(.402,3.598),(.417,3.74),(.522,3.811),(.568,3.966),(.663,4.045),(.732,4.051),(.75,0)],'stone',64)
 for k in range(80):
  a=tau*k/80;g.box('pale',(3.762*cos(a),1+3.762*sin(a),12.678),(.25,.14,.173),a)
 g.part('04  |  Ribbed cupola and gilt finial')
 dome=[(12.938,3.946),(13.074,3.977),(13.124,3.71)]+[(13.123+2.898*sin(i*pi/32),3.71*cos(i*pi/32)) for i in range(1,17)]
 g.post('lead',0,1,dome,80)
 for k in range(20):
  a=tau*k/20
  for (z,r),(h,b) in zip(dome[2:],dome[3:]):
   g.rod('zinc',(r*cos(a),1+r*sin(a),z),(b*cos(a),1+b*sin(a),h),.034)
 pipe(0,1,15.941,[(0,.53),(.174,.47),(.209,.337),(.25,.341),(.32,.177),(.695,.116),(.849,.026)],'lead')
 pipe(0,1,16.52,[(0,.069),(.117,.192),(.233,.191),(.321,.101),(.64,.026),(.67,0)],'gold')
 g.part('05  |  Caroline • robed figure')
 box(0,.845,8.296,1.87,1.76,.265,'pale')
 box(0,.845,8.622,1.498,1.381,.484)
 box(0,.845,8.934,1.724,1.671,.163,'pale')
 from sculpt import effigy
 effigy(f,0,.845,9.013,2.975,'caroline')
 g.part('06  |  Forecourt')
 box(0,22,.004,44,38,.121,'grass')
 box(0,22,.064,4.35,39,.097,'walk')
 for y in (5.341,39.616):
  box(0,y,.051,44,4.171,.106,'walk')
  for j in (-1,1):
   box(j*10.473,y+2.158*(1 if y<10 else -1),.104,16.629,.115,.082,'grit')
 for x in (-18.801,-2.214,2.214,18.801):
  box(x,22.493,.107,.115,30.155,.085,'grit')
 for s in [-1,1]:
  box(19.744*s,22,.06,4.312,39,.098,'walk')
  for j in range(12):
   y=4.6+j*3.26
   classical(19.1*s,y,.081,4.749,.299)
  box(20.66*s,21.5,4.878,3.64,39,.403)
  box(20.66*s,21.5,5.098,4.1,39,.196,'lead')
  for j in range(11):
   for k in [1,2]:
    y=5.5+j*3.49
    box(s*21.972,y,k*4.33+3.28,.143,1.662,2.475,'glass')
    box(s*21.868,y,k*4.33+3.271,.137,.088,2.478,'stone')
    box(s*21.839,y,k*4.33+3.277,.157,1.68,.115,'pale')
    box(s*21.799,y,k*4.33+2.011,.492,1.94,.151,'stone')
  box(28*s,.41,14.682,12.08,.826,.581)
  # Pediment over the end pavilion
  def P(t,z):return (s*28+t,-.281,z)
  g.face('limestone',P(-6,14.57),P(6,14.57),P(0,17.03))
  for j in [-1,1]:
   for h,r,m in [(0,.226,'stone'),(.264,.081,'pale')]:
    g.rod(m,P(j*6.18,14.592+h),P(0,17.07+h),r)
  g.rod('stain',(28*s,-.312,15.51),(28*s,-.46,15.51),.74,n=36)
  g.rod('stone',(28*s,-.459,15.51),(28*s,-.512,15.51),.589,n=36)
  group=('mathematics','jupiter','geography') if s<0 else ('medicine','apollo','religion')
  for j in [-1,0,1]:
   z=17.276-abs(j)*2.131;u=s*28+j*5.63
   box(u,-.169,z,.856,.828,.432)
   effigy(f,u,-.169,z+.213,1.83 if not j else 1.675,group[j+1])

 # The north range closes the vista through the front gates. The existing
 # urban shells behind this portico provide the rear hall volume.
 g.part('07  |  Chapel and Hall • north portico')
 box(0,42.542,7.058,44.31,3.145,14.361,'limestone')
 for x in [-20,-16,-12,-8,-4,0,4,8,12,16,20]:
  base=4.917
  # Upper arched lights with individual straight and radiating glazing bars.
  box(x,40.875,base+2.829,2.071,.201,5.67,'Crown glass')
  for j in range(-3,4):
   u=j*.264
   box(x+u,40.721,base+2.837,.026,.042,5.682,'lead')
  for i in range(13):
   box(x,40.713,base+i*.469,2.067,.047,.035,'lead')
  for side in (-1,1):
   box(x+side*1.195,40.739,base+2.835,.273,.58,5.716)
   box(x+side*1.197,40.592,10.586,.481,.738,.179,'pale')
  box(x,40.617,base-.079,2.879,.933,.207)
  for i in range(20):
   def p(j):return (x+1.183*cos(j*pi/20),40.765,10.572+1.18*sin(j*pi/20))
   apex=(x,40.765,10.572)
   g.face('Crown glass',apex,p(i),p(i+1))
   if i%2==0:g.rod('lead',apex,p(i),.031)
  stone(x,40.468,10.56,1.061,.33,13,.67)
  # The lower arcade reads through the freestanding colonnade.
  box(x,40.877,1.442,2.51,.219,2.936,'oak' if x==0 else 'Crown glass')
  for i in range(16):
   def rim(j):return (x+1.253*cos(j*pi/16),40.753,2.892+1.255*sin(j*pi/16))
   g.face('Crown glass',(x,40.753,2.892),rim(i),rim(i+1))
   if i%2==0:g.rod('lead',(x,40.733,2.892),rim(i),.033)
  stone(x,40.58,2.89,1.234,.192,11,.491)
  for side in (-1,1):
   box(x+side*1.336,40.735,1.486,.236,.423,2.937)
   box(x+side*1.322,40.601,2.881,.381,.53,.196)
   box(x+side*.403,40.728,1.442,.077,.088,2.93,'lead')
  if x==0:box(x,40.692,1.442,.079,.129,2.926,'oak')
  if abs(x)>8:
   u=x+copysign(1.881,x)
   box(u,40.717,8.817,.724,.73,8.362)
   for z in [4.83,12.76,13.046]:box(u,40.611,z,1.03,.831,.27,'pale')
 for z in (4.427,13.159,13.94):
  mould(0,40.865,z,44.321,[(.14,1.21,'stain'),(.272,1.67,'stone'),(.102,1.821,'pale')])
 for i in range(6):
  u=(i-2.5)*3.608
  box(u,38.762,2.206,1.535,2.342,4.116,'limestone')
  for j in range(10):
   box(u,37.619,.39+.405*j,1.639,.271,.37)
  classical(u,38.578,4.605,8.721,.521)
  for j in range(12):
   a=j*pi/6
   g.rod('stone',(u+.519*cos(a),38.578+.519*sin(a),5.059),
         (u+.422*cos(a),38.578+.422*sin(a),12.708),.043,n=6)
  for j in (-1,1):bead(u+j*.396,38.053,12.907,.181,.193,n=12)
 for z in (4.171,13.197):
  mould(0,39.506,z,20.401,[(.136,4.19,'stain'),(.205,4.31,'stone'),(.116,4.44,'pale')])
 box(0,39.426,14.086,20.503,4.259,.953,'stone')
 f.poly('limestone',[(-10.15,14.439),(10.15,14.439),(0,17.322)],37.267,41.716)
 for side in (-1,1):
  for off,r,m in ((0,.103,'stain'),(.176,.196,'stone'),(.366,.077,'pale')):
   g.rod(m,(side*10.418,37.119,14.328+off),(0,37.119,17.384+off),r)
 for j in range(53):box((j-26)*.382,37.204,14.289,.196,.343,.208,'pale')
 g.rod('stone',(0,37.324,15.644),(0,36.91,15.644),1.091,n=40)
 g.rod('stain',(0,37.006,15.644),(0,36.872,15.644),.902,n=40)
 g.rod('pale',(0,36.921,15.644),(0,36.78,15.644),.723,n=40)
 for side in (-1,1):
  for i in range(7):
   x=side*(2.579+2.221*i)
   for y in [8.011,36.731]:
    # Clipped balls along the court, avoiding the path.
    if i not in (0,3,6):continue
    bead(x,y,.078,.078,.651,'bark')
    from evergreen import boxwood,edges
    boxwood(g,x,y)
 edges(g)

 g.part('08  |  Clock turret • verdigris lantern')
 # Lift the drum clear of the portico, even from the near end of the walk.
 box(0,44,17.744,6.015,6.01,7.612,'limestone')
 start=len(g.v)
 for z,width,h,mat in [(16.638,6.318,.343,'stone'),(19.857,6.327,.213,'stain'),
                      (20.086,6.669,.257,'stone'),(20.277,6.935,.116,'pale')]:
  box(0,44,z,width,width,h,mat)
 for j in range(4):
  q=f.at(0,44,j*pi/2)
  for x in [-2.537,2.537]:
   q.b('stone',x,-3.062,18.34,.569,.496,3.393)
   q.b('pale',x,-3.091,19.78,.813,.596,.196)
  for r,y,m in [(1.407,-3.319,'stone'),(1.245,-3.413,'lead'),(1.179,-3.489,'dark')]:
   q.rod(m,(0,y+.405,18.359),(0,y,18.359),r,n=36)
  for k in range(12):
   a=k*pi/6
   q.rod('gold',(.894*cos(a),-3.509,18.359+.894*sin(a)),(1.119*cos(a),-3.509,18.359+1.119*sin(a)),.043)
  for a,r in [(1.127,.909),(-.81,.607)]:
   q.rod('gold',(0,-3.544,18.359),(r*cos(a),-3.544,18.359+r*sin(a)),.049)
 for k in range(8):
  a=(k+.5)*pi/4
  classical(2.386*cos(a),44+2.386*sin(a),20.307,3.225,.234)
 pipe(0,44,23.477,[(0,0),(.003,2.866),(.18,3.101),(.287,3.121),(.46,2.886),(.517,3.11)],'stone',48)
 cap=[(23.953,3.124),(24.172,3.073),(24.209,2.916),(24.493,2.664),
      (24.896,2.119),(25.403,1.517),(25.927,1.071),(26.479,.899),(26.644,.93),(26.831,.847),(26.94,.111)]
 g.post('copper',0,44,cap,48)
 for k in range(12):
  a=k*pi/6
  for (z,r),(Z,R0) in zip(cap,cap[1:]):
   g.rod('copper',(r*cos(a),44+r*sin(a),z),(R0*cos(a),44+R0*sin(a),Z),.044,n=6)
 bead(0,44,26.771,.054,1.745,'gold')
 f.egg('gold',0,44,27.118,.235,.235,.241)
 f.poly('gold',[(-.93,27.892),(1.125,27.932),(.727,28.351),(.656,28.151),(-.93,28.289)],43.973,44.033)
 g.v[start:]=[(x,y,z+1.422) for x,y,z in g.v[start:]]
