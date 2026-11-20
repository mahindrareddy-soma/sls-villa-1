from pathlib import Path
import json, math
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent.parent; O=R/'output/lift-procurement-model'
m=json.loads((O/'lift-balcony-procurement-model.json').read_text()); take=json.loads((O/'main-steel-takeoff.json').read_text()); bx,bz=m['buildingOrigin']
im=Image.new('RGB',(2400,1800),'#f1f5f8'); d=ImageDraw.Draw(im); font='/System/Library/Fonts/Supplemental/Arial.ttf'
def text(x,y,s,n=25,c='#263b4b'): d.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
def proj(p):
 x,y,z=p; x-=bx+4;z-=bz+12;return (555+x*82+z*53,1395-y*76+x*14-z*30)
text(55,35,'LIFT + BALCONY: MAIN STEEL SECTIONS & ESTIMATED WEIGHT',38)
text(55,92,'R101 · Your proposed sections applied to the model · dimensions in mm · candidate sizes, engineering pending',25)
faces=[]
allowed=['columns','rings','b1','braces','arms','rails','posts','grating','guards']
for o in m['objects']:
 cat=o.get('procurementCategory100')
 if cat not in allowed and not o.get('liftContext100'):continue
 if 'vertices' in o:v=o['vertices'];fs=o['faces']
 elif 'poly' in o:
  pp=o['poly'];N=len(pp);v=[[x,o['y'],z] for x,z in pp]+[[x,o['y']+o['h'],z] for x,z in pp];fs=[list(range(N)),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 else:
  x,y,z=o['p'];w,h,dep=o['s'];a=o.get('rot',0);c,s=math.cos(a),math.sin(a);v=[[x+u*c+t*s,y+vv,z-u*s+t*c] for u,vv,t in [(-w/2,-h/2,-dep/2),(w/2,-h/2,-dep/2),(w/2,h/2,-dep/2),(-w/2,h/2,-dep/2),(-w/2,-h/2,dep/2),(w/2,-h/2,dep/2),(w/2,h/2,dep/2),(-w/2,h/2,dep/2)]];fs=[[0,1,2,3],[4,5,6,7],[0,4,7,3],[1,5,6,2],[0,1,5,4],[3,2,6,7]]
 rgb=tuple(int(t*255) for t in m['materials'][o['mat']][:3]) if cat in ['columns','rings','b1','braces'] else (182,191,199)
 for i,ff in enumerate(fs):
  pts=[v[k] for k in ff];depth=sum(-p[0]+p[2]+p[1]*.18 for p in pts)/len(pts);shade=.83 if i%3 else 1
  faces.append((depth,[proj(p) for p in pts],tuple(int(t*shade) for t in rgb)))
for _,pp,c in sorted(faces,key=lambda a:a[0]):d.polygon(pp,fill=c)
colors={c['id']:c['color'] for c in m['liftSupportProcurement100']['catalog']}
def center(o):
 if 'p' in o:return o['p']
 return [sum(p[k] for p in o['vertices'])/len(o['vertices']) for k in range(3)]
def call(cat,label,xy,pick):
 oo=[o for o in m['objects'] if o.get('procurementCategory100')==cat]; o=pick(oo); p=proj(center(o));x,y=xy
 d.line([p,(x-16,y+18)],fill=colors[cat],width=4);d.ellipse((p[0]-7,p[1]-7,p[0]+7,p[1]+7),fill=colors[cat],outline='white',width=2)
 d.rounded_rectangle((x-8,y-7,x+330,y+72),radius=10,fill='white',outline=colors[cat],width=2)
 for i,s in enumerate(label):text(x,y+i*30,s,22)
call('columns',['1  LIFT COLUMNS','SHS 150 × 150 × 6'],(45,205),lambda oo:max(oo,key=lambda o:center(o)[1]))
call('rings',['2  LIFT BEAMS','RHS 200 × 150 × 6'],(740,215),lambda oo:max(oo,key=lambda o:center(o)[1]))
call('braces',['3  X BRACING','SHS 60 × 60 × 4'],(750,680),lambda oo:min(oo,key=lambda o:abs(center(o)[1]-8)))
call('b1',['2  FIRST-FLOOR B1','RHS 200 × 150 × 6'],(50,1120),lambda oo:oo[0])
text(45,1460,'Grey: existing RCC + other unselected main items.',23)
text(45,1500,'S1 / S2 / S3 and P12 extension: blue. No S4.',23)
text(45,1540,'B1 supports the outer ends of first-floor A1–A5.',23)
text(45,1580,'B1 canopy-post positions remain survey guides.',23)
# Right-hand schedule
x=1160
for i,q in enumerate(take['rows']):
 y=165+i*315;cat=['columns','rings','braces'][i];col=colors[cat]
 d.rounded_rectangle((x,y,2345,y+290),radius=18,fill='white',outline='#d6e0e7',width=2)
 d.rectangle((x+25,y+27,x+51,y+53),fill=col)
 text(x+70,y+20,f"{i+1}   {q['profile']} {' × '.join(map(str,q['sectionMM']))} mm",34)
 text(x+28,y+83,'NET LENGTH',21,'#657789');text(x+340,y+83,'APPROX. kg/m',21,'#657789');text(x+710,y+83,'NET WEIGHT',21,'#657789')
 text(x+28,y+118,f"{q['netCentrelineLengthM']:.3f} m",35);text(x+340,y+118,f"{q['approxKgPerM']:.2f}",35);text(x+710,y+118,f"{q['approxNetMassKg']:,.1f} kg",35,col)
 lines=[['Used for S1 segments, S2 / S3 columns and steel extension above P12.','13 model segments; existing P12 concrete is excluded.'],['Lift frame: 31.680 m / 1,008.7 kg (16 members).','First-floor B1: 4.105 m / 130.7 kg (1 member). 200 mm vertical.'],['Used for north and west X bracing over the four storeys.','16 modeled diagonal members.']][i]
 for j,s in enumerate(lines):text(x+28,y+190+j*35,s,23)
y=1130;d.rounded_rectangle((x,y,2345,y+140),radius=16,fill='#203b4e')
text(x+28,y+20,'SELECTED-SECTIONS SUBTOTAL ONLY',25,'white');text(x+28,y+62,f"{take['knownSectionsSubtotalKg']:,.1f} kg  ≈  2.77 tonnes",40,'white')
text(x,1310,'OTHER MAIN ITEMS — SIZES / WEIGHTS STILL TBD',26)
for j,s in enumerate(['Balcony support arms / outriggers (including A1–A6)','Grating edge / threshold rails','Intended canopy posts beneath B1 and their extensions','Open steel grating panels and guardrail sections']):text(x+12,1360+j*39,'• '+s,24)
text(55,1670,'Weight method: nominal sharp-corner hollow-section area × 7,850 kg/m³. Supplier rounded-corner weights may differ.',24)
text(55,1710,'Net model lengths only: excludes RCC, hardware, plates, weld metal, coatings and cutting waste. No stock-cut optimization.',24)
text(55,1750,'This is an incomplete assembly estimate; section capacities, connections and existing RCC / foundations need structural design.',24,'#9b4435')
im.save(O/'main-steel-sections-and-weights.png')
