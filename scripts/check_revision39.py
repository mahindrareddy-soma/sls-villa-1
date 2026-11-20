from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/villa-002-model.json').read_text());old=json.loads((r/'revisions/39-before-master-dressing/villa-002-model.json').read_text())
new=[o for o in m['objects'] if o['name'].startswith('Master dressing ')]
assert len(new)==26,len(new)
assert [o for o in m['objects'] if o not in new]==old['objects'],'Existing geometry changed'
px,pz=m['buildingOrigin']
def named(n):return next(o for o in new if o['name']==n)
def edge(o,i,side):return o['p'][i]+side*o['s'][i]/2
n=named('Master dressing north cupboard body');s=named('Master dressing east beside bathroom cupboard body')
assert math.isclose(edge(n,2,-1)-edge(s,2,1),.6096)
for o in new:
 assert o['floor']==1
 if 'cupboard' in o['name']:
  if 'north' in o['name']:assert edge(o,2,-1)>=pz+3.0354-1e-8
  else:assert edge(o,2,1)<=pz+2.4258+1e-8
# Verify actual solid geometry and openings, including frames and pillars.
def overlap(a,b):return all(min(edge(a,i,1),edge(b,i,1))-max(edge(a,i,-1),edge(b,i,-1))>1e-6 for i in range(3))
for a in new:
 for b in old['objects']:
  if b['floor']==1 and 'p' in b and b['kind'] in ['structure','pillar','opening','furniture']:
   assert not overlap(a,b),(a['name'],b['name'])
assert math.isclose(edge(named('Master dressing makeup desktop'),1,1),4.62)
print('R39 passed: 609.6 mm clear aisle, contained fronts/pulls, no collisions with existing walls/pillars/openings/furniture; all prior geometry unchanged.')
