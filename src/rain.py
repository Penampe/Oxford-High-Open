# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from kernel import *
def shade(k,col,tex=None,scale=2,r=.56,metal=0,age=False,glow=0):
 m=bpy.data.materials.new(k);M[k]=m;m.diffuse_color=(*col,1)
 if tex and k not in ('asphalt','patch','walk'):
  m.diffuse_color=(*{'ashlar':(.57,.44,.30),'block':(.39,.36,.28),'limestone':(.59,.53,.448),'brick':(.34,.152,.095),'slate':(.117,.134,.152),'tile':(.28,.12,.059),'bark':(.099,.082,.062),'soil':(.131,.18,.067),'grass':(.099,.18,.04)}.get(k,(.54,.46,.32)),1)
 if k in ('asphalt','patch','walk'):m.diffuse_color=(.239,.229,.216,1) if k=='walk' else (.069,.072,.079,1)
 m.use_nodes=True;t=m.node_tree;b=t.nodes.get("Principled BSDF");b.location=(750,200)
 t.nodes.get('Material Output').location=(1080,200)
 def make(typ,x,y,txt=''):
  n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);n.label=txt;return n
 def setv(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):t.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def mix(a,c,f,mode,x,y,txt=''):
  n=make('MixRGB',x,y,txt);n.blend_type=mode
  for i,w in enumerate((f,a,c)):setv(n,i,w)
  return n.outputs[0]
 def ramp(v,l,h,a,c,x,y,label):
  n=make('ValToRGB',x,y,label);setv(n,0,v)
  for i,(pos,cl) in enumerate([(l,a),(h,c)]):
   e=n.color_ramp.elements[i];e.position=pos;e.color=(*cl,1)
  return n.outputs[0]
 def op(name,a,c,x,y,label=''):
  n=make('Math',x,y,label);n.operation=name;setv(n,0,a)
  if c is not None:setv(n,1,c)
  return n.outputs[0]
 def mult(v,a,x,y):
  n=make('VectorMath',x,y);n.operation='MULTIPLY';setv(n,0,v);setv(n,1,a);return n.outputs[0]
 def noise(v,s,x,y,d=5):
  n=make('TexNoise',x,y);setv(n,0,v);setv(n,'Scale',s);setv(n,'Detail',d);setv(n,'Roughness',.64);return n.outputs[0]
 def bump(v,s,d,x,y,normal=None):
  n=make('Bump',x,y);setv(n,'Strength',s);setv(n,'Distance',d);setv(n,'Height',v)
  if normal is not None:setv(n,'Normal',normal)
  return n.outputs[0]
 base=(*col,1)
 normal=None
 wet=k in ('asphalt','walk','stripe','yellow','patch')
 c=make('TexCoord',-1700,250);v=c.outputs['Object'];w=make('NewGeometry',-1700,700).outputs[0]
 if tex:
  v0=mult(v,(1/scale,)*3,-1460,-100)
  def photo(nm,y):
   p=make("TexImage",-1200,y,tex+' • '+nm)
   p.image=bpy.data.images.load(str(basepath/(tex+'_'+nm+'.jpg')),check_existing=True)
   if nm!='diff':p.image.colorspace_settings.name='Non-Color'
   p.projection='BOX';p.projection_blend=.095;setv(p,'Vector',v0);return p.outputs[0]
  base=mix(photo('diff',100),(*col,1),1,'MULTIPLY',-865,0)
  rough=noise(v0,38,-1200,-230,5) if tex=='soil' else photo('rough',-230)
  nor=photo('nor_gl',-550)
  chan=make("SeparateXYZ",-860,-550);setv(chan,0,nor)
  detail=mix(rough,chan.outputs[1],.35,'MIX',-620,-470)
  normal=bump(detail,.36 if not wet else .28,.028,-320,-460)
  if not wet:r=mix((r,r,r,1),rough,.32,'MIX',-300,-130)
 if age:
  stain=noise(mult(w,(1,1,.106),-1490,800),2.0,-1250,840)
  dust=ramp(stain,.31,.61,(.15,.145,.134),(1.13,1.1,1.02),-960,850,'Coal dust • runnels')
  cloud=noise(w,.41,-1230,470)
  tint=ramp(cloud,.31,.63,(.26,.245,.207),(1.12,1.06,1),-945,470,'Sulfation • repair')
  base=mix(mix(base,dust,.48,'MULTIPLY',-560,540),tint,.54,'MULTIPLY',-300,570)
  if k in ('stone','pale','stain','soot','iron','grit','buff'):
   pore=noise(v,32,-530,-760,4)
   base=mix(base,pore,.16,'MULTIPLY',-65,505)
   normal=bump(pore,.35,.014,0,-460,normal)
   grit=ramp(noise(mult(w,(3.75,3.75,.94),-1490,1240),2.27,-1190,1260,6),.29,.584,(.122,.105,.088),(1.1,1.04,1),-911,1290,'Lichen & exposed lime')
   base=mix(base,grit,.63,'MULTIPLY',196,878)
   if k=='iron':
    oxide=ramp(stain,.295,.386,(.755,.199,.037),(.009,.005,.002),-473,1157,'Ferric oxide')
    base=mix(base,oxide,.19,'ADD',421,962)
  if k in ('ashlar','block','limestone','brick','stone','pale','grit'):
   ao=make('AmbientOcclusion',-641,1680,'Grime on sheltered faces')
   ao.samples=3;setv(ao,'Distance',.36)
   crust=ramp(ao.outputs['AO'],.32,.99,(.255,.213,.193),(1.03,1.025,1),-268,1640,'Particulates')
   base=mix(base,crust,.46,'MULTIPLY',420,1430)
 if wet:
  vn=mult(w,(.365,.83,.83),-1900,820)
  bed=noise(vn,.83,-1640,800,7)
  ponds=bed
  if k in ('asphalt','stripe','yellow','walk'):
   uv=make('UVMap',-3500,1960);uv.uv_map='Road section'
   sep=make('SeparateXYZ',-3280,2020);setv(sep,0,uv.outputs[0])
   u,vv=sep.outputs[:2]
   d=op('ABSOLUTE',vv,None,-3060,1970)
   def trough(p,at,span,x,y,title):
    dx=op('SUBTRACT',p,at,x,y)
    r=op('MULTIPLY',dx,1/span,x+182,y)
    return op('DIVIDE',1,op('ADD',1,op('MULTIPLY',r,r,x+360,y),x+550,y),x+740,y,title)
   drain=trough(op('FLOORED_MODULO',op('ADD',u,5,-3160,1410),14,-2960,1430),7,1.04,-2740,1420,'Gully spacing 14 m')
   gutter=trough(d,4.25,.444,-2770,1860,'Sunken channel')
   edge=op('MULTIPLY',op('SUBTRACT',drain,.77,-1730,1450),gutter,-1510,1590)
   if k=='walk':
    recess=trough(d,4.98,.283,-2750,2320,'Paving splash')
    ponds=op('SUBTRACT',bed,op('MULTIPLY',recess,.071,-1490,2290),-1220,1020)
   else:
    tracks=trough(op('ABSOLUTE',op('SUBTRACT',d,2.215,-3050,2320),None,-2850,2480),.866,.325,-2580,2390,'Twin worn wheel paths')
    profile=op('SUBTRACT',op('MULTIPLY',edge,.208,-1280,1530),op('MULTIPLY',tracks,.042,-1440,2380),-1020,1880)
    ponds=op('ADD',bed,profile,-1200,1030,'Crown & ponding')
    base=mix(base,tracks,.095,'MULTIPLY',-151,1074)
  sheet=ramp(ponds,.382 if k=='walk' else .404,.463 if k=='walk' else .496,(.089 if k=='walk' else .047,)*3,(.502 if k=='walk' else .352,)*3,-955,800,'Wet aggregates • standing water')
  r=sheet
  base=mix(base,r,.245,'MULTIPLY',-326,580)
  ripple=noise(w,87,-520,-800,3)
  level=ramp(ponds,.405,.501,(.006,)*3,(.84,)*3,-950,465,'Grain disappears under water')
  normal=bump(ripple,level,.0075,70,-430,bump(detail,level,.019,-235,-360) if tex else None)
  grit=noise(w,124,-321,59,3)
  base=mix(base,ramp(grit,.32,.67,(.16,.18,.18),(1.52,1.48,1.51),-91,45,'Mineral speckle'),.57,'MULTIPLY',259,384)
  if k in ('walk','asphalt','patch'):
   pool=ramp(ponds,.388,.465,(1,1,1),(0,0,0),-684,977,'Optical water film')
   setv(b,'Coat Weight',pool);setv(b,'Coat IOR',1.333);setv(b,'Coat Roughness',.056)
   vv=make('TexVoronoi',-1400,-1110,'Sparse rain impacts')
   vv.voronoi_dimensions='2D';setv(vv,'Vector',w);setv(vv,'Scale',2.87)
   wave=op('SINE',op('MULTIPLY',vv.outputs[0],116,-1136,-958),None,-910,-947)
   decay=ramp(vv.outputs[0],.034,.181,(1,1,1),(0,0,0),-1110,-1260,'Concentric rings')
   noise1=op('MULTIPLY',wave,decay,-614,-1057)
   rain=bump(noise1,.203,.0025,-307,-952,bump(noise(w,3,-931,-1620,2),.27,.0062,-612,-1462))
   setv(b,'Coat Normal',rain)
  if k in ('stripe','yellow'):
   base=mix(base,noise(w,16,-537,93),.64,'MULTIPLY',50,600)
 if k=='water':
  a=noise(mult(v,(.39,1,1),-1400,100),2,-1170,110)
  normal=bump(noise(v,12,-790,120),.16,.009,-200,-100,bump(a,.39,.055,-530,240))
 if k.startswith('leaf') or k in ('hedge','stems'):
  v1=noise(w,1.65,-850,-190,3)
  base=mix(base,ramp(v1,.26,.7,(.23,.23,.17),(1.65,1.33,.86),-590,240,'Chlorophyll'),1,'MULTIPLY',-240,240)
 if k=='lamplit':
  linen=mix((.75,.366,.132,1),noise(mult(w,(10,10,.27),-1100,300),1.14,-878,282),.61,'MULTIPLY',-258,714)
  setv(b,'Emission Color',linen);setv(b,'Emission Strength',.65)
 if k in ('stripe','yellow'):
  chip=ramp(noise(w,29,-854,1265),.342,.409,(0,0,0),(1,1,1),-483,1255,'Lost paint')
  setv(b,'Alpha',chip)
 if k=='oak':
  fibre=noise(mult(w,(14,14,.38),-1490,820),2.17,-1170,720,5)
  base=mix(base,ramp(fibre,.32,.63,(.36,.25,.12),(1.42,1.16,.97),-884,785,'Waxed, open grain'),.77,'MULTIPLY',-324,726)
  r=.384;normal=bump(fibre,.17,.0022,16,-410)
 if k=='lead':
  clouds=noise(w,1.18,-1150,303)
  base=mix(base,ramp(clouds,.28,.67,(.35,.42,.49),(1.59,1.57,1.53),-895,629,'Oxidised lead'),.7,'MULTIPLY',-224,783)
  normal=bump(noise(w,3,-890,91,4),.17,.013,-477,-187)
 if k in ('glass','greenGlass'):
  normal=bump(noise(w,2.24,-830,-130,3),.29,.022,-433,-66)
  setv(b,'Coat Weight',.34);setv(b,'Coat Roughness',.136)
 if k in ('apple','pippin','saffron','plum','crust','crumb','cane','cider','vellum','glaze','gilt'):
  dapple=noise(w,42 if k!='cane' else 12,-843,324,3)
  tint=ramp(dapple,.26,.71,(.48,.389,.31),(1.27,1.2,1.12),-475,200,'Minor surface wear')
  base=mix(base,tint,.64,'MULTIPLY',-193,163)
  normal=bump(noise(w,140,-839,-230,3),.19,.0008,-280,-289)
  if k in ('cider','gilt','glaze'):
   setv(b,'Coat Weight',.379)
 if k in ('carve','recess'):
  # A much finer pore than the ashlar. Let dirt remain in sheltered folds
  # and wash the exposed crests. Distances are in metres.
  pits=noise(w,163,-728,-338,3)
  grit=noise(w,37,-828,-611,4)
  normal=bump(pits,.28,.0011,35,-390,bump(grit,.13,.0027,-302,-554))
  lime=ramp(grit,.31,.65,(.49,.448,.385),(1.23,1.2,1.17),-570,-157,'Calcite and open grain')
  base=mix(base,lime,.54,'MULTIPLY',-131,309)
  ao=make('AmbientOcclusion',-409,33,'Trapped soot')
  ao.samples=4
  setv(ao,'Distance',.062)
  base=mix(base,ao.outputs[0],.55,'MULTIPLY',278,302)
 if normal is not None:setv(b,'Normal',normal)
 setv(b,'Base Color',base);setv(b,'Roughness',r);setv(b,'Metallic',metal)
 if k.startswith('leaf'):
  out=t.nodes.get('Material Output');out.location=(1540,250)
  tr=make('BsdfTranslucent',777,-222);setv(tr,0,base)
  mx=make('MixShader',1270,300);setv(mx,0,.33);setv(mx,1,b.outputs[0]);setv(mx,2,tr.outputs[0]);setv(out,'Surface',mx.outputs[0])
  setv(b,'Emission Color',base);setv(b,'Emission Strength',.058)
 if glow:
  setv(b,'Emission Color',(*col,1));setv(b,'Emission Strength',glow)
def materials():
 shade('carve',(.795,.704,.567),age=True,r=.63)
 shade('recess',(.33,.284,.21),age=True,r=.77)
 global basepath
 basepath=base/'ref'
 for k,c,te,s in [('ashlar',(1.20,1.155,1.07),'wall',1.89),('block',(.93,.91,.89),'wall',3.1),('limestone',(.88,.87,.81),'lightwall',2.55),('brick',(1.26,.62,.41),'brick',1.76),('buff',(1.37,1.45,1.51),'rock',2.05),('slate',(.40,.46,.51),'slate',3.38),('tile',(1.12,.51,.32),'slate',3.6),('bark',(.69,.63,.54),'bark',2.7)]:
  shade(k,c,te,s,age=k not in ('slate','tile','bark'))
 for k,c in [('stone',(.585,.481,.336)),('pale',(.69,.573,.407)),('grit',(.37,.337,.29)),('stain',(.364,.302,.244)),('soot',(.112,.081,.059)),('stucco',(.62,.568,.49)),('iron',(.044,.048,.045))]:shade(k,c,age=True,metal=.55 if k=='iron' else 0)
 for k,c,te,s in [('asphalt',(.63,.665,.71),'asphalt',4.85),('patch',(.42,.44,.49),'asphalt',3.43),('walk',(.92,.915,.916),'walk',2.15),('soil',(.34,.45,.23),'soil',3.5),('grass',(.235,.46,.21),'soil',4.1)]:
  shade(k,c,te,s)
 for k,c,r,mt in [('water',(.016,.026,.021),.072,.24),('glass',(.041,.058,.063),.18,.45),('greenGlass',(.077,.153,.132),.19,.51),('lead',(.103,.122,.133),.49,.54),('gold',(.584,.31,.091),.32,.75),('zinc',(.32,.33,.34),.29,.78),('copper',(.123,.24,.201),.46,.58)]:shade(k,c,r=r,metal=mt)
 for k,c in dict(oak=(.124,.054,.022),dark=(.009,.007,.006),green=(.016,.061,.046),white=(.69,.68,.606),stripe=(.73,.707,.618),yellow=(.848,.556,.125),blue=(.016,.074,.186),claret=(.198,.017,.013),red=(.56,.025,.012),hedge=(.029,.07,.018),leaf1=(.093,.163,.031),leaf2=(.219,.247,.045),leaf3=(.342,.168,.032),leaf4=(.062,.105,.032),leaf5=(.224,.058,.028),leaf6=(.57,.266,.044),stems=(.149,.139,.054),paper=(.51,.429,.315)).items():shade(k,c)
 # Ink, ceramics, brass and produce. All colours are linear scene values.
 for key,colour in dict(teal=(.021,.108,.089),sage=(.145,.222,.148),
     umber=(.203,.071,.029),vellum=(.751,.652,.457),cane=(.414,.223,.096),
     crumb=(.721,.45,.191),crust=(.417,.132,.037),saffron=(.875,.328,.025),
     apple=(.537,.046,.021),pippin=(.355,.491,.069),plum=(.138,.032,.095),
     cider=(.398,.092,.019),rosebud=(.654,.092,.146),shell=(.811,.523,.411),
     glaze=(.594,.631,.553),gilt=(.686,.462,.151)).items():
  shade(key,colour,r=.27 if key in ('cider','plum','glaze','apple','pippin','gilt') else .49,metal=.58 if key=='gilt' else 0)
 shade('lamplit',(.058,.046,.041),r=.254,metal=.236)
 shade('warm',(1,.448,.145),glow=1.46)
 shade('lantern',(1,.584,.26),glow=5.65)
 shade('amber',(.73,.317,.094),glow=.28)
def sky(scene):
 world=scene.world=bpy.data.worlds.new('After rain  |  Cherwell')
 world.use_nodes=True;nt=world.node_tree;env=nt.nodes.new('ShaderNodeTexEnvironment');env.location=(-610,120)
 env.image=bpy.data.images.load(str(base/'ref/sky.hdr'))
 bg=nt.nodes.get('Background');bg.inputs[1].default_value=.614
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.773,.9,1.065,1);mix.location=(-296,138)
 nt.links.new(env.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],bg.inputs[0])

