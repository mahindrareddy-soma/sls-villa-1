from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model';m=json.loads((O/'lift-balcony-procurement-model.json').read_text());bx,bz=m['buildingOrigin'];font='/System/Library/Fonts/Supplemental/Arial.ttf'
im=Image.new('RGB',(2300,1800),'#f0f4f6');d=ImageDraw.Draw(im)
def text(x,y,s,n=24,c='#243744'):d.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
text(50,35,'R101 — INTEGRATED LIFT / GRATING SUPPORT PROCUREMENT CONCEPT',36)
text(50,95,'Existing RCC grey · colored categories with specs · selected candidates + remaining TBD · NOT READY TO ORDER',24,'#a44231')
def proj(p):
 x,y,z=p;x-=bx+4;z-=bz+12;return (650+x*85+z*55,1390-y*75+x*15-z*32)
faces=[]
for o in m['objects']:
 if o.get('procurementCategory100') in ['enclosure','welding','bolt','nut','washer','anchor']:continue
 if 'vertices' in o:v=o['vertices'];fs=o['faces']
 elif 'poly' in o:
  pp=o['poly'];N=len(pp);v=[[x,o['y'],z] for x,z in pp]+[[x,o['y']+o['h'],z] for x,z in pp];fs=[list(range(N)),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 else:
  x,y,z=o['p'];w,h,dep=o['s'];a=o.get('rot',0);c,s=math.cos(a),math.sin(a);v=[[x+u*c+t*s,y+vv,z-u*s+t*c] for u,vv,t in [(-w/2,-h/2,-dep/2),(w/2,-h/2,-dep/2),(w/2,h/2,-dep/2),(-w/2,h/2,-dep/2),(-w/2,-h/2,dep/2),(w/2,-h/2,dep/2),(w/2,h/2,dep/2),(-w/2,h/2,dep/2)]];fs=[[0,1,2,3],[4,5,6,7],[0,4,7,3],[1,5,6,2],[0,1,5,4],[3,2,6,7]]
 col=m['materials'][o['mat']];rgb=tuple(int(t*255) for t in col[:3])
 for i,ff in enumerate(fs):
  pts=[v[k] for k in ff];depth=sum(-p[0]+p[2]+p[1]*.18 for p in pts)/len(pts);shade=.83 if i%3 else 1
  faces.append((depth,[proj(p) for p in pts],tuple(int(t*shade) for t in rgb)))
for _,pp,c in sorted(faces,key=lambda a:a[0]):d.polygon(pp,fill=c)
text(70,1565,'Actual integrated model geometry; cladding / small hardware hidden in this preview.',21)
text(70,1605,'First-floor B1 shown green; canopy-post guide reservations shown pink.',21)
text(70,1645,'Existing canopy posts / cars retained; guide post positions are not surveyed locations.',21)
text(70,1700,'Modeled clear-space check: no assembly intrusion into 1780 × 1500 mm reservation.',21)
text(70,1745,'Structural capacities, supplier equipment fit and purchase quantities remain unverified.',21,'#a44231')
text(1350,170,'COLOR / ITEM / SPECIFICATION',27)
for i,c in enumerate(m['liftSupportProcurement100']['catalog']):
 y=225+i*65;d.rectangle((1350,y,1375,y+25),fill=c['color']);text(1390,y-3,c['title'],21);text(1390,y+26,c['specification'],17)
im.save(O/'procurement-model-preview.png')
