"""Latest owner-steered room placement, fixed-geometry and export checks."""
import copy,json,math,struct
from collections import deque
from pathlib import Path
from bedroom1_nw_corner_beds_east_study import apply,in_scope,KEY
R=Path(__file__).resolve().parents[1]
m=json.loads((R/'output/villa-002-model.json').read_text())
b=json.loads((R/'revisions/before-bedroom1-nw-stepped-beds-east-study/villa-002-model.json').read_text())
fixed=lambda model:[o for o in model['objects'] if not in_scope(o)]
assert fixed(m)==fixed(b)
clone=copy.deepcopy(m);apply(clone);assert clone==m
ox,oz=m['buildingOrigin']
get=lambda n:next(o for o in m['objects'] if o['floor']==1 and o['name']==n)
def rect(o):
 x,_,z=o['p'];w,_,d=o['s'];return [x-ox-w/2,z-oz-d/2,x-ox+w/2,z-oz+d/2]
a=rect(get('Bedroom 1 corner NW south-head platform'))
ah=rect(get('Bedroom 1 corner NW south-head headboard'))
c=rect(get('Bedroom 1 corner north west-head platform'))
ch=rect(get('Bedroom 1 corner north west-head headboard'))
desk=rect(get('Bedroom 1 corner east study top'));cup=rect(get('Bedroom 1 south cupboard'))
assert math.isclose(ah[1]-cup[3],.7562,abs_tol=1e-9)
assert math.isclose(c[1]-cup[3],1.8962,abs_tol=1e-9)
assert math.isclose(c[0]-desk[2],.7634,abs_tol=1e-9)
assert math.isclose(a[3],c[3],abs_tol=1e-9)
assert math.isclose(ch[2],a[0],abs_tol=1e-9)
assert math.isclose(10.8354-c[3],.02,abs_tol=1e-9)
boxes=[a,ah,c,ch,desk,cup]
for i,r in enumerate(boxes):
 assert r[0]>=3.525-1e-9 and r[2]<=7.5484+1e-9
 assert r[1]>=7.562 and r[3]<=10.8354+1e-9
 for t in boxes[i+1:]:
  assert min(r[2],t[2])-max(r[0],t[0])<=1e-9 or min(r[3],t[3])-max(r[1],t[1])<=1e-9
chairs=[rect(o) for o in m['objects'] if o['name'].startswith('Bedroom 1 corner chair') and ('seat' in o['name'] or 'back' in o['name'])]
obstacles=boxes+chairs+[[4.775,5.,7.825,7.562],[3.36,7.287,3.590,7.737]]
radius=.375
points=set()
for i in range(210):
 for j in range(180):
  x,z=3.525+i*.02,7.+j*.02
  if x-radius<3.525 or x+radius>7.5484 or z+radius>10.8354:continue
  if all(math.hypot(max(xa-x,0,x-xb),max(za-z,0,z-zb))>=radius-1e-9 for xa,za,xb,zb in obstacles):points.add((i,j))
def near(x,z):return min(points,key=lambda p:(3.525+p[0]*.02-x)**2+(7.+p[1]*.02-z)**2)
start=near(4.15,7.65);seen={start};q=deque([start])
while q:
 i,j=q.popleft()
 for t in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
  if t in points and t not in seen:seen.add(t);q.append(t)
for target in [(6.2,9.25),(5.5,9.45),(4.9,9.4)]:assert near(*target) in seen
fan=m[KEY]['fan']['localPoint'];assert not any(r[0]<fan[0]<r[2] and r[1]<fan[1]<r[3] for r in [a,c])
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(g['nodes'])==len(m['objects'])
for obj,node in zip(m['objects'],g['nodes']):
 assert obj['name']==node['name']
 if 'p' in obj and 'vertices' not in obj:assert obj['p']==node['translation'] and obj['s']==node['scale']
r=dict(status='passed',totalObjects=len(m['objects']),unchangedOutOfScopeObjects=len(fixed(m)),allWallsOpeningsStorageOtherRoomsFloorsExactlyRetained=True,bedDirections=['NW:south','north:west'],northBedMovedToNorthWall=True,bedPlatformsMeetWithoutOverlap=True,clearancesMM=m[KEY]['clearancesMM'],idempotent=True,glbSynchronized=True,staticRouteCheck='750 mm disc on20 mm grid reaches bed approaches and study approach from vestibule; occupied chair use is not through circulation',reachableGridPoints=len(seen),fanOverCentralOpenFloor=True,limitations=['Window safeguards/escape/cordless coverings and joined-bed gap/fixing details pending.','Ages/product selection and actual fan airflow unknown.'])
(R/'output/bedroom1-nw-corner-beds-east-study-validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
