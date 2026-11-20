"""Dimensioned north-up furniture plan from current model, east right."""
import json, math, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[1]
m=json.loads((R/'output/villa-002-model.json').read_text());ox,oz=m['buildingOrigin']
im=Image.new('RGB',(2000,1800),'#f6f4ef');d=ImageDraw.Draw(im)
fp='/System/Library/Fonts/Supplemental/Arial.ttf'
f=lambda n:ImageFont.truetype(fp,n)
ink='#223f3c'; muted='#576b67'; teal='#286c70'; orange='#bb623b'
S=260
pt=lambda x,z:(160+(7.95-x)*S,210+(11.3-z)*S)
def box(xa,za,xb,zb,fill,outline='#78857a',width=2):
 a,b=pt(xb,zb),pt(xa,za);d.rectangle([a,b],fill=fill,outline=outline,width=width)
def label(t,x,z,size=23,color=ink):d.multiline_text(pt(x,z),t,font=f(size),fill=color,anchor='mm',align='center',spacing=6)
def line(x1,z1,x2,z2,fill=teal,width=2):d.line([pt(x1,z1),pt(x2,z2)],fill=fill,width=width)
def vdim(x,z1,z2,t):
 line(x,z1,x,z2)
 for z in (z1,z2):line(x-.035,z,x+.035,z)
 label(t,x-.16,(z1+z2)/2,21,teal)
def hdim(x1,x2,z,t):
 line(x1,z,x2,z)
 for x in (x1,x2):line(x,z-.035,x,z+.035)
 label(t,(x1+x2)/2,z-.13,21,teal)
d.text((70,45),'BEDROOM 1  /  TWO CHILDREN',font=f(43),fill=ink)
d.text((70,105),'Northwest / north beds + east study  ·  Furniture redesign  ·  20 October 2026',font=f(25),fill=muted)
d.text((70,151),'NORTH ↑     WEST ←     EAST →     Dimensions in millimetres',font=f(23),fill=teal)
# Current physical wall faces, rather than superseded room-flooring extents.
box(3.525,7.562,7.5484,10.8354,'#eee9df',None)
box(3.525,6.347,4.775,7.562,'#eee9df',None)
box(7.5484,7.0,7.7516,11.0386,'#c7c3b9')
box(3.525,10.8354,7.5484,11.0386,'#c7c3b9')
box(3.425,7.737,3.525,10.887,'#c7c3b9')
box(4.775,7.462,7.5484,7.562,'#c7c3b9')
box(4.775,6.347,4.875,7.462,'#c7c3b9')
# Retained openings and columns.
box(3.85,10.8354,5.374,11.0386,'#8fced1',teal)
box(7.5484,9.8426,7.7516,10.757,'#8fced1',teal)
box(3.36,7.287,3.590,7.737,'#987b61')
box(3.36,10.907,3.81,11.137,'#987b61')
box(7.375,10.907,7.825,11.137,'#987b61')
# Use actual furniture projections. Headboards and mattress layers are retained.
cols={'oak':'#bba17b','bed':'#e1b68f','fabric':'#a4c1bd','white':'#f6f4ed','wood':'#bba17b'}
for o in m['objects']:
 if o['floor']!=1 or o['kind']!='furniture' or not o['name'].startswith('Bedroom 1 '):continue
 n=o['name']
 if 'leg' in n or 'pull' in n or 'notebook' in n or 'chair' in n:continue
 x,_,z=o['p'];w,_,dep=o['s'];box(x-ox-w/2,z-oz-dep/2,x-ox+w/2,z-oz+dep/2,cols.get(o['mat'],'#e7dfd1'))
# Chairs as top-view rounded outlines; illustrative upholstery only.
for z in [9.25,10.15]:
 x=4.225
 a=pt(x+.20,z+.20);b=pt(x-.20,z-.20)
 d.rounded_rectangle([a,b],radius=13,fill='#a4c1bd',outline='#55766f',width=2)
label('NORTH WINDOW  1524 × 1524',4.612,11.23,22,teal)
a=pt(7.90,10.30);d.text(a,'WEST\nWINDOW\n914 × 1524',font=f(19),fill=teal,anchor='rm',align='right')
label('NORTH BED B',5.65,10.48,23)
label('900 × 1900  ·  Head west ←',5.65,10.23,21)
label('EAST STUDY',3.75,8.60,19)
label('1800 × 400',3.75,8.46,19)
# East bed label fits the narrow mattress.
x,y=pt(7.0784,9.8)
t=Image.new('RGBA',(520,105),(0,0,0,0));td=ImageDraw.Draw(t)
td.text((260,52),'BED A · Head south',font=f(22),fill=ink,anchor='mm')
t=t.rotate(90,expand=True);im.paste(t,(int(x-t.width/2),int(y-t.height/2)),t)
label('SLIDING CUPBOARDS  2753 × 457',6.14,7.79,21)
label('Bathroom\nretained',6.1,6.9,26,muted)
label('Vestibule\nretained',4.14,6.94,23,muted)
label('P09',3.475,7.51,19,'#ffffff')
vdim(5.85,8.0192,9.9154,'1896')
vdim(7.12,8.0192,8.7754,'756')
hdim(3.925,4.6884,10.8,'763 chair bay')
hdim(3.590,4.775,7.98,'1185 entry')
# Fan point only, no invented diameter / sweep.
fx,fz=m['bedroom1NorthwestCornerBedsEastStudy']['fan']['localPoint'];x,y=pt(fx,fz)
d.ellipse((x-11,y-11,x+11,y+11),fill='#c7653c',outline='#ffffff',width=2)
d.line((x,y,x+80,y+95),fill=orange,width=2)
d.text((x+85,y+100),'Existing fan point',font=f(20),fill=orange,anchor='lm')
# Window caution marker at the foot of east bed.
x,y=pt(5.05,10.85);d.line((x,y,x-60,y-70),fill=orange,width=2)
d.text((x-65,y-75),'Window protection required',font=f(19),fill=orange,anchor='rm')
# Right-hand editorial notes.
d.line((1350,215,1350,1580),fill='#d4d8cf',width=2)
x=1370;y=240
blocks=[('01  YOUR BED DIRECTIONS',
 'Bed A in the northwest has its head SOUTH. Bed B is against the NORTH wall with its head WEST. Their platforms meet at the corner without overlapping.'),
 ('02  OPEN CENTRAL FLOOR',
 'Cupboard aisle: 756 mm to Bed A; 1896 mm to Bed B. Retained bedroom entry: 1185 mm. The fan point is now over the central open floor.'),
 ('03  EAST-WALL STUDY',
 'Straight 1800 × 400 mm desk for two east-facing seats. The north L return is omitted to fit Bed B. North chair bay: 763 mm; tuck the chair for access.'),
 ('04  RETAINED STORAGE',
 'South sliding cupboards stay 2753 × 457 × 2400 mm. Vestibule cupboards, doors, walls, windows, granite, structure and all other rooms remain unchanged.'),
 ('05  CHILD DETAILS TO RESOLVE',
 'Beds are near the west/north windows. Window guards/stops, escape and cordless coverings need coordination. Detail the joined-bed junction; specify rounded edges and anchored storage.'),
 ('06  TWO LOW SINGLES',
 '900 × 1900 mattresses, tops 400 mm high. Bed A platform: 900 × 2000. Compact Bed B platform: 900 × 1900. Head panels add 40 mm. Ages and actual fan airflow remain unknown.')]

for title,body in blocks:
 d.text((x,y),title,font=f(25),fill=teal);y+=43
 for line_ in textwrap.wrap(body,43):
  d.text((x,y),line_,font=f(23),fill=ink);y+=32
 y+=32
# Footer is separate from the drawing and notes.
d.rectangle((0,1610,2000,1800),fill='#e9ece4')
d.text((70,1640),'OPENINGS / WALLS / RCC / DOORS RETAINED',font=f(26),fill=ink)
d.text((70,1685),'Furniture coordination plan. Window safeguards and furniture fixing details are not modeled or certified.',font=f(23),fill=muted)
d.text((70,1725),'Fan marker is a location only. Current source-wall geometry governs this drawing; east is right, west is left.',font=f(23),fill=muted)
im.save(R/'output/bedroom1-nw-corner-beds-east-study-plan.png')
print(R/'output/bedroom1-nw-corner-beds-east-study-plan.png')
