"""Render actual model geometry into architectural floor plans and a joint schematic."""
from pathlib import Path
import json, math, zipfile
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent.parent; O=R/'output/lift-rcc-aac-p12-option'
D=json.loads((O/'rcc-aac-model.json').read_text());bx,bz=D['buildingOrigin']
font='/System/Library/Fonts/Supplemental/Arial.ttf'
colors={'house':'#7f878c','balconies':'#c7cbd0','ground':'#c7cbd0','rcc':'#457aae','aac':'#e8d9b0','additions':'#8fd0ba','cantilever':'#1c967a','pending':'#e68c24','joints':'#d4396e','clear':'#d6edf6','doors':'#42667d','guards':'#52616c','pit':'#83878b'}
for role in colors:
 if role in D['materials'] and role!='clear':colors[role]='#'+''.join(f'{round(c*255):02x}' for c in D['materials'][role][:3])
names=['Ground floor','First floor','Second floor','Terrace'];slugs=['ground','first','second','terrace']
def poly(o):
 if 'poly' in o:return [(x-bx,z-bz) for x,z in o['poly']]
 x,y,z=o['p'];w,h,d=o['s'];return [(x-bx-w/2,z-bz-d/2),(x-bx+w/2,z-bz-d/2),(x-bx+w/2,z-bz+d/2),(x-bx-w/2,z-bz+d/2)]
def bounds(o):
 if 'poly' in o:return o['y'],o['y']+o['h']
 return o['p'][1]-o['s'][1]/2,o['p'][1]+o['s'][1]/2
for f,title in enumerate(names):
 im=Image.new('RGB',(1900,1240),'#eef2f5');dr=ImageDraw.Draw(im)
 def text(x,y,s,n=24,c='#243442'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
 def p(x,z):return (1230-(x-.0)*132,845-(z-10.45)*170)
 def shape(pp,c,outline='#607282',w=2):dr.polygon([p(*q) for q in pp],fill=c,outline=outline,width=w)
 text(55,30,title.upper()+' — RCC + AAC / P12 REUSE OPTION',35)
 text(55,88,'Separate architectural alternative · +'+str(round(D['levels'][f]*1000))+' mm floor · NORTH UP / EAST RIGHT',24)
 text(55,130,'Existing beams: 452 mm overall incl. 150 slab; downstand 302 · cantilever/slab tops aligned at floors · new sections require design',22,'#a55031')
 dr.rounded_rectangle((40,190,1340,895),16,fill='white',outline='#d7e0e6',width=2)
 # Plans show support beams below, wall/column cut above, and clear reference.
 for role in ['ground','balconies','additions','cantilever','pending','house','rcc','aac','doors','joints']:
  for o in D['objects']:
   if o['floor']!=f or o['role']!=role:continue
   lo,hi=bounds(o);lev=D['levels'][f]
   if role in ['rcc','house'] and not (lo<=lev+.31<=hi or (('ring beam' in o['name'] or (role=='house' and 'beam' in o['name'])) and abs(hi-lev)<.03)):continue
   if role in ['aac','doors'] and not(lo<=lev+.4<=hi):continue
   if role=='joints' and lo>lev+.05:continue
   shape(poly(o),colors[role])
 # AAC block coursing on footprint denotes masonry, not equipment support.
 for o in D['objects']:
  if o['floor']==f and o['role']=='aac' and bounds(o)[0]<=D['levels'][f]+.4<=bounds(o)[1]:
   pp=poly(o); x0,z0=min(x for x,z in pp),min(z for x,z in pp);x1,z1=max(x for x,z in pp),max(z for x,z in pp)
   if x1-x0>z1-z0:
    for i in range(1,int((x1-x0)/.3)+1):dr.line([p(x0+i*.3,z0),p(x0+i*.3,z1)],fill='#af9b78',width=1)
   else:
    for i in range(1,int((z1-z0)/.3)+1):dr.line([p(x0,z0+i*.3),p(x1,z0+i*.3)],fill='#af9b78',width=1)
 shape([(6.075,11.437),(7.575,11.437),(7.575,13.217),(6.075,13.217)],colors['clear'],'#4b91b0')
 x,y=p(7.45,12.75);text(x,y,'1780 W',20);text(x,y+28,'× 1500 D',20);text(x,y+65,'Finished clear',17)
 for n,x,z in [('C1',5.940,11.022),('C2',5.940,13.352),('C3',7.710,13.352),('P12',7.6,11.022),('P11',3.585,11.022)]:
  a,b=p(x,z);text(a-15,b-32 if z>13 else b+25,n,19)
 a,b=p(5.825,12.327);text(a+15,b-22,'800 × 2100',19);text(a+15,b+6,'east entry',18)
 for x in ([.8,2.2,3.585,4.625,5.45] if f==1 else ([4.625,5.45] if f else [])):
  a,b=p(x,11.8);text(a-12,b,'A',17,'#255d50' if x>=3.36 else '#a15b14')
 if f:
  for i,z in enumerate([12.337,12.902,13.352]):
   a,b=p(4.77,z);text(a+18,b-10,'K'+str(i+1),17,'#255d50')
 a,b=p(0,13.25);dr.line((a,b+52,a,b),fill='#334b60',width=4);dr.polygon([(a,b-10),(a-7,b+5),(a+7,b+5)],fill='#334b60');text(a-9,b-40,'N',22)
 text(1380,215,'MATERIAL / STATUS',24)
 for i,(role,label) in enumerate([('house','Existing RCC / P12'),('balconies','Original balcony / deck'),('rcc','New RCC shaft frame'),('aac','200 mm AAC infill*'),('additions','New RCC slabs*'),('cantilever','RCC cantilever beams*'),('pending','Root support unconfirmed'),('joints','New-to-existing RCC joints')]):
  y=265+i*47;dr.rectangle((1380,y,1401,y+21),fill=colors[role]);text(1420,y-2,label,20)
 text(1380,682,'* Assumed visual sizes only',20,'#a55031')
 for i,s in enumerate(['C1/C2/C3: 230 × 230 mm*','Ring beams: 230 × 300 mm*','Cantilevers: 230 × 450 mm*','New slab: 150 mm*','AAC + inner plaster: 200 + 15*']):text(1380,727+i*30,s,18)
 text(60,933,'READ THIS PLAN',24)
 txt=(['Ground bearing / pit / P12 footing interface must be designed.','Existing car-1 conflict with enlarged landing is inherited; parking is unchanged.'] if f==0 else
      ['A: cantilever/slab assembly tops aligned with existing 452 mm overall house beams.','K1–K3: lift-frame RCC cantilevers supporting landing; combined reactions require design.'])
 if f==1:txt+=['Amber eastern roots are NOT confirmed as existing RCC supports; drawings required.']
 else:txt+=['South house-facing shaft closure/fire separation is to be coordinated; not certified.']
 txt+=['New RCC may require developed post-installed reinforcement / designed strengthening, not simple abutment.','Only 5 mm nominal reserve at plastered column faces; supplier fit and construction tolerance need review.','Approved northern shaft / east entrance directions retained; no new traditional Vastu exception identified.']
 for i,s in enumerate(txt):text(60,977+i*34,s,20,'#a55031' if '5 mm' in s or 'Amber' in s else '#435869')
 im.save(O/(slugs[f]+'-rcc-plan.png'))

im=Image.new('RGB',(1750,1080),'#eef2f5');dr=ImageDraw.Draw(im)
def text(x,y,s,n=23,c='#243442'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
text(55,35,'RCC BALCONY EXTENSION — NEW-TO-EXISTING JOINT CONCEPT',32)
text(55,90,'Schematic section only · no reinforcement / embedment / capacity prescribed',23,'#a55031')
dr.rounded_rectangle((40,160,1710,660),15,fill='white',outline='#d7e0e6',width=2)
dr.rectangle((210,230,1000,300),fill='#c7cbd0',outline='#68747e',width=2)
dr.rectangle((260,230,390,441),fill=colors['house'],outline='#56636b',width=2)
dr.rectangle((1005,230,1420,300),fill='#8fd0ba',outline='#1c967a',width=2)
dr.rectangle((390,300,1420,480),fill='#1c967a',outline='#176953',width=2)
# Conceptual interface at existing house beam face; no rebar layout drawn.
dr.line((390,230,390,480),fill='#d4396e',width=8)
dr.line((1002,230,1002,300),fill='#d4396e',width=5)
text(430,185,'Existing balcony slab retained',22)
text(1080,185,'New cast RCC slab',22)
text(480,500,'450 mm cantilever web + 150 mm slab zone; assembly top aligned',22,'#176953')
text(70,575,'Existing RCC beam',20);text(70,605,'452 mm overall deep',20)
dr.line((245,590,325,435),fill='#52616c',width=2)
text(860,555,'Joint at original slab edge: continuity / movement to design',20,'#a55031')
text(55,710,'ENGINEER TO RESOLVE',24)
for i,s in enumerate(['Scan/survey existing RCC reinforcement and concrete; obtain the balcony structural drawings.','Design root moment / shear / torsion and developed reinforcement into the existing frame.','Check whether post-installed reinforcement is feasible; strengthening or revised supports may be required.','Design new slab reinforcement and its interface with the retained original slab; no unsupported edge assumed.','Check P12 / house beams / foundations for additional RCC, AAC, balcony, guard and lift loads.','AAC is infill, not the lift load path. Coordinate rail supports, fire enclosure, pit and supplier GA.']):text(55,761+i*39,s,22)
im.save(O/'rcc-joint-concept.png')
gallery='<!doctype html><meta charset="utf-8"><title>RCC + AAC floor plans</title><style>body{background:#eef2f5;color:#243442;font:17px system-ui;margin:32px}img{display:block;max-width:100%;margin:18px 0 36px}a{color:#21597b}</style><h1>Separate RCC + AAC option</h1><p>Original steel study retained. Conceptual sections and RCC continuity require structural design.</p><p><a href="rcc-aac-viewer.html">Return to 3D viewer</a> · <a href="README.md">Design notes</a></p>'
for slug,title in zip(slugs,names):gallery+=f'<h2>{title}</h2><a href="{slug}-rcc-plan.png"><img src="{slug}-rcc-plan.png" alt="{title} RCC plan"></a>'
gallery+='<h2>New-to-existing RCC joint concept</h2><img src="rcc-joint-concept.png">'
(O/'plans.html').write_text(gallery)
with zipfile.ZipFile(O/'rcc-aac-p12-option.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in O.iterdir():
  if p.suffix!='.zip':z.write(p,p.name)
print('Four floor plans, RCC joint schematic and separate package generated.')
