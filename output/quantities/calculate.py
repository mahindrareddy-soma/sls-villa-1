import json, math, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
m=json.loads((ROOT/'output/villa-002-model.json').read_text()); obs=m['objects']; SF=1/.09290304
labels=['Ground floor','First floor','Second floor','Terrace / headroom']
# Rectangle union avoids counting overlapping wall pieces or structure deductions twice.
def union(rs):
 xs=sorted(set(v for r in rs for v in r[:2])); area=0
 for a,b in zip(xs,xs[1:]):
  ys=sorted((r[2],r[3]) for r in rs if r[0]<(a+b)/2<r[1]); end=-1e99; total=0
  for lo,hi in ys:
   total+=max(0,hi-max(lo,end)); end=max(end,hi)
  area+=(b-a)*total
 return area
def rect(o,axis):
 i=axis; p=o['p'];s=o['s'];return [p[i]-s[i]/2,p[i]+s[i]/2,p[1]-s[1]/2,p[1]+s[1]/2]
def clip(a,b):
 r=[max(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3])]
 return r if r[1]>r[0] and r[3]>r[2] else None
xnames={'Rear wall','Entrance wall','Front glazed facade','Living south stair partition','Guest bedroom front wall','Pooja front lining','Rear bedroom entrance','Rear bathroom front','Bedroom 1 south wall','Toilet rear wall','Home theatre rear','R26 Sloped 4 inch panel roof closure'}
wallgroups=collections.defaultdict(list)
for o in obs:
 if o['floor']<0 or o['kind'] not in ['structure','terrace-wall'] or 'beam' in o['name'].lower():continue
 if 's' not in o:continue
 n=o['name'];rot=o.get('rot',0)
 if o['kind']=='terrace-wall':axis=2 if abs(math.sin(rot))>.5 else 0
 elif n.startswith('R26'):axis=2 if 'west panel' in n.lower() else 0
 else:axis=0 if n in xnames else 2
 # seg stores length in sx and thickness in sz regardless of world direction.
 q=dict(o)
 if abs(math.sin(rot))>.5:q['s']=[o['s'][2],o['s'][1],o['s'][0]]
 fixed=q['p'][2-axis];th=q['s'][2-axis]
 wallgroups[(o['floor'],n,axis,round(fixed,7),round(th,7))].append(q)
structure=[o for o in obs if o['kind'] in ['pillar','terrace-column','stair-beam'] or o['kind']=='structure' and 'beam' in o['name'].lower()]
rows=[]
for (f,n,axis,fixed,th),os in wallgroups.items():
 rs=[rect(o,axis) for o in os];cuts=[]
 for p in structure:
  if 's' not in p:continue
  j=2-axis
  if min(fixed+th/2,p['p'][j]+p['s'][j]/2)-max(fixed-th/2,p['p'][j]-p['s'][j]/2)<=1e-7:continue
  for r in rs:
   c=clip(r,rect(p,axis))
   if c:cuts.append(c)
 gross=union(rs);ded=union(cuts)
 category='External bathroom panels' if n.startswith('R26') else ('Terrace masonry' if f==3 else ('External walls' if n in ['Rear wall','Entrance wall','Front glazed facade','Left side wall','Right side wall','Lift entrance wall','West exterior south of stair bay','West exterior north of stair bay','West stair-back wall P06–P07','R43 West stair bay masonry'] else 'Internal walls'))
 rows.append(dict(floor=f,name=n,category=category,thickness=th,opening_net=gross,structure_deduction=ded,net=gross-ded))
# Upper west wall triangular/trapezoidal closure is a mesh, rather than rectangular wall pieces.
for o in obs:
 if o['kind']=='terrace-wall' and 'vertices' in o:
  pts=sorted(set((v[2],v[1]) for v in o['vertices']))
  # Polygon convex hull in elevation.
  def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  lo=[];up=[]
  for p in pts:
   while len(lo)>1 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
   lo.append(p)
  for p in reversed(pts):
   while len(up)>1 and cross(up[-2],up[-1],p)<=0:up.pop()
   up.append(p)
  poly=lo[:-1]+up[:-1];a=abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1])))/2
  # subtract overlapping columns by clipping convex polygon to each axis-aligned column.
  def pc(poly,idx,bound,greater):
   out=[]
   for p,q in zip(poly,poly[1:]+poly[:1]):
    ip=(p[idx]>=bound) if greater else (p[idx]<=bound);iq=(q[idx]>=bound) if greater else (q[idx]<=bound)
    if ip:out.append(p)
    if ip!=iq:
     t=(bound-p[idx])/(q[idx]-p[idx]);out.append(tuple(p[k]+t*(q[k]-p[k]) for k in range(2)))
   return out
  ded=0;xlo=min(v[0] for v in o['vertices']);xhi=max(v[0] for v in o['vertices'])
  for p in structure:
   if min(xhi,p['p'][0]+p['s'][0]/2)<=max(xlo,p['p'][0]-p['s'][0]/2)+1e-7:continue
   pp=poly[:];r=rect(p,2)
   for idx,b,g in [(0,r[0],True),(0,r[1],False),(1,r[2],True),(1,r[3],False)]:
    if pp:pp=pc(pp,idx,b,g)
   if pp:ded+=abs(sum(v[0]*w[1]-w[0]*v[1] for v,w in zip(pp,pp[1:]+pp[:1])))/2
  rows.append(dict(floor=3,name=o['name'],category='Terrace masonry',thickness=xhi-xlo,opening_net=a,structure_deduction=ded,net=a-ded))
# Pillar bay lengths: clear inner faces and centre-to-centre. East P10 is offset from facade.
pillars={p[0]:p[1:] for p in m['pillars']['layout']}
chains={'east':['P01','P04','P08','P10'],'south':['P01','P02','P03'],'west':['P03','P06','P07','P12']}
chs=[]
groups=m['chajjaRevision46']['groups']+[dict(m['diningChajjaRevision47'],windows=['Dining glass door + transom'])]
for i,g in enumerate(groups):
 side=g['side'];a,b=g['span'];proj=g['projection'];chain=chains[side];dim=0 if side=='south' else 1
 # Enclosing pillars around complete window interval; common continuous shades span intermediate pillar.
 start=g.get('start',a);end=g.get('end',b)
 left=max((pid for pid in chain if pillars[pid][dim]<=start),key=lambda pid:pillars[pid][dim])
 right=min((pid for pid in chain if pillars[pid][dim]>=end),key=lambda pid:pillars[pid][dim])
 p,q=pillars[left],pillars[right];cl=q[dim]-p[dim];clear=cl-(p[dim+2]+q[dim+2])/2
 chs.append(dict(id=f'C{i+1:02}',floor=g['floor'],side=side,name=' + '.join(g['windows']),length=b-a,projection=proj,actual=(b-a)*proj,modeled=(b-a)*(proj+.03),pillars=left+'–'+right,clear=clear,centre=cl,thickness=.2032,internal=clear*.2032,internal_centre=cl*.2032,height=g['undersideAtWall'],note=('Crosses lift zone: pillar strip interrupted by lift entrance/enclosure; conceptual allowance only.' if side=='east' and left=='P04' else ('P10 is inset from east wall; projected span, connection detail required.' if side=='east' and right=='P10' else ''))))
# Merge overlapping internal strips only when side, floor and elevation match.
# Current shade elevations all distinct in shared bays, so each strip is counted separately.
summary=[]
for f in range(4):
 rr=[r for r in rows if r['floor']==f];cc=[c for c in chs if c['floor']==f]
 summary.append(dict(floor=f,wall=sum(r['net'] for r in rr)*SF,opening_net=sum(r['opening_net'] for r in rr)*SF,columns=sum(r['structure_deduction'] for r in rr)*SF,chajja=sum(c['actual'] for c in cc)*SF,internal=sum(c['internal'] for c in cc)*SF,internal_centre=sum(c['internal_centre'] for c in cc)*SF,count=len(cc)))
result=dict(model_revision=m['revision'],walls=rows,chajjas=chs,summary=summary)
(ROOT/'output/quantities/takeoff-data.json').write_text(json.dumps(result,indent=2))
lines=['# Villa wall and chajja quantity takeoff — revision 48','', 'Units: square feet (SFT). 1 m² = 10.7639104 SFT. Model read directly; no design changes.','', '## Measurement basis','', '- Walls measured once in elevation, not both plaster/paint faces. Internal and external walls included. Doors, windows, vents and open entrances are already absent from the modeled wall pieces.', '- Report shows opening-net wall envelope, then deducts projected overlap of modeled RCC columns and beams to give wall-only area. No allowance for unmodeled lintels or beams. Wall junctions follow model dimensions; this is a model estimate, not a site-certified BOQ.', '- Ground-floor external bathroom/powder panels are included and identified separately. Wooden screens, glass lift enclosure, balcony glass, railings, slabs, paint overlays and compound/landscape walls excluded.', '- Terrace solid parapets and headroom included. Open terracotta screens are separate; their perforations are not treated as solid masonry.', '- Chajja actual area = length × projection outside wall. Model also includes 30 mm overlap into the wall; that overlap is excluded from external area to avoid double-counting the internal strip.', '- Internal strip = pillar clear-face span × 203.2 mm wall thickness. Centre-to-centre alternative also supplied. This is geometric strip area, not steel quantity, development length or structural approval.', '- Chajjas grouped by the floor of the window they serve. W2 stair shade is attached to first-floor window even though its elevation is above second-floor FFL.', '- Pillar strips are independent at each chajja height. Repeated bays at different heights are counted separately. East lift interruptions and offset P10 connections require detailing; lengths are indicative projected pillar bays.', '', '## Floor summary','', '| Floor | Walls after opening deductions | RCC overlap deduction | Wall-only SFT | Chajjas | External chajja SFT | Internal clear-span SFT | Internal centre-span SFT |','|---|---:|---:|---:|---:|---:|---:|---:|']
for s in summary:lines.append(f"| {labels[s['floor']]} | {s['opening_net']:.2f} | {s['columns']:.2f} | {s['wall']:.2f} | {s['count']} | {s['chajja']:.2f} | {s['internal']:.2f} | {s['internal_centre']:.2f} |")
lines.append('| **Total** | '+ ' | '.join(f"{sum(s[k] for s in summary):.2f}" for k in ['opening_net','columns','wall','count','chajja','internal','internal_centre'])+' |')
lines+=['','## Walls by location','','| Floor | Wall | Thickness mm | Opening-net SFT | RCC deduction SFT | Wall-only SFT |','|---|---|---:|---:|---:|---:|']
agg=collections.defaultdict(lambda:[0,0,0])
for r in rows:
 key=(r['floor'],r['name'],r['thickness']); v=agg[key]
 for j,k in enumerate(['opening_net','structure_deduction','net']):v[j]+=r[k]*SF
for (f,n,t),v in sorted(agg.items()):lines.append(f'| {labels[f]} | {n} | {t*1000:.1f} | '+ ' | '.join(f'{a:.2f}' for a in v)+' |')
lines+=['','## Chajja schedule','','Dimensions below are millimetres. Areas are SFT. Internal thickness is 203.2 mm throughout.','','| ID | Floor | Side / opening | Actual L × projection | External SFT | Pillars | Clear span | Internal SFT | Centre span | Centre-span internal SFT |','|---|---|---|---:|---:|---|---:|---:|---:|---:|']
for c in chs:lines.append(f"| {c['id']} | {labels[c['floor']]} | {c['side']} / {c['name']} | {c['length']*1000:.1f} × {c['projection']*1000:.0f} | {c['actual']*SF:.2f} | {c['pillars']} | {c['clear']*1000:.1f} | {c['internal']*SF:.2f} | {c['centre']*1000:.1f} | {c['internal_centre']*SF:.2f} |")
lines+=['','Connections needing confirmation:']+[f"- {c['id']}: {c['note']}" for c in chs if c['note']]
lines+=['','Chajja external areas are horizontal plan quantities. With the modeled 1:50 fall, true sloped top areas are about 0.02% greater. The complete modeled footprints including the 30 mm overlap total '+f"{sum(c['modeled'] for c in chs)*SF:.2f} SFT."]
# Screen envelope inferred from modeled horizontal webs / full vertical webs; exclude coping.
screen=collections.defaultdict(list)
for o in obs:
 if o['kind']=='terrace-screen' and 'terracotta ' in o['name']:screen[o['name'].split(' terracotta ')[0]].append(o)
lines+=['','## Terrace open terracotta screens (separate)','','These are gross panel areas, including their designed open cells. Not included in solid wall totals.','','| Screen | Gross panel SFT |','|---|---:|'];screen_total=0
for name,os in screen.items():
 length=max(o['s'][0] for o in os if 'horizontal' in o['name']);height=max(o['s'][1] for o in os if 'vertical' in o['name']);area=length*height*SF;screen_total+=area;lines.append(f'| {name} | {area:.2f} |')
lines.append(f'| **Total regular screen panels** | **{screen_total:.2f}** |');lines.append('\nSmall headroom entrance upper band/webs and copings excluded from regular screen panel total.')
(ROOT/'output/quantities/WALL-AND-CHAJJA-TAKEOFF.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(summary,indent=2));print('Wall objects',len(rows),'chajjas',len(chs),'screens',screen_total)
# Site walls are a separate quantity, not a building floor.
site=[]
for o in obs:
 if o['name']=='Plot boundary' or o['kind'] in ['boundary','exterior-edge'] and 'wall' in o['name'].lower():
  if 's' in o:site.append((o['name'],o['s'][0],o['s'][1],o['s'][0]*o['s'][1]*SF))
with (ROOT/'output/quantities/WALL-AND-CHAJJA-TAKEOFF.md').open('a') as out:
 out.write('\n## Site / compound walls (separate)\n\nSingle-face modeled wall lengths × heights; gate gaps absent, gate piers excluded. Not added to building-floor totals.\n\n| Wall | Length m | Height m | SFT |\n|---|---:|---:|---:|\n')
 for n,l,h,a in site:out.write(f'| {n} | {l:.4f} | {h:.4f} | {a:.2f} |\n')
 out.write(f'| **Total** | | | **{sum(s[3] for s in site):.2f}** |\n')
# Internal-strip and outside-shade arithmetic checked against every chajja mesh.
meshes=[o for o in obs if o['kind']=='chajja']
assert len(meshes)==len(chs)==23
for c,o in zip(chs,meshes):
 v=o['vertices'];dx=max(p[0] for p in v)-min(p[0] for p in v);dz=max(p[2] for p in v)-min(p[2] for p in v)
 assert abs(dx*dz-c['modeled'])<1e-8,(c['id'],dx*dz,c['modeled'])
assert all(r['net']>=0 and r['structure_deduction']<=r['opening_net'] for r in rows)
assert abs(union([[0,2,0,2],[1,3,1,3]])-7)<1e-9
print('Verified all 23 chajja mesh footprints; nonnegative wall areas; rectangle union arithmetic.')
