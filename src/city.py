# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from bank import *
excepted={38255267,38255376,38255377,77881309,77881357,77881410,77881425,77881439,77881441,100355568,100355569,100355573,100355580,112185732,112185735,112185736,220257037,228387550,297556575,297556577,297913636,297913650,297913652,297913654,927927814,927927815,927927816,927927817,993452213,204275571,100355576,100355561,100355563,100355567,77881448}
C='08   /   High Street   •   urban fabric'
D='09   /   Cloister & hinterland'
def buildrange(g,ps,H,m,R,fac=1,gothic=False,tower=False):
 if ps[-1]==ps[0]:ps=ps[:-1]
 ps=[p for i,p in enumerate(ps) if dist(p,ps[i-1])>.045]
 if len(ps)<3:return
 if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(ps,ps[1:]+ps[:1]))<0:ps=ps[::-1]
 tile=R.choice(['slate','slate','slate','tile','lead'])
 h=H*(.95 if tower else .88);e=H-h;hh=h+.43
 g.mesh(tile,[(*p,h+.07) for p in ps],[range(len(ps))])
 N=max(2,round(h/3.48)) if not tower else 4
 hgt=h/N
 long=max(trace(ps+[ps[0]]),key=lambda i:i[2])
 for k,(p,q,l,a) in enumerate(trace(ps+[ps[0]])):
  def P(u,v,z):return pt(p,a,u,v,z)
  def b(mat,u,v,z,w,d,hh):g.box(mat,P(u,v,z),(w,d,hh),a)
  g.face(m,(*p,-.14),(*q,-.14),(*q,h+.08),(*p,h+.08))
  b('grit',l/2,0,.27,l+.074,.12,.54)
  b('stone',l/2,0,h-.14,l+.12,.224,.275)
  b('stain',l/2,0,h+.084,l+.216,.271,.121)
  if l<1.05:continue
  if tower or gothic:
   b(m,l/2,0,h+.45,l+.1,.35,.82)
   b('stone',l/2,0,h+.885,l+.16,.39,.14)
   n=ceil(l/1.56)
   for j in range(n):
    b('stone',(j+.5)*l/n,0,h+1.22,l/n*.52,.38,.58)
   if tower:
    g.rod('stone',P(0,0,0),P(0,0,h+1.36),.543,.492)
    g.rod('stone',P(0,0,h+1.36),P(0,0,h+3.97),.51,.043)
  if l>=4 and not tower:
   width=min(3.12,l*.4)
   g.face(tile,P(-.06,-.01,h+.08),P(l+.06,-.01,h+.08),P(l-width*.68,width,H+1),P(width*.68,width,H+1))
   if l>7:
    b('lead',l/2,width,H+1,l-width*1.35,.19,.19)
    g.face('slate',P(width*.68,width,H+1),P(l-width*.68,width,H+1),P(l+.06,width*1.8,h+.083),P(-.06,width*1.8,h+.083))
    for u in [0,l]:
     s=1 if u==0 else -1
     g.face(tile,P(u,0,h+.08),P(u+width*.68*s,width,H+1),P(u,width*1.8,h+.083))
   if fac>0 and (l>8 or R.random()<.35):
    for v in range(ceil(l/17)):
     x=(v+.22)*l/ceil(l/17)
     z=H+R.uniform(1.3,2.39)
     b('brick' if not gothic else m,x,1.31,(z+h)/2,1.22,.66,z-h)
     b('stone',x,1.31,z,1.37,.77,.159)
     for d in (-.38,0,.38):g.post('stain' if gothic else 'brick',*P(x+d,1.31,0)[:2],[(z,.143),(z+.62,.126),(z+.63,.151),(z+.713,.152),(z+.713,0)])
  if l<1.6:continue
  n=round(l/(2.88 if gothic else 2.64));pitch=l/n
  if fac>0:
   b('stone',l/2,-.03,hgt,l,.167,.16)
   if l>3.55:g.rod('iron',P(.285,-.14,.09),P(.285,-.14,h),.063)
  for i in range(n):
   x=pitch*(i+.5)
   for j in range(N):
    width=min(1.48,pitch*.46);t=min(hgt*.615,2.04);z=j*hgt+(.63 if j==0 else .51)*hgt
    if tower and j<N-1 and i>0:continue
    door=(i==n//2 and j==0 and l>4)
    if door:z=1.41;t=2.63
    b('oak' if door else ('glass' if R.random()>.067 else 'amber'),x,-.031,z,width,.08,t)
    if fac==0:continue
    rm='stone' if gothic else 'pale'
    for si in [-1,1]:
     b(rm,x+si*width*.5,-.09,z,.109,.184,t+.15)
     b(rm,x,-.083,z+si*t*.5,width+.33,.24,.126)
    if door:
     b('dark',x,-.095,z+.876,width-.16,.067,.517)
     b('stone',x,-.20,z+t/2+.126,width+.53,.48,.207)
     for dt in [-.24,.24]:b('green',x+dt,-.085,z-.34,.41,.07,1.58)
    else:
     b(rm if gothic else 'white',x,-.102,z,.092 if gothic else .046,.079,t)
     b(rm if gothic else 'white',x,-.098,z+.15,width,.075,.093)
     if fac==2:
      for v in [-.27,.29]:b('lead',x,-.101,z+v*t,width,.05,.026)
      if gothic:
       b('stone',x,-.198,z+t*.5+.109,width+.54,.192,.12)
       for f in [-1,1]:b('stain',x+f*(width/2+.18),-.202,z+t*.5-.012,.109,.19,.31)
     if fac==2 and not gothic and j==N-1 and i%2==1 and l>6.5:
      b('slate',x,1,h+.79,1.46,1.39,1.24);b('white',x,.289,h+.76,1.11,.09,1.17);b('glass',x,.226,h+.77,.91,.08,1.01)
      b('white',x,.176,h+.77,.041,.09,1.01);b('lead',x,.881,h+1.45,1.62,1.751,.159)
def relationloop(w):
 seq=[ways[int(o.get('ref'))][0] for o in w.findall('member') if o.get('role')=='outer' and int(o.get('ref')) in ways]
 if not seq:return []
 p=seq.pop(0)[:]
 while seq:
  n=len(p)
  for q in seq:
   if p[-1]==q[0]:p+=q[1:]
   elif p[-1]==q[-1]:p+=q[::-1][1:]
   elif p[0]==q[-1]:p=q[:-1]+p
   elif p[0]==q[0]:p=q[::-1][:-1]+p
   else:continue
   seq.remove(q);break
  if n==len(p):break
 return p
def extraRoad(ps,width,g,z=.013,m='asphalt'):
 for p,q,l,a in trace(ps):
  g.box(m,pt(p,a,l/2,0,z-.068),(l+.14,width,.136),a)
  if width>=3.95:
   for side in (-1,1):
    g.box('walk',pt(p,a,l/2,side*(width/2+1.589),.054),(l+.09,3.18,.143),a)
    g.box('grit',pt(p,a,l/2,side*width/2,.071),(l+.09,.152,.139),a)
    g.box('yellow',pt(p,a,l/2,side*(width*.5-.25),.017),(l,.075,.004),a)
def city():
 excepted.update([27151764,227502403,227661665,60903337,311139684,297760074,297913656,301650413,301650424,301774452,301650428,301650431,297525317,297525321,297525322,297525323,297525324,297525327,297525330,297525315,958133165,66454360])
 done=set()
 r=random.Random(1591)
 shapes=[(i,p,t) for i,(p,t) in ways.items() if 'building' in t and i not in excepted]
 for w in root.findall('relation'):
  i=int(w.get('id'))
  if 'building'in tags(w) and i not in (12631157,12631159,12631160,12631161,12631162,182657):shapes.append((i,relationloop(w),tags(w)))
 for i,p,t in shapes:
  if i in done:continue
  done.add(i)
  if len(p)<4 or p[0]!=p[-1]:continue
  (x,X),(y,Y)=bbox(p);mx=(x+X)/2;my=(y+Y)/2
  if mx>295 or mx<-957 or (mx<-314 and abs(my)>180) or my<-294 or my>197:continue
  if min(X-x,Y-y)<2.2:continue
  name=t['building']
  d=min(hypot(mx-u,my-v) for u,v in route[::8])
  near=d<53 or hypot(mx-142,my+204)<92
  g=G(C if near else D,name+'   •   '+str(i))
  goth=t['building'] in ('university','church','college','chapel') or i in (60860891,21470798,77881412,77881383)
  tw=t.get('oxford:tower')=='yes' or i in (77881412,77881383)
  m='ashlar' if goth else r.choice(['limestone','brick','stucco','ashlar','limestone','stucco'])
  if i in [278203017,226693037]:m='limestone'
  try:H=float(t.get('building:levels',r.choice([2,3,3,3,4])))*3.04+2
  except:H=11
  if i in [60860891,21470798]:H=17.46 if i==60860891 else 13.46
  elif i==278203017:H=13.84
  elif tw:H=21.78
  elif min(X-x,Y-y)<6:H=r.uniform(4.46,7.52)
  buildrange(g,p,H,m,r,2 if near else (1 if d<140 else 0),goth,tw)
  g.done()
 g=G(D,'Great Quad  |  walks and garth')
 inner=ways[38255268][0]
 island(g,inner,.032,'grass','grass')
 for i,(p,q,l,a) in enumerate(trace(inner)):
  wid=9.2 if i!=3 else 4.5
  buildrange(g,[p,q,pt(p,a,l,wid)[:2],pt(p,a,0,wid)[:2]],11.4,'ashlar',r,1,True)
  g.box('walk',pt(p,a,l/2,-1.5,.006),(l,3.08,.13),a)
  for j in range(round(l/2.87)):
   x=(j+.5)*l/round(l/2.87)
   g.box('dark',pt(p,a,x,-.166,1.76),(2.46,.088,3.52),a)
   for s in [-1,1]:
    g.rod('stone',pt(p,a,x+1.23*s,-.27,2.61),pt(p,a,x,-.27,3.62),.156)
    g.rod('stone',pt(p,a,x+1.23*s,-.27,0),pt(p,a,x+1.23*s,-.27,2.61),.16)
 g.done()
 g=G(C,'Rose • Longwall • Merton • Queen’s Lane')
 for i,wid in [(2987976,3.8),(2987986,6.1),(33384140,5.87),(78501273,5.87),(255672159,4.05),(27895998,4.04),(1304105131,3.21),(8126433,3.19)]:
  ps=ways[i][0][:]
  if i in (2987976,2987986,1304105131,255672159):
   if i==255672159:ps.reverse()
   setback=7.15 if i==2987986 else 4.5
   ps=[pt(ps[0],line(*ps[:2])[1],setback,0)[:2]]+[p for p in ps if dist(ps[0],p)>setback+.05]
  extraRoad(ps,wid,g)
 g.part('The Plain   /   approaches to St Clements')
 for i,(p,t) in ways.items():
  if p[0][0]>62 and -315<p[0][1]<-140 and t.get('highway') in ('primary','secondary','tertiary','residential') and 'bridge' not in t:
   extraRoad(p,6.1,g)
 g.post('grass',128,-208,[(-.14,15),(.17,15),(.17,0)],42)
 g.done()
