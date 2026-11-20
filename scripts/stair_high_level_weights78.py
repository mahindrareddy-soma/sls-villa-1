"""Grouped model takeoff: alternate landing, no CU or original landing."""
from pathlib import Path
import json,math,re,csv,html
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';m=json.loads((R/'output/villa-002-model.json').read_text());D=7850;rows=[]
def mass(o):
 if 'vertices' not in o:return math.prod(o['s'])*D
 v=o['vertices'];v=[[a[i]-v[0][i] for i in range(3)] for a in v];total=0
 for f in o['faces']:
  for j in range(1,len(f)-1):
   a,b,c=[v[k] for k in [f[0],f[j],f[j+1]]];total+=sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))/6
 return abs(total)*D
objs=[o for o in m['objects'] if o['kind']=='q01' and o.get('role') not in ['landing-frame','concrete'] and not o['name'].startswith('Q01 CU ')]
def row(item,sec,dims,qty,oo):
 w=sum(mass(o) for o in oo);rows.append(dict(item=item,section=sec,dimensions_mm=dims,quantity=qty,weight_each_kg=round(w/qty,3),total_weight_kg=round(w,3)))
groups={}
for o in objs:
 if re.search(r'\| wall [1-4] \| (?:125|100)',o['name']):groups.setdefault(o['name'].split(' | wall ')[0],[]).append(o)
for name,oo in groups.items():
 if name.endswith(('support 2','standoff 2')):continue
 qty=1
 if name.endswith(('support 1','standoff 1')):oo=oo+groups[name[:-1]+'2'];qty=2
 # reference centreline endpoints are computed per member, before combining duplicates.
 first=groups[name];a=[sum(v[i] for o in first for v in o['vertices'][:4])/16 for i in range(3)];b=[sum(v[i] for o in first for v in o['vertices'][4:])/16 for i in range(3)];L=math.dist(a,b);u=[(b[i]-a[i])/L for i in range(3)];proj=[sum((v[i]-a[i])*u[i] for i in range(3)) for o in first for v in o['vertices']];blank=(max(proj)-min(proj))*1000
 row(name.removeprefix('Q01 ').removesuffix(' 1'),'100 ×150 ×4 RHS' if first[0].get('tubeSection') else '125 ×125 ×6 SHS',f'{L*1000:.2f} centre-line / {blank:.2f} longest blank',qty,oo)
stair=m['groundStair']
for label,rises,g in [
 ('First tread frame',[1],stair['firstTreadGoingMetres']*1000),
 ('Lower tread frames 2–6',list(range(2,7)),stair['lowerGoingMetres']*1000),
 ('Upper tread frames',list(range(8,18)),stair['upperGoingMetres']*1000),
]:
 oo=[o for o in objs if o.get('role')=='tread-frame' and any(o['name'].startswith(f'Q01 Tread frame rise {r} RHS') for r in rises)]
 # R73 internal rails use the same rise prefix with different RHS wording.
 row(label,'20 ×40 ×3 RHS',f'1000 ×{g:g} ×20 overall; 2 ×920 middle rails per frame',len(rises),oo)
row('Alternate landing frame','20 ×40 ×3 RHS','914.4 ×2072 ×20 overall; 6 ×834.4 middle rails',1,[o for o in objs if o.get('role')=='landing-frame-alt' and not re.search(r'\| wall [1-4] \| (?:125|100)',o['name'])])
for flight in ['Lower','Upper']:
 pp=[p for p in m['stairSteelRevision67']['treadSupports'] if (p['rise']<7)==(flight=='Lower')];p=pp[0];h=p['heightAtCentre']*1000;delta=p['outerAcrossAlong'][1]*500*math.tan(math.radians(p['cutAngleDegrees']))
 row(f'{flight} tread-support pipes','100 ×150 ×4 RHS',f'{h+delta:.2f} long edge / {h-delta:.2f} short edge; bottom {p["cutAngleDegrees"]:.3f}°',len(pp),[o for o in objs if o.get('role')=='tread-support' and o['name'].startswith('Q01 '+flight+' tread')])

plate_groups={}
for p in m['stairSteelRevision67']['anchorGroups']:
 if p['name'].startswith('CU '):continue
 key=tuple(p['size']);plate_groups.setdefault(key,[]).append(p['name'])
for size,names in plate_groups.items():
 row(' / '.join(names),'steel plate',' ×'.join(f'{v*1000:g}' for v in size)+'; four Ø18 holes each',len(names),[o for o in objs if any(o['name'].startswith('Q01 '+name+' perforated plate') for name in names)])
 a,b,t=size;pw=(a*b-4*math.pi*.009**2)*t*D;rows[-1]['weight_each_kg']=round(pw,3);rows[-1]['total_weight_kg']=round(pw*len(names),3)
for item,match,dims in [('Anchor bolts','anchor M16 shank','M16 ×160 modeled shank'),('Anchor nuts','anchor M16 nut','M16; 13 high / 28 hexagon corners modeled'),('Anchor washers','anchor washer','Ø36 ×4 modeled')]:row(item,'provisional hardware',dims,20,[o for o in objs if match in o['name']])
with (O/'high-level-dimensions-weights.csv').open('w',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
# Aggregate equal connection types/member sections, and exclude all CU interfaces.
d=json.loads((O/'dimensions-and-joints.json').read_text());parts={p['id']:p for p in d['parts']};omit={i for i,p in parts.items() if 'CU upper-flight' in p['item']};jgroups={}
for j in d['joints']:
 if j['member_a'] in omit or j['member_b'] in omit:continue
 aa=parts[j['member_a']];bb=parts[j['member_b']];dims=' / '.join(sorted([aa['section'],bb['section']]))
 if aa['section']=='steel plate' or bb['section']=='steel plate':dims+='; '+(aa if aa['section']=='steel plate' else bb)['dimensions']
 key=(j['type'],dims);jgroups[key]=jgroups.get(key,0)+1
jr=[dict(joint_type=k[0],member_sizes=k[1],quantity=v,weight='Included in members/hardware above; weld metal not quantified') for k,v in jgroups.items()]
with (O/'grouped-joints.csv').open('w',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(jr[0]));wr.writeheader();wr.writerows(jr)
net=sum(r['total_weight_kg'] for r in rows);hardware=sum(r['total_weight_kg'] for r in rows if r['section']=='provisional hardware')
head=f'''Alternate landing only. Original landing frame/support stubs and CU post/base plate/four anchors/nuts/washers excluded. Drawing geometry is unchanged. Weight assumes steel density 7850 kg/m³, derived from actual modeled member volume, including mitres and pipe angle cuts. Plate weights use nominal rectangular areas minus four Ø18 holes, rather than tessellated display geometry. Real rounded tube corners and manufacturing tolerances will change weight. Hardware uses simplified solid models: nuts/washers lack bores and shanks lack threads, so hardware weights are approximate visualization values. No weld metal, coating, infill, guards or cutting waste included. Total tube/plate steel: {net-hardware:.2f} kg; modeled hardware: {hardware:.2f} kg; combined approximate total: {net:.2f} kg. Connections remain provisional.'''
def table(rr):
 keys=list(rr[0]);return '<table><tr>'+''.join('<th>'+html.escape(k.replace('_',' '))+'</th>' for k in keys)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in keys)+'</tr>' for r in rr)+'</table>'
page='<!doctype html><meta charset="utf-8"><title>High-level stair dimensions and weights</title><style>body{font:15px system-ui;margin:30px;color:#203646}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #cbd6dc;padding:9px;text-align:left}th{background:#eaf2f5}p{line-height:1.6;max-width:1100px}</style><h1>High-level dimensions and weights</h1><p>'+html.escape(head)+'</p><h2>Grouped materials</h2>'+table(rows)+'<h2>Grouped joint items</h2><p>Connections of the same type and member sizes are grouped into one line with quantity. Joint quantities count interfaces, not weld passes. Their parent steel/hardware mass is already counted above.</p>'+table(jr)
(O/'high-level-dimensions-weights.html').write_text(page)
text=['# High-level dimensions and weights','',head,'','| Item | Section | Dimensions (mm) | Qty | Each kg | Total kg |','|---|---|---|---:|---:|---:|']
for r in rows:text.append('| '+' | '.join(str(r[k]) for k in r)+' |')
text+=['','## Grouped joints','','| Joint type | Member sizes | Qty |','|---|---|---:|']
for r in jr:text.append(f'| {r["joint_type"]} | {r["member_sizes"]} | {r["quantity"]} |')
(O/'high-level-dimensions-weights.md').write_text('\n'.join(text)+'\n')
assert sum(r['quantity'] for r in rows if r['section']=='125 ×125 ×6 SHS')==(11 if m.get('stairP06AnchorFaceCorrection') else 10)
assert sum(j['quantity'] for j in jr)==(233 if m.get('stairP06AnchorFaceCorrection') else 232)
print(json.dumps(dict(total_kg=net,tubes_plates_kg=net-hardware,hardware_kg=hardware,rows=rows)))
