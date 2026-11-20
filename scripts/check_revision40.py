from pathlib import Path
import json, copy, math
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/villa-002-model.json').read_text()); old=json.loads((r/'revisions/40-before-second-floor/villa-002-model.json').read_text())
for floor in [-1,0,1,3]:
 assert [o for o in m['objects'] if o['floor']==floor]==[o for o in old['objects'] if o['floor']==floor],f'Floor {floor} changed'
for kind in ['stairs','slab','pillar','lift']:
 assert [o for o in m['objects'] if o['floor']==2 and o['kind']==kind]==[o for o in old['objects'] if o['floor']==2 and o['kind']==kind],kind
for prefix in ['Theatre','Home theatre rear','Home theatre entrance','Sit-out room separation','R30 Lower west stair window']:
 assert [o for o in m['objects'] if o['floor']==2 and o['name'].startswith(prefix)]==[o for o in old['objects'] if o['floor']==2 and o['name'].startswith(prefix)],prefix
for source in m['objects']:
 if source['floor']==1 and source['name'].startswith(('Master ','Lounge 1 ')) and source['kind'] in ['furniture','structure']:
  target=copy.deepcopy(source);target['floor']=2;target['p'][1]+=3.15
  target['name']=target['name'].replace('Master ','Bedroom 2 ').replace('Lounge 1 ','Lounge 2 ')
  matches=[o for o in m['objects'] if o['floor']==2 and o['name']==target['name'] and all(math.isclose(a,b,abs_tol=1e-8) for a,b in zip(o['p'],target['p'])) and o['s']==target['s']]
  assert matches,source['name']
for prefix in ['Master south window','Master west window','Sit-out east window']:
 for source in [o for o in m['objects'] if o['floor']==1 and o['name'].startswith(prefix)]:
  assert any(o['floor']==2 and o['name']==source['name'] and o['s']==source['s'] and all(math.isclose(o['p'][i],source['p'][i]+(3.15 if i==1 else 0),abs_tol=1e-8) for i in range(3)) for o in m['objects']),prefix
assert not any(o['floor']==2 and o['name']=='Lounge / sit-out' for o in m['objects'])
assert not any(o['floor']==2 and o['name'].startswith('Bedroom 1 ') for o in m['objects'])
print('R40 passed: copied suite/lounge match at +3150 mm; theater interiors, stairs/columns/slabs/lift shaft, other floors and R30 window unchanged.')
