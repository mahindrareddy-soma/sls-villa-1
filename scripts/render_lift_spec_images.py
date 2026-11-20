"""Two high-level coordination specification images; no construction/fabrication release."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-specification-images';O.mkdir(exist_ok=True)
FONT='/System/Library/Fonts/Supplemental/Arial.ttf';BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
W,H=2600,2200
STEEL=json.loads((R/'output/lift-procurement-model/lift-balcony-procurement-model.json').read_text())
LOWER_REMOVED=bool(STEEL.get('lowerS1RCCSupportRevision'))
EAST_CORNER=bool(STEEL.get('eastCornerSupportRevision'))
SOLID_GROUND=bool(STEEL.get('solidGroundLandingRevision'))
MASS=STEEL['mainSteelTakeoff101']['knownSectionsSubtotalKg']
def generate(kind,rows,actions,issue,preview,filename):
 im=Image.new('RGB',(W,H),'#eef2f6');d=ImageDraw.Draw(im)
 def text(x,y,s,size=30,color='#273b4d',bold=False):
  d.text((x,y),s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=color)
 def wrap(s,width,size=28,bold=False):
  f=ImageFont.truetype(BOLD if bold else FONT,size);lines=[];line=''
  for word in s.split():
   trial=(line+' '+word).strip()
   if d.textlength(trial,font=f)>width and line:lines.append(line);line=word
   else:line=trial
  if line:lines.append(line)
  return lines
 def para(x,y,s,width,size=28,color='#4b6172',gap=8):
  for line in wrap(s,width,size):text(x,y,line,size,color);y+=size+gap
  return y
 accent='#175fcb' if kind=='RCC + AAC' else '#14735a'
 text(60,34,'VILLA 1  /  P12 REUSE  /  LIFT + BALCONY',25,accent,True)
 text(60,80,kind+' — HIGH-LEVEL SPECIFICATIONS',56,'#1c3346',True)
 text(60,155,'COORDINATION / BUDGET REVIEW ONLY — NOT FOR CONSTRUCTION, FABRICATION OR ORDERING',28,'#a44532',True)
 d.rounded_rectangle((60,211,2540,316),14,fill='white')
 for x,title,value in [(90,'FINISHED-CLEAR REFERENCE','1780 W × 1500 D mm'),(750,'EAST-FACING LANDING DOORS','800 W × 2100 H mm'),(1395,'SUPPLIER REFERENCES — PROVISIONAL','Pit 1350 / overhead 4200 mm')]:
  text(x,228,title,21,'#677d8b',True);text(x,266,value,31,'#203c51',True)
 d.rounded_rectangle((60,347,920,1780),16,fill='white',outline='#dce4ea',width=2)
 text(88,372,'CURRENT MODEL / MATERIAL CONCEPT',25,accent,True)
 shot=Image.open(R/preview).convert('RGB')
 # Crop away source viewer controls, supporting-file links and footer. Show only the actual geometry.
 cropped=shot.crop((460,70,min(1300,shot.width),min(1005 if kind=='STEEL + GRATING' else 1060,shot.height)))
 fitted=ImageOps.contain(cropped,(815,1220))
 im.paste(fitted,(82+(815-fitted.width)//2,430+(1220-fitted.height)//2))
 text(88,1665,'Existing structure retained in grey.',26,'#435c6c')
 text(88,1705,'New materials / members shown in colour.',26,'#435c6c')
 text(955,356,'MEMBER / MATERIAL',26,'#3c5263',True)
 text(1390,356,'DIMENSION / REQUIREMENT',26,'#3c5263',True)
 text(2265,356,'STATUS',26,'#3c5263',True)
 y=403
 for item,spec,status in rows:
  linesA=wrap(item,385,28,True);linesB=wrap(spec,820,28);linesC=wrap(status,220,24)
  ht=max(74,18+36*max(len(linesA),len(linesB),len(linesC)))
  d.rounded_rectangle((950,y,2540,y+ht-8),7,fill='white')
  for i,line in enumerate(linesA):text(975,y+13+i*36,line,28,'#233d50',True)
  for i,line in enumerate(linesB):text(1390,y+13+i*36,line,28)
  col='#267153' if status.endswith('CONFIRMED') else '#996134'
  for i,line in enumerate(linesC):text(2265,y+15+i*32,line,24,col,True)
  y+=ht
 y+=24;text(975,y,'BEFORE CONSTRUCTION / FABRICATION',29,accent,True);y+=50
 for action in actions:
  text(978,y,'•',28,accent);y=para(1010,y,action,1450,27,gap=7)+14
 assert y<1930, (kind,y)
 d.rounded_rectangle((60,1810,920,2135),14,fill='#e5ecf3')
 text(88,1835,'SHARED DESIGN REFERENCES',25,accent,True)
 y1=para(88,1880,'Ground +0.624 m  /  first +3.870 m\nSecond +7.020 m  /  terrace +10.170 m',780,27)
 y1=para(88,y1+18,'Width is north–south across the east entrance; depth is east–west. Dimensions are in mm unless stated.',780,25)
 para(88,y1+16,'Lift GA/reactions, actual travel, rail locations and equipment fit are not verified.',780,25,'#a44532')
 d.rounded_rectangle((950,1950,2540,2135),14,fill='#fff0e8',outline='#dfb6a3',width=2)
 text(977,1970,'COORDINATION ISSUE TO RESOLVE',26,'#a44532',True)
 para(977,2015,issue,1515,26,'#874d38',gap=7)
 text(60,2156,'4 Oct 2026  •  Current model references  •  Approved location/directions retained; no new Vastu change.',22,'#647b8b')
 text(60,2184,'Connection design reference: Hilti India — post-installed rebar. Reference does not validate this structure.',18,'#647b8b')
 im.save(O/filename,dpi=(200,200))

generate('RCC + AAC',[
 ('Existing P11–P12 beams','452 mm overall incl. 150 slab; downstand 302; width 230 mm remains provisional','DEPTH CONFIRMED'),
 ('Existing P12 / extension','Reuse P12; add RCC extension above terrace. Existing 450 × 230 footprint is a model reference.','VERIFY'),
 ('New RCC columns','3 proposed columns, C1/C2/C3: 230 × 230 visual sections; C1 interrupted at existing beam zones.','CONCEPT'),
 ('Shaft RCC beams / roof','Ring beams 230 W × 300 H; overhead roof slab 150 thick.','CONCEPT'),
 ('New balcony / landing','RCC slab 150 thick; preserve original cast balcony slabs.','CONCEPT'),
 ('RCC cantilever assembly','230 W × 450 downstand web + 150 slab zone = 600 overall; tops align with existing floor-level beams.','CONCEPT'),
 ('AAC enclosure','North/east/west: non-loadbearing AAC 200 + inner plaster 15. East doors 800 × 2100.','CONCEPT'),
 ('Door lintel / open guards','Lintel 200 W × 150 H; guard sections, fixings and compliance to be designed.','CONCEPT'),
], [
 'Survey/scan P12, house beams and reinforcement; verify concrete strength, existing loads and foundations.',
 'Engineer new-to-existing moment/shear transfer, reinforcement development and construction joints. Casting against old RCC alone does not establish continuity.',
 'Design cantilever/slab reinforcement and deflection. Eastern first-floor beam roots are unconfirmed; original slab is retained, not replaced.',
 'Specify concrete grade, steel grade, bars/stirrups, cover, anchorage, lap lengths, foundations, waterproofing and AAC restraints. No values selected yet.',
 'Resolve lift GA/reactions, pit/footing interface, south closure/fire enclosure and the inherited ground landing/car clash.',
], 'Only 5 mm nominal clearance reserve at the closest plastered columns. Construction tolerances and supplier fit may require a larger or revised frame.',
 'output/lift-rcc-aac-p12-option/rcc-aac-preview.png','villa1-rcc-lift-shaft-specifications.png')

STEEL_ROOF_ROWS=[]
if STEEL.get('cementBoardIndependentRoofRevision'):
 STEEL_ROOF_ROWS=[
  ('Primary columns','SHS150 × 150 × 6 candidate; terrace S1, S2/S3, P12 extension; S4 stops at terrace.','CANDIDATE'),
  ('Primary rings / bracing','RHS200 × 150 × 6 rings/B1; SHS60 × 60 × 4 bracing; adequacy/joints TBD.','CANDIDATE'),
  ('Landing / balcony','Uniform solid ground plinth +624 mm. Upper grating retained beneath waterproof walking covers; falls/loads/details TBD.','CONCEPT'),
  ('Exterior cladding','Nonstructural exterior-finished cement board on secondary frame. Thickness/fire/weather barrier/fixings TBD.','TBD'),
  ('Lift top / rail support','Dedicated horizontal beam on S2/S3, lift loads ONLY. Separate steel rail-bracket reservations; supplier GA/reactions TBD.','VENDOR'),
  ('Doors / hoisting','Separate steel door jamb/header substrates and top/hoisting anchorage reservations. NEVER fix lift equipment to boards/roof.','VENDOR'),
  ('Independent RHS roof','Separate column-mounted posts/brackets/purlins ABOVE lift beam. Roof dead/wind/uplift only; no lift loads.','TBD'),
  ('PUF / weathering','PUF falling NE:10% north +10% east provisional slopes. Panel/roof sizing, fire rating, Weathering and shared floor/roof riser to ground need hydraulic sizing.','TBD'),
  ('Connections / foundations','Base plates/anchors/welds and RCC interfaces are envelopes, not fabrication/drilling specs; combined column loads need design.','TBD'),
  ('Selected main steel',f'{MASS:.0f} kg / {MASS/1000:.2f} t candidate subtotal. EXCLUDES vendor top beam and added roof/cladding/rail/door/hoisting steel.','PARTIAL'),
 ]
generate('STEEL + GRATING',STEEL_ROOF_ROWS or [
 ('Lift columns','SHS 150 × 150 × 6; '+(('S1 terrace only; S2/S3, new S4 east corner and P12 upper extension. S4 stops at terrace; base-plate anchorage on continuous RCC plinth, all details TBD.' if EAST_CORNER else 'S1 terrace ONLY, S2/S3 and upper steel extension above P12. No lower S1 / S4.') if LOWER_REMOVED else 'S1 segments, S2/S3 and upper steel extension above reused P12. No S4.'),'CANDIDATE'),
 ('Rings / first-floor B1','RHS 200 × 150 × 6 — 200 vertical. B1 outer support relies on unverified canopy-post bearing zones.','CANDIDATE'),
 ('North / west bracing','SHS 60 × 60 × 4; diagonal cuts/joints and frame stability need design.','CANDIDATE'),
 ('Ground landing',('Uniform plinth aligned with west plinth/south deck, top +624 mm; ground grating/flush covers removed. Construction build-up/support TBD.' if SOLID_GROUND else 'Ground landing support/build-up to be designed.'),'CONCEPT'),
 ('Balcony arms / outriggers',('House-beam arms extend to north ring; lift-frame projecting arms removed. Section/thickness and joints TBD.' if EAST_CORNER else 'Section / thickness TBD. Current visual envelope 100 × 150; landing support/load path unverified.'),'TBD'),
 ('Edge / threshold rails','Section / thickness TBD; current visual envelope 80 × 100.','TBD'),
 ('Grating / guards / posts','Grating visual depth 40; bar/aperture/panel cuts, guard sections and actual post positions/footings TBD.','TBD'),
 ('Plates / bolts / anchors','300 × 300 × 20 base plates, 16 plate graphics and M20 bolt graphics are examples, not fabrication specs.','TBD'),
 ('Welds / lining / finish','Weld sizes, grades, connection details, corrosion protection, enclosure fire rating and transition gaps TBD.','TBD'),
 ('Selected main steel only',f'Approx. {MASS:.0f} kg / {MASS/1000:.2f} t. Excludes support/grating/guard steel, hardware, coatings, waste and unselected sections.','ESTIMATE'),
], [
 ('Design lower steel reactions directly into 452 mm overall RCC beams; terrace S1 bearing/continuity remains unresolved. Red brick carries no shaft loads.' if LOWER_REMOVED else 'Survey existing RCC; coordinate the confirmed 452 mm overall beam depth before issuing S1 lengths or RCC bearing/anchor details.'),
 'Obtain supplier GA/reactions, rail stations and lifting method; verify dedicated lift beam and combined column/foundation loads.',
 'Issue engineered connection drawings: plate/anchor/bolt schedules, weld details, steel grade, stock/cut lists and corrosion finish.',
 'Select grating by span/load/deflection; verify B1 post bearings, thresholds, guards and inherited parking access conflict.',
], ('Lower S1 is removed; proposed RCC connection envelopes are NOT designed joints. Assess beam torsion, shear/moment/uplift, anchors, frame stability and foundations before fabrication.' if LOWER_REMOVED else 'Existing house beams are owner-confirmed 452 mm overall deep, but this steel viewer still uses 300 mm placeholders. S1 segments, RCC joints and related take-off must be revised before fabrication.'),
 'output/lift-procurement-model/procurement-viewer-left-ledger.png','villa1-steel-lift-shaft-specifications.png')
print('Created two high-level specification images:',O)
