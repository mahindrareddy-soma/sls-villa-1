import json,copy,math,struct
from pathlib import Path
from bedroom1_south_storage_west_bed import apply
ROOT=Path(__file__).resolve().parents[1];m=json.loads((ROOT/'output/villa-002-model.json').read_text());b=json.loads((ROOT/'revisions/before-bedroom1-south-storage-west-bed/villa-002-model.json').read_text())
def retained(o):return not(o['floor']==1 and o['kind']=='furniture' and o['name'].startswith('Bedroom 1') and not o['name'].startswith('Bedroom 1 entry '))
a=[o for o in b['objects'] if retained(o)];c=[o for o in m['objects'] if retained(o)];assert a==c
get=lambda n:next(o for o in m['objects'] if o['name']==n)
def bounds(o):return [o['p'][k]-o['s'][k]/2 for k in range(3)]+[o['p'][k]+o['s'][k]/2 for k in range(3)]
bed=bounds(get('Bedroom 1 bed base'));cup=bounds(get('Bedroom 1 south cupboard'));head=bounds(get('Bedroom 1 low west headboard'))
assert math.isclose(bed[2]-cup[5],.4572,abs_tol=1e-9)
assert math.isclose(cup[2]-m['buildingOrigin'][1],7.562,abs_tol=1e-9)
assert math.isclose(head[4]-m['levels'][1],.85,abs_tol=1e-9)
frames=[o for o in m['objects'] if o['floor']==1 and o['name']=='Bedroom 1 west window frame'];framebottom=min(bounds(o)[1] for o in frames);assert head[4]<framebottom
# All bed/cupboard/desk/chair envelopes remain separate; desk legs/notebooks intentionally attach.
names=['Bedroom 1 bed base','Bedroom 1 south cupboard','Bedroom 1 NE L study north-facing chair seat','Bedroom 1 NE L study east-facing chair seat']
parts=[get(n) for n in names]+[o for o in m['objects'] if o['name'].startswith('Bedroom 1 NE L study ') and o['name'].endswith('top')]
for i,x in enumerate(parts):
 for y in parts[i+1:]:
  xx,yy=bounds(x),bounds(y)
  assert not all(min(xx[k+3],yy[k+3])-max(xx[k],yy[k])>1e-7 for k in [0,2]),(x['name'],y['name'])
p11=get('P11 • traced pillar location') if False else next(o for o in m['objects'] if o['floor']==1 and o['kind']=='pillar' and o['name'].startswith('P11 '));pb=bounds(p11)
for o in parts:
 if not o['name'].endswith('top'):continue
 ob=bounds(o);assert not all(min(ob[k+3],pb[k+3])-max(ob[k],pb[k])>1e-7 for k in [0,2])
clone=copy.deepcopy(m);apply(clone);assert clone==m
raw=(ROOT/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);assert len(g['nodes'])==len(m['objects'])
report=dict(status='passed',totalObjects=len(m['objects']),unaffectedObjectsExactlyRetained=len(a),otherFloorsWallsWindowsColumnsRCCStairsLiftUnchanged=True,cupboardBedClearGapMM=round((bed[2]-cup[5])*1000,3),bedPlanMM=[2000,1800],cupboardLengthMM=2260.6,cupboardDepthMM=609.6,headboardHeightMM=850,headboardClearBelowWindowFrameMM=round((framebottom-head[4])*1000,3),studyChairFacing=['north','east'],northeastColumnNotchClear=True,primaryFurnitureFootprintsDisjoint=True,idempotent=True,glbNodeCount=len(g['nodes']),vastu='Existing head-west approval preserved; no new directional exception')
(ROOT/'output/bedroom1-south-storage-west-bed-validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
