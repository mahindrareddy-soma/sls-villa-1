"""Conditional P12-reuse coordination study, deliberately separate from main villa."""
from pathlib import Path
import json,copy,math,zipfile
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-p12-reuse-study';O.mkdir(exist_ok=True)
D=json.loads((R/'output/lift-shaft/lift-shaft-model.json').read_text());bx,bz=D['buildingOrigin'];old=D['objects'];objects=[]
for o in old:
 n=o['name']
 if 'S4' in n or 'S1' in n or 'Ring west' in n or 'Ring south' in n or 'Ring east' in n or 'West-plane X brace' in n:continue
 # Remove the former west-rear brace joint at S4's coordinate, not S3's joint.
 if 'J4' in n:
  x,z=(o['p'][0],o['p'][2]) if 'p' in o else (sum(p[0] for p in o['vertices'])/len(o['vertices']),sum(p[2] for p in o['vertices'])/len(o['vertices']))
  if abs(x-bx-7.725)<.10 and abs(z-bz-11.287)<.10:continue
 objects.append(copy.deepcopy(o))
 # Drawing-only jamb/header envelopes must not shrink the stated finished-clear box.
 if n.startswith(('R90 lift door jamb','R90 lift door header')):
  objects[-1]['p'][0]=bx+6.075-objects[-1]['s'][0]/2
  objects[-1]['note']='R95 illustrative frame aligned outside finished-clear plane. Actual supplier frame/track/rail fit not verified.'
def box(n,x,y,z,w,h,d,role,f=0,note='Conditional concept only; reactions, member and joint design required'):
 objects.append({'name':n,'p':[bx+x,y,bz+z],'s':[w,h,d],'rot':0,'role':role,'mat':role,'floor':f,'kind':'p12-reuse-study','note':note})
def seg(n,a,b,w,h,role,f):
 u=[b[i]-a[i] for i in range(3)];L=math.sqrt(sum(t*t for t in u));u=[t/L for t in u];v=[-u[2],0,u[0]];V=math.sqrt(sum(t*t for t in v));v=[t/V for t in v];q=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];vv=[]
 for p in [a,b]:
  for sv,sq in [(-1,-1),(1,-1),(1,1),(-1,1)]:vv.append([bx+p[0]+sv*w/2*v[0]+sq*h/2*q[0],p[1]+sv*w/2*v[1]+sq*h/2*q[1],bz+p[2]+sv*w/2*v[2]+sq*h/2*q[2]])
 objects.append({'name':n,'vertices':vv,'faces':[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'role':role,'mat':role,'floor':f,'kind':'p12-reuse-study','note':'Trial visual section; complete joint/load path not designed.'})
levels=[.624,3.87,7.02,10.17,14.67]
# R94: S1 sits on the RCC beam axis. Segment steel around, rather than through,
# each already-cast concrete beam. Pads/joints are reference envelopes only.
for f,y in enumerate(levels[:-1]):
 start=y if f==0 else y+.020
 end=levels[f+1]-.320 if f<3 else levels[f+1]
 box('R94 S1 segment on P11–P12 RCC beam line',5.925,(start+end)/2,11.022,.20,end-start,.20,'lift',f,'Segmented around existing RCC beams; no concrete cut. Transfer of axial/lateral/uplift forces and concentrated RCC beam loads must be engineered.')
 if f:
  box('J8 S1 upper bearing plate envelope / design TBD',5.925,y+.008,11.022,.25,.016,.21,'plates',f)
  box('J8 S1 upper bearing grout envelope / design TBD',5.925,y+.018,11.022,.25,.004,.21,'concrete',f)
  box('J8 S1 lower bearing plate envelope / design TBD',5.925,y-.308,11.022,.25,.016,.21,'plates',f-1)
  box('J8 S1 lower bearing grout envelope / design TBD',5.925,y-.318,11.022,.25,.004,.21,'concrete',f-1)
 else:
  box('J8 S1 ground seat on existing plinth/RCC / design TBD',5.925,.612,11.022,.25,.024,.21,'plates',0)
for f,y in enumerate(levels):
 floor=min(f,3)
 rear=11.022 if f==4 else 11.137
 box('P12 study: straight S3–P12 west beam',7.725,y-.15,(rear+13.367)/2,.15,.3,13.367-rear,'lift',floor)
 box('R94 S1–S2 east beam / RCC interface design TBD',5.925,y-.15,(rear+13.367)/2,.15,.3,13.367-rear,'lift',floor)
 if f==4:box('R94 TOP ONLY S1–P12 steel tie',6.825,y-.15,11.022,1.8,.3,.15,'lift',3)
 box('J7 P12 north-face connection plate envelope',7.725,y-.20,11.153,.25,.40,.016,'plates',floor)
 box('J7 P12 seat / stiffener envelope',7.725,y-.325,11.237,.25,.05,.20,'plates',floor)
 # Joint graphics do not assign an anchor diameter, count or embedment.
 for dy in [-.11,.11]:box('J7 anchor-location marker; sizes TBD',7.725,y-.20+dy,11.18,.03,.03,.04,'bolts',floor)
 if f<4:
  lo=y+.20;hi=levels[f+1]-.5
  seg('P12 study: west brace to engineered P12 joint A',(7.725,lo,11.137),(7.725,hi,13.367),.075,.075,'bracing',f)
  seg('P12 study: west brace to engineered P12 joint B',(7.725,hi,11.137),(7.725,lo,13.367),.075,.075,'bracing',f)
# Existing RCC P12 ends at terrace FFL. Upper support cannot disappear with S4.
box('P12 upper steel extension ON existing column; trial envelope',7.725,(10.17+14.67)/2,11.022,.20,4.5,.20,'lift',3,'Not a new ground column. Offset atop P12; cap plate, eccentricity, anchors and existing capacity must be designed.')
box('P12 terrace transition / cap envelope; dimensions TBD',7.6,10.18,11.022,.45,.02,.23,'plates',3,'Envelope matches modeled P12 top only. Not a designed plate or anchor layout.')
D.update(objects=objects,title='R94 S1 under RCC beam / P12 reuse study',sourceRevision='94-S1-under-existing-house-beam-NOT-APPLIED',S1Revision94={'localCentre':[5.925,11.022],'southMoveMM':265,'steelSouthTies':'none at ground/first/second/terrace; one top-only tie at14.670','existingRCCBeam':'retained as south connection at floor levels; structural role/capacity unverified','S1Segments':'terminate around RCC beams; J8 bearing/force-transfer envelopes, not engineered joints','vastuReview':'Uses existing approved house beam line; shaft clear space/direction unchanged. No new traditional exception identified.'},notes=['Main villa retains S4. This separate study removes S4 and reuses existing P12, subject to structural assessment.','S1 moved265 mm south to local Z11.022, under the existing P11–P12 RCC beam. Ground/first/second/terrace S1–P12 steel ties removed; top tie retained.','S1 is segmented around existing RCC beams, with reference J8 bearing interfaces. Extra point loads and axial/lateral/uplift force transfer require engineering; no RCC cutting is shown.','Straight S3–P12 beam fits within P12 plan width but is offset125 mm from its centre. Eccentricity and anchorage require calculation.','Existing P12 top is +10.170 m; a steel extension ON P12 is shown to support the +14.670 m overhead ring.','All trial steel and connection envelopes are uncalculated. No concrete drilling/cutting/strengthening is specified.'])
D['shaft']=dict(D['shaft'],status='R94 conditional reused study; main villa unchanged',columns='S1 segmented on existing RCC beam line, S2/S3 new; existing P12 plus upper steel extension; no S4',localSteelBounds=[5.825,10.922,7.825,13.467])
D['shaft'].update(outerFrameMM=[2545,2000],outerFrameDefinition='Steel support bounding envelope, not finished clear or exterior enclosure; excludes plates/cladding. S1 overlaps the existing house beam line.',supportEnvelopeIncludingP12MM=[2560,2000],northProjectionFromRCCBeamFaceMM=2330)
D['dimensionAuditRevision95']={'requiredFinishedClearMM':[1780,1500],'axes':'W north–south across east-facing entrance; D east–west','currentClearLocalBounds':[6.075,11.437,7.575,13.217],'bareMemberFaceGapMM':[2130,1600],'bareGapDefinition':'Typical member faces before linings/hardware: RCC beam north face to north-column south face; between east/west column inner faces. Not guaranteed clear throughout.', 'steelEnvelopeMM':[2545,2000],'includingP12EnvelopeMM':[2560,2000],'exteriorLiningEnvelopeMM':[2365,2085],'liningDefinition':'Illustrative lining panels only; excludes rear support projecting onto house and roof/plates. Not a final exterior size.','doorDrawingCorrectionMM':{'jamb':8,'header':14},'possibleCompactComparison':{'notApplied':True,'moveNorthPostsSouthMM':250,'clearLocalBounds':[6.075,11.187,7.575,12.967],'steelEnvelopeMM':[2295,2000],'includingP12EnvelopeMM':[2310,2000],'northProjectionFromRCCBeamFaceMM':2080,'doorCentreLocalZ':12.077,'assumption':'Retains arbitrary50 mm coordination space between clear rectangle and RCC/column faces. Supplier GA must approve; whole frame/door/lining/pit/access design must be coordinated.'},'structuralOrManufacturerApproval':False}
(O/'p12-reuse-model.json').write_text(json.dumps(D,separators=(',',':')))
t=(R/'output/lift-shaft/lift-shaft-viewer.html').read_text();a=t.rindex('\nconst D=')+len('\nconst D=');b=t.index(';const scene',a);t=t[:a]+json.dumps(D,separators=(',',':'))+t[b:]
t=t.replace('R93 · Existing RCC house beams','R94 · S1 under house beam').replace('Trial frame · not for fabrication','S1 under existing RCC beam<br>Top S1–P12 steel tie only · conditional study').replace("['S4',7.725,11.287],",'').replace("['S1',5.925,11.287]","['S1',5.925,11.022]").replace('Owner approved larger footprint / taller shaft; structural design pending.','Existing RCC beam / P12 capacity and J8 force-transfer joints unverified. Main model unchanged.')
t=t.replace('</aside>', '<p><b>Dimension audit:</b> 1780 × 1500 mm finished clear; steel supports 2545 × 2000 mm (2560 × 2000 including P12). Excludes plates and lining.</p><p><a href="shaft-dimension-audit.png" target="_blank">Measured plan / compact comparison</a> · <a href="dimension-audit.md" target="_blank">Audit notes</a></p></aside>')
(O/'p12-reuse-viewer.html').write_text(t)
font='/System/Library/Fonts/Supplemental/Arial.ttf';im=Image.new('RGB',(1450,1180),'#eef2f5');d=ImageDraw.Draw(im)
def text(x,y,s,n=24,c='#243442'):d.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
text(55,35,'R94 — S1 UNDER EXISTING RCC BEAM / P12 REUSE',31)
text(55,91,'Main villa retains S4 until structural review. This diagram is not a construction design.',22,'#b34435')
scale=190
def p(x,z):return (140+(x-5.7)*scale,730-(z-10.9)*scale)
def rect(b,c):d.rectangle((*p(b[0],b[3]),*p(b[2],b[1])),fill=c,outline='#526173',width=2)
rect([6.075,11.437,7.575,13.217],'#d9e9f0')
# Typical floor: existing RCC beam substitutes for the separate south steel tie.
rect([5.80,10.907,7.825,11.137],'#e66b1f')
for n,x,z in [('S1',5.925,11.022),('S2',5.925,13.367),('S3',7.725,13.367)]:
 rect([x-.1,z-.1,x+.1,z+.1],'#1f75b8');X,Y=p(x,z);text(X-48 if n=='S1' else X-16,Y+18 if n=='S1' else Y-50,n,21)
rect([7.375,10.907,7.825,11.137],'#e66b1f');X,Y=p(7.6,11.022);text(X-25,Y+30,'P12 RCC',22,'#c35f1c')
for a,b in [((5.925,13.367),(7.725,13.367)),((5.925,11.137),(5.925,13.367)),((7.725,11.137),(7.725,13.367))]:d.line([p(*a),p(*b)],fill='#1f75b8',width=15)
X,Y=p(6.4,11.022);text(X-50,Y+37,'Existing P11–P12 RCC beam',18,'#c35f1c')
X,Y=p(6.825,12.327);text(X-70,Y-22,'Finished clear',20);text(X-95,Y+12,'1780 W × 1500 D',20)
X,Y=p(7.725,12.1);text(X+24,Y-30,'Straight',21);text(X+24,Y,'S3–P12 beam',21)
# Former S4 dashed outline; no new column in proposed study.
X,Y=p(7.725,11.287);d.rectangle((X-19,Y-19,X+19,Y+19),outline='#b34435',width=3);d.line((X-19,Y-19,X+19,Y+19),fill='#b34435',width=3);text(X+35,Y-15,'S4 removed in study',20,'#b34435')
text(790,205,'Conditions for reusing P12',27)
for i,s in enumerate(['1. Check S1 concentrated loads on RCC beam.','2. Design J8 axial/lateral/uplift force transfer.','3. Verify P12 and existing RCC reinforcement.','4. Check footing / soil / foundation capacity.','5. Obtain supplier reactions and rail positions.','6. Design S3–P12 joints and bracing.','7. Design P12 upper extension and top tie.','8. Resolve pit / existing footing interface.']):text(790,260+i*48,s,21)
text(55,885,'Typical floors: no separate S1–P12 steel tie; existing RCC beam retained.',23)
text(55,931,'Top only: straight S1–P12 steel tie retained at +14.670 m.',23)
text(55,977,'S1 is segmented around RCC beams; bearing and force transfer are not engineered.',22,'#b34435')
text(55,1040,'No new footprint / direction introduced: previous Vastu approvals retained.',22)
text(55,1084,'Structural feasibility is unconfirmed; engineer approval is required before fabrication or modifying RCC.',22)
im.save(O/'p12-reuse-plan.png')
(O/'README.md').write_text('# Conditional P12 reuse study\n\n'+'\n\n'.join(D['notes'])+'\n\nReusing P12 can be investigated but is not confirmed structurally. Required checks include its as-built reinforcement/concrete/column loads and footing/soil capacity, lift reactions, eccentric beam/brace forces, and engineered steel-to-RCC connections. No drilling/anchor specification is provided. P12 cap and upper steel extension are conceptual. Main villa retains independent S4. Architectural footprint and clear references unchanged, so no new traditional Vastu directional exception identified; previous approved northern treatment retained. Traditional guidance is not scientific structural evidence.\n\nOwner confirms P11–P12 RCC beams are already cast at all floors. Those existing RCC members are retained in this study; no parallel steel house-face beam is added. Their visual230×300 mm section is unmeasured, not an as-built or reinforcement specification.\n\nReferences: [Hilti steel-to-concrete manuals](https://www.hilti.in/content/landing-page/local/technical-manual), [SCI steel/concrete connection guidance](https://www.steelconstruction.info/images/d/d6/SCI_P102.pdf). These do not validate this structure or any shown size.\n')
with (O/'README.md').open('a') as f:f.write('\nR95 measured steel support envelope:2545 W ×2000 D mm; including P12:2560 W ×2000 D mm. Required finished clear1780 ×1500 mm retained. See [dimension audit](dimension-audit.md) and [comparison plan](shaft-dimension-audit.png). Compact comparison is NOT applied.\n')
with zipfile.ZipFile(O/'p12-reuse-study.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in O.iterdir():
  if f.suffix!='.zip':z.write(f,f.name)
assert not any('S4' in o['name'] for o in objects)
print(json.dumps({'studyObjects':len(objects),'mainS4Unchanged':True,'output':str(O)}))
