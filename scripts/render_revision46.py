from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1];m=json.loads((root/'output/villa-002-model.json').read_text());r=m['chajjaRevision46']
im=Image.new('RGB',(1800,1100),'#f5f3ee');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf';title=ImageFont.truetype(font,30);f=ImageFont.truetype(font,20);sm=ImageFont.truetype(font,16)
d.text((40,25),'REVISION 46 / WINDOW CHAJJAS',font=title,fill='#243d3a')
d.text((40,70),'750 mm south/west · 600 mm east · No north chajjas · East Vastu exception approved',font=f,fill='#425b57')
scale=58
for i,side in enumerate(['east','west','south']):
 left=40+i*590; width=m['width'] if side=='south' else m['depth'];scale_x=500/width
 X=lambda x:left+x*scale_x
 Y=lambda y:960-y*scale
 d.text((left,120),side.upper()+' ELEVATION',font=f,fill='#243d3a')
 d.rectangle((X(0),Y(10.17),X(width),Y(.6)),fill='#e5e0d5',outline='#aaa79c')
 for y in m['levels']:
  d.line((X(0),Y(y),X(width),Y(y)),fill='#bbb7ab',width=2)
 for w in r['windows']:
  if w['side']!=side:continue
  # Dimensions sourced from matching existing window or pooja ventilator.
  obj=next((o for o in m['objects'] if o['name']==w['name'] and o.get('mat')=='glass'),None)
  height=obj['s'][1] if obj else .35
  d.rectangle((X(w['start']),Y(w['head']),X(w['end']),Y(w['head']-height)),fill='#a5c7ce',outline='#3d5557',width=2)
 for g in r['groups']:
  if g['side']!=side:continue
  a,b=g['span'];yy=Y(g['undersideAtWall']+.075)
  d.rectangle((X(a),yy,X(b),yy+5),fill='#98643f',outline='#754327')
  if len(g['windows'])==2:d.text((X(a),yy-22),'Continuous 4640 mm',font=sm,fill='#754327')
 d.text((left,990),'Projection: '+('600 mm' if side=='east' else '750 mm'),font=f,fill='#243d3a')
d.text((40,1040),'Schematic opening/shade elevations. Roofs, balconies and external enclosures omitted for clarity.',font=sm,fill='#52645f')
d.text((40,1068),'75 mm shade thickness · 1:50 outward fall · Structural attachment, waterproofing and drip details require design.',font=sm,fill='#52645f')
im.save(root/'output/chajjas-revision-46-elevations.png')
