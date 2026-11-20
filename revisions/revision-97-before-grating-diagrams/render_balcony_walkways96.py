"""Floor-specific balcony/walkway diagrams from R95 study geometry. No structural joints."""
from pathlib import Path
import json,math,zipfile
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent; O=R/'output/balcony-walkway-floor-views';O.mkdir(exist_ok=True)
M=json.loads((R/'output/lift-p12-reuse-study/p12-reuse-model.json').read_text());bx,bz=M['buildingOrigin']
C={'old':'#c4c7c8','add':'#63bfb1','gold':'#f2c352','joint':'#cf3b72','door':'#5c7185','ink':'#253744'}
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def polygon(o):
 if 'poly' in o:return [(x-bx,z-bz) for x,z in o['poly']]
 x,y,z=o['p'];w,h,d=o['s'];return [(x-bx-w/2,z-bz-d/2),(x-bx+w/2,z-bz-d/2),(x-bx+w/2,z-bz+d/2),(x-bx-w/2,z-bz+d/2)]
def inside(p,poly):
 x,z=p;v=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]:v=not v
 return v
floors=['Ground floor','First floor','Second floor','Terrace'];levels=[.624,3.87,7.02,10.17]
notes=['Existing ground deck meets the side infill and new landing.','Gold widening straightens the original tapered balcony edge.','Teal infill fills the short strip and the recessed west end.','Teal infill fills the short strip and extends the west end.']
files=[]
for f,label in enumerate(floors):
 objs=[o for o in M['objects'] if o.get('floor')==f]
 old=[polygon(o) for o in objs if o.get('role') in ['ground','balconies']]
 add=[(polygon(o),'gold' if o.get('role')=='adjustment' else 'add') for o in objs if o.get('role')=='adjustment' or (o.get('role')=='connections' and 'J6' not in o['name'])]
 assert old and add
 im=Image.new('RGB',(1700,1210),'#f5f7f8');d=ImageDraw.Draw(im)
 def text(x,y,s,size=23,c=C['ink']):d.text((x,y),s,font=ImageFont.truetype(font,size),fill=c)
 text(55,35,label.upper()+' — BALCONY TO LIFT WALKWAY',34)
 text(55,89,'Current reused concept · floor level +'+str(round(levels[f]*1000))+' mm · balcony interface only',23)
 text(55,135,notes[f],24)
 # Large crop: north up, east left, shaft/door to right.
 def p(x,z):return (85+(x-3.65)*270,905-(z-10.85)*240)
 d.rounded_rectangle((45,210,1050,990),18,fill='white',outline='#d6dfe4',width=2)
 def drawpoly(poly,key,fun=p):
  if fun is p:
   clipped=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    ina=a[0]>=3.65;inb=b[0]>=3.65
    if ina:clipped.append(a)
    if ina!=inb:
     t=(3.65-a[0])/(b[0]-a[0]);clipped.append((3.65,a[1]+t*(b[1]-a[1])))
   poly=clipped
  if poly:d.polygon([fun(*a) for a in poly],fill=C[key],outline='#657783',width=2)
 for a in old:drawpoly(a,'old')
 for a,key in add:drawpoly(a,key)
 # Draw only original-surface edges adjacent to added surfaces.
 segments=[]
 for poly in old:
  for a,b in zip(poly,poly[1:]+poly[:1]):
   dx,dz=b[0]-a[0],b[1]-a[1];ln=math.hypot(dx,dz);n=(-dz/ln,dx/ln)
   for k in range(160):
    t=(k+.5)/160;q=(a[0]+dx*t,a[1]+dz*t)
    if q[0]>=3.65 and any(inside((q[0]+sg*n[0]*.006,q[1]+sg*n[1]*.006),ap) for ap,key in add for sg in [-1,1]):
     aa=(a[0]+dx*k/160,a[1]+dz*k/160);bb=(a[0]+dx*(k+1)/160,a[1]+dz*(k+1)/160)
     d.line([p(*aa),p(*bb)],fill=C['joint'],width=7);segments.append((aa,bb))
 assert segments
 # Door reference only. No columns, beams, steel anchors or brackets.
 d.line([p(6.064,11.927),p(6.064,12.727)],fill=C['door'],width=11)
 x,y=p(6.064,12.327);d.line((x,y,x-90,y),fill='#253744',width=3);d.polygon([(x-90,y),(x-75,y-8),(x-75,y+8)],fill='#253744')
 text(x+15,y-25,'LIFT',22);text(x+15,y+9,'800 mm door',18)
 text(120,845,'EXISTING BALCONY' if f else 'EXISTING GROUND DECK',22)
 text(360,345,'ADDED LANDING',21)
 # Nominal landing width dimension, measured in modeled plan.
 xa,ya=p(4.625,13.53);xb,yb=p(5.825,13.53);d.line((xa,ya,xb,yb),fill=C['ink'],width=2)
 for xx in [xa,xb]:d.line((xx,ya-6,xx,ya+6),fill=C['ink'],width=2)
 text((xa+xb)/2-112,ya-36,'1200 mm nominal',22)
 text(75,942,'Pink = where the new surface meets the existing balcony / deck',20,C['joint'])
 text(950,235,'N ↑',24);text(75,233,'PLAN CLOSE-UP',21)
 # Overview inset includes complete extracted balcony, not invented restoration.
 text(1110,220,'Whole balcony / deck reference',23)
 def mini(x,z):return (1125+(x+.45)*72,490-(z-10.85)*72)
 for a in old:drawpoly(a,'old',mini)
 for a,key in add:drawpoly(a,key,mini)
 d.line([mini(6.064,11.927),mini(6.064,12.727)],fill=C['door'],width=4)
 text(1110,520,'East ←     North ↑     → West',20)
 for i,(key,caption) in enumerate([('old','Existing balcony / deck'),('add','Added walkway and infill'),('gold','First-floor widening'),('joint','Existing-to-new interface'),('door','Lift entrance reference')]):
  yy=595+i*47;d.rectangle((1110,yy,1141,yy+22),fill=C[key]);text(1154,yy-2,caption,20)
 text(1110,870,'Walking surfaces align at the',21);text(1110,900,'same finished floor level.',21)
 text(55,1040,'The pink line identifies the attachment interface; it does not specify anchors or reinforcement.',23)
 text(55,1086,'Walkway support and the existing slab capacity still require structural design.',22)
 text(55,1130,'No lift-frame beam connections are included. Geometry retained from the current model.',21)
 fn=['ground-floor','first-floor','second-floor','terrace'][f]+'-balcony-walkway.png';im.save(O/fn);files.append(fn)
(O/'README.md').write_text('# Balcony-to-walkway floor views\n\nFour plan close-ups generated from the R95 reused concept. Grey existing balcony/deck; teal new landing/infills; gold first-floor widening; pink interfaces; blue-grey lift-door reference. No structural connections or lift frame are displayed. The 1200 mm dimension is nominal modeled landing width, not verified clear width after guards. These show geometry and attachment locations, not a construction detail. Support/load path, existing slab survey and joint design require the structural engineer. Main model unchanged; no new traditional Vastu location/direction change. Prior approvals retained.\n')
with zipfile.ZipFile(O/'balcony-walkway-floor-images.zip','w',zipfile.ZIP_DEFLATED) as z:
 for fn in files+['README.md']:z.write(O/fn,fn)
print('Created four floor images and package:',O)
