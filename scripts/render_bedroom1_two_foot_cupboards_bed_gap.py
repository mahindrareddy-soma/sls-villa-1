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
d.text((70,105),'2 ft cupboards / bed gap + south-shifted east study  ·  Furniture redesign  ·  20 October 2026',font=f(25),fill=muted)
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
for z in [8.95,9.65]:
 x=4.225
 a=pt(x+.20,z+.20);b=pt(x-.20,z-.20)
 d.rounded_rectangle([a,b],radius=13,fill='#a4c1bd',outline='#55766f',width=2)
label('NORTH WINDOW  1524 × 1524',4.612,11.23,22,teal)
a=pt(7.90,10.30);d.text(a,'WEST\nWINDOW\n914 × 1524',font=f(19),fill=teal,anchor='rm',align='right')
label('NORTH BED B',4.85,10.48,23)
label('900 × 1900  ·  Head west ←',4.85,10.23,21)
label('EAST STUDY',3.75,8.43,18)
label('1800 × 400',3.75,8.30,18)
# East bed label fits the narrow mattress.
x,y=pt(7.0784,9.8)
t=Image.new('RGBA',(520,105),(0,0,0,0));td=ImageDraw.Draw(t)
td.text((260,52),'BED A · Head south',font=f(22),fill=ink,anchor='mm')
t=t.rotate(90,expand=True);im.paste(t,(int(x-t.width/2),int(y-t.height/2)),t)
label('SLIDING CUPBOARDS  2753 × 610',6.14,7.79,21)
label('Bathroom\nretained',6.1,6.9,26,muted)
label('Vestibule\nretained',4.14,6.94,23,muted)
label('P09',3.475,7.51,19,'#ffffff')
vdim(5.35,8.1716,9.9154,'1744')
vdim(7.12,8.1716,8.7754,'604')
hdim(6.0188,6.6284,10.6,'609.6 gap')
hdim(3.590,4.775,7.98,'1185 entry')
# Fan point only, no invented diameter / sweep.
fx,fz=m['bedroom1TwoFootCupboardsBedGap']['fan']['localPoint'];x,y=pt(fx,fz)
d.ellipse((x-11,y-11,x+11,y+11),fill='#c7653c',outline='#ffffff',width=2)
d.line((x,y,x+80,y+95),fill=orange,width=2)
d.text((x+85,y+100),'Existing fan point',font=f(20),fill=orange,anchor='lm')
# Window caution marker at the foot of east bed.
x,y=pt(5.05,10.85);d.line((x,y,x-60,y-70),fill=orange,width=2)
d.text((x-65,y-75),'Window protection required',font=f(19),fill=orange,anchor='rm')
# Right-hand editorial notes.
d.line((1350,215,1350,1580),fill='#d4d8cf',width=2)
x=1370;y=240
blocks=[('01  BEDS NOW 2 FT APART',
 'Northwest Bed A keeps its head SOUTH. North Bed B keeps its head WEST and moves 609.6 mm EAST. Clear frame/headboard gap: exactly 609.6 mm.'),
 ('02  CUPBOARD-TO-BED GAPS',
 '603.8 mm to Bed A: 5.8 mm short of 2 ft, a compact aisle. 1743.8 mm to Bed B. Measurements include the cupboard front and the nearest headboard/bed edge.'),
 ('03  STUDY MOVED SOUTH',
 'The east-wall 1800 × 400 mm desk moves 710 mm south, stopping 20 mm before Bed B. Both chairs face east, with 700 mm between seat centres.'),
 ('04  DEEPER SOUTH STORAGE',
 'Main sliding cupboards are now 2753 × 609.6 × 2400 mm. Width, height and back wall remain. Vestibule cupboards, doors, windows and other rooms stay unchanged.'),
 ('05  CHILD DETAILS REMAIN',
 'Beds remain near west/north windows: resolve guards/stops, escape and cordless coverings. Specify rounded furniture edges, anchored tall storage and soft-close anti-jump tracks.'),
 ('06  RETAINED BEDS / FAN',
 'Both mattresses stay 900 × 1900, tops 400 mm high. Bed directions, NW bed position and fan point are retained. Ages, product fit, occupied chair movements and actual fan airflow need checking.')]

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
im.save(R/'output/bedroom1-two-foot-cupboards-bed-gap-plan.png')
print(R/'output/bedroom1-two-foot-cupboards-bed-gap-plan.png')
