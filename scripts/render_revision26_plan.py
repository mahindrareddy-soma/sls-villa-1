from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());o=m['objects'];px,pz=m['buildingOrigin']
im=Image.new('RGB',(1400,1450),'#f6f3ec');d=ImageDraw.Draw(im)
def font(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
d.text((50,30),'Villa · exterior revision 26',font=font(34),fill='#25352d')
d.text((50,80),'NORTH ↑   EAST ←   WEST →      Plan extracted from the model · roof omitted',font=font(20),fill='#59665e')
def panel(bounds,origin,scale,title):
 xmin,zmin,xmax,zmax=bounds; ox,oy=origin
 def pt(x,z):return ox+(x-xmin)*scale,oy+(zmax-z)*scale
 d.text((ox,oy-45),title,font=font(25),fill='#25352d')
 d.rectangle((ox,oy,ox+(xmax-xmin)*scale,oy+(zmax-zmin)*scale),fill='#cfd9c3')
 candidates=[]
 for ob in o:
  if ob['floor']!=0:continue
  if ob['kind']=='exterior-canopy' or ob['kind'].startswith('pillar-'):continue
  if 'poly' in ob:
   if ob['y']>1.2:continue
   poly=ob['poly']
  else:
   x,y,z=ob['p'];w,h,dep=ob['s']
   if y-h/2>1.6:continue
   a=ob.get('rot',0)
   poly=[(x+xx*math.cos(a)+zz*math.sin(a),z-xx*math.sin(a)+zz*math.cos(a)) for xx,zz in [(-w/2,-dep/2),(w/2,-dep/2),(w/2,dep/2),(-w/2,dep/2)]]
  if 'quat' in ob:
   qx,qy,qz,qw=ob['quat'];ux=1-2*(qy*qy+qz*qz);uz=2*(qx*qz-qw*qy);length=math.hypot(ux,uz) or 1;tx=-uz/length*dep/2;tz=ux/length*dep/2
   poly=[(x+a*w/2*ux+b*tx,z+a*w/2*uz+b*tz) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  if max(p[0] for p in poly)<xmin or min(p[0] for p in poly)>xmax or max(p[1] for p in poly)<zmin or min(p[1] for p in poly)>zmax:continue
  for axis,bound,keep in [(0,xmin,1),(0,xmax,-1),(1,zmin,1),(1,zmax,-1)]:
   result=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    ai=keep*(a[axis]-bound)>=0;bi=keep*(b[axis]-bound)>=0
    if ai:result.append(a)
    if ai!=bi:
     t=(bound-a[axis])/(b[axis]-a[axis]);result.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
   poly=result
   if not poly:break
  if len(poly)<3:continue
  priority=0 if ob['kind'] in ['floor','slab','exterior-deck'] else 1 if ob['kind'] in ['structure','exterior-edge'] else 2
  candidates.append((priority,ob,poly))
 for _,ob,poly in sorted(candidates,key=lambda q:q[0]):
  rgba=m['materials'][ob['mat']];c=tuple(int(a*255) for a in rgba[:3]);d.polygon([pt(*p) for p in poly],fill=c,outline='#6b736b')
 return pt
p=panel((px+7.65,pz+2.25,px+9.9,pz+7.45),(60,180),220,'West bathroom + powder room')
for txt,z in [('BATHROOM',3.65),('8 ft × 5 ft 3.7 in',3.82),('POWDER',5.73)]:d.text(p(px+8.3,pz+z),txt,font=font(17),fill='#263831')
d.text((65,1360),'Guest door → bathroom     North slider → powder room',font=font(18),fill='#25352d')
p2=panel((.0,pz+3.9,px+.10,pz+7.9),(670,180),180,'Garden steps beside lift')
d.text((680,950),'750 mm stair width beside existing lift',font=font(19),fill='#25352d')
d.text((680,990),'Solid deck plinths extend down to ground.',font=font(19),fill='#25352d')
d.text((680,1030),'Southwest deck is now uncovered.',font=font(19),fill='#25352d')
d.text((680,1100),'4-inch panels · 8 ft bathroom',font=font(22),fill='#25352d')
d.text((680,1140),'Powder room: 1617 × 1060 mm clear',font=font(20),fill='#25352d')
d.text((680,1190),'Concept only: wet-area and structural',font=font(18),fill='#59665e')
d.text((680,1220),'detailing remain to be engineered.',font=font(18),fill='#59665e')
im.save(r/'output/exterior-revision-26-plan.png')
