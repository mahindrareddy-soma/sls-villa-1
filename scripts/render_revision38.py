from pathlib import Path
import json, math
from PIL import Image, ImageDraw, ImageFont
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());px,pz=m['buildingOrigin']
im=Image.new('RGB',(1400,1200),'#f5f3ee');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf';f=ImageFont.truetype(font,21);sm=ImageFont.truetype(font,17);h=ImageFont.truetype(font,30)
d.text((45,25),'FIRST FLOOR / BEDROOM 1',fill='#253d38',font=h)
d.text((45,70),'North ↑   |   West ←   |   Dimensions in mm   |   Revision 38',fill='#55635e',font=f)
scale=158
def pt(x,z):return (95+(8.1-x)*scale,150+(11.45-z)*scale)
colors={'wall':'#d8d3c6','pillar':'#805637','wood':'#997557','white':'#ebe6d8','bed':'#d6dfd4','glass':'#63bec7','trim':'#415653','floor':'#e9e2d5','fabric':'#9bb4aa','paving':'#aeb3ad','oak':'#b59162','slab':'#dfd9cd'}
for kind in ['slab','floor','stairs','structure','pillar','opening','furniture']:
 for o in m['objects']:
  if o['floor']!=1 or o['kind']!=kind or 'p' not in o:continue
  x,y,z=o['p'];x-=px;z-=pz;w,ht,dep=o['s']
  if z+dep/2<5.9 or z-dep/2>11.2 or x+w/2<3.3 or x-w/2>7.95:continue
  if kind=='structure' and not(y-ht/2<=4.9<=y+ht/2):continue
  if kind=='furniture' and ('leg' in o['name'] or 'pull' in o['name']):continue
  if kind=='opening' and 'frame' in o['name']:continue
  a=o.get('rot',0);corners=[]
  for xx,zz in [(-w/2,-dep/2),(w/2,-dep/2),(w/2,dep/2),(-w/2,dep/2)]:corners.append(pt(x+xx*math.cos(a)+zz*math.sin(a),z-xx*math.sin(a)+zz*math.cos(a)))
  d.polygon(corners,fill=colors.get(o['mat'],'#c0c8bf'),outline='#7c837c')
# Mask geometry outside the plan viewport, then redraw headings.
d.rectangle((0,0,1400,139),fill='#f5f3ee')
d.rectangle((0,1020,1400,1200),fill='#f5f3ee')
d.text((45,25),'FIRST FLOOR / BEDROOM 1',fill='#253d38',font=h)
d.text((45,70),'North ↑   |   West ←   |   Dimensions in mm   |   Revision 38',fill='#55635e',font=f)
def label(t,x,z):
 a,b=pt(x,z);d.text((a,b),t,font=sm,fill='#203d38',anchor='mm')
label('North window 1219 × 1524',4.9,11.28)
label('Bed · head south',5.7082,8.65)
label('Bathroom',6.3,6.6)
label('West cupboards',7.35,8.7)
label('457 aisle',6.84,9.5)
label('914 passage',4.05,7.5)
label('Study',4.4596,10.72)
label('Study',6.855,10.762)
label('P12',7.60,11.022)
label('300 deep cupboards',4.15,6.20)
label('P09',3.47,7.58)
label('Lounge 1',2.9,6.7)
label('838 entry',3.9,6.5)
label('750 door',4.95,7.07)
# West window callout.
a,b=pt(7.75,10.45);d.line((a,b,28,b),fill='#366b70',width=2)
d.text((22,b+15),'914 × 1524',font=sm,fill='#366b70')
d.text((45,1030),'Both window sills: 900 above finished floor. Bed: 1800 × 2000.',font=f,fill='#253d38')
d.text((45,1070),'West cupboards: 610 deep × 2261 long. Clear aisle: 457. Bed: head south.',font=f,fill='#253d38')
d.text((45,1110),'Northwest desk attached to north wall beside P12. Entrance cupboards keep both doors clear.',font=sm,fill='#59655e')
im.save(r/'output/bedroom-1-revision-38-plan.png')
