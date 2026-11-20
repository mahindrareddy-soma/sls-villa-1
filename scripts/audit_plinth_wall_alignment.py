"""Read-only wall audit against SD-4. Registration is provisional, not surveyed."""
from pathlib import Path
import json,csv,hashlib,collections
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/plinth-wall-alignment';OUT.mkdir(exist_ok=True)
m=json.loads((ROOT/'output/villa-002-model.json').read_text());px,pz=m['buildingOrigin']
# Values transcribed visually; PDF text extraction reverses rotated labels.
# Source E assumed south, A north from column pattern; no north arrow on SD-4.
# 200 mm horizontal beam width from PB1(200x300) detail.
beams=[('E south perimeter',0,0,7.750,.200),('A north perimeter',0,10.837,7.750,11.037),
 ('east perimeter',0,0,.200,11.037),('west perimeter',7.550,0,7.750,11.037),
 ('internal spine',3.375,.200,3.575,10.837),('D transverse',.200,3.544,7.550,3.744),
 ('B east bay',.200,7.661,3.375,7.861),('stair south transverse',3.575,5.116,7.550,5.316),
 ('stair north transverse',3.575,6.410,7.550,6.610),
 ('stair south short spine',4.987,3.744,5.187,5.116),
 ('stair north short spine',6.028,5.316,6.228,6.410)]
ref={'source':'source-structure/plinth-beams/Villa no.01 LS North PB.pdf','drawing':'SD-4','revision':'R0','drawingDate':'30-11-2025','project':'LS NORTH FACING VILLA - 01','beamSectionLabelMm':[200,300],
 'visualClearDimensionsMm':{'E_east':3175,'E_west':3975,'D_east':3175,'A_east':3176,'A_west':3975,'E_D':3344,'D_B':3917,'B_A':2976,'D_stairSouth':1372,'betweenStairTransverse':1094,'stairNorth_A':4202,'stairShortSouth_west':2363,'stairShortNorth_east':2453,'stairShortNorth_west':1297},
 'registration':'PROVISIONAL: source exterior east/south beam corner registered to house local (0,0), E south / A north inferred from pillar pattern; SD-4 has no explicit north arrow. Not confirmed site coordinates.',
 'closureIssuesMm':{'eastBayWidth':1,'northSouthChain':25,'shortNorthSpineWidthChain':25},
 'beamRectanglesProvisionalMetres':beams,
 'limitations':['Clear-face interpretation inferred visually. Column positions not dimensioned completely.','PB1 width/depth are source labels only, not a new engineering selection.','New external baths, utility, decks, boundary walls and lift foundations are outside this source plan.','Upper-floor walls require upper-floor framing/slab drawings; plinth projection alone does not establish support.','Owner confirmed Villa 01 as governing source; primary wall planes have been coordinated; full support verification remains incomplete.']}
(OUT/'reference-dimensions.json').write_text(json.dumps(ref,indent=2))
rows=[]
for i,o in enumerate(m['objects']):
 if not o.get('wallSpecification'):continue
 status='upper-level: floor framing required' if o.get('floor',-1)>0 else 'outside source footprint / separate support reference required'
 axis='';coordinate='';offset='';nearest=''
 if 'p' in o and abs(o.get('rot',0))<1e-8 and not o.get('quat'):
  x,y,z=o['p'];x-=px;z-=pz;w,h,d=o['s'];axis='X' if w>=d else 'Z';coordinate=z if axis=='X' else x
  if -.11<=x<=7.86 and -.11<=z<=11.15:
   candidates=[]
   for name,x0,z0,x1,z1 in beams:
    if axis=='X' and x1-x0>z1-z0 and x+w/2>x0 and x-w/2<x1:candidates.append((abs(z-(z0+z1)/2),name,z-(z0+z1)/2))
    if axis=='Z' and z1-z0>x1-x0 and z+d/2>z0 and z-d/2<z1:candidates.append((abs(x-(x0+x1)/2),name,x-(x0+x1)/2))
   if candidates:
    _,nearest,off=min(candidates);offset=round(off*1000,3)
    if o.get('floor')==0:status='provisional centreline comparison; not support verification'
 rows.append({'object_index':i,'floor':o.get('floor'),'wall':o['name'],'axis':axis,'local_perpendicular_coordinate_m':coordinate,'nearest_parallel_source_beam':nearest,'signed_centreline_offset_mm':offset,'status':status})
with (OUT/'all-wall-audit.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
# Comparison image: full plan, schematically derived beam rectangles, current ground walls.
im=Image.new('RGB',(1500,1500),'#f8fafc');draw=ImageDraw.Draw(im)
def font(size):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',size)
draw.text((45,30),'Villa 01 plinth / current villa wall comparison',font=font(34),fill='#182838')
draw.text((45,82),'Primary walls coordinated | provisional site registration | support verification incomplete',font=font(22),fill='#a84216')
scale=105;ox=80;oy=180
# North up in model; flips source page to inferred E south / A north orientation.
def point(x,z):return ox+x*scale,oy+(11.35-z)*scale
for name,x0,z0,x1,z1 in beams:
 draw.rectangle((*point(x0,z1),*point(x1,z0)),fill='#bee3f5',outline='#1684ae',width=2)
for o in m['objects']:
 if not o.get('wallSpecification') or o.get('floor')!=0 or 'p' not in o or abs(o.get('rot',0))>1e-8:continue
 x,y,z=o['p'];x-=px;z-=pz;w,h,d=o['s']
 if x-w/2<-.11 or x+w/2>7.95 or z-d/2<-.11 or z+d/2>11.25:continue
 draw.rectangle((*point(x-w/2,z+d/2),*point(x+w/2,z-d/2)),outline='#c33257',width=3)
draw.text((80,140),'NORTH assumed / model +Z ↑     EAST ←',font=font(21),fill='#182838')
notes=['Blue fill: SD-4 PB1 beam envelope','Pink outline: current ground walls','','Illustrative corner registration:','source E/east outer corner → local 0,0','','Source bay clear widths: 3175 / 3975 mm','Source PB1 label: 200 x 300 mm','','Previous offsets now corrected:','Kitchen / guest divider: +125 mm','Guest north wall: +51 mm','West outer wall: +127 mm','North entrance wall: +152 mm','','Dimension closure discrepancies:','25 mm north/south; 1 mm east width','25 mm short-spine horizontal chain','','Upper-floor and exterior walls need','their own framing / foundation drawings.','','Existing directions / approvals retained.']
for j,line in enumerate(notes):draw.text((960,220+j*34),line,font=font(21),fill='#182838')
draw.text((45,1450),'Source: Villa 01, SD-4 R0, 30-11-2025 | Existing model: Villa 002 architectural trace',font=font(22),fill='#536374')
im.save(OUT/'plinth-wall-comparison.png')
print(json.dumps({'wallsInventoried':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'sourceSha256':hashlib.sha256((ROOT/ref['source']).read_bytes()).hexdigest()},indent=2))
