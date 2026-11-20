"""Build a self-contained, furniture-free opening plan; source model is read only."""
import json, hashlib, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
model_path=ROOT/'output/villa-002-model.json'
m=json.loads(model_path.read_text()); src=json.loads((ROOT/'output/pdf/masonry-setting-out-data.json').read_text())
assert src['sourceSHA256']==hashlib.sha256(model_path.read_bytes()).hexdigest(), 'Refresh current masonry extraction before building HTML'
ox,oz=m['buildingOrigin']; levels=m['levels']; ops=src['openings']
# An unframed vestibule passage has no door object; recover its actual clear faces.
bath=m['bedroom1Revision37']['bathroomNorthWall']
p09=next(o for o in m['objects'] if o['floor']==1 and o['kind']=='pillar' and o['name'].startswith('P09 '))
passage_start=p09['p'][0]-ox+p09['s'][0]/2
passage_end=bath['xInterval'][0]
soffit=min(o['p'][1]-o['s'][1]/2 for o in m['objects'] if o['floor']==2 and o['kind']=='slab' and o.get('p') and o['p'][0]-o['s'][0]/2<=ox+passage_start<=o['p'][0]+o['s'][0]/2 and o['p'][2]-o['s'][2]/2<=oz+bath['z']<=o['p'][2]+o['s'][2]/2)
ops.append(dict(floor=1,name='Bedroom 1 open passage beside bathroom',axis=0,fixed=bath['z'],start=passage_start,end=passage_end,width=passage_end-passage_start,height=soffit-levels[1],sill=0,head=soffit-levels[1],headKind='soffit',type='O',granite=False,host='--',source='Open passage from vestibule into Bedroom 1; clear from P09 west face to bathroom-wall end. Head is the modeled slab soffit; no separate lintel or door assembly is modeled.'))
for o in ops:
 if o['floor']==1 and o['name']=='Bedroom 1 entry':o['name']='Bedroom 1 vestibule entrance door'
 if o['floor']==1 and o['name']=='Bathroom door' and o['axis']==2:o['name']='Bedroom 1 bathroom door'
# Follow the brick-only extraction: omit non-brick partitions and their own assemblies.
# Merge adjoining subassemblies sharing an uninterrupted aperture and level interval.
merged=[]
for o in sorted(ops,key=lambda o:(o['floor'],o['axis'],round(o['fixed'],5),round(o['sill'],5),round(o['head'],5),o['start'])):
 o=dict(o)
 prev=next((q for q in reversed(merged) if q['floor']==o['floor'] and q['axis']==o['axis']
  and abs(q['fixed']-o['fixed'])<1e-5 and abs(q['sill']-o['sill'])<1e-5
  and abs(q['head']-o['head'])<1e-5 and abs(q['end']-o['start'])<1e-5),None)
 if prev:
  prev.setdefault('components',[dict(prev)])
  prev['components'].append(dict(o));prev['end']=o['end'];prev['width']=prev['end']-prev['start']
  prev['name']='Dining continuous glazed opening + door' if prev['floor']==0 and any('Dining' in q['name'] for q in prev['components']) else 'Continuous opening'
  prev['type']='G';prev['granite']=False
  prev['source']='Single uninterrupted aperture; includes fixed glazing and 1400 mm door with transom. Door head 2100 mm; overall opening head 2970 mm. Internal frame divisions are not separate wall openings.'
 else:merged.append(o)
ops=merged
columns=[]; panels=[]
for o in m['objects']:
 if o.get('kind') in ['pillar','pillar-marker'] and o.get('p'):
  columns.append(dict(floor=o['floor'],name=o['name'].split(' • ')[0],x=o['p'][0]-ox,z=o['p'][2]-oz,w=o['s'][0],d=o['s'][2],projection=o['kind']=='pillar-marker'))
for f in range(4):
 for i,o in enumerate(sorted([q for q in ops if q['floor']==f],key=lambda o:(o['axis'],o['fixed'],o['start'],o['sill'])),1):o['key']=f'{f}-{i}';o['ref']=f'{i:02}'
ops.sort(key=lambda o:(o['floor'],int(o['ref'])))
data=dict(levels=levels,walls=src['walls'],openings=ops,columns=columns,panels=panels,sourceSHA256=src['sourceSHA256'])
html=Path(__file__).with_name('opening-plan-template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')))
out=ROOT/'output/opening-plans/Villa-Opening-Plans.html';out.write_text(html)
(ROOT/'output/opening-plans/opening-plan-data.json').write_text(json.dumps(data,indent=2))
print(out)
print({f:dict(walls=len([w for w in data['walls'] if w['floor']==f]),openings=len([o for o in ops if o['floor']==f]),columns=len([c for c in columns if c['floor']==f])) for f in range(4)})
