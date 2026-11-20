"""Owner-requested east-bay study; do not mutate approved/main car positions."""
from pathlib import Path
import json,copy,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-steel-option-1';m=json.loads((R/'output/villa-002-model.json').read_text());bx,bz=m['buildingOrigin'];P=m['northParkingRevision27']
ped=P['pedestrianGate']['xInterval'];east=ped[0]-.1-2.4;west=ped[0]-.1
def front(x):return m['plot'][3][1]+x*(m['plot'][2][1]-m['plot'][3][1])/m['plot'][2][0]
north=min(front(east),front(west))-.15;south=north-4.5;bounds=[east,south,west,north];center=[(east+west)/2,(south+north)/2]
body=[center[0]-.875,center[1]-2.1,center[0]+.875,center[1]+2.1]
current=next(o for o in m['objects'] if o['name']=='R27 Compact car 1 body');study=copy.deepcopy(m);delta=[center[0]-current['p'][0],center[1]-current['p'][2]]
# Translation is available as a study JSON, not applied to main villa.
group=[o for o in m['objects'] if o['kind']=='parking-vehicle' and o['p'][0]<10]
for o in study['objects']:
 if o['kind']=='parking-vehicle' and o['p'][0]<10:o['p'][0]+=delta[0];o['p'][2]+=delta[1]
study['revision']='90-east-parking-bay-study-NOT-APPLIED';study['parkingStudy90']={'status':'owner chose to retain this as a study; current main car positions unchanged','bay1SiteBounds':bounds,'car1BodySiteBounds':body,'nominalBayMM':[2400,4500],'carSizeMM':[1750,4200],'carToPedestrianGateXGapMM':(ped[0]-body[2])*1000,'currentCanopyEastEdge':P['canopy']['xInterval'][0],'carOutsideCanopyEastMM':max(0,P['canopy']['xInterval'][0]-body[0])*1000,'turning':'No swept-path assessment; access via existing west vehicle gate across forecourt, requires study','traditionalVastu':'Relocates parked car into northeast sector. New traditional directional uncertainty disclosed; obtain owner approval before applying. Not scientific evidence.','mainCarPositionsUnchanged':True}
(O/'east-parking-study-model.json').write_text(json.dumps(study,separators=(',',':')))
font='/System/Library/Fonts/Supplemental/Arial.ttf';im=Image.new('RGB',(1700,1250),'#eef2f5');d=ImageDraw.Draw(im)
def text(x,y,s,size=23,color='#243442'):d.text((x,y),s,font=ImageFont.truetype(font,size),fill=color)
text(55,35,'TWO-CAR STUDY — BAY 1 EAST OF PEDESTRIAN GATE',34)
text(55,90,'Separate study only • Main cars/gates retained • Owner kept this as a study; car positions unchanged',23,'#b34435')
def panel(ox,title,alternative):
 text(ox,150,title,27);scale=46
 def p(x,z):return (ox+(x-2.4)*scale,230+(23.5-z)*scale)
 def poly(q,fill,outline='#536575'):d.polygon([p(x,z) for x,z in q],fill=fill,outline=outline,width=2)
 def rect(b,c):poly([[b[0],b[1]],[b[2],b[1]],[b[2],b[3]],[b[0],b[3]]],c)
 poly([[0,23.286],[15.878870747,20.531563616],[15.5,14.8],[0,14.8]],'#fff')
 rect([bx,bz+10.3,bx+7.825,bz+11.137],'#e5b084')
 rect([bx+4.625,bz+11.137,bx+5.825,bz+13.467],'#5ab5a4')
 rect([bx+5.825,bz+11.187,bx+7.825,bz+13.467],'#569acb')
 rect([bx+6.075,bz+11.437,bx+7.575,bz+13.217],'#bddbeb')
 rect([bx+2.1058,bz+11.137,bx+3.325,bz+12.337],'#dfc4a1')
 # Exact aligned entrance/pedestrian route, no altered gate positions.
 rect([ped[0],bz+12.337,ped[1],front(ped[0])-.05],'#ece3c5')
 for key,c in [('pedestrianGate','#288a7b'),('vehicleGate','#526173')]:
  a,b=P[key]['xInterval'];d.line([p(a,front(a)),p(b,front(b))],fill=c,width=9)
 b1=bounds if alternative else P['bays'][0]['bounds']
 rect(b1,'#edf0f3');rect(P['bays'][1]['bounds'],'#edf0f3')
 if alternative:c1=body
 else:c1=[current['p'][0]-.875,current['p'][2]-2.1,current['p'][0]+.875,current['p'][2]+2.1]
 car2=next(o for o in m['objects'] if o['name']=='R27 Compact car 2 body');c2=[car2['p'][0]-.875,car2['p'][2]-2.1,car2['p'][0]+.875,car2['p'][2]+2.1]
 for i,b in enumerate([c1,c2]):
  rect(b,'#bfc7d0');x,z=p((b[0]+b[2])/2,(b[1]+b[3])/2);text(x-20,z-10,'Car '+str(i+1),18)
 if not alternative:rect(m['liftSteelRevision90']['parking']['car1ClashSiteBounds'],'#ef7769')
 x,z=p(bx+6.8,bz+12.327);text(x-22,z,'Lift',19)
 x,z=p(bx+4.85,bz+13.2);text(x-24,z,'Access',17)
 x,z=p((ped[0]+ped[1])/2,front(ped[0])+.28);text(x-45,z,'Ped gate',17)
 x,z=p(sum(P['vehicleGate']['xInterval'])/2,front(P['vehicleGate']['xInterval'][0])+.20);text(x-45,z,'Vehicle gate unchanged',17)
 # Dashed east edge of retained canopy; study car is partly outside this roof.
 x=P['canopy']['xInterval'][0]
 for z in [16+i*.22 for i in range(32)]:d.line([p(x,z),p(x,z+.10)],fill='#b58951',width=3)
 text(ox,740,'N ↑  |  Left = east  |  Study bay: 2400 × 4500 mm',20)
panel(55,'Current main model: car/access clash',False);panel(875,'Proposed east bay: two cars retained',True)
text(55,830,'Study findings',28)
lines=[f'• Car 1 body clears pedestrian-gate X envelope by {study["parkingStudy90"]["carToPedestrianGateXGapMM"]:.0f} mm nominally.',f'• Car 1 extends {study["parkingStudy90"]["carOutsideCanopyEastMM"]:.0f} mm east of the current canopy; no canopy extension is applied.','• New bay does not overlap the enlarged lift/access envelope or the straight pedestrian route in plan.','• Car 2, both gates and main-entrance alignment are unchanged.','• Vehicle access to the east bay crosses the forecourt from the existing west gate; turning/door opening unverified.','• Northeast parked-car placement introduces a new traditional Vastu uncertainty; owner approval required.']
for i,s in enumerate(lines):text(55,884+i*46,s,22)
im.save(O/'east-parking-study.png');print(json.dumps(study['parkingStudy90'],indent=2))
