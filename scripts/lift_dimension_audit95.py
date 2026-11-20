"""Measure the built study, not stale inherited labels. Compact case is not applied."""
from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-p12-reuse-study';D=json.loads((O/'p12-reuse-model.json').read_text());bx,bz=D['buildingOrigin'];A=D['dimensionAuditRevision95']
def bounds(o):
 if 'vertices' in o:vv=o['vertices']
 elif 'poly' in o:vv=[[x,o['y'],z] for x,z in o['poly']]+[[x,o['y']+o['h'],z] for x,z in o['poly']]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c=math.cos(a);s=math.sin(a);vv=[[x+u*c+t*s,y+v,z-u*s+t*c] for u in [-w/2,w/2] for v in [-h/2,h/2] for t in [-d/2,d/2]]
 return [min(p[k] for p in vv) for k in range(3)]+[max(p[k] for p in vv) for k in range(3)]
# Positive-volume intersections with the reserved clear box, throughout its useful height.
clear=[bx+6.075,.624,bz+11.437,bx+7.575,14.37,bz+13.217];clashes=[]
for o in D['objects']:
 b=bounds(o);over=[min(b[i+3],clear[i+3])-max(b[i],clear[i]) for i in range(3)]
 if all(v>1e-7 for v in over):clashes.append({'name':o['name'],'overlapMM':[v*1000 for v in over]})
assert not clashes,clashes
steel=[o for o in D['objects'] if ('S1 segment' in o['name'] or 'S2 trial' in o['name'] or 'S3 trial' in o['name'] or 'upper steel extension ON' in o['name'])]
B=[bounds(o) for o in steel];xmin=min(b[0] for b in B);xmax=max(b[3] for b in B);zmin=min(b[2] for b in B);zmax=max(b[5] for b in B)
assert abs((zmax-zmin)*1000-2545)<1e-6;assert abs((xmax-xmin)*1000-2000)<1e-6
p12=next(o for o in D['objects'] if o['name'].startswith('P12 •'));rc=bounds(p12)
assert abs((zmax-min(zmin,rc[2]))*1000-2560)<1e-6
A['measuredSteelLocalBounds']=[xmin-bx,zmin-bz,xmax-bx,zmax-bz];A['clearBoxPositiveVolumeIntersections']=clashes;A['clearBoxCheckLimits']='Bounding-volume check against modeled parts only; does not verify supplier rails/counterweight/machine/doors, movements, construction tolerances, fire lining or actual RCC dimensions.'
(O/'dimension-audit.json').write_text(json.dumps(A,indent=2))
(O/'dimension-audit.md').write_text('''# R95 reused-lift dimension audit

All dimensions are model measurements, not a site survey. W is north–south across the east-facing entrance; D is east–west.

| Measurement | W × D mm | Meaning |
|---|---:|---|
| Supplier required finished clear | 1780 ×1500 | Attached OTIS offer, minimum after plastering. Not an exterior/frame size. |
| Current retained clear rectangle | 1780 ×1500 | Local X6.075–7.575, Z11.437–13.217. |
| Typical bare member-face gap | 2130 ×1600 | Before hardware/linings; not guaranteed throughout height. |
| Current steel support envelope | 2545 ×2000 | Local X5.825–7.825, Z10.922–13.467; includes S1 under existing beam; excludes plates/linings. |
| Support envelope including P12 | 2560 ×2000 | P12 south face is Z10.907. Excludes full attached P11–P12 beam run. |
| Current north projection from RCC beam north face | 2330 | Z11.137–13.467. |
| Illustrative exterior lining panels | 2365 ×2085 | Excludes rear support overlap onto house, roof and plates; not a final exterior size. |

The old2280×2000 frame label belonged to the independent S4 arrangement and was stale after moving S1. Corrected the reused model metadata only; main villa remainsR93.

Illustrative door jambs/header intruded 8/14 mm into the 1500 mm clear-depth rectangle. Retracted their drawing positions outside the clear plane. All modeled parts now pass a positive-volume bounding-box intersection check against the 1780×1500 clear rectangle between+624 and+14370 mm. This is a geometry check ONLY: manufacturer rail/counterweight/door/machine layout, movements, tolerances, wall finish/fire lining and as-built RCC dimensions remain unverified.

## Possible compact comparison — NOT APPLIED

There may be 250 mm recoverable rear reserve in the present clear-box placement. Retaining an arbitrary50 mm coordination gap after the RCC beam north face would put the clear rear atZ11.187 instead of11.437. Move S2/S3 and the northern frame south 250 mm, and the clear north becomesZ12.967; retain 1780×1500 clear. Resulting steel support envelope2295×2000; including existingP12 south face2310×2000. North projection beyond beam face reduces2330→2080 mm. The centred door would move south 250 mm toZ12.077, and beams/bracing/lining/pit/access/roof and all supplier interfaces would need coordination. These are architectural arithmetic only, not an approved compact hoistway. Nothing has been moved in this check.

Required pit1350 mm and overhead 4200 mm remain unchanged by reusing the frame. Current pit floor-726 and overhead underside+14370 mm follow ground landing+624 and terrace+10170. The supplier travel mismatch9546 vs10500 mm still needs reconciliation.

Same existing approved locations/directions; this audit and smaller-footprint comparison introduce no new traditional Vastu exception. Traditional guidance is not scientific structural evidence.
''')
font='/System/Library/Fonts/Supplemental/Arial.ttf';im=Image.new('RGB',(1650,1330),'#eef2f5');dr=ImageDraw.Draw(im)
def text(x,y,s,n=23,c='#243442'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
text(55,35,'REUSED SHAFT — MEASURED DIMENSIONS / COMPACT COMPARISON',31)
text(55,90,'1780 W ×1500 D mm finished clear stays unchanged • Frame dimensions are different',23)
def panel(ox,title,compact=False):
 text(ox,155,title,25);scale=160;north=13.117 if compact else 13.367;rear=11.187 if compact else 11.437;cn=12.967 if compact else 13.217
 def p(x,z):return (ox+80+(x-5.7)*scale,690-(z-10.8)*scale)
 def rect(b,c):dr.rectangle((*p(b[0],b[3]),*p(b[2],b[1])),fill=c,outline='#526173',width=2)
 rect([6.075,rear,7.575,cn],'#d9e9f0');rect([5.8,10.907,7.825,11.137],'#e66b1f')
 for x,z in [(5.925,11.022),(5.925,north),(7.725,north)]:rect([x-.1,z-.1,x+.1,z+.1],'#1f75b8')
 for a,b in [((5.925,11.137),(5.925,north)),((5.925,north),(7.725,north)),((7.725,11.137),(7.725,north))]:dr.line([p(*a),p(*b)],fill='#1f75b8',width=13)
 rect([7.375,10.907,7.825,11.137],'#e66b1f')
 X,Y=p(6.825,(rear+cn)/2);text(X-75,Y-20,'1780 ×1500',23);text(X-62,Y+15,'finished clear',18)
 X1,Y1=p(7.825,10.922);X2,Y2=p(7.825,north+.1);xx=X1+65;dr.line((xx,Y1,xx,Y2),fill='#526173',width=2)
 for yy in [Y1,Y2]:dr.line((xx-8,yy,xx+8,yy),fill='#526173',width=2)
 text(xx+12,(Y1+Y2)/2-10,str(2295 if compact else 2545)+' W',22)
 X1,Y=p(5.825,10.8);X2,_=p(7.825,10.8);Y+=24;dr.line((X1,Y,X2,Y),fill='#526173',width=2);text((X1+X2)/2-62,Y+8,'2000 D',22)
 if not compact:
  X1,Y1=p(6.825,11.187);X2,Y2=p(6.825,11.437);dr.line((X1,Y1,X2,Y2),fill='#b34435',width=3);text(ox+40,790,'250 mm rear reserve can be studied for recovery.',21,'#b34435')
 else:text(ox+40,790,'S2 / S3 and centred door shift south 250 mm.',21,'#288a7b')
 text(ox+40,762,'Orange: existing RCC beam / P12 • Blue: steel',18)
panel(55,'Current reuse study — supports unchanged');panel(860,'Compact arithmetic — NOT APPLIED',True)
for i,s in enumerate(['Current steel frame: 2545 W ×2000 D mm; including P12: 2560 W ×2000 D mm.','Compact possibility: 2295 W ×2000 D mm; including P12: 2310 W ×2000 D mm.','Dimensions exclude plates, lining and roof; S1 overlaps the existing house beam line.','Model clear box checked after retracting illustrative jamb/header projections 8–14 mm.','Supplier GA / reactions / rail and door fit, structural design and site dimensions remain unverified.','Pit 1350 mm and overhead 4200 mm unchanged. Main villa not modified; compact layout not applied.']):text(55,895+i*54,s,23)
im.save(O/'shaft-dimension-audit.png');print(json.dumps({'steelEnvelopeMM':[2545,2000],'includingP12MM':[2560,2000],'clearBox':[1780,1500],'modeledClearBoxClashes':len(clashes),'compactApplied':False}))
