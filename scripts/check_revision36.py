from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/bedroom-1-revision-36-proposal/villa-002-model.json').read_text());old=json.loads((r/'revisions/36-bedroom-proposal/before-model.json').read_text())
for f in [-1,0,2,3]:assert [o for o in m['objects'] if o['floor']==f]==[o for o in old['objects'] if o['floor']==f],f
v=m['bedroom1Revision36'];assert v['westWindow']['size']==[.9144,1.524]
assert math.isclose(v['cupboards']['frontX']-v['bed']['westEdge'],.4572)
assert math.isclose(v['bathroomNorthWall']['xInterval'][0]-(3.475+.115),.9144)
assert math.isclose(v['bed']['headboardSouthFace'],7.512+.05)
assert math.isclose(v['westWindow']['zInterval'][0]-v['cupboards']['zInterval'][1],.02)
assert v['cupboards']['depth']==.6096
objs=[o for o in m['objects'] if o['floor']==1 and 'p' in o]
def overlap(a,b,axes=(0,1,2)):
 return all(min(a['p'][i]+a['s'][i]/2,b['p'][i]+b['s'][i]/2)-max(a['p'][i]-a['s'][i]/2,b['p'][i]-b['s'][i]/2)>1e-6 for i in axes)
windows=[o for o in objs if o['name'].startswith('Bedroom 1') and o['mat']=='glass']
for w in windows:
 assert math.isclose(w['p'][1]-w['s'][1]/2,4.77)
 for solid in objs:
  if solid['kind'] in ['structure','pillar']:assert not overlap(w,solid),(w['name'],solid['name'])
main=[o for o in objs if o['name'] in ['Bedroom 1 bed base','Bedroom 1 west cupboard','Bedroom 1 north study desktop','Bedroom 1 west study desktop','Bedroom 1 north study chair seat','Bedroom 1 west study chair seat']]
assert len(main)==6
for i,a in enumerate(main):
 for b in main[i+1:]:
  if 'study' in a['name'] and 'study' in b['name'] and a['name'].split()[2]==b['name'].split()[2]:continue
  assert not overlap(a,b,(0,2)),(a['name'],b['name'])
assert m['terraceWallRevision35']==old['terraceWallRevision35']
print('R36 proposal passed: clear 3 ft passage, 1.5 ft cupboard aisle, window/column clearance, bed and study furniture separation, other floors unchanged.')
