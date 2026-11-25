#!/usr/bin/env python3
"""Read frozen survey; derive an explicitly provisional mapping, residuals and SVG/HTML.
No architectural model inputs or writes. Python standard library + rsvg-convert for PNG.
"""
import json, hashlib, math, html, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/structural-survey-2026-11-25'
raw_bytes=(OUT/'survey-data.json').read_bytes()
s=json.loads(raw_bytes)
assert hashlib.sha256((OUT/'survey-brief.txt').read_bytes()).hexdigest()==s['source_sha256']
C={}; B={}; checks=[]
w=s['beam']['width_mm']
def size(i,axis): return s['columns'][i][axis+'_mm']
def dist(a,b): return next(r['mm'] for r in s['clear_distances'] if {r['from'],r['to']}=={a,b})
def rect(x,y,dx,dy): return [[round(x,5),round(y,5)],[round(x+dx,5),round(y,5)],[round(x+dx,5),round(y+dy,5)],[round(x,5),round(y+dy,5)]]
def column(i,x,y,basis):
    dx,dy=size(i,'ew'),size(i,'ns')
    C[i]={'x_east_mm':x,'y_south_mm':y,'width_mm':dx,'height_mm':dy,'polygon':rect(x,y,dx,dy),'placement_basis':basis,'status':'provisional'}
def edge(i,k):
    c=C[i]; return {'e':c['x_east_mm'],'w':c['x_east_mm']+c['width_mm'],'s':c['y_south_mm'],'n':c['y_south_mm']+c['height_mm']}[k]
column('P1',0,0,'Origin; east and south faces at datum.')
column('P2',edge('P1','w')+dist('P1','P2'),0,'South chain; B1 south face.')
column('P3',edge('P2','w')+dist('P2','P3'),0,'South chain; B1 south face.')
W=edge('P3','w')
column('P4',0,edge('P1','n')+dist('P1','P4'),'East chain; B2 east face.')
column('P8',0,edge('P4','n')+dist('P4','P8'),'East chain; B2 east face.')
column('P10',s['offsets']['P10_east_face_from_NE_mm'],edge('P8','n')+dist('P8','P10'),'East projected clear chain; measured 340 mm inset.')
H=edge('P10','n')
column('P11',edge('P10','w')+dist('P10','P11'),H-size('P11','ns'),'North chain anchored at P10; B4 north face.')
column('P6',W-size('P6','ew'),edge('P3','n')+dist('P6','P3'),'West chain from P3; B3 west face.')
column('P7',W-size('P7','ew'),edge('P6','n')+dist('P7','P6'),'West chain; B3 west face.')
column('P12',W-size('P12','ew'),edge('P7','n')+dist('P12','P7'),'West chain; retains closure conflict against B4.')
column('P5',edge('P4','w')+dist('P4','P5'),edge('P4','s'),'P4–P5 clear; B5 south at P4 and full P5 depth.')
column('P9',edge('P8','w')+dist('P8','P9'),edge('P5','n')+dist('P5','P9'),'P8–P9 west clear and P5–P9 north clear; not snapped to B6/B7.')
def beam(i,x,y,dx,dy,basis):
    B[i]={'x_east_mm':x,'y_south_mm':y,'ew_extent_mm':dx,'ns_extent_mm':dy,'width_mm':w,'total_depth_mm':s['beam']['total_depth_mm'],'polygon':rect(x,y,dx,dy),'placement_basis':basis,'status':'provisional'}
beam('B1',0,0,W,w,'South faces P1/P2/P3.')
beam('B2',0,0,w,H,'East faces P1/P4/P8; ends at NE reference from east chain.')
beam('B3',W-w,0,w,edge('P12','n'),'West faces P3/P6/P7/P12.')
beam('B4',0,H-w,W,w,'North faces P10/P11; P12 conflict retained. Extent to B3 does not assert rectangular closure.')
beam('B5',0,edge('P4','s'),W,w,'South P4; entire P5 depth; north-face P6 constraint fails.')
beam('B6',edge('P5','w')-w,edge('P5','s'),w,H-edge('P5','s'),'West face P5; P9/P11 constraints unresolved. No south extension.')
beam('B7',0,edge('P8','s'),W,w,'South face P8; full connection to B3; P9 centering fails.')
y8=(edge('P7','s')+edge('P7','n')-w)/2
beam('B8',B['B6']['x_east_mm'],y8,W-B['B6']['x_east_mm'],w,'Centered on P7: 6.35 mm overhang each side; joins full B3 and B6 widths.')
beam('B9',edge('P5','e')-w,0,w,edge('P4','s')+w,'West face at P5 east face: zero area overlap. Joins B1 and B5.')
beam('B10',0,s['offsets']['B10_south_from_B1_south_mm'],edge('P5','e'),w,'South face fixed 1727.2 from B1 outer south; joins B2/B9.')
x11=W-s['offsets']['B11_west_from_B3_west_towards_east_mm']
beam('B11',x11-w,y8,w,edge('P8','s')+w-y8,'West face 2794 east of B3 outer west; joins B8/B7.')
def check(name,actual,target,category):
    delta=actual-target
    checks.append({'constraint':name,'category':category,'actual_mm':round(actual,5),'required_mm':round(target,5),'difference_mm':round(delta,5),'difference_in':round(delta/25.4,7),'passed':abs(delta)<0.00001})
for r in s['clear_distances']:
    a,b,d=r['from'],r['to'],r['direction']
    actual={'west':lambda:edge(b,'e')-edge(a,'w'),'north':lambda:edge(b,'s')-edge(a,'n'),'south':lambda:edge(a,'s')-edge(b,'n')}[d]()
    check(f'{a}–{b} clear {d}',actual,r['mm'],'survey distance')
Wn=s['offsets']['P10_east_face_from_NE_mm']+size('P10','ew')+dist('P10','P11')+size('P11','ew')+dist('P11','P12')+size('P12','ew')
check('North-derived width minus south-derived width',Wn,W,'perimeter closure')
check('West-derived height minus east-derived height',edge('P12','n'),H,'perimeter closure')
check('B5 north face aligned to P6 north face',B['B5']['y_south_mm']+w,edge('P6','n'),'beam alignment')
check('B6 west face aligned to P5 west face',B['B6']['x_east_mm']+w,edge('P5','w'),'beam alignment')
check('B6 east face aligned to P11 east face',B['B6']['x_east_mm'],edge('P11','e'),'beam alignment')
check('P9 center on B6 center (nominal width difference allowance)',(edge('P9','e')+edge('P9','w'))/2,B['B6']['x_east_mm']+w/2,'beam alignment')
check('P9 center on B7 center',(edge('P9','s')+edge('P9','n'))/2,B['B7']['y_south_mm']+w/2,'beam alignment')
check('B4 north face aligned to P12 north face',H,edge('P12','n'),'beam alignment')
check('P10 inset from actual NE east reference',edge('P10','e'),340,'offset')
check('B10 south from B1 south',B['B10']['y_south_mm'],1727.2,'offset')
check('B11 west from B3 west towards east',W-(B['B11']['x_east_mm']+w),2794,'offset')
def bounds(o):
    p=o['polygon']; return p[0][0],p[0][1],p[2][0],p[2][1]
def overlap(a,b):
    a0,a1,a2,a3=bounds(a); b0,b1,b2,b3=bounds(b)
    return max(0,min(a2,b2)-max(a0,b0))*max(0,min(a3,b3)-max(a1,b1))
connections=[]
for c,beams in s['connectivity'].items():
    for b in beams:
        area=overlap(C[c],B[b]); connections.append({'column':c,'beam':b,'overlap_mm2':round(area,5),'connected_in_plan':area>0})
junction_pairs=[('B1','B2'),('B1','B3'),('B2','B4'),('B3','B4'),('B3','B7'),('B3','B8'),('B6','B8'),('B1','B9'),('B5','B9'),('B2','B10'),('B9','B10'),('B7','B11'),('B8','B11'),('B5','B6'),('B6','B7'),('B4','B6'),('B2','B5'),('B3','B5'),('B2','B7')]
junctions=[{'beams':[a,b],'overlap_mm2':round(overlap(B[a],B[b]),5),'connected_in_plan':overlap(B[a],B[b])>0} for a,b in junction_pairs]
unexpected=[]
for c in C:
    for b in B:
        if b not in s['connectivity'][c] and overlap(C[c],B[b])>1e-5:
            unexpected.append({'column':c,'beam':b,'overlap_mm2':round(overlap(C[c],B[b]),5)})
check('B9/P5 positive-area overlap',overlap(C['P5'],B['B9']),0,'adjacency')
sunken={
 'ST1':{'polygon':rect(w,w,B['B9']['x_east_mm']-w,B['B10']['y_south_mm']-w),'clear_ew_mm':B['B9']['x_east_mm']-w,'clear_ns_mm':B['B10']['y_south_mm']-w,'boundaries':['B1','B2','B9','B10']},
 'ST2':{'polygon':rect(x11,y8+w,W-w-x11,B['B7']['y_south_mm']-y8-w),'clear_ew_mm':W-w-x11,'clear_ns_mm':B['B7']['y_south_mm']-y8-w,'boundaries':['B3','B11','B7','B8']}}
check('ST1 recorded clear north–south',sunken['ST1']['clear_ns_mm'],1485.9,'sunken boundary')
check('ST2 recorded clear east–west',sunken['ST2']['clear_ew_mm'],2552.7,'sunken boundary')
diagonals={}
for a,b in [('P2','P5'),('P7','P9')]:
    dx=(edge(b,'e')+edge(b,'w')-edge(a,'e')-edge(a,'w'))/2
    dy=(edge(b,'s')+edge(b,'n')-edge(a,'s')-edge(a,'n'))/2
    gapx=max(0,edge(b,'e')-edge(a,'w'),edge(a,'e')-edge(b,'w'))
    gapy=max(0,edge(b,'s')-edge(a,'n'),edge(a,'s')-edge(b,'n'))
    diagonals[f'{a}–{b}']={'center_dx_mm':dx,'center_dy_mm':dy,'center_distance_mm':math.hypot(dx,dy),'nearest_rectangle_distance_mm':math.hypot(gapx,gapy),'status':'derived provisional; center and nearest-edge definitions explicitly distinguished'}
assumptions=[
 'All clear distances are interpreted as axis-projected facing-edge gaps, not slanted tape lengths between particular corners. Confirm exact surveyed corner pairs, especially inset P10.',
 'Column rectangles remain axis-aligned with exact recorded sizes. Straight constant-width beams follow named face datums. No skew angle is inferred without a bearing or diagonal survey.',
 'For this one provisional placement, the south chain sets west-face reference X; east and west northward chains are independently retained. P10/P11 set the B4 datum. The failed north chain is reported, not applied as an unrecorded size change.',
 'P5 uses P4–P5 X and B5/P4 south Y. P9 uses P8–P9 X and P5–P9 Y. Conflicting B6/B7 alignments remain visibly unresolved.',
 'B8 is centered over P7; 241.3 versus 228.6 mm leaves 6.35 mm on each side. B6 centering at P9 is tested with the same nominal 12.7 mm width difference, but fails beyond that allowance.',
 'B4 is drawn straight across to B3 at the P10/P11 north datum; it misses P12. This is an unresolved schematic run, not evidence of a rectangular house or a supported western corner.',
 'Beam-to-beam ends extend through the receiving beam width to show full plan junctions. Overlap is a 2D connectivity check, not joint detailing.',
 'Sunken beams are recorded only at ground-floor roof / first-floor floor structure. No repetition at other levels or sunken slab depth is assumed.',
 'Actual NE reference is (0, east-chain north datum); P10 is inset 340 mm and is supported by B4 only. No corner column is inserted.'
]
g={'status':'PROVISIONAL — constraints inconsistent; not a resolved as-built plan','survey_sha256':hashlib.sha256(raw_bytes).hexdigest(),'units':'mm','coordinate_system':s['axes'],'reference_extents_mm':{'south_chain_width':W,'north_chain_width':Wn,'east_chain_height':H,'west_chain_height':edge('P12','n')},'columns':C,'beams':B,'sunken_boundaries':sunken,'checks':checks,'column_beam_connectivity':connections,'unexpected_column_beam_overlaps':unexpected,'beam_junctions':junctions,'provisional_diagonals':diagonals,'assumptions':assumptions}
(OUT/'structural-geometry.json').write_text(json.dumps(g,indent=2)+'\n')
def fi(mm):
    inches=round(mm/25.4,4); feet=int(inches//12); rest=round(inches-feet*12,4)
    return f'{feet}′ {rest:g}″'
def n(v): return f'{v:.3f}'.rstrip('0').rstrip('.')
# Render in a dedicated view transform: positive world X west maps left; Y north maps up.
SC=.09; ox=1070; oy=1330
parts=[]
def add(t): parts.append(t)
def xy(x,y): return ox-x*SC,oy-y*SC
def poly(o,cls):
    pts=' '.join(f'{n(x)},{n(y)}' for x,y in [xy(*p) for p in o['polygon']])
    return f'<polygon class="{cls}" points="{pts}"/>'
def text(x,y,t,cls='label',anchor='middle',rot=None):
    rotate=f' transform="rotate({rot} {n(x)} {n(y)})"' if rot else ''
    return f'<text class="{cls}" x="{n(x)}" y="{n(y)}" text-anchor="{anchor}"{rotate}>{html.escape(t)}</text>'
add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1480 1540" width="1480" height="1540" role="img" aria-labelledby="title desc"><title id="title">Villa structural survey — provisional</title><desc id="desc">Twelve columns and eleven beams, survey 25 November 2026. Conflicting measurements retained. North up, east right; origin south-east.</desc>')
add('''<style>text{font-family:Arial,sans-serif;fill:#172b45}.col{fill:#183e68;stroke:#102b4c;stroke-width:1}.beam{fill:#e0e3e7;stroke:#465467;stroke-width:1}.label{font-size:16px;font-weight:700;paint-order:stroke;stroke:white;stroke-width:4px;stroke-linejoin:round}.beamlabel{font-size:15px;font-weight:700;paint-order:stroke;stroke:white;stroke-width:4px}.dim{stroke:#56677a;stroke-width:.9;fill:none}.dimtext{font-size:13px;paint-order:stroke;stroke:white;stroke-width:5px}.small{font-size:14px}.note{font-size:12px}.warning{font-size:16px;fill:#a23c21;font-weight:bold}.gridline{stroke:#dce4ec;stroke-width:.6}.sunken{fill:#76b4ae;fill-opacity:.12;stroke:#20867b;stroke-width:1.5;stroke-dasharray:6 4}</style><rect width="1480" height="1540" fill="white"/>''')
add(text(75,60,'VILLA / STRUCTURAL SURVEY','label','start'))
add(text(75,88,'25 NOVEMBER 2026 · RCC plan mapping · millimeter calculation / feet & inches display','small','start'))
add(text(75,120,'PROVISIONAL — 16″ perimeter height conflict; 2.8858″ width conflict. See validation report.','warning','start'))
add('<g id="coordinate-grid" style="display:none">')
for x in range(0,8001,1000):
    sx,_=xy(x,0); add(f'<path class="gridline" d="M{sx} 320V1330"/>'); add(text(sx,1350,f'X {x}','small'))
for y in range(0,11001,1000):
    _,sy=xy(0,y); add(f'<path class="gridline" d="M360 {sy}H1070"/>'); add(text(1080,sy+4,f'Y {y}','small','start'))
add('</g><g id="beams">')
for b in B.values(): add(poly(b,'beam'))
add('</g><g id="sunken-boundaries" style="display:none">')
for key,o in sunken.items():
    add(poly(o,'sunken')); x,y=xy((o['polygon'][0][0]+o['polygon'][2][0])/2,(o['polygon'][0][1]+o['polygon'][2][1])/2)
    add(text(x,y,key,'label')); add(text(x,y+23,fi(o['clear_ew_mm'])+' × '+fi(o['clear_ns_mm']),'small'))
add('</g><g id="columns">')
for c in C.values(): add(poly(c,'col'))
add('</g><g id="column-labels">')
for key,c in C.items():
    x,y=xy(c['x_east_mm']+c['width_mm']/2,c['y_south_mm']+c['height_mm']/2)
    # Leader-free labels sit adjacent to tiny true-scale columns.
    if key in ['P1','P4','P8']: x+=42
    elif key in ['P3','P6','P7','P12']: x-=45
    elif key in ['P10','P11']: y-=24
    elif key=='P2': y+=35
    elif key=='P5': x+=40;y+=25
    else: x-=40;y-=18
    add(text(x,y+5,key))
add('</g><g id="beam-labels">')
for key,b in B.items():
    x,y=xy(b['x_east_mm']+b['ew_extent_mm']/2,b['y_south_mm']+b['ns_extent_mm']/2)
    if key=='B6': y=xy(0,4600)[1]
    if key=='B9': y=xy(0,2500)[1]
    add(text(x,y+5,key,'beamlabel'))
add('</g><g id="dimension-lines">')
def dim(a,b,offset,vertical=False,label=None):
    ax,ay=xy(*a); bx,by=xy(*b)
    if vertical:
        v=offset; path=f'M{ax},{ay}H{v}M{bx},{by}H{v}M{v},{ay}V{by}'
        ticks=f'M{v-4},{ay-4}l8,8M{v-4},{by-4}l8,8'
        tx,ty=v-9,(ay+by)/2
    else:
        v=offset; path=f'M{ax},{ay}V{v}M{bx},{by}V{v}M{ax},{v}H{bx}'
        ticks=f'M{ax-4},{v-4}l8,8M{bx-4},{v-4}l8,8'
        tx,ty=(ax+bx)/2,v-9
    val=abs(b[1]-a[1]) if vertical else abs(b[0]-a[0])
    add(f'<path class="dim" d="{path} {ticks}"/>');add(text(tx,ty,label or fi(val),'dimtext',rot=-90 if vertical else None))
for r in s['clear_distances']:
    a,b,d=r['from'],r['to'],r['direction']; failed=next(c for c in checks if c['constraint']==f'{a}–{b} clear {d}')
    lab=fi(r['mm'])+(' measured *' if not failed['passed'] else '')
    if d=='west':
        yy=(edge(a,'s')+edge(a,'n'))/2
        off=1380 if a in ['P1','P2'] else 280 if a in ['P10','P11'] else xy(0,yy)[1]-65
        if a=='P8': off=xy(0,edge('P8','s'))[1]-80
        dim((edge(a,'w'),yy),(edge(b,'e'),yy),off,label=lab)
    else:
        xx=(edge(a,'e')+edge(a,'w'))/2
        if d=='north': p,q=(xx,edge(a,'n')),(xx,edge(b,'s'))
        else: p,q=(xx,edge(a,'s')),(xx,edge(b,'n'))
        off=1175 if a in ['P1','P4','P8'] else 230 if d=='south' else 690
        dim(p,q,off,True,lab)
# Explicit measured offsets, not centerline dimensions.
dim((0,H),(340,H),220,label='340 mm inset = '+fi(340))
dim((0,0),(0,1727.2),1250,True,'B10 south: '+fi(1727.2))
dim((W,6500),(x11,6500),xy(0,6500)[1]+28,label='B11 west: 9′ 2″')
add('</g>')
add('<path d="M1300 260V180M1300 180l-9 20h18Z" fill="#183e68" stroke="#183e68"/>')
add(text(1300,166,'N','label'));add(text(1300,287,'E →','small'))
# Unresolved region marker is annotation only, not a structural member.
x,y=xy(W,edge('P12','n'));add(text(x+15,y-90,'P12 / B4 unresolved','warning','start'))
add(text(1200,720,'CONFLICTS','label','start'))
for j,t in enumerate(['West height +16″','North width +2.8858″','P5–P6 clear +5.5″','B5 / P6 north −5.5″','B6 misses P11 by 0.3858″','P9 off B6 / B7 axes','* measured label differs','from rendered clear gap']): add(text(1200,750+j*25,t,'note','start'))
add(text(75,1460,'Dark blue: RCC columns · Gray: 9.5″ wide RCC beams · Total beam depth 18″ including slab','small','start'))
add(text(75,1487,'Origin: actual SE external corner (0,0) · +X west / +Y north · No column at B2–B4 NE junction','small','start'))
add(text(75,1514,'As-measured mapping for verification; unresolved geometry is not a certified structural design.','small','start'))
add('</svg>')
svg=''.join(parts)
(OUT/'structural-plan.svg').write_text(svg)
fail=[c for c in checks if not c['passed']]
report=['# Villa structural survey validation — 25 November 2026','',g['status'],'','The data do not admit a single exact solution under the stated straight face-aligned beam constraints. No raw measurement was averaged or altered. The drawing is one explicitly prioritized provisional schematic. Existing villa files are not inputs and remain unchanged.','', '## Independent perimeter closure','',f'South chain: {W:g} mm. North chain including the 340 mm NE offset: {Wn:g} mm. Difference: {Wn-W:.3f} mm ({(Wn-W)/25.4:.7f} in).',f'East chain: {H:g} mm. West chain: {edge("P12","n"):g} mm. Difference: {edge("P12","n")-H:.3f} mm ({(edge("P12","n")-H)/25.4:g} in).','', 'These are independent axis projections, not proof that any side is square. The site needs bearings/diagonals or explicit correction of conflicting face measurements. The P10–P11–P12 north chain is not silently stretched to meet the south-derived west face.','', '## Nonzero residuals','', 'Signed difference = provisional actual minus required, in the coordinate/reference stated.','', '| Constraint | Actual mm | Required mm | Difference mm | Difference in |','|---|---:|---:|---:|---:|']
for c in fail: report.append(f'| {c["constraint"]} | {c["actual_mm"]:g} | {c["required_mm"]:g} | {c["difference_mm"]:+g} | {c["difference_in"]:+.7f} |')
report+=['','## Plan connectivity','',f'{sum(v["connected_in_plan"] for v in connections)}/{len(connections)} required column/beam pairs have positive plan overlap; {sum(v["connected_in_plan"] for v in junctions)}/{len(junctions)} prescribed beam junctions overlap. Plan contact alone does not satisfy face alignment or establish support.','']
for v in connections:
    if not v['connected_in_plan']: report.append(f'- **Missing:** {v["column"]} / {v["beam"]}.')
report+=['- B6 ends 9.8 mm east of P11 east face: no plan overlap. B4 lies 177.8 mm south of P12 south face: no plan overlap. B3/B4 still overlap at a column-free location below P12; this is a conflict, not the intended supported corner.','- B9 touches P5 at its east face with zero area overlap; B9 is separate from B6. All beams retain 241.3 mm width. No additional structural member is introduced.',f'- Unexpected column/beam positive overlaps: {len(unexpected)} (see geometry JSON).','', '## Provisional sunken clear sizes','', '| Boundary | E–W | N–S |','|---|---|---|']
for k,o in sunken.items(): report.append(f'| {k} | {o["clear_ew_mm"]:.3f} mm / {fi(o["clear_ew_mm"])} | {o["clear_ns_mm"]:.3f} mm / {fi(o["clear_ns_mm"])} |')
report+=['','ST1 uses B10 south face as its north clear face. ST2 uses B11 west face as its east clear face. These sizes depend on the provisional conflicting global geometry; only ST1 N–S and ST2 E–W are directly fixed by the supplied offsets.','', '## Diagonal relationships','', '| Pair | Center ΔX mm | Center ΔY mm | Center distance mm | Nearest rectangle distance mm |','|---|---:|---:|---:|---:|']
for k,v in diagonals.items(): report.append(f'| {k} | {v["center_dx_mm"]:.3f} | {v["center_dy_mm"]:.3f} | {v["center_distance_mm"]:.3f} | {v["nearest_rectangle_distance_mm"]:.3f} |')
report+=['','No diagonal was supplied by the survey. These are calculated only after provisional coordinate placement; no common grid was forced.','', '## Assumptions and unresolved constraints','']+[f'{i}. {a}' for i,a in enumerate(assumptions,1)]
report+=['','## Provisional column coordinate schedule','', 'Coordinates are east/south faces in mm; polygon points use the stated +X west / +Y north system. Sizes are unchanged raw survey sizes.','', '| Column | East X mm | South Y mm | E–W size | N–S size |','|---|---:|---:|---|---|']
for k in sorted(C,key=lambda k:int(k[1:])):
    v=C[k]; report.append(f'| {k} | {v["x_east_mm"]:.3f} | {v["y_south_mm"]:.3f} | {fi(v["width_mm"])} | {fi(v["height_mm"])} |')
report+=['','## Measurements needed to resolve the plan','', '- Recheck each clear face gap and column N–S size in both perimeter height chains (16 in total disagreement).','- Confirm the north chain, 340 mm inset reference and west external alignment (73.3 mm width disagreement).','- Recheck P5–P6 clear and B5 north/south face references (139.7 mm differences).','- Confirm B6 faces at P5/P9/P11 and P9 clearance from P8; the half-inch nominal width difference cannot resolve the measured offsets.','- Confirm B7 centering at P9 and P5–P9 north clear (247.65 mm center residual).','- Supply surveyed corner-to-corner diagonals or bearings and exact endpoint descriptions to distinguish a skewed footprint from transcription/measurement conflicts.','', '## Reproducibility and checks','', '- Raw survey JSON and original brief are separate from calculated geometry; generator verifies the brief hash and does not write raw survey data.',f'- Survey JSON SHA-256: `{g["survey_sha256"]}`.',f'- {len(C)} exact-size rectangular columns; {len(B)} continuous constant-width beam polygons. All {len(checks)} numerical checks and full connectivity details are in structural-geometry.json.', '- Run `python3 scripts/build_structural_survey.py` from the repository. PNG rendering requires rsvg-convert. Viewer is self-contained and opens offline; toggles do not change geometry.','- First-floor floor structure / ground-floor roof survey only; other levels unconfirmed. Total beam depth 457.2 mm includes slab thickness once.','- This mapping is for visualization and verification, not a certified structural engineering design.','']
(OUT/'validation-report.md').write_text('\n'.join(report))
controls=[('column-labels','Column labels',True),('beam-labels','Beam labels',True),('dimension-lines','Dimension lines',True),('sunken-boundaries','Sunken boundaries',False),('coordinate-grid','Coordinate grid (mm)',False)]
inputs=''.join(f'<label><input type="checkbox" data-layer="{k}" {"checked" if on else ""}>{label}</label>' for k,label,on in controls)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Villa structural survey · 25 November 2026</title><style>*{box-sizing:border-box}body{margin:0;background:#eef1f5;color:#172b45;font:15px system-ui}header{padding:22px 28px;background:white;border-bottom:1px solid #d6dde6}h1{font-size:24px;margin:0 0 6px}p{margin:8px 0;line-height:1.5}.notice{background:#fff1de;border-left:4px solid #b65a22;padding:12px 16px;margin:16px 0}nav,.controls{display:flex;gap:16px;flex-wrap:wrap;align-items:center}a{color:#204e81}label{display:flex;align-items:center;gap:6px}button{padding:7px 12px;background:white;border:1px solid #bac7d7;border-radius:5px;color:#172b45;cursor:pointer}main{max-width:1600px;margin:18px auto;padding:0 16px}#canvas{overflow:auto;max-height:78vh;background:white;border:1px solid #d6dde6;margin-top:16px}#canvas svg{display:block;width:100%;height:auto;min-width:680px}.hint{font-size:13px;color:#53657b}@media print{header,.controls,.hint{display:none}main{margin:0;padding:0}#canvas{border:0;max-height:none;overflow:visible}#canvas svg{width:100%!important;min-width:0}@page{size:A3 portrait;margin:8mm}}</style><header><h1>Villa / structural survey</h1><p>25 November 2026 · 12 RCC columns · 11 RCC beams · North up / east right</p><div class="notice"><strong>Provisional — measured constraints conflict.</strong> Perimeter height differs by 406.4 mm (16″); width differs by 73.3 mm (2.8858″). Face alignments also conflict. No measurements were averaged. Read the validation report before relying on this mapping.</div><nav><a href="structural-plan.svg" download>SVG</a><a href="structural-plan.png">PNG preview</a><a href="survey-data.json">Raw survey</a><a href="structural-geometry.json">Geometry & checks</a><a href="validation-report.md">Validation report</a></nav></header><main><div class="controls">'''+inputs+'''<button id="minus" aria-label="Zoom out">−</button><span id="zoom">100%</span><button id="plus" aria-label="Zoom in">+</button><button id="fit">Fit</button><button id="print">Print</button></div><p class="hint">Dimensions are clear face gaps unless identified as beam-face offsets. “Measured *” marks a conflicting value; the physical rendered gap differs. Sunken boundaries and millimeter coordinate grid start hidden. Horizontal × vertical sunken sizes are clear dimensions.</p><div id="canvas">'''+svg+'''</div><p class="hint">Origin: actual south-east external corner; +X west and +Y north. As-measured structural mapping for visualization and verification; not a certified structural engineering design.</p></main><script>document.querySelectorAll('[data-layer]').forEach(el=>el.addEventListener('change',()=>{document.getElementById(el.dataset.layer).style.display=el.checked?'':'none'}));let zoom=1;const diagram=document.querySelector('#canvas svg');function scale(){diagram.style.width=(zoom*100)+'%';document.getElementById('zoom').textContent=Math.round(zoom*100)+'%'}document.getElementById('plus').onclick=()=>{zoom=Math.min(3,zoom+.25);scale()};document.getElementById('minus').onclick=()=>{zoom=Math.max(.5,zoom-.25);scale()};document.getElementById('fit').onclick=()=>{zoom=1;scale()};document.getElementById('print').onclick=()=>window.print();</script></html>'''
(OUT/'index.html').write_text(page)
subprocess.run(['rsvg-convert','-w','1480','-o',str(OUT/'structural-plan.png'),str(OUT/'structural-plan.svg')],check=True)
assert (OUT/'survey-data.json').read_bytes()==raw_bytes
assert len(C)==12 and len(B)==11 and all(j['connected_in_plan'] for j in junctions)
assert not unexpected
print(json.dumps({'output':str(OUT),'columns':len(C),'beams':len(B),'checks':len(checks),'failed_constraints':len(fail),'missing_column_beam_contacts':[v for v in connections if not v['connected_in_plan']],'raw_sha256':g['survey_sha256']},indent=2))
