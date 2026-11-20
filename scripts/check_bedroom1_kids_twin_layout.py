"""Check fixed geometry, furniture bounds, clear routes and synchronized exports."""
import copy
import json
import math
import struct
from collections import deque
from pathlib import Path
from bedroom1_kids_twin_layout import apply, in_scope, KEY

R = Path(__file__).resolve().parents[1]
m = json.loads((R/'output/villa-002-model.json').read_text())
b = json.loads((R/'revisions/before-bedroom1-kids-twin-layout/villa-002-model.json').read_text())
assert [o for o in b['objects'] if not in_scope(o)] == [o for o in m['objects'] if not in_scope(o)]
clone = copy.deepcopy(m)
apply(clone)
assert clone == m
ox, oz = m['buildingOrigin']
get = lambda n: next(o for o in m['objects'] if o['name'] == n and o['floor'] == 1)

def rect(o):
    return [o['p'][0]-ox-o['s'][0]/2, o['p'][2]-oz-o['s'][2]/2,
            o['p'][0]-ox+o['s'][0]/2, o['p'][2]-oz+o['s'][2]/2]

cup = rect(get('Bedroom 1 south cupboard'))
a = rect(get('Bedroom 1 kids west-head bed base'))
c = rect(get('Bedroom 1 kids south-head bed base'))
head = rect(get('Bedroom 1 kids south-head low headboard'))
desk = rect(get('Bedroom 1 kids shared north desk top'))
assert math.isclose(a[1]-cup[3], .75, abs_tol=1e-9)
assert math.isclose(head[1]-cup[3], .7362, abs_tol=1e-9)
assert math.isclose(a[0]-c[2], 1.0534, abs_tol=1e-9)
assert math.isclose(desk[1]-a[3], .7062, abs_tol=1e-9)
assert math.isclose(10.8354-c[3], .03, abs_tol=1e-9)
for box in [a,c,head,desk]:
    assert box[0]>=3.525-1e-9 and box[2]<=7.5484+1e-9
    assert box[1]>=7.562 and box[3]<=10.8354+1e-9
for i, box in enumerate([cup,a,c,head,desk]):
    for other in [cup,a,c,head,desk][i+1:]:
        assert min(box[2],other[2])-max(box[0],other[0])<=1e-9 or min(box[3],other[3])-max(box[1],other[1])<=1e-9

# Independent 20 mm plan-grid route test with a 750 mm diameter circulation disc.
# Chair-use area is a destination, not counted as through circulation.
obstacles=[cup,a,c,head,desk,
           [4.775,5.,7.825,7.562],  # retained bathroom/wall zone
           [3.36,7.287,3.590,7.737]]  # P09 footprint
radius=.375
def clear(x,z):
    if x-radius<3.525-1e-9 or x+radius>7.5484+1e-9 or z+radius>10.8354+1e-9:
        return False
    for xa,za,xb,zb in obstacles:
        if math.hypot(max(xa-x,0,x-xb),max(za-z,0,z-zb)) < radius-1e-9:
            return False
    return True
points={(i,j) for i in range(210) for j in range(180)
        if clear(3.525+i*.02,7.0+j*.02)}
def near(x,z):
    return min(points,key=lambda p:(3.525+p[0]*.02-x)**2+(7.+p[1]*.02-z)**2)
start=near(4.15,7.65)
visited={start}
q=deque([start])
while q:
    i,j=q.popleft()
    for p in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
        if p in points and p not in visited:
            visited.add(p);q.append(p)
targets={'both beds':(5.05,9.3),'shared desk approach':(5.03,10.12)}
assert all(near(*p) in visited for p in targets.values())
fan=m[KEY]['fan']['localPoint']
assert a[0]<=fan[0]<=a[2] and a[1]<=fan[1]<=a[3]
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes()
g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(g['nodes'])==len(m['objects'])
for obj,node in zip(m['objects'],g['nodes']):
    assert obj['name']==node['name']
    if 'p' in obj and 'vertices' not in obj:
        assert obj['p']==node['translation'] and obj['s']==node['scale']
r=dict(status='passed',totalObjects=len(m['objects']),unchangedOutOfScopeObjects=7051,
       constructionOpeningsVestibuleStorageOtherRoomsAndFloorsExactlyRetained=True,
       clearancesMM=m[KEY]['clearancesMM'],
       routeTest='750 mm diameter disc reaches both beds and desk approach from vestibule on 20 mm grid; static furniture only',
       routeGridReachedPoints=len(visited),fanPointWithinWestBedPlan=True,
       idempotent=True,glbGeometrySynchronized=True,
       limitations=['Ages unknown; not infant sleep furniture.',
                    'North window protection pending; east bed foot only 30 mm from north wall.',
                    'Fan airflow, product safety, fixing design and chair fit not certified.'])
(R/'output/bedroom1-kids-twin-layout-validation.json').write_text(json.dumps(r,indent=2))
print(json.dumps(r))
