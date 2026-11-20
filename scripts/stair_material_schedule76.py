"""Measured material schedule for alternate landing, based on current model."""
from pathlib import Path
import json,re,math,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';m=json.loads((R/'output/villa-002-model.json').read_text());steel=m['stairSteelRevision67'];rows=[]
def add(section,item,qty,length=None,note='',centre=None):
 rows.append(dict(section=section,item=item,quantity=qty,cut_length_mm=round(length,2) if length is not None else '',centre_length_mm=round(centre,2) if centre is not None else '',total_length_m=round(qty*length/1000,6) if length is not None else '',notes=note))
groups={}
for o in m['objects']:
 if o['kind']=='q01' and o.get('role')!='landing-frame' and re.search(r'\| wall [1-4] \| (?:125|100)',o['name']):groups.setdefault(o['name'].split(' | wall ')[0],[]).append(o)
for name,objs in groups.items():
 assert len(objs)==4
 a=[sum(v[i] for o in objs for v in o['vertices'][:4])/16 for i in range(3)];b=[sum(v[i] for o in objs for v in o['vertices'][4:])/16 for i in range(3)];L=math.dist(a,b);u=[(b[i]-a[i])/L for i in range(3)];proj=[sum((v[i]-a[i])*u[i] for i in range(3)) for o in objs for v in o['vertices']]
 add('RHS 100 x150 x4 mm' if objs[0].get('tubeSection') else 'SHS 125 x125 x6 mm',name.removeprefix('Q01 '),1,(max(proj)-min(proj))*1000,'Geometric blank along member axis, before saw kerf or trimming; retain modeled mitre/sloped end cuts.',L*1000)
st=m['groundStair'];lf=m['stairLandingAlternativeRevision76'];w,d=lf['size']
for label,qty,length in [('All step perimeter width rails',32,1000),('First step perimeter depth rails',2,st['firstTreadGoingMetres']*1000),('Steps 2–6 perimeter depth rails',10,st['lowerGoingMetres']*1000),('Upper step perimeter depth rails',20,st['upperGoingMetres']*1000),('Step middle width rails: two per step',32,920),('Landing short perimeter rails',2,w*1000),('Landing long perimeter rails',2,d*1000),('Landing internal rails',6,lf['internalRailClearLength']*1000)]:
 add('RHS 20 x40 x3 mm',label,qty,length,'Perimeter lengths are outside long-point dimensions for mitred corners; middle rails fit between perimeter rails.')
for label,subset in [('Lower tread support pipes',[p for p in steel['treadSupports'] if p['rise']<7]),('Upper tread support pipes',[p for p in steel['treadSupports'] if p['rise']>7])]:
 p=subset[0];h=p['heightAtCentre']*1000;delta=75*math.tan(math.radians(p['cutAngleDegrees']))
 add('RHS 100 x150 x4 mm',label,len(subset),h+delta,f'Horizontal top, sloped bottom {p["cutAngleDegrees"]:.3f} deg; short edge {h-delta:.2f} mm; centre height {h:.2f} mm. 150 mm side along stringer.',h)
for p in steel['anchorGroups']:
 a,b,t=[round(v*1000,2) for v in p['size']];add(f'Plate {t:g} mm',p['name']+f': {a:g} x{b:g} mm',1,note='Illustrative plate, 4 nominal 18 mm holes; engineer to confirm plate and hole pattern.')
add('M16 anchor bolt', str(len(steel['anchorGroups']))+' groups, 4 per group',steel['anchorCount'],note='160 mm modeled shank; anchor system/embedment not specified.')
add('M16 nut','One modeled per anchor',steel['anchorCount'],note='Provisional; actual anchor kit may require additional hardware.')
add('Washer','36 mm outside diameter x4 mm modeled',24,note='Illustrative; hole and rated washer specification not detailed.')
with (O/'alternate-landing-materials.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
text=['# Stair material schedule — alternate 20 ×40 ×3 mm landing','',f'Based on model `{m["revision"]}`. Existing 50 ×100 mm landing frame and its two short support stubs are excluded. First tread extension included. All dimensions in mm unless stated.','', 'Landing 914.4 ×2072 mm; first step 1000 ×525.420 mm; steps 2–6 each 1000 ×318.156 mm; ten upper steps 1000 ×302 mm. Eighteen risers 181.6667 mm.','', 'This is a quantity takeoff from modeled geometry, not a fabrication or structural release. Steel grade is not specified. Mitres, bearing standoffs, weld prep, connections and anchor details need confirmation before cutting.','', '| Material / member | Qty | Model blank or outside length (mm) | Centre-line length (mm) |','|---|---:|---:|---:|']
for r in rows:text.append(f'| {r["section"]}: {r["item"]} | {r["quantity"]} | {r["cut_length_mm"] or "—"} | {r["centre_length_mm"] or "—"} |')
text+=['','Geometric blank lengths for main SHS include the modeled longest ends along each member axis; centre-line lengths show end reference positions. Perimeter frame rail dimensions are outside long points for mitred corners. Internal rails are clear lengths. No allowance for kerf, trimming, weld gaps or stock-end damage is included.','', '| Tube section | Piece count | Total modeled blank/rail length (m) | Example stock allowance |','|---|---:|---:|---|']
totals={}
for sec,stock in [('SHS 125 x125 x6 mm','3 ×6 m =18 m'),('RHS 20 x40 x3 mm','15 ×6 m =90 m'),('RHS 100 x150 x4 mm','One 3 m length, or one 6 m length if standard supply')]:
 rr=[r for r in rows if r['section']==sec];total=sum(r['total_length_m'] for r in rr);totals[sec]=total;text.append(f'| {sec} | {sum(r["quantity"] for r in rr)} | {total:.3f} | {stock} |')
text+=['','Stock examples are rounded planning allowances, not optimized cutting plans. Verify supplier stock lengths and final cutting layout before ordering.','', 'Tread-support long/short edge dimensions and bottom cut angles are given in the item rows above; top cuts horizontal.','', 'Alternative landing supports included: two 100 ×150 ×4 mm RHS lower stubs (lengths above) and two30mm SHS125 ×125 ×6 upper standoffs. Their size and bearing arrangement are indicative.','', 'Six provisional 12 mm plates: 250 ×250 (2), 220 ×260 (1), 200 ×240 (2), 210 ×260 (1). Total unperforated plate area 0.3328 m². Twenty-four modeled M16 anchors, nuts and washers. Bolt shank length 160 mm is illustrative, not confirmed embedment.','', 'Weld consumables, paint, infill/deck, guards/handrails, frame fasteners, delivery and spare hardware are not specified or quantified. Existing P06/P07, upper RC beam and plinth beams are reference supports, not new concrete material quantities.','', 'No design change is applied by this schedule. Existing traditional Vastu review and approved layout retained.']
(O/'alternate-landing-materials.md').write_text('\n'.join(text)+'\n');print(json.dumps(totals))
