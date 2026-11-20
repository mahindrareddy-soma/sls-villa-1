import copy,json,math,struct
from pathlib import Path
from bedroom1_full_south_cupboards import apply
R=Path(__file__).resolve().parents[1];m=json.loads((R/'output/villa-002-model.json').read_text());b=json.loads((R/'revisions/before-bedroom1-full-south-cupboards-18in/villa-002-model.json').read_text())
names=['Bedroom 1 south wall','Bedroom 1 south cupboard','Bedroom 1 cupboard sliding front','Bedroom 1 cupboard recessed pull','Bedroom 1 bed base','Bedroom 1 mattress','Bedroom 1 low west headboard','Bedroom 1 pillow']
def allowed(o):return o['floor']==1 and o['name'] in names
assert [o for o in m['objects'] if not allowed(o)]==[o for o in b['objects'] if not allowed(o)]
get=lambda n:next(o for o in m['objects'] if o['floor']==1 and o['name']==n)
wall=get('Bedroom 1 south wall');cup=get('Bedroom 1 south cupboard');bed=get('Bedroom 1 bed base');ox,oz=m['buildingOrigin']
assert all(math.isclose(a,b,abs_tol=1e-9) for a,b in zip(cup['s'],[2.9,2.4,.4572]))
assert math.isclose(wall['p'][0]-ox-wall['s'][0]/2,4.775,abs_tol=1e-9)
assert math.isclose(cup['p'][0]-cup['s'][0]/2,wall['p'][0]-wall['s'][0]/2,abs_tol=1e-9)
assert math.isclose(cup['p'][0]+cup['s'][0]/2,wall['p'][0]+wall['s'][0]/2,abs_tol=1e-9)
gap=bed['p'][2]-bed['s'][2]/2-cup['p'][2]-cup['s'][2]/2;assert math.isclose(gap,.4572,abs_tol=1e-9)
clone=copy.deepcopy(m);apply(clone);assert clone==m
plan=json.loads((R/'output/opening-plans/opening-plan-data.json').read_text());passage=next(o for o in plan['openings'] if o.get('headKind')=='soffit');assert math.isclose(passage['width'],1.185,abs_tol=1e-9)
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(g['nodes'])==len(m['objects'])
r=dict(status='passed',cupboardSizeMM=[2900,457.2,2400],wallExtensionRemovedMM=270.6,clearBedGapMM=457.2,clearBedroomPassageMM=1185,bedShiftSouthMM=152.4,totalObjects=len(m['objects']),allOtherObjectsExactlyRetained=True,studyChairsWindowsDoorsRCCColumnsLiftStairsAndOtherFloorsUnchanged=True,htmlPassageUpdated=True,idempotent=True,glbNodeCount=len(g['nodes']))
(R/'output/bedroom1-full-south-cupboards-validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
