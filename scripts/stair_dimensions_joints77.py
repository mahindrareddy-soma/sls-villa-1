"""Individual member and connection schedules; no geometry changes."""
from pathlib import Path
import json,re,math,csv,html
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';m=json.loads((R/'output/villa-002-model.json').read_text());parts=[];joints=[];labels=[];lookup={};shs={}
def part(i,desc,sec,dims,source='',length=None):
 p=dict(id=i,item=desc,section=sec,dimensions=dims,quantity=1,source=source);parts.append(p)
 if source:lookup[source]=i+' · '+sec+' · '+dims
 return p
def joint(i,a,b,typ,detail):joints.append(dict(id=i,member_a=a,member_b=b,type=typ,quantity=1,detail=detail))
groups={}
for o in m['objects']:
 if o['kind']=='q01' and o.get('role')!='landing-frame' and re.search(r'\| wall [1-4] \| (?:125|100)',o['name']):groups.setdefault(o['name'].split(' | wall ')[0],[]).append(o)
for k,(name,objs) in enumerate(groups.items(),1):
 a=[sum(v[i] for o in objs for v in o['vertices'][:4])/16 for i in range(3)];b=[sum(v[i] for o in objs for v in o['vertices'][4:])/16 for i in range(3)];L=math.dist(a,b);u=[(b[i]-a[i])/L for i in range(3)];proj=[sum((v[i]-a[i])*u[i] for i in range(3)) for o in objs for v in o['vertices']]
 ident=f'S{k:02}';desc=name.removeprefix('Q01 ');part(ident,desc,'100 ×150 ×4 RHS' if objs[0].get('tubeSection') else '125 ×125 ×6 SHS',f'{(max(proj)-min(proj))*1000:.2f} long-point blank; {L*1000:.2f} centre line',name);shs[desc]=ident
 labels.append(dict(text=f'{ident} · {(max(proj)-min(proj))*1000:.1f} mm',position=[(a[0]+b[0])/2-m['buildingOrigin'][0]-3.425,(a[1]+b[1])/2-.6+.13,(a[2]+b[2])/2-m['buildingOrigin'][1]-3.695],variant='metric' if desc.startswith('Alternative') else 'both'))
for p in m['stairTreadFrameRevision71']['frames']:
 rise=p['rise'];surface=next(s for s in m['groundStair']['surfaces'] if s['rise']==rise);flight='L' if rise<7 else 'U';num=rise if rise<7 else rise-7;root=f'{flight}{num:02}';x0,x1=p['outerX'];z0,z1=p['outerZ'];going=(x1-x0)*1000
 rails=[('A','north perimeter',going),('B','south perimeter',going),('C','east perimeter',1000),('D','west perimeter',1000),('M1','middle width rail 1',920),('M2','middle width rail 2',920)]
 for suffix,desc,length in rails:part(root+'-'+suffix,root+' '+desc,'20 ×40 ×3 RHS',f'{length:.3f} length; 20 high ×40 wide',f'{root} {desc}')
 for i,(aa,bb) in enumerate([('A','C'),('A','D'),('B','C'),('B','D'),('M1','A'),('M1','B'),('M2','A'),('M2','B')],1):joint(root+f'-J{i}',root+'-'+aa,root+'-'+bb,'frame joint','Perimeter corner: mitred; middle rail: end to side. Weld size/preparation pending.')
 pipe=next(q for q in m['stairSteelRevision67']['treadSupports'] if q['rise']==rise);h=pipe['heightAtCentre']*1000;delta=75*math.tan(math.radians(pipe['cutAngleDegrees']));dim=f'Long edge {h+delta:.2f}; short edge {h-delta:.2f}; centre {h:.2f}; bottom cut {pipe["cutAngleDegrees"]:.3f}°'
 source='Q01 '+surface['mark']+' RHS support';part(root+'-P',root+' tread support','100 ×150 ×4 RHS',dim,source)
 for j,rail in enumerate(['M1','M2'],9):joint(root+f'-J{j}',root+'-P',root+'-'+rail,'support-to-frame','Two middle rails intersect pipe top; final fastening/weld detail pending.')
 joint(root+'-J11',root+'-P','S01' if rise<7 else shs['S2 upper sloping stringer'],'pipe-to-stringer',f'Sloped bottom {pipe["cutAngleDegrees"]:.3f}°; level top. Weld detail pending.')
 lookup['Q01 Tread frame rise '+str(rise)+' RHS']=root+f' · frame 1000 ×{going:.3f} ×20 mm; RHS20 ×40 ×3; four perimeter rails +two 920 mm middle rails'
 labels.append(dict(text=root+f' · 1000 ×{going:.2f}',position=[(x0+x1)/2-3.425,p['topGF']+.08,(z0+z1)/2-3.695],variant='both'))
lf=m['stairLandingAlternativeRevision76'];w,d=[v*1000 for v in lf['size']]
for suffix,desc,length in [('A','south perimeter',w),('B','north perimeter',w),('C','east perimeter',d),('D','west perimeter',d)]+[(f'M{i+1}',f'middle rail {i+1}',lf['internalRailClearLength']*1000) for i in range(6)]:part('LA-'+suffix,'Landing '+desc,'20 ×40 ×3 RHS',f'{length:.2f} length; 20 high ×40 wide')
for i,(a,b) in enumerate([('A','C'),('A','D'),('B','C'),('B','D')],1):joint(f'LA-J{i}',f'LA-{a}',f'LA-{b}','frame corner','Mitred corner; weld detail pending.')
for j in range(1,7):
 for side in ['C','D']:joint(f'LA-M{j}-{side}',f'LA-M{j}',f'LA-{side}','middle rail end','834.4 mm rail meets inside face of perimeter; weld detail pending.')
for desc,ident in shs.items():
 if not desc.startswith('Alternative'):continue
 upper='upper-branch' in desc;side='C' if desc.endswith('1') else 'D'
 joint(ident+'-BOTTOM',ident,shs['L2 upper 90-degree landing branch'] if upper else shs['L1 lower 90-degree landing branch'],'standoff bearing joint','Support footprint: see section in member row; connection pending.')
 joint(ident+'-TOP',ident,'LA-'+side,'standoff-to-frame','20 ×40 frame bears at support head; interface/fastening design pending.')
lookup['Q01 Alternative landing frame']='LA · 914.4 ×2072 ×20 overall; RHS20 ×40 ×3; perimeter 2 ×914.4 +2 ×2072'
lookup['Q01 Alternative landing internal level rail']='LA-M · six separate 834.4 mm rails; RHS20 ×40 ×3'
core=[('S1 lower sloping stringer','L1 lower 90-degree landing branch','shared mitre'),('S2 upper sloping stringer','L2 upper 90-degree landing branch','shared mitre'),('L1 lower 90-degree landing branch','LB P06-P07 landing iron beam','90 degree branch'),('L2 upper 90-degree landing branch','Upper landing raised-branch vertical link','upper branch/link'),('Upper landing raised-branch vertical link','LB P06-P07 landing iron beam','link/beam')]
if m.get('stairP06AnchorFaceCorrection'):
 core.append(('LB P06-P07 landing iron beam','LB P06-P07 landing iron beam P06 return','local return mitre; design pending'))
for i,(a,b,t) in enumerate(core,1):joint(f'CJ{i:02}',shs[a],shs[b],t,'SHS125 ×125 ×6 member ends; mitre and weld reinforcement pending.')
for k,(post,head,plate) in enumerate([('C1 steel post','S1 lower sloping stringer','C1 base anchor'),('CP central steel post','LB P06-P07 landing iron beam','CP base anchor')],1):
 joint(f'POST{k}-HEAD',shs[post],shs[head],'post head','Sloped for C1, level for CP; weld/bearing pending.')
 joint(f'POST{k}-BASE',shs[post],plate,'post base','Post-to-plate weld pending; anchor items listed separately.')
for k,p in enumerate(m['stairSteelRevision67']['anchorGroups'],1):
 size=' ×'.join(f'{a*1000:g}' for a in p['size']);ident=f'AP{k:02}';part(ident,p['name'],'steel plate',size+'; 4 nominal Ø18 holes','Q01 '+p['name'])
 for j in range(1,5):
  part(f'{ident}-B{j}',p['name']+f' anchor {j}','M16 anchor','160 modeled shank; specification provisional')
  part(f'{ident}-N{j}',p['name']+f' nut {j}','M16 nut','13 high; 28 across modeled hexagon corners; provisional')
  part(f'{ident}-W{j}',p['name']+f' washer {j}','steel washer','Ø36 ×4 thick modeled; hole/rating unspecified')
  joint(f'{ident}-J{j}',ident,f'{ident}-B{j}','bolted anchorage','Plate to concrete; anchor type/embedment/edge distances pending.')
 if p['name'].startswith(('P06','P07','A2')):
  head='S2 upper sloping stringer' if p['name'].startswith('A2') else 'LB P06-P07 landing iron beam P06 return' if p['name'].startswith('P06') and m.get('stairP06AnchorFaceCorrection') else 'LB P06-P07 landing iron beam'
  joint(ident+'-WELD',shs[head],ident,'member-to-anchor-plate','Eccentricity, weld and bearing detail pending.')
for plate in m['stairSteelRevision67']['anchorGroups']:
 lookup['Q01 '+plate['name']+' anchor M16']='M16 anchor · 160 mm modeled shank; provisional hardware'
 lookup['Q01 '+plate['name']+' anchor washer']='Washer · Ø36 ×4 mm modeled; provisional'
lookup['Q01 Landing large frame']='Original option · 914.4 ×2072 ×50 mm; RHS50 ×100 ×3; excluded from alternate schedule'
plate_ids={p['name']:f'AP{k:02}' for k,p in enumerate(m['stairSteelRevision67']['anchorGroups'],1)}
for j in joints:
 j['member_a']=plate_ids.get(j['member_a'],j['member_a']);j['member_b']=plate_ids.get(j['member_b'],j['member_b'])
assert all(j['member_a'] in {p['id'] for p in parts} and j['member_b'] in {p['id'] for p in parts} for j in joints)
data=dict(parts=parts,joints=joints,labels=labels,lookup=lookup,units='mm',scope='Alternate landing only; geometry unchanged; joints are connection interfaces, not weld passes.')
(O/'dimensions-and-joints.json').write_text(json.dumps(data,separators=(',',':')))
for name,rr in [('individual-members',parts),('separate-joints',joints)]:
 with (O/(name+'.csv')).open('w',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(rr[0]));wr.writeheader();wr.writerows(rr)
def table(rr,keys):
 return '<table><thead><tr>'+''.join('<th>'+html.escape(k.replace('_',' '))+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr data-step-dimensions="'+('true' if re.match(r'^[LU]\d{2}-',r['id']) and 'dimensions' in keys else 'false')+'">'+''.join('<td>'+html.escape(str(r.get(k,'')))+'</td>' for k in keys)+'</tr>' for r in rr)+'</tbody></table>'
page='''<!doctype html><meta charset="utf-8"><title>Stair member dimensions and separate joints</title><style>body{font:15px system-ui;color:#203646;margin:32px}table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:8px;border:1px solid #cad6dd;text-align:left}th{background:#eaf2f5;position:sticky;top:0}input[type="text"]{padding:10px;width:320px}label{display:block;margin:14px 0}input[type="checkbox"]{width:auto;margin-right:8px}tr.hide{display:none}</style><h1>Alternate landing: individual dimensions and joints</h1><p><a href="high-level-dimensions-weights.html">High-level dimensions & weights — no CU, alternate landing only</a></p><p>All dimensions mm. Each member and each joint is a separate item. Perimeter lengths are outside long points; SHS lists longest modeled blank and centre-line length. No kerf/weld allowance included. Geometry and previous stair design unchanged.</p><p>Connections, weld sizes and anchor details remain provisional. Joint counts are proposed interfaces, not weld passes or confirmed fastening specifications.</p><label><input id="stepDimensions" type="checkbox" checked>Show support-pipe and tread-frame dimensions</label><input type="text" id="filter" placeholder="Filter by item ID or name"><h2>Individual members</h2>'''+table(parts,['id','item','section','dimensions','quantity'])+'<h2>Separate joint items</h2>'+table(joints,['id','member_a','member_b','type','quantity','detail'])+'''<script>function filterDimensions(){const q=document.getElementById('filter').value.toLowerCase(),showSteps=document.getElementById('stepDimensions').checked;document.querySelectorAll('tbody tr').forEach(r=>r.classList.toggle('hide',!r.textContent.toLowerCase().includes(q)||(!showSteps&&r.dataset.stepDimensions==='true')));}document.getElementById('filter').oninput=filterDimensions;document.getElementById('stepDimensions').onchange=filterDimensions;filterDimensions();</script>'''
(O/'dimensions-and-joints.html').write_text(page)
print(json.dumps(dict(individualItems=len(parts),separateJoints=len(joints))))
