from pathlib import Path
import json, math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];m=json.loads((root/'output/villa-002-model.json').read_text());r=m['liftRevision49'];px,pz=m['buildingOrigin'];xa,zs,xb,zn=r['localBounds']
im=Image.new('RGB',(2180,1680),'#f5f6f8');d=ImageDraw.Draw(im)
def F(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
def txt(x,y,t,n=26,c='#293845'):d.text((x,y),t,font=F(n),fill=c)
def rect(box,color,edge=None,width=2):d.rectangle(box,fill=color,outline=edge,width=width)
txt(60,35,'R51 · LIFT / P12 / STRAIGHT WEST BEAMS',43)
txt(60,100,'Conceptual 230 × 300 mm beams; 230 mm new-column envelopes. Existing P12: 450 × 230 mm.',27)
txt(60,148,'Architectural reservation 1456 × 1524 mm. Equipment space is reduced by P12, walls and frame projections.',27)
# Plan around shaft, main-house north edge, connection and shifted car 2.
rect((45,215,1130,1320),'white','#d6dde6');txt(70,240,'FIRST-FLOOR FRAMING PLAN',31)
txt(70,290,'North ↑   East ←   West →',25)
S=265;X=90;Y=965
P=lambda x,z:(X+(x-5.25)*S,Y-(z-10.8)*S)
# balcony connection only crop, at first-floor level
a=P(5.58,12.337);b=P(xa,11.137);rect((a[0],a[1],b[0],b[1]),'#f9ddb3','#b88b40')
a=P(xa,zn);b=P(xb,zs);rect((a[0],a[1],b[0],b[1]),'#edf1f4','#8493a3')
# Ring beams computed from actual support centres.
sp=r['supportPillars']
for akey,bkey in [('L01','P12'),('L01','L02'),('L02','L03'),('L03','P12')]:
 a=sp[akey];b=sp[bkey];b=(a[0],b[1],b[2],b[3]) if (akey,bkey)==('L03','P12') else b;d.line([P(a[0],a[1]),P(b[0],b[1])],fill='#697e89',width=round(.230*S))
# P12 covering band extends exactly across outer shaft width.
a=P(xa,11.137);b=P(xb,10.907);rect((a[0],a[1],b[0],b[1]),'#697e89')
for ident,(x,z,w,dp) in sp.items():
 a=P(x-w/2,z+dp/2);b=P(x+w/2,z-dp/2);rect((a[0],a[1],b[0],b[1]),'#a67842' if ident=='P12' else '#374b56')
 xx,yy=P(x,z);txt(xx-25,yy-13,ident,24,'white')
# East door / arrival arrow
u=P(xa,11.637);d.line([(u[0]-100,u[1]),(u[0]+20,u[1])],fill='#178a7a',width=6);d.polygon([(u[0]+20,u[1]),(u[0]+2,u[1]-13),(u[0]+2,u[1]+13)],fill='#178a7a')
txt(85,1050,'P12 rear band covers the full pillar footprint.',26)
txt(85,1100,'East: L01–L02   /   North: L02–L03',26)
txt(85,1150,'West: L03–P12   /   Rear: L01–P12',26)
txt(85,1200,'Short lift-connection beams only; no full north rim.',26)
txt(85,1250,'L03–P12 beam straight; all pillars retained.',25,'#6b7885')
# East elevation floor/cap ring bands.
rect((1160,215,2135,1320),'white','#d6dde6');txt(1190,240,'EAST ELEVATION · FLOOR BANDS',31)
scale=64;Y0=1230;xx0=1260;xx1=1470
E=lambda y:Y0-y*scale
# floor-ring visible east projections; door from modeled 900 opening
rect((xx0,E(13.02),xx1,E(.6)),'#e4edf0','#94a9b1')
for f,ffl in enumerate(m['levels']):
 hi=m['levels'][f+1] if f<3 else 13.02
 for xx in [xx0,xx1-25]:rect((xx,E(hi),xx+25,E(ffl)),'#788992')
 rect((xx0+30,E(ffl+2.10),xx1-30,E(ffl)),'#b6c8ce','#8ea2aa')
for band in r['beamSchedule']:
 top=band['top'];rect((xx0-10,E(top),xx1+10,E(top-.3)),'#455e6a')
 name=band['levelName'];yy=E(top)
 d.line([(xx1+15,yy),(1540,yy)],fill='#6a7a84',width=2)
 txt(1560,yy-21,f'{name.title()}  +{top:.3f} m',27)
 txt(1560,yy+14,'P12 band + 3 linking beams',23,'#677681')
# Compact summary below panels
rect((45,1360,2135,1630),'white','#d6dde6')
txt(75,1390,'Completed model changes',31)
txt(75,1440,'Old east lift removed; first/second-floor openings closed; ground P04–P08 glazing widened to 3367 mm.',27)
txt(75,1485,'Three new continuous supports + retained P12; beams at GF / first / second / terrace + overhead.',27)
txt(75,1530,'Both compact cars retained; bay 2 moved west; parking canopy extended and trimmed around shaft.',27)
txt(75,1575,'Unverified: lift product fit, P12 capacity, foundations, beam sizing/connections, vehicle turning and ground access.',25,'#916241')
im.save(root/'output/lift-revision-51-framing.png')
print(root/'output/lift-revision-51-framing.png')
