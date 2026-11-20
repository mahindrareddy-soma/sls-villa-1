"""Extend S4 into modeled ground bearing and close deck/plinth gap, isolated steel only."""
from pathlib import Path
import json,struct,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('s4PlinthDeckJoinRevision'):
 print('S4 plinth / deck join already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:]
bx,bz=D['buildingOrigin']
base=next(o for o in D['objects'] if o['floor']==0 and o.get('procurementCategory100')=='groundbase' and abs(o['p'][0]-(bx+4.625))<.001)
bottom=base['p'][1]-base['s'][1]/2
plinth=next(o for o in D['objects'] if 'RCC east pit wall to plinth' in o['name'])
joinX=plinth['p'][0]-plinth['s'][0]/2
for o,n in zip(D['objects'],g['nodes']):
 if o['floor']==0 and o['name'].startswith('S4 NEW EAST'):
  top=o['p'][1]+o['s'][1]/2;oldbottom=o['p'][1]-o['s'][1]/2
  added=oldbottom-bottom;o['p'][1]=(top+bottom)/2;o['s'][1]=top-bottom
  o['name']='S4 NEW EAST landing-corner pillar — extended into modeled plinth bearing'
  o['note']='Graphical extension to existing modeled bearing bottom +304 mm; embedment/anchorage, pedestal dimensions and footing are NOT designed. Do not interpret enclosed steel as an approved embedded-column detail.'
  n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o['name']=='R57 Joined north deck to lift':
  oldmin=min(v[0] for v in o['poly']);oldmax=max(v[0] for v in o['poly'])
  oldZ=[min(v[1] for v in o['poly']),max(v[1] for v in o['poly'])]
  factor=(joinX-oldmin)/(oldmax-oldmin)
  for v in o['poly']:
   if abs(v[0]-oldmax)<1e-8:v[0]=joinX
  n['scale']=[factor,1,1];n['translation']=[oldmin*(1-factor),0,0]
  o['name']='R57 Ground deck joined flush to lift plinth — depth retained'
  o['note']='150 mm plan gap closed to east outer face of modeled lift plinth. Original north/south edges, 624 mm deck thickness and +624 mm top retained. New-to-existing joint, support and waterproofing require design.'
  n['name']=o['name']
t=D['mainSteelTakeoff101'];row=t['rows'][0]
row['netCentrelineLengthM']+=added;row['approxNetMassKg']=row['netCentrelineLengthM']*row['approxKgPerM']
row['breakdown'][0].update(lengthM=row['netCentrelineLengthM'],netMassKg=row['approxNetMassKg'])
t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
D['s4PlinthDeckJoinRevision']={'S4ExtensionMM':round(added*1000),'S4BottomModelLevelMM':round(bottom*1000),
 'deckGapClosedMM':round((joinX-oldmax)*1000),'deckNorthSouthDepthMM':round((oldZ[1]-oldZ[0])*1000,1),
 'deckThicknessMM':624,'deckTopMM':624,'status':'Visual coordination only; column anchorage, bearing/pedestal/footing and deck joint/support not designed',
 'vastu':'Same approved northern deck/lift direction; no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')))
(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2))
with (O/'main-steel-takeoff.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'])
 for r in t['rows']:w.writerow([r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']])
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## S4 plinth / deck join\n'+json.dumps(D['s4PlinthDeckJoinRevision'],indent=2)+'\nCurrent selected-steel subtotal '+str(round(t['knownSectionsSubtotalKg'],2))+' kg supersedes earlier totals.\n')
print(json.dumps(D['s4PlinthDeckJoinRevision']))
