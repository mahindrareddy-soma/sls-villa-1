from pathlib import Path
import json,math,struct
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());old=json.loads((r/'revisions/30-before-open-stair-west/output/villa-002-model.json').read_text());objs=m['objects'];q=m['stairWestRevision30'];px,pz=m['buildingOrigin']
assert m['revision']=='30-open-stair-west'
assert not any(o['floor']==3 and o['name']=='Level slab with stair opening' and abs(o['s'][0]-1.15)<1e-8 for o in objs)
assert not any(o['name'].startswith('R28 Stairwell east guard replacement') for o in objs)
assert [o for o in objs if o['floor']<2]==[o for o in old['objects'] if o['floor']<2]
assert [o for o in objs if o['kind']=='stairs']==[o for o in old['objects'] if o['kind']=='stairs']
beam=next(o for o in objs if o['name']=='R28 P06-P07 terrace slab-level beam')
assert abs(beam['p'][1]+beam['s'][1]/2-10.17)<1e-9
for label,yy,floor in [('Lower',8.57,2),('Upper',11.17,3)]:
 o=next(o for o in objs if o['name'].startswith('R30 '+label+' west stair window •'))
 assert abs(o['p'][1]-o['s'][1]/2-yy)<1e-9
 assert abs(o['s'][1]-1.2)<1e-9 and abs(o['s'][2]-1.2)<1e-9
 assert abs(o['p'][2]-pz-4.846)<1e-9 and o['floor']==floor
 # Window midpoint must occupy a genuine opening in its enclosing masonry.
 for wall in objs:
  if wall['floor']!=floor or wall['mat']!='wall' or 'p' not in wall:continue
  if abs(wall.get('rot',0))>1e-9:continue
  assert not all(abs(wall['p'][i]-o['p'][i])<wall['s'][i]/2-1e-8 for i in range(3)),wall['name']
closure=next(o for o in objs if 'sloping roof closure' in o['name'])
for v in closure['vertices'][4:]:assert abs(v[1]-(10.17+4.2-.16*(v[2]-pz)-.12))<1e-8
assert not any(o['kind']=='terrace-screen' and 'p' in o and o['p'][0]-px>7.6 and 3.81<o['p'][2]-pz<5.88 for o in objs)
assert any(o['name']=='R28 Stairwell north enclosure extension solid base' for o in objs)
b=(r/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);assert len(g['nodes'])==len(objs)
assert m['terraceRevision28']['eastScreen']['vastuExceptionApproved']
print('PASS: slab removed; no suspended inset wall; P06-P07 beam at slab level; two genuine aligned window openings; solid sloping west closure; stairs and lower floors retained; GLB consistent.')
