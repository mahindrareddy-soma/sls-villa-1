from pathlib import Path
import json,math
R=Path(__file__).resolve().parent.parent;old=json.loads((R/'revisions/revision-100-before-support-model/villa-002-model.json').read_text());new=json.loads((R/'output/villa-002-model.json').read_text());bx,bz=new['buildingOrigin']
def bounds(o):
 if 'vertices' in o:v=o['vertices']
 elif 'poly' in o:v=[[x,o['y'],z] for x,z in o['poly']]+[[x,o['y']+o['h'],z] for x,z in o['poly']]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c,s=math.cos(a),math.sin(a);v=[[x+u*c+t*s,y+vv,z-u*s+t*c] for u in [-w/2,w/2] for vv in [-h/2,h/2] for t in [-d/2,d/2]]
 return [min(p[i] for p in v) for i in range(3)]+[max(p[i] for p in v) for i in range(3)]
clear=[bx+6.075,.624,bz+11.437,bx+7.575,14.37,bz+13.217];clashes=[]
for o in new['objects']:
 if not o.get('liftAssembly100'):continue
 b=bounds(o);over=[min(b[i+3],clear[i+3])-max(b[i],clear[i]) for i in range(3)]
 if all(v>1e-7 for v in over):clashes.append([o['name'],[round(v*1000,3) for v in over]])
assert not clashes,clashes
for kind in ['furniture','stairs','parking-canopy']:
 a=[o for o in old['objects'] if o['kind']==kind];b=[o for o in new['objects'] if o['kind']==kind];assert a==b,kind
assert all(o['readyToOrder']==False for o in new['liftSupportProcurement100']['catalog'])
assert not any('S4' in o['name'] for o in new['objects'] if o.get('liftAssembly100'))
assert any(' B1 ' in o['name'] for o in new['objects'])
assert all(o['mat'] in new['materials'] for o in new['objects'])
report={'finishedClearReferenceMM':[1780,1500],'modeledAssemblyClearBoxIntersections':0,'unchangedGeometryKinds':['furniture','stairs','parking-canopy'],'newObjects':len(new['objects']),'manufacturerAndStructuralApproval':False}
(R/'output/lift-procurement-model/geometry-check.json').write_text(json.dumps(report,indent=2));print(report)
