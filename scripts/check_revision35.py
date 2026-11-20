from pathlib import Path
import json, math, collections
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/villa-002-model.json').read_text());old=json.loads((r/'revisions/35-before-bedroom-1/villa-002-model.json').read_text())
x0,z0=m['buildingOrigin'];rev=m['bedroom1Revision35']
for f in [-1,0,2,3]:
 assert [o for o in m['objects'] if o['floor']==f]==[o for o in old['objects'] if o['floor']==f],f
assert rev['northWindow']['size']==[1.2192,1.524]
assert rev['westWindow']['size']==[.6096,1.524]
assert all(rev[k]['sill']==.9 for k in ['northWindow','westWindow'])
assert math.isclose(rev['entrance']['zInterval'][1],7.512-.225)
assert math.isclose(rev['entrance']['zInterval'][1]-rev['entrance']['zInterval'][0],2.75*.3048)
assert not any(o['floor']==1 and o['name'].startswith('W3') for o in m['objects'])
assert not any(o['floor']==1 and o['name']=='Bedroom 1 entrance' for o in m['objects'])
assert m['terraceFinishRevision34']==old['terraceFinishRevision34']
# New north/window openings must not intersect columns or solid masonry.
windows=[o for o in m['objects'] if o['floor']==1 and o['mat']=='glass' and o['name'].startswith('Bedroom 1')]
assert len(windows)==2
for w in windows:
 assert math.isclose(w['p'][1]-w['s'][1]/2,3.87+.9)
 for o in m['objects']:
  if o['floor']!=1 or o['kind'] not in ['structure','pillar'] or 'p' not in o:continue
  assert not all(min(w['p'][i]+w['s'][i]/2,o['p'][i]+o['s'][i]/2)-max(w['p'][i]-w['s'][i]/2,o['p'][i]-o['s'][i]/2)>1e-6 for i in range(3)),(w['name'],o['name'])
bed=next(o for o in m['objects'] if o['name']=='Bedroom 1 bed base')
cup=next(o for o in m['objects'] if o['name']=='Bedroom 1 south cupboard')
assert cup['p'][0]+cup['s'][0]/2 < bed['p'][0]-bed['s'][0]/2
assert math.isclose(cup['s'][2],.6096)
print('R35 passed: window sizes/sills and column clearance; P09 entry; accessible storage; other floors and Kota terrace unchanged.')
