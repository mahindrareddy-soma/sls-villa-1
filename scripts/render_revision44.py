from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());rev=m['stairWindowRevision43'];px,pz=m['buildingOrigin']
im=Image.new('RGB',(1150,1510),'#f5f3ee');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf';h=ImageFont.truetype(font,30);f=ImageFont.truetype(font,20);sm=ImageFont.truetype(font,17)
d.text((45,30),'P06–P07 / WEST STAIR WINDOWS',font=h,fill='#263f3c')
d.text((45,77),'Revision 44 · 4 ft wide · Maximum 6 ft high · 300 mm provisional beams',font=f,fill='#50625c')
scale=103
X=lambda z:320+(6.1-z)*scale
Y=lambda y:1320-(y-3.3)*scale
palette={'wall':'#ded9cc','slab':'#7d8584','glass':'#a1cbd0','trim':'#35494c'}
selected=[o for o in m['objects'] if o['name'].startswith('R43 ') or o['name']=='R30 Solid west headroom sloping roof closure']
for mat in ['wall','slab','glass','trim']:
 for o in selected:
  if o['mat']!=mat:continue
  if 'vertices' in o:
   vs=o['vertices'];points=[(X(vs[i][2]-pz),Y(vs[i][1])) for i in [0,3,7,4]]
   d.polygon(points,fill=palette[mat]);continue
  x,y,z=o['p'];w,ht,dep=o['s'];z-=pz
  d.rectangle((X(z+dep/2),Y(y+ht/2),X(z-dep/2),Y(y-ht/2)),fill=palette[mat])
for i,top in enumerate(rev['beamTops']):
 yy=Y(top)
 d.line((160,yy,300,yy),fill='#727d77',width=1)
 label=['GF roof beam','First landing beam','Second landing beam','Terrace beam'][i]
 d.text((40,yy-43),label,font=sm,fill='#263f3c');d.text((40,yy-20),f'Top +{top:.3f} m',font=sm,fill='#263f3c')
for w in rev['windows']:
 yy=Y((w['sill']+w['head'])/2)
 d.line((570,yy,650,yy),fill='#667d78',width=1)
 d.text((670,yy-38),f'{w["id"]}   1219.2 × {w["height"]*1000:.1f} mm',font=f,fill='#263f3c')
 d.text((670,yy-5),f'Sill +{w["sill"]:.4f} m',font=sm,fill='#50625c')
 d.text((670,yy+23),f'Head +{w["head"]:.4f} m',font=sm,fill='#50625c')
d.text((320,1370),'NORTH ←                         → SOUTH',font=sm,fill='#50625c')
d.text((45,1420),'Levels measured above site ground. Windows and beam bands drawn from current model geometry.',font=sm,fill='#50625c')
d.text((45,1460),'Vastu exception approved. Structural support, glazing frames and guarding require detailed design.',font=sm,fill='#50625c')
im.save(r/'output/stair-windows-revision-44-elevation.png')
