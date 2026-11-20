from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
R=Path(__file__).parent
W,H=2400,2260
im=Image.new('RGB',(W,H),'#f7f8fa');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def f(n):return ImageFont.truetype(font,n)
def text(x,y,s,n=27,c='#253346'):d.text((x,y),s,font=f(n),fill=c)
def line(points,c='#536477',w=3):d.line(points,fill=c,width=w)
def dashed(a,b,c='#72849a',w=3):
 import math
 dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
 for v in range(0,int(L),16):
  e=min(v+9,L);line([(a[0]+dx*v/L,a[1]+dy*v/L),(a[0]+dx*e/L,a[1]+dy*e/L)],c,w)
def dim(x1,x2,y,s):
 line([(x1,y),(x2,y)],'#52657b',2)
 for x in [x1,x2]:line([(x,y-9),(x,y+9)],'#52657b',2)
 tw=d.textbbox((0,0),s,font=f(24))[2];d.rectangle(( (x1+x2-tw)/2-7,y-17,(x1+x2+tw)/2+7,y+15),fill='white');text((x1+x2-tw)/2,y-16,s,24)
def box(x1,y1,x2,y2,fill,outline='#4f647c',width=3):d.rectangle((x1,y1,x2,y2),fill=fill,outline=outline,width=width)
text(64,38,'BALCONY / LIFT ENTRY CHECK',48)
text(64,106,'First floor · Second floor · Terrace   |   North up / East left / West right',29)
text(64,150,'Review drawing only. Source dimensions retained; CAD alignment to P12 is still to be verified.',27,'#667487')
legend=[('#cae0ec','Existing balcony / supplied outline'),('#ffdeb0','Proposed landing / slab addition'),('#e5c4d8','Proposed lift: 1524 × 1524 mm')]
for i,(c,s) in enumerate(legend):box(65+i*755,215,93+i*755,243,c);text(107+i*755,212,s,25)
# All proposed coordinates local to model. Three new pillars + P12 at southeast corner.
entry=7.375;west=entry+1.524;south=-.230;north=south+1.524
S=141;X=100
panels=[
 ('FIRST FLOOR — image 3',5.580,1.061,.610,
  ['Printed: 5580 × 900 mm (18\'3" × 2\'11").','Blue: ~18.69 ft outer length; tapered depths','~3.48 ft east / ~2.00 ft west.'],
  ['1. Extend westward to the proposed lift door.','2. Tapered west end (~610 mm) is too shallow','   for the illustrated 900 mm door opening.','3. Enlarge the landing / approach depth.','   Orange outline shows a 1200 mm slab-depth','   test; clear width reduces with walls/guards.']),
 ('SECOND FLOOR — image 2',5.545,.915,.915,
  ['Printed clear/nominal: 5545 × 915 mm.','Label: 18\'2" × 3\'. Blue outer: ~19.42 ft.','Blue outer depth at east end: ~3.60 ft.'],
  ['1. Extend westward from the balcony end.','2. A 915 mm slab gives little space beside','   a 900 mm lift opening before guarding.','3. Enlarge the landing / approach depth.','   Orange outline shows 1200 mm slab depth.','4. Alter the end guard for an open connection.']),
 ('TERRACE — image 1',19.42*.3048,3.5*.3048,3.5*.3048,
  ['Blue projection outline: ~19.42 × 3.50 ft.','Approximately 5919 × 1067 mm overall.','Note in drawing: “BALCONY PROJECTION BELOW”.'],
  ['1. The dashed outline depicts the balcony below;','   it does not confirm a terrace-level slab.','2. Provide a new terrace landing/connection','   if the relocated lift retains its terrace stop.','3. Adjust terrace parapet / grill for access.','4. Orange shows a 1200 mm slab-depth test.'])]
for idx,(title,L,de,dw,src,notes) in enumerate(panels):
 top=300+idx*555
 d.rounded_rectangle((55,top,2345,top+527),radius=15,fill='white',outline='#d5dce5',width=2)
 text(83,top+22,title,35)
 y=top+370
 def pt(x,z):return (X+x*S,y-z*S)
 # New continuous arrival strip at 1200 nominal slab depth; existing overlay on top.
 coords=[pt(0,0),pt(entry,0),pt(entry,1.2),pt(0,1.2)]
 d.polygon(coords,fill='#ffdeb0',outline='#c9842f');line(coords+[coords[0]],'#c9842f',3)
 coords=[pt(0,0),pt(L,0),pt(L,dw),pt(0,de)]
 if idx<2:d.polygon(coords,fill='#cae0ec',outline='#42738d');line(coords+[coords[0]],'#42738d',3)
 else:
  # Outline alone, no claimed existing terrace slab.
  for a,b in zip(coords,coords[1:]+coords[:1]):dashed(a,b,'#42738d',3)
 # House facade under north balcony.
 line([pt(0,0),pt(8,0)],'#4d5967',6)
 text(X,y+12,'HOUSE NORTH FACE / BALCONY REAR EDGE',22)
 # lift north/west of P12.
 a=pt(entry,north);b=pt(west,south);box(a[0],a[1],b[0],b[1],'#e5c4d8','#934d78',4)
 text(a[0]+25,a[1]+32,'LIFT',27,'#733459');text(a[0]+15,a[1]+75,'1524 mm',21,'#733459');text(a[0]+22,a[1]+108,'square',21,'#733459')
 # East entry 900mm. z=0.163..1.063 clears P12 and north post.
 za,zb=.163,1.063
 line([pt(entry,za),pt(entry,zb)],'#ffffff',10)
 line([pt(entry,za),pt(entry,zb)],'#158579',4)
 ex,ey=pt(entry,(za+zb)/2)
 line([(ex-60,ey),(ex+18,ey)],'#158579',5)
 d.polygon([(ex+18,ey),(ex+3,ey-8),(ex+3,ey+8)],fill='#158579')
 text(ex-204,ey+8,'900 mm door',22,'#14766c')
 # Existing P12 at southeast. New columns contained in envelope, illustrative 230mm.
 for cx,cz,existing in [(7.6,-.115,True),(west-.115,south+.115,False),(west-.115,north-.115,False),(entry+.115,north-.115,False)]:
  ww=.45 if existing else .23;hh=.23
  aa=pt(cx-ww/2,cz+hh/2);bb=pt(cx+ww/2,cz-hh/2);box(aa[0],aa[1],bb[0],bb[1],'#53505b','#53505b')
  if existing:text(aa[0]-5,bb[1]+10,'P12 retained',22)
  else:text(aa[0]-10,aa[1]-29,'NEW',19,'#733459')
 # Source length dim and indicative gap.
 dim(X,X+L*S,y+80,f'{int(round(L*1000))} mm '+('projection outline' if idx==2 else 'printed length'))
 dim(X+L*S,X+entry*S,y-1.5*S,f'{(entry-L)*1000:.0f} mm*')
 text(X,top+96,'N ↑    E ←     W →',23)
 text(X,top+132,f'Source depth: '+(f'{int(de*1000)} → {int(dw*1000)} mm approx.' if idx==0 else f'{int(round(de*1000))} mm'),23,'#42738d')
 for j,s in enumerate(src):text(1470,top+92+j*34,s,25,'#53657b')
 for j,s in enumerate(notes):text(1470,top+218+j*34,s,25)
 text(90,top+478,'*Gap uses assumed east-edge registration to the model; verify against the complete CAD plan.',24,'#788496')
text(65,1995,'WHAT THE CHECK REQUIRES',31)
text(65,2042,'Three new pillars + retained P12; east-facing door; connecting slab; altered guards; coordinated landings at each stop.',26)
text(65,2084,'Ground impact: the shaft enters parking bay 2 and crosses its canopy. Parking and canopy changes remain unresolved.',26,'#a4553d')
text(65,2126,'No building-model changes made. Northern shaft Vastu uncertainty still needs owner approval before implementation.',25,'#6f627a')
text(65,2168,'1200 mm is an illustrative slab-depth test, not a verified clear-access requirement. Lift product / structure not selected.',25)
text(65,2209,'Supplied blue measurements are approximate. Printed dimensions, outer measurements and model alignment differ.',25,'#667487')
im.save(R/'balcony-lift-entry-check.png')
# Separate readable floor views retain common title and footer.
for i,label in enumerate(['first-floor','second-floor','terrace']):
 crop=Image.new('RGB',(2400,1115),'#f7f8fa');crop.paste(im.crop((0,0,2400,280)),(0,0));crop.paste(im.crop((0,300+i*555,2400,827+i*555)),(0,290));crop.paste(im.crop((0,1985,2400,2260)),(0,835));crop.save(R/f'{label}-lift-entry-check.png')
print(R/'balcony-lift-entry-check.png')
