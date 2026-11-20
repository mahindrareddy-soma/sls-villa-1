"""Check requested 2 ft cupboard depth/bed gap and actual reduced aisle."""
import copy,json,math,struct
from pathlib import Path
from collections import deque
from bedroom1_two_foot_cupboards_bed_gap import apply,in_scope,KEY
R=Path(__file__).resolve().parents[1]
m=json.loads((R/'output/villa-002-model.json').read_text());b=json.loads((R/'revisions/before-bedroom1-two-foot-cupboards-bed-gap/villa-002-model.json').read_text())
assert len(m['objects'])==len(b['objects'])==7087
fixed=lambda model:[o for o in model['objects'] if not in_scope(o)]
assert fixed(m)==fixed(b)
clone=copy.deepcopy(m);apply(clone);assert clone==m
ox,oz=m['buildingOrigin'];get=lambda n:next(o for o in m['objects'] if o['floor']==1 and o['name']==n)
def rect(o):
 x,_,z=o['p'];w,_,d=o['s'];return [x-ox-w/2,z-oz-d/2,x-ox+w/2,z-oz+d/2]
cup=get('Bedroom 1 south cupboard');assert math.isclose(cup['s'][2],.6096,abs_tol=1e-9)
a=rect(get('Bedroom 1 corner NW south-head platform'));ah=rect(get('Bedroom 1 corner NW south-head headboard'))
c=rect(get('Bedroom 1 corner north west-head platform'));ch=rect(get('Bedroom 1 corner north west-head headboard'))
desk=rect(get('Bedroom 1 corner east study top'));cp=rect(cup)
for v,expected in [(a[0]-ch[2],.6096),(ah[1]-cp[3],.6038),(c[1]-cp[3],1.7438),(c[1]-desk[3],.02)]:assert math.isclose(v,expected,abs_tol=1e-9)
for name in ['Bedroom 1 cupboard sliding front','Bedroom 1 cupboard recessed pull']:
 for o in [o for o in m['objects'] if o['floor']==1 and o['name']==name]:assert rect(o)[3]<=cp[3]+1e-9
boxes=[a,ah,c,ch,desk,cp]
chairs=[rect(o) for o in m['objects'] if o['name'].startswith('Bedroom 1 corner chair ') and ('seat' in o['name'] or 'back' in o['name'])]
for i,r in enumerate(boxes):
 assert r[0]>=3.525-1e-9 and r[2]<=7.5484+1e-9 and r[1]>=7.562 and r[3]<=10.8354+1e-9
 for t in boxes[i+1:]+chairs:
  assert min(r[2],t[2])-max(r[0],t[0])<=1e-9 or min(r[3],t[3])-max(r[1],t[1])<=1e-9
# The NW cupboard aisle is 603.8 mm: test a 600 mm disc, never claim750 mm.
obstacles=boxes+chairs+[[4.775,5.,7.825,7.562],[3.36,7.287,3.590,7.737]]
radius=.3;points=set();x0,z0,step=3.525,7.0035,.01
for i in range(405):
 for j in range(385):
  x,z=x0+i*step,z0+j*step
  if x-radius<3.525 or x+radius>7.5484 or z+radius>10.8354:continue
  if all(math.hypot(max(xa-x,0,x-xb),max(za-z,0,z-zb))>=radius-1e-9 for xa,za,xb,zb in obstacles):points.add((i,j))
def near(x,z):return min(points,key=lambda p:(x0+p[0]*step-x)**2+(z0+p[1]*step-z)**2)
start=near(4.15,7.65);seen={start};q=deque([start])
while q:
 i,j=q.popleft()
 for t in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
  if t in points and t not in seen:seen.add(t);q.append(t)
for target in [(6.95,8.4735),(6.32,10.3),(5.2,9.5)]:assert near(*target) in seen
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(g['nodes'])==len(m['objects'])
for o,n in zip(m['objects'],g['nodes']):
 assert o['name']==n['name']
 if 'p' in o and 'vertices' not in o:assert o['p']==n['translation'] and o['s']==n['scale']
r=dict(status='passed',totalObjects=len(m['objects']),unchangedOutOfScopeObjects=len(fixed(m)),cupboardDepthMM=609.6,bedGapMM=609.6,clearancesMM=m[KEY]['clearancesMM'],studyShiftSouthMM=710,allConstructionOpeningsNWBedVestibuleStorageOtherRoomsFloorsExactlyRetained=True,noFurnitureOverlaps=True,idempotent=True,glbSynchronized=True,staticRouteCheck='600 mm disc reaches NW cupboard aisle, between-bed aisle and north bed approach on10 mm grid, displayed chair footprints included. No occupied-movement/accessibility certification.',limitations=['NW cupboard gap only603.8 mm (5.8 mm short of2ft).','Actual window/furniture/product details and occupied chair movements remain pending.'])
(R/'output/bedroom1-two-foot-cupboards-bed-gap-validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
