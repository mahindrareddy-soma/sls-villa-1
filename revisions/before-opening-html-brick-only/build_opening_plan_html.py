"""Build a self-contained, furniture-free opening plan; source model is read only."""
import json, hashlib, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
model_path=ROOT/'output/villa-002-model.json'
m=json.loads(model_path.read_text()); src=json.loads((ROOT/'output/pdf/masonry-setting-out-data.json').read_text())
assert src['sourceSHA256']==hashlib.sha256(model_path.read_bytes()).hexdigest(), 'Refresh current masonry extraction before building HTML'
ox,oz=m['buildingOrigin']; levels=m['levels']; ops=src['openings']
# Restore non-brick opening context for this complete architectural view only.
for g in m['fourSideGraniteOpenings']['openings']:
 if g['floor']==0 and g['name'].startswith('R26 '):
  axis=g['axis']; normal=2 if axis==0 else 0;p=g['p']; start=p[axis]-[ox,0,oz][axis]-g['width']/2
  ops.append(dict(floor=0,name=g['name'].split(' • ')[0],axis=axis,fixed=p[normal]-[ox,0,oz][normal],start=start,end=start+g['width'],width=g['width'],height=g['height'],sill=p[1]-g['height']/2-levels[0],head=p[1]+g['height']/2-levels[0],type='V',granite=True,host='panel',source='Non-brick bathroom / powder panel'))
def add(name,axis,fixed,start,width,height,sill,source):
 ops.append(dict(floor=0,name=name,axis=axis,fixed=fixed,start=start,end=start+width,width=width,height=height,sill=sill,head=sill+height,type='D',granite=False,host='panel',source=source))
j=sorted([o for o in m['objects'] if o['name']=='Pooja west double-door jamb'],key=lambda o:o['p'][2])
add('Pooja paired doors',2,j[0]['p'][0]-ox,j[0]['p'][2]-oz-.02,j[-1]['p'][2]-j[0]['p'][2]+.04,2.95,0,'Overall timber assembly envelope; non-brick partition')
j=next(o for o in m['objects'] if o['name']=='R26 Powder north panel east jamb')
add('Powder sliding door',0,j['p'][2]-oz,j['p'][0]+j['s'][0]/2-ox,.7,2.1,.024,'Nominal clear width; panel threshold +24 mm above house FFL')
columns=[]; panels=[]
for o in m['objects']:
 if o.get('kind') in ['pillar','pillar-marker'] and o.get('p'):
  columns.append(dict(floor=o['floor'],name=o['name'].split(' • ')[0],x=o['p'][0]-ox,z=o['p'][2]-oz,w=o['s'][0],d=o['s'][2],projection=o['kind']=='pillar-marker'))
 if o['floor']==0 and o.get('p') and ((o['name'].startswith('R26 ') and o['mat']=='panel26' and 'roof closure' not in o['name'].lower()) or o['name']=='Pooja front lining' or o['name'].startswith('Pooja south screen')):
  panels.append(dict(floor=0,name=o['name'],x=o['p'][0]-ox,z=o['p'][2]-oz,w=o['s'][0],d=o['s'][2]))
for f in range(4):
 for i,o in enumerate(sorted([q for q in ops if q['floor']==f],key=lambda o:(o['axis'],o['fixed'],o['start'],o['sill'])),1):o['key']=f'{f}-{i}';o['ref']=f'{i:02}'
data=dict(levels=levels,walls=src['walls'],openings=ops,columns=columns,panels=panels,sourceSHA256=src['sourceSHA256'])
html=Path(__file__).with_name('opening-plan-template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')))
out=ROOT/'output/opening-plans/Villa-Opening-Plans.html';out.write_text(html)
(ROOT/'output/opening-plans/opening-plan-data.json').write_text(json.dumps(data,indent=2))
print(out)
print({f:dict(walls=len([w for w in data['walls'] if w['floor']==f]),openings=len([o for o in ops if o['floor']==f]),columns=len([c for c in columns if c['floor']==f])) for f in range(4)})
