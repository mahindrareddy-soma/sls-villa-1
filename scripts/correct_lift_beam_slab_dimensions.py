"""Apply owner-confirmed existing beam/slab dimensions to isolated steel exports."""
from pathlib import Path
import json, struct
R=Path(__file__).resolve().parent.parent
O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
raw=(O/'lift-balcony-procurement.glb').read_bytes()
jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]); binary=raw[28+jl:]
assert len(D['objects'])==len(g['nodes'])
for o,n in zip(D['objects'],g['nodes']):
 if o['kind']=='existing-house-beam':
  top=o['p'][1]+o['s'][1]/2
  o['s'][1]=.452;o['p'][1]=top-.226
  o['name']='Existing P11–P12 RCC beam | 452 mm overall including 150 mm slab'
  o['note']='Owner-confirmed 452 mm overall depth: 150 mm slab and 302 mm downstand. Width 230 mm provisional; reinforcement and capacity unverified.'
  n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o['kind']=='slab' and 'poly' in o and abs(o['h']-.15)>1e-8:
  top=o['y']+o['h'];factor=.15/o['h']
  # Polygon mesh positions are baked in world coordinates; retain their top.
  n['scale']=[1,factor,1];n['translation']=[0,top*(1-factor),0]
  o['h']=.15;o['y']=top-.15
 if o.get('procurementCategory100')=='brick':
  lo=[.624,3.87,7.02][o['floor']];hi=[3.87,7.02,10.17][o['floor']]-.452
  o['p'][1]=(lo+hi)/2;o['s'][1]=hi-lo
  n.update(translation=o['p'],scale=o['s'])
 for k in ['note','procurementSpec100']:
  if isinstance(o.get(k),str):o[k]=o[k].replace('900 mm','452 mm overall including 150 mm slab')
if D.get('lowerS1RCCSupportRevision'):
 D['lowerS1RCCSupportRevision'].update(existingBeamDepthMM=452,existingSlabThicknessMM=150,beamDownstandBelowSlabMM=302)
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')))
p=O/'README.md';s=p.read_text().replace('900 mm','452 mm overall including 150 mm slab')
p.write_text(s+'\nOwner dimension correction: existing beam overall depth 452 mm = 150 mm slab + 302 mm downstand. Floor tops retained.\n' if 'Owner dimension correction:' not in s else s)
print('Corrected existing steel-context beams and balcony slabs; retained floor tops.')
