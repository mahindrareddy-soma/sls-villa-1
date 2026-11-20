"""Architectural support/load-path study; no calculated structural specifications."""
from pathlib import Path
import json,math,zipfile,sys
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/balcony-grating-support-concept';O.mkdir(exist_ok=True)
D=json.loads((R/'output/lift-p12-reuse-study/p12-reuse-model.json').read_text());bx,bz=D['buildingOrigin'];font='/System/Library/Fonts/Supplemental/Arial.ttf'
C={'old':'#d8dadd','teal':'#e0f1ed','gold':'#fff0c8','arm':'#234c73','edge':'#287a6d','joint':'#cd3b70','rcc':'#e58c45','pending':'#b34b36','ink':'#243744'}
def poly(o):
 if 'poly' in o:return [(x-bx,z-bz) for x,z in o['poly']]
 x,y,z=o['p'];w,h,d=o['s'];return [(x-bx-w/2,z-bz-d/2),(x-bx+w/2,z-bz-d/2),(x-bx+w/2,z-bz+d/2),(x-bx-w/2,z-bz+d/2)]
def inside(q,pp):
 x,z=q;v=False
 for a,b in zip(pp,pp[1:]+pp[:1]):
  if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]:v=not v
 return v
levels=[.624,3.87,7.02,10.17];names=['Ground floor','First floor','Second floor','Terrace'];slugs=['ground-floor','first-floor','second-floor','terrace'];audit=[]
for f,title in enumerate(names):
 old=[poly(o) for o in D['objects'] if o.get('floor')==f and o.get('role') in ['ground','balconies']]
 adds=[(poly(o), 'gold' if o.get('role')=='adjustment' else 'teal') for o in D['objects'] if o.get('floor')==f and (o.get('role')=='adjustment' or (o.get('role')=='connections' and 'J6' not in o['name']))]
 im=Image.new('RGB',(1900,1540),'#f3f6f8');dr=ImageDraw.Draw(im)
 def text(x,y,s,n=23,c=C['ink']):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
 text(55,32,title.upper()+' — GRATING SUPPORT CONCEPT',35)
 text(55,86,'Plan looking down through grating · supports below · +'+str(round(levels[f]*1000))+' mm finished floor',24)
 text(55,131,'CONCEPT ONLY — member sizes, bearings, reactions and RCC / lift attachments remain uncalculated.',23,C['pending'])
 dr.rounded_rectangle((40,190,1300,850),16,fill='white',outline='#d9e1e7',width=2)
 def p(x,z):return (100+(x+.35)*162,770-(z-10.55)*172)
 def line(a,b,color,width=6,dash=False):
  a=p(*a);b=p(*b)
  if not dash:dr.line([a,b],fill=color,width=width);return
  dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
  for t in range(0,int(L),15):
   u=t/L;v=min(t+8,L)/L;dr.line((a[0]+u*dx,a[1]+u*dy,a[0]+v*dx,a[1]+v*dy),fill=color,width=width)
 for pp in old:dr.polygon([p(*a) for a in pp],fill=C['old'],outline='#7d8991',width=2)
 for pp,key in adds:dr.polygon([p(*a) for a in pp],fill=C[key],outline='#86ada5',width=2)
 # Pink original/new boundaries.
 for pp in old:
  for a,b in zip(pp,pp[1:]+pp[:1]):
   dx,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dz);nx,nz=-dz/L,dx/L
   for k in range(150):
    t=(k+.5)/150;q=(a[0]+t*dx,a[1]+t*dz)
    if any(inside((q[0]+sg*nx*.006,q[1]+sg*nz*.006),ap) for ap,key in adds for sg in [-1,1]):line((a[0]+dx*k/150,a[1]+dz*k/150),(a[0]+dx*(k+1)/150,a[1]+dz*(k+1)/150),C['joint'],4)
 members=[]
 def member(n,a,b,role,dash=False):
  members.append({'id':n,'localPlanEnds':[a,b],'role':role,'size':'TBD by structural engineer','level':'below grating; actual depth/offset TBD'})
  line(a,b,C['arm'] if role in ['arm','outrigger'] else C['edge'],6,dash)
 # Confirmed house beam / unconfirmed east continuation — no invented as-built beam.
 line((3.36,11.022),(6.7,11.022),C['rcc'],17) # full beam continues off this balcony-focused crop
 x,y=p(3.36,11.022);text(x-10,y+30,'Existing P11–P12 RCC beam',19,'#b85c1e')
 line((.52,11.022),(3.36,11.022),C['pending'],7,True)
 text(85,810,'Dashed red east support line: verify house frame; not a confirmed existing beam.',20,C['pending'])
 # House-supported infill frame / arms for upper floors. Underslung to avoid existing slab.
 if f==1:
  start=.52;xs=[.75,1.75,2.75,3.75,4.625,5.65]
  zsource=lambda x:12.197704+(11.77761839272338-12.197704)*(x-.52)/(5.825-.52)
  inner=[(start,zsource(start)),(5.825,zsource(5.825))]
 elif f==2:
  start=4.625;xs=[4.625,5.25,5.65]
  inner=[(4.625,12.23428),(5.545,12.23428),(5.545,11.7466),(5.825,11.7466)]
 elif f==3:
  start=4.625;xs=[4.625,5.25,5.65]
  inner=[(4.625,12.205324),(5.545,12.2038),(5.545,11.137),(5.825,11.137)]
 else:start=4.625;xs=[];inner=[(4.625,12.337),(5.425,12.337),(5.425,11.137)]
 if f:
  for i,x in enumerate(xs):
   member('A'+str(i+1),(x,11.137),(x,12.337),'arm',True)
   xx,yy=p(x,11.5);text(xx+8,yy,'A'+str(i+1),18,C['arm'])
  member('E1',(start,12.337),(5.825,12.337),'edge')
  for i,(a,b) in enumerate(zip(inner,inner[1:])):member('I'+str(i+1),a,b,'edge')
  text(85,237,'A1–A5: concrete at house end + B1 / canopy posts at outer end' if f==1 else 'A = arms UNDER existing slab; risers support new edge rails',20)
 else:
  text(85,237,'Ground: frame bears on engineer-designed RCC plinth / base',20)
  for i,(a,b) in enumerate(zip(inner,inner[1:])):member('I'+str(i+1),a,b,'edge')
  member('E1',(4.625,12.337),(5.825,12.337),'edge')
  member('G1',(5.825,11.137),(5.825,12.337),'edge')
 # Lift landing platform: cantilever outriggers from the lift-side support line.
 # No bolt/weld or beam-to-lift joint details included.
 member('L1',(4.625,12.337),(4.625,13.467),'edge')
 member('L2',(5.825,11.137),(5.825,13.467),'edge')
 member('T1',(6.05,11.927),(6.05,12.727),'edge')
 for i,z in enumerate([11.927,12.727]):member('T'+str(i+2),(5.825,z),(6.05,z),'edge')
 for a,b in zip(inner,inner[1:]):line(a,b,C['joint'],2)
 for i,z in enumerate([12.337,12.902,13.467]):
  member(('O' if f else 'J')+str(i+1),(5.925 if f else 5.825,z),(4.625,z),'outrigger' if f else 'joist')
  x,y=p(4.625,z);text(x-39,y-24,('O' if f else 'J')+str(i+1),18,C['arm'])
 if f==1:
  member('B1',(.52,12.337),(4.625,12.337),'edge')
  line((.52,12.337),(4.625,12.337),'#9558a5',14)
  # Symbols represent possible post bearing zones, NOT specified centres or count.
  for xx in [1.10,4.25]:
   xp,yp=p(xx,12.337);dr.rectangle((xp-12,yp-12,xp+12,yp+12),fill='#f8f0fb',outline='#9558a5',width=3)
  text(290,420,'B1: beam on canopy posts — exact centres / count TBD',19,'#82498f')
  text(335,560,'A1–A5 supported at BOTH ends',21,'#82498f')
  text(985,593,'A6 unchanged',17)
 # Shaft support interface line only, capacity explicitly unverified.
 if f:
  line((5.925,11.137),(5.925,13.467),'#7b6bb0',7,True)
  text(1000,305,'Lift-side support',18,'#685797');text(1000,335,'capacity to check',18,'#685797')
 else:
  text(980,310,'RCC base / plinth',18,'#685797');text(980,340,'bearings to design',18,'#685797')
 line((6.064,11.927),(6.064,12.727),'#5c7185',9)
 x,y=p(6.064,12.327);text(x+15,y-12,'Lift door',19)
 # Load-bar span direction on landing: north–south between transverse outriggers.
 a=p(5.1,12.48);b=p(5.1,12.77);dr.line([a,b],fill=C['ink'],width=3)
 for pt,sg in [(a,1),(b,-1)]:dr.polygon([pt,(pt[0]-5,pt[1]+sg*8),(pt[0]+5,pt[1]+sg*8)],fill=C['ink'])
 text(475,370,'Grating spans between '+('O' if f else 'J')+' members',18)
 # Frame member legend and floor-specific review.
 text(1340,213,'HOW THE LOADS TRAVEL',24)
 for i,s in enumerate(['Grating → bearing rails / crossmembers','→ proposed frame (capacity to verify)','→ columns / foundations']):text(1340,258+i*37,s,20)
 text(1340,401,'UPPER FLOORS' if f else 'GROUND FRAME',23)
 for i,s in enumerate(((['A1–A5: two-end-supported arms','B1: beam on canopy posts','A6: previous RCC-arm concept','O / L / T: landing / threshold frame','Pink: transition cover / gap'] if f==1 else ['A: underslung cantilever arms','E / I: outer and inner edge rails','O: lift-side landing outriggers','L / T: edge / threshold rails','Pink: transition cover / gap']) if f else ['J: ground transverse joists','E / I: outer and inner edge rails','L / T: edge / threshold rails','RCC bearings: locations to verify','Pink: transition cover / gap'])):text(1340,446+i*38,s,20)
 text(1340,670,'POST / BASE CHECK' if f==1 else 'GROUND BASE CHECK',23)
 text(1340,712,'Canopy + walkway combined loads' if f==1 else 'Bearing locations and RCC base',20);text(1340,744,'Check posts, splices and footings.' if f==1 else 'must avoid pit / existing footings.',20)
 # Specific illustration under existing slab; actual heights deliberately unspecified.
 dr.rounded_rectangle((40,885,1860,1370),16,fill='white',outline='#d9e1e7',width=2)
 text(70,910,('FIRST FLOOR SECTION — A1–A5 ON CONCRETE + CANOPY-POST BEAM' if f==1 else 'SECTION A — UPPER-FLOOR WIDENING / INFILL SUPPORT (schematic)') if f else 'GROUND SECTION — BASE / PLINTH BEARING CONCEPT (schematic)',25)
 text(70,950,('Arms pass below the old slab; B1 on canopy posts provides the outer support.' if f==1 else 'Arms pass below the old slab; risers carry the new grating rails outside its edge.') if f else 'Ground rails require designed RCC bearing; base extents and pit interface are not fixed.',21)
 dr.rectangle((140,1030,250,1250),fill=C['rcc'],outline='#b45f28',width=2)
 dr.rectangle((250,1030,655,1110 if f else 1250),fill=C['old'],outline='#7d8991',width=2)
 # No structural plate/anchor details implied.
 if f:dr.line((250,1190,1060,1190),fill=C['arm'],width=22)
 else:dr.rectangle((670,1160,1060,1250),fill=C['rcc'],outline='#b45f28',width=2)
 dr.line((675,1190,675,1070),fill=C['edge'],width=15)
 dr.line((1040,1190,1040,1070),fill=C['edge'],width=15)
 dr.rectangle((675,1030,1060,1055),fill=C['teal'],outline=C['edge'],width=2)
 for xx in range(680,1060,18):dr.line((xx,1031,xx,1054),fill=C['edge'],width=2)
 dr.rectangle((640,1030,697,1040),fill='#dee3e7',outline=C['joint'],width=2)
 text(275,1060,'Existing balcony slab' if f else 'Existing ground deck',20)
 text(738,1060,'New grating',20)
 text(345,1220,'A1–A5: supported arm — size TBD' if f==1 else 'Underslung arm — depth / size TBD',20,C['arm']) if f else text(650,1270,'RCC base / bearing zone TBD',20,'#b85c1e')
 text(90,1320,('Concrete bearing / lateral restraint and post-supported B1 require engineering.' if f==1 else 'RCC root must resist bending, shear and any torsion; no simple slab-edge fixing is assumed.') if f else 'Ground: verify foundation / soil, existing deck support and lift-pit / footing interference.',21)
 if f==1:
  # Schematic B1 section seen end-on; post directly beneath it.
  dr.rectangle((1015,1155,1070,1210),fill='#9558a5',outline='#82498f',width=2)
  dr.rectangle((1030,1210,1055,1340),fill='#9558a5',outline='#82498f',width=2)
  text(1078,1180,'B1',19,'#82498f')
  text(1078,1260,'Canopy',18,'#82498f');text(1078,1285,'post',18,'#82498f')
 text(1160,1025,'DESIGN CHECKS',23,C['pending'])
 checks=(['Canopy post sections / actual centres','Posts + footings: canopy / walkway loads','B1 span, lateral stability and arm bearings','A6 / landing concept remains provisional','Grating span / fixings and movement gap','Post height and canopy-roof coordination'] if f==1 else ['RCC reinforcement / concrete / footing','Root moment and anchor feasibility','Lift frame: combined lift + walkway loads','Deflection, vibration and guard loads','Grating span / bearing / secure fixings','Finished levels and clearance below'])
 for i,s in enumerate(checks):text(1160,1070+i*36,s,20)
 text(55,1420,'No member / anchor / weld sizes specified. Structural drawings are needed to validate this scheme.',23,C['pending'])
 text(55,1470,'Main villa and reused shaft unchanged. Original balcony shapes, doors, cars and approved location retained.',21)
 if '--first-only' not in sys.argv or f==1:im.save(O/(slugs[f]+'-support-plan.png'))
 audit.append({'floor':f,'name':title,'finishedLevelMM':round(levels[f]*1000),'members':members,'landingOutriggerProjectionMM':1300 if f else None,'landingClearReferenceWidthMM':1200,'landingOutriggerPositionsLocalZ':[12.337,12.902,13.467],'positionsStatus':'Coordination proposals; not fabrication spacing. Interface at lift-side frame must be checked for moment/torsion and combined loads.','firstFloorPostSupportedBeam':({'id':'B1','localPlanEnds':[[.52,12.337],[4.625,12.337]],'armsSupported':['A1','A2','A3','A4','A5'],'posts':'Owner confirms intended canopy posts directly below B1; exact centres/count/sections/foundations not supplied. Diagram symbols are illustrative only.','A6':'Unchanged prior RCC-arm concept; not included in requested A1–A5 revision','capacity':'Not calculated; combined canopy and walkway loads, frame interaction, lateral stability and bearing/height coordination required'} if f==1 else None),'houseSupport':'P11–P12 beam exists; section/rebar/capacity not verified. East continuation for first-floor widening is NOT confirmed.','groundSupport':'Engineered RCC bearing/base locations not fixed; coordinate pit, soil and existing footings.','gratingBearingDirection':'Landing north–south between transverse O members; widening across strip between inner/outer rails; confirm supplier span/load tables.'})
(O/'support-concept.json').write_text(json.dumps({'revision':99,'status':'UNVERIFIED ARCHITECTURAL SUPPORT CONCEPT — NOT FOR FABRICATION','geometrySource':'R95 reused shaft / R97 grating diagrams','floors':audit,'mainModelModified':False,'vastu':'Same approved footprint and directions; no new exception identified. Traditional guidance is not scientifically established structural evidence.'},indent=2))
(O/'README.md').write_text('''# R98 grating underside support concept

Four floor plans show a proposed support/load path only, using unchanged R95 balcony/landing geometry. No steel section, anchor, weld, grating-bar or footing specification is supplied. T rails indicate a separately supported threshold carrier; supplier sill bearing and movement coordination are unresolved. The structural drawings are available with the owner but have not yet been supplied/reviewed here. This is not a verified buildable structural design.

R99 first floor supersedes the A1–A5 cantilever interpretation: owner confirms intended canopy posts directly beneath the balcony-edge beam. New B1 connects A1–A5 at local Z12.337, from X.52 to4.625, providing outer support in addition to the concrete-house support. Post symbols are indicative bearing zones only; actual number, centres, steel sections, heights and foundations are unknown. This does NOT relocate the existing modeled perimeter posts or assert they already align. A6 and lift-landing concept retained. Check combined roof/walkway loads, B1 bending/deflection/stability, post buckling/base/footing, connection eccentricity and lateral restraint. Ground/second/terrace images retained byte-for-byte.

Upper balcony widening/infills (prior R98, retained except first-floor A1–A5): underslung arms A carry inner/outer edge rails I/E through risers outside the existing slab edge. Roots transfer moment and shear into an assessed RCC house frame; feasibility, reinforcement, anchor design, torsion and any strengthening are unresolved. First-floor eastern widening lies outside the confirmed P11–P12 beam, and its underlying house support is dashed/unconfirmed. Do not fabricate or drill based on that assumed continuation.

Larger lift landing: transverse O outriggers project approximately1300 mm east from lift-side reference line X5.925 to outer rail X4.625, supporting nominal1200 mm grating width. Proposed O positions Z12.337/12.902/13.467 are diagram coordinates, not approved spacing. Moment/torsion at roots and added loads on the reused lift frame/P12/S1, existing beams and foundations must be calculated with manufacturer reactions. Lift attachments are interface markers only; no beam-to-lift joint hardware is drawn. Landing bearing bars run north–south between transverse members; widening grating bears across the strip between I/E rails. Select product using load/deflection and bearing data.

Ground: bearing on an engineer-designed RCC plinth/base is a candidate; exact support positions, pit/footing interference, bearing and soil remain unresolved. The upper-floor section explains A arms only and is labelled accordingly.

Pink/silver transition covers a movement gap with designed bearing and fixed/sliding-side detail. It supports the local crossing, not the walkway. Old slab not assumed to carry new walkway gravity loads. Check flush finish, space for steel below, guard loads, corrosion protection, drainage/waterproofing termination, walking aids/wheels and maintenance fixings. No equipment-space reduction or compact shaft option applied. Main villa, reused model and car positions unchanged.

Traditional Vastu review: retains approved northern addition location and directions, no new exception identified; no scientific structural claim or universal certification.

References: [Webforge grating installation](https://www.webforge.com.au/engineering/installation), [Hilti steel-to-concrete manuals](https://www.hilti.in/content/landing-page/local/technical-manual). These do not validate any proposed geometry or connection.
''')
html='<html><meta charset="utf-8"><title>Grating support concepts</title><style>body{font:18px system-ui;background:#eef2f5;margin:32px}img{width:100%;max-width:1450px;display:block;margin:24px 0}a{color:#275d87}</style><h1>Grating support concepts — R99 first-floor update</h1><p>Architectural load-path study; sizes and attachments require structural design. Main model unchanged.</p>'
for f,title in enumerate(names):html+='<h2>'+title+'</h2><a href="'+slugs[f]+'-support-plan.png"><img src="'+slugs[f]+'-support-plan.png"></a>'
html+='<p><a href="README.md">Design notes</a> · <a href="support-concept.json">Member coordinates</a></p></html>'
(O/'support-gallery.html').write_text(html)
with zipfile.ZipFile(O/'grating-support-concept.zip','w',zipfile.ZIP_DEFLATED) as z:
 for pth in O.iterdir():
  if pth.suffix!='.zip':z.write(pth,pth.name)
print('Four support plans, member coordinates, gallery and review package created:',O)
