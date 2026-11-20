from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1];old=json.loads((r/'revisions/57-before-north-deck/villa-002-model.json').read_text());m=json.loads((r/'output/villa-002-model.json').read_text())
modified={'R49 Ground lift external landing','R26 Solid main entrance landing','R26 Main entrance steps outside deck','R49 Lift threshold','R49 Lift indicative cabin floor','R49 Ground lift east access step'}
f=lambda o:o['name'] not in modified and not o['name'].startswith('R57 ')
assert list(filter(f,old['objects']))==list(filter(f,m['objects']))
d=m['northDeckRevision57'];assert d['deckTop']==.624
for o in m['objects']:
 if o['name']=='R49 Ground lift external landing' or o['floor']==0 and o['name'] in ['R49 Lift threshold','R49 Lift indicative cabin floor']:
  assert abs(o['p'][1]+o['s'][1]/2-.624)<1e-8
 if o['name'].startswith('R57 North access grill') and 'p' in o:
  # No post or bar projects into the main-step clear X interval.
  if o['name'].endswith('post') or o['name'].endswith('vertical'):assert o['p'][0]-o['s'][0]/2>=d['grillSiteX'][0]-1e-8
assert not any(o['name']=='R49 Ground lift east access step' for o in m['objects'])
assert m['northParkingRevision27']['bays']==old['northParkingRevision27']['bays']
# Deck/rail front stops before any existing car geometry reaches this X interval.
rail_n=d['grillNorthEdgeSiteZ']+.020
for o in m['objects']:
 if o['kind']=='parking-vehicle' and 'p' in o:
  rot=o.get('rot',0);hx=(abs(math.cos(rot))*o['s'][0]+abs(math.sin(rot))*o['s'][2])/2;hz=(abs(math.sin(rot))*o['s'][0]+abs(math.cos(rot))*o['s'][2])/2
  if o['p'][0]+hx>d['grillSiteX'][0] and o['p'][0]-hx<d['grillSiteX'][1]:assert o['p'][2]-hz>rail_n
print('PASS: joined +624 mm level; clear main-step opening; car clearance; all other geometry and parking unchanged.')
