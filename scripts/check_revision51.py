from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'output/villa-002-model.json').read_text());old=json.loads((root/'revisions/51-before-straight-lift-beam/villa-002-model.json').read_text());px,pz=m['buildingOrigin']
def changed(o):return o['kind']=='lift-beam' and 'west L03-P12 connecting beam' in o['name']
new=[o for o in m['objects'] if changed(o)];before=[o for o in old['objects'] if changed(o)]
assert len(new)==len(before)==5
for o,prior in zip(new,before):
 assert o['floor']==prior['floor'] and o['p'][1]==prior['p'][1]
 assert o['rot']==0 and 'quat' not in o
 assert math.isclose(o['p'][0]-px,7.710)
 assert math.isclose(o['p'][0]+o['s'][0]/2-px,7.825)
 assert math.isclose(o['p'][2]-o['s'][2]/2-pz,11.022)
 assert math.isclose(o['p'][2]+o['s'][2]/2-pz,12.316)
 assert o['p'][0]-o['s'][0]/2>=px+7.375 and o['p'][0]+o['s'][0]/2<=px+7.825+1e-8
assert [o for o in m['objects'] if not changed(o)]==[o for o in old['objects'] if not changed(o)]
assert m['rooms']==old['rooms'] and m['levels']==old['levels']
assert not any('balcony north rim beam' in o['name'] for o in m['objects'])
print('PASS R51: five L03-P12 beams straight on shared west edge; bearing falls within P12; all pillars and all other geometry preserved.')
