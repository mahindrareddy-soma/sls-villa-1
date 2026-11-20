from pathlib import Path
import json,math,struct
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());e=m['exteriorRevision26'];o=m['objects']
assert abs(e['bathroom']['clearSize'][1]-2.4384)<1e-8
assert abs(e['wallPanelThickness']-.1016)<1e-8
assert abs(e['powderRoom']['localZ'][1]+.1016-6.25)<1e-8
assert not any(x['name']=='Entrance step' or x['name']=='R25 Northeast access step' for x in o)
assert not any(x['name'].startswith('P13') for x in o)
for x in o:
 if x['name'].startswith('R25 ') and x.get('kind')=='exterior-deck' and 'poly' in x:assert x['y']==0 and x['h']==.624
 if x['name'].startswith('R25 West ') and x.get('kind')=='exterior-canopy':
  # All western roof members now north of southwest open-deck area.
  assert x['p'][2]>=m['buildingOrigin'][1]+2.4464-1e-8
stairs=[x for x in o if x['name']=='R26 Garden steps south of NE deck beside lift']
lift_e=m['buildingOrigin'][0]-1.524
assert len(stairs)==3
assert all(x['p'][0]+x['s'][0]/2<lift_e for x in stairs)
wall=[x for x in o if x['name']=='R26 East plot boundary low solid wall'];assert len(wall)==1
assert all(all(math.isfinite(v) for v in x.get('p',[])+x.get('s',[])) for x in o)
b=(r/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);assert len(g['nodes'])==len(o)
print('PASS: 8 ft bathroom, 4 inch panels, powder boundary, solid deck bases, obsolete steps removed, roof extent, lift stair clearance, east boundary and GLB export.')
