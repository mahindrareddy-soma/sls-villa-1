from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[1];m=json.loads((root/'output/villa-002-model.json').read_text());before=json.loads((root/'revisions/52-before-continuous-east-chajja/villa-002-model.json').read_text());r=m['chajjaRevision52'];px,pz=m['buildingOrigin']
old=set(r['removedSeparateShades']);new=[o for o in m['objects'] if o['name'].startswith('R52 ')];assert len(new)==1
assert not any(o['name'] in old for o in m['objects'])
assert [o for o in m['objects'] if not o['name'].startswith('R52 ')]==[o for o in before['objects'] if o['name'] not in old]
o=new[0];v=o['vertices'];vent=next(o for o in before['objects'] if o['name']=='R46 East chajja 03')
assert o['floor']==0 and o['kind']=='chajja'
assert math.isclose(v[0][1],vent['vertices'][0][1])
assert math.isclose(v[0][2]-pz,3.805) and math.isclose(v[1][2]-pz,11.022)
assert math.isclose(v[1][2]-v[0][2],7.217)
assert math.isclose((px-.0532)-v[2][0],.600)
assert all(math.isclose(v[i+4][1]-v[i][1],.075) for i in range(4))
assert math.isclose(v[0][1]-v[3][1],.012)
assert m['rooms']==before['rooms'] and m['levels']==before['levels']
print('PASS R52: one 7217 mm ground-east shade at former pooja shade height; 600 mm projection / 75 mm thick / 1:50 fall; three old shades removed, all remaining geometry preserved.')
