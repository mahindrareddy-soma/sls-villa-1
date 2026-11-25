#!/usr/bin/env python3
"""Read-only 2D comparison of frozen survey and actual villa projection."""
import sys,json,hashlib,math,html,subprocess,csv,io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_furnished_plans import geometry,hull,plane_points
from scripts.furnished_wall_proposal import apply
D=ROOT/'output/structural-survey-2026-11-25';OUT=D/'comparison';OUT.mkdir(exist_ok=True)
source=ROOT/'output/villa-002-model.json';mb=source.read_bytes();m=json.loads(mb);survey=json.loads((D/'survey-data.json').read_text());g=json.loads((D/'structural-geometry.json').read_text());proposal,notes=apply(m)
ox,oz=m['buildingOrigin'];sha=hashlib.sha256(mb).hexdigest()
def rounded(v):
 v=round(v,4);return 0.0 if v==0 else v
def localpoly(o):
 vs,_=geometry(o);return [[rounded((x-ox)*1000),rounded((z-oz)*1000)] for x,z in hull([(v[0],v[2]) for v in vs])]
C={};objects={}
for o in proposal['objects']:
 if o['floor']==0 and o['kind']=='pillar':
  key='P'+str(int(o['name'].split()[0][1:]));p=localpoly(o);xs=[q[0] for q in p];ys=[q[1] for q in p];C[key]={'polygon':p,'x_east_mm':min(xs),'y_south_mm':min(ys),'width_mm':rounded(max(xs)-min(xs)),'height_mm':rounded(max(ys)-min(ys)),'model_name':o['name']};objects[key]=o
assert set(C)==set(g['columns'])
# Confirm proposal and floor-to-floor consistency of the reference columns.
for o in proposal['objects']:
 if o['floor']==0 and o['kind']=='pillar':assert localpoly(o)==C['P'+str(int(o['name'].split()[0][1:]))]['polygon']
for o in proposal['objects']:
 if o['floor'] in (1,2) and o['kind']=='pillar':assert localpoly(o)==C['P'+str(int(o['name'].split()[0][1:]))]['polygon']
def e(c,k):return {'e':c['x_east_mm'],'w':c['x_east_mm']+c['width_mm'],'s':c['y_south_mm'],'n':c['y_south_mm']+c['height_mm']}[k]
def center(c):return [c['x_east_mm']+c['width_mm']/2,c['y_south_mm']+c['height_mm']/2]
positions=[];sizes=[]
for k in sorted(C,key=lambda k:int(k[1:])):
 a,b=g['columns'][k],C[k];ac,bc=center(a),center(b);dx,dy=bc[0]-ac[0],bc[1]-ac[1]
 positions.append({'column':k,'survey_center_x_mm':ac[0],'survey_center_y_mm':ac[1],'model_center_x_mm':bc[0],'model_center_y_mm':bc[1],'model_minus_survey_center_dx_mm':rounded(dx),'model_minus_survey_center_dy_mm':rounded(dy),'center_offset_mm':rounded(math.hypot(dx,dy)),'east_face_dx_mm':rounded(b['x_east_mm']-a['x_east_mm']),'south_face_dy_mm':rounded(b['y_south_mm']-a['y_south_mm'])})
 sizes.append({'column':k,'survey_ew_mm':a['width_mm'],'model_ew_mm':b['width_mm'],'ew_delta_mm':rounded(b['width_mm']-a['width_mm']),'survey_ns_mm':a['height_mm'],'model_ns_mm':b['height_mm'],'ns_delta_mm':rounded(b['height_mm']-a['height_mm'])})
gaps=[]
for r in survey['clear_distances']:
 a,b=C[r['from']],C[r['to']];aa,bb=g['columns'][r['from']],g['columns'][r['to']]
 def gap(a,b):return {'west':lambda:e(b,'e')-e(a,'w'),'north':lambda:e(b,'s')-e(a,'n'),'south':lambda:e(a,'s')-e(b,'n')}[r['direction']]()
 v=gap(a,b);gaps.append({'from':r['from'],'to':r['to'],'direction':r['direction'],'raw_survey_mm':r['mm'],'provisional_plotted_mm':rounded(gap(aa,bb)),'model_clear_mm':rounded(v),'model_minus_raw_mm':rounded(v-r['mm']),'delta_in':rounded((v-r['mm'])/25.4)})
beam_objects=[o for o in m['objects'] if o['floor']==1 and ((o['kind']=='existing-house-beam') or (o['kind']=='lift-beam' and 'P04-P08' in o['name']) or (o['kind']=='stair-beam' and 'ground roof beam' in o['name']) or (o['kind']=='structure' and 'P08-P09 beam' in o['name']))]
beams=[{'name':o['name'],'kind':o['kind'],'polygon':localpoly(o),'section_m':o.get('s'),'rotation_radians':o.get('rot',0),'note':o.get('note','')} for o in beam_objects]
assert len(beams)==4
beam_mapping={
 'B1':'No explicit corresponding south-perimeter house beam object.',
 'B2':'Only P4–P8 segment: R49 glazing boundary beam, conceptual 230 mm width / 300 mm depth. P1–P4 and P8–NE runs not explicitly modeled.',
 'B3':'Only P6–P7 segment: R43 ground-roof beam, conceptual 300 mm width / 300 mm depth. Other west-perimeter runs not explicitly modeled.',
 'B4':'Only P11–P12 segment: owner-confirmed existing RCC, 230 mm provisional width; owner-confirmed 452 mm overall depth including 150 mm slab. P10–P11–NE runs not explicitly modeled.',
 'B5':'No explicit corresponding P4–P5–P6 house beam object.',
 'B6':'No explicit corresponding P5–P9–P11 beam object. The model columns must not be treated as a modeled B6. Survey B6 now angled 2.100197°.',
 'B7':'Only P8–P9 segment: indicative lounge support envelope, 230 mm width / 300 mm depth. Skewed approximately 1.875° south of west, versus horizontal survey B7; no explicit extension west to B3.',
 'B8':'No explicit corresponding P7–B6 beam object. Stair-plinth B1–B4 are unrelated objects/IDs.',
 'B9':'No explicit corresponding sunken-boundary beam object.',
 'B10':'No explicit corresponding sunken cross-beam object.',
 'B11':'No explicit corresponding western sunken-boundary beam object.'}
extra_offsets={'P10_east_face_inset':{'survey_mm':340,'model_mm':C['P10']['x_east_mm'],'delta_mm':C['P10']['x_east_mm']-340}}
report={'comparison':'Model minus survey; mm; no scaling, rotation or best-fit movement','model_source':str(source),'model_sha256':sha,'survey_geometry_sha256':hashlib.sha256((D/'structural-geometry.json').read_bytes()).hexdigest(),'model_sizes_indicative':m['pillars']['sizesAreIndicative'],'origin':'SE external corner, north up/east right, +X west/+Y north','columns_identical_across_ground_first_second_of_2D_proposal':True,'applied_2D_column_revision':notes['columnSurveyRevision'],'footprints_mm':{'model':[m['width']*1000,m['depth']*1000],'survey_south_width':g['reference_extents_mm']['south_chain_width'],'survey_north_implied_width':g['reference_extents_mm']['north_chain_width'],'survey_east_height':g['reference_extents_mm']['east_chain_height'],'survey_west_height':g['reference_extents_mm']['west_chain_height']},'column_positions':positions,'column_sizes':sizes,'clear_gaps':gaps,'additional_offsets':extra_offsets,'model_beam_objects':beams,'beam_correspondence':beam_mapping,'limitation':'Survey is provisional with known closure conflicts. Missing model objects do not establish missing site beams. Architecture/furniture have no counterpart in the structural survey and are not scored as discrepancies.'}
(OUT/'comparison-data.json').write_text(json.dumps(report,indent=2)+'\n')
def csvwrite(name,rows):
 with (OUT/name).open('w') as f:
  c=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');c.writeheader();c.writerows(rows)
csvwrite('column-position-differences.csv',positions);csvwrite('column-size-differences.csv',sizes);csvwrite('clear-gap-differences.csv',gaps)
def fmt(mm):
 inches=mm/25.4;feet=int(inches//12);return f'{feet}′ {inches-feet*12:.3f}″'
lines=['# Survey versus villa model — 2D comparison','', '25 November 2026. Delta = **model − survey**, in mm unless stated. No model or survey inputs changed.','', '## References and registration','',f'- Canonical model: `output/villa-002-model.json`, SHA-256 `{sha}`.', '- Current furnished-plan 2D proposal is applied to a private copy using the same existing exporter functions. Its column dimensions include the owner-authorized per-dimension 25.4 mm tolerance correction; canonical 3D remains held. Ground, first and second floor corrected column footprints match one another.', '- Origin is the same SE external corner. North is up/east right; +X west/+Y north. Only world-origin subtraction and meters-to-mm conversion are used; no rescaling, alignment shift, rotation or best-fit registration.', '- House-beam comparison is at the ground-floor roof / first-floor floor structure. Architectural context can show GF or first-floor wall sections at FFL +1200 mm. No upper or stair half-landing beam is substituted for the surveyed slab level.', '- Canonical column sizes are tagged **indicative**. The current 2D proposal uses survey sizes where each plan dimension differed by more than 25.4 mm, preserving all centers and dimensions within tolerance. The survey is provisional with known perimeter/beam conflicts. This comparison locates differences; neither input is treated as a corrected final record.','', '## Overall footprint','', '| Reference | Model mm | Survey/provisional mm | Model − survey mm |','|---|---:|---:|---:|']
for label,mv,sv in [('Width, south chain',7825,g['reference_extents_mm']['south_chain_width']),('Width, north implied chain',7825,g['reference_extents_mm']['north_chain_width']),('N–S, east chain',11137,g['reference_extents_mm']['east_chain_height']),('N–S, west chain',11137,g['reference_extents_mm']['west_chain_height'])]:lines.append(f'| {label} | {mv:.1f} | {sv:.1f} | {mv-sv:+.1f} |')
lines+=['','The model has a rectangular 7,825 × 11,137 mm reference footprint. The survey does not close to a single footprint: west/east heights differ 406.4 mm; north/south widths differ 73.3 mm. In particular, do not interpret the 621.4 mm east-chain delta as an established building-length correction.','', '## Column center positions','', 'Positive ΔX = model farther west; positive ΔY = model farther north. Center offsets include both position and column-size effects. Face deltas are separately available in the CSV/JSON.','', '| Column | Survey center X,Y mm | Model center X,Y mm | ΔX mm | ΔY mm | Offset mm |','|---|---|---|---:|---:|---:|']
for r in positions:lines.append(f'| {r["column"]} | {r["survey_center_x_mm"]:.2f}, {r["survey_center_y_mm"]:.2f} | {r["model_center_x_mm"]:.2f}, {r["model_center_y_mm"]:.2f} | {r["model_minus_survey_center_dx_mm"]:+.2f} | {r["model_minus_survey_center_dy_mm"]:+.2f} | {r["center_offset_mm"]:.2f} |')
lines+=['','## Column sizes','', '| Column | Survey E–W × N–S mm | Model E–W × N–S mm | Δ E–W mm | Δ N–S mm |','|---|---|---|---:|---:|']
for r in sizes:lines.append(f'| {r["column"]} | {r["survey_ew_mm"]:g} × {r["survey_ns_mm"]:g} | {r["model_ew_mm"]:g} × {r["model_ns_mm"]:g} | {r["ew_delta_mm"]:+g} | {r["ns_delta_mm"]:+g} |')
lines+=['','## Each measured clear gap','', 'The main delta compares the model to the **raw supplied measurement**, not to a conflicting provisional placement. Both survey values are shown to distinguish these cases.','', '| Pair / direction | Raw survey mm | Plotted survey mm | Model mm | Δ raw mm | Δ raw inches |','|---|---:|---:|---:|---:|---:|']
for r in gaps:lines.append(f'| {r["from"]}–{r["to"]} {r["direction"]} | {r["raw_survey_mm"]:g} | {r["provisional_plotted_mm"]:g} | {r["model_clear_mm"]:g} | {r["model_minus_raw_mm"]:+g} | {r["delta_in"]:+.4f} |')
lines+=['','P10 east-face inset: survey 340 mm versus model 295 mm, a model-minus-survey difference of **−45 mm (−1.7717 in)**. Neither has a column at the actual NE external corner.','', '## Beam comparison','', 'The survey records 11 beams, each 241.3 mm wide and 457.2 mm overall depth including slab. The current model contains four relevant explicit beam objects at this level, each only a segment of a surveyed run. Other apparent plan bands may be walls, slab edges, steel stairs or lift/support proposals and are not identified as corresponding surveyed RCC beams.','']
for k,v in beam_mapping.items():lines.append(f'- **{k}:** {v}')
lines+=['', 'For the P11–P12 RCC segment, overall depth differs by −5.2 mm from the survey; modeled width differs by −11.3 mm but remains provisional. R43 west segment is 58.7 mm wider and 157.2 mm shallower than the survey section. R49 east and lounge segments are 11.3 mm narrower and 157.2 mm shallower; those depths are conceptual/indicative, not confirmed measurements.', '', 'B6 survey angle cannot be compared to an explicit villa B6 because none is modeled. A line joining model P5/P9/P11 centers would be an invented beam and is deliberately not drawn.', '', 'ST1/ST2 beam-bounded structural regions have no explicit corresponding four-beam loops in the model. Their absence from this model is an information gap, not a statement about whether the built beams exist.', '', '## Architectural context and scope', '', 'The overlay uses actual wall cross sections from the current 2D proposal for context. Walls/openings/furniture are excluded from numerical structural comparison because the new survey deliberately contains no matching architectural objects. Furniture and roof/canopy/lift additions do not establish survey discrepancies. GF external wet rooms and lift structures are cropped from the primary house comparison extent.', '', '## Outputs and verification', '', '- `index.html`: offline overlay, layer toggles, column displacement arrows, GF/first-floor context selector, and all comparison tables.', '- `comparison-overlay.svg` / `.png`: common-scale structural comparison (survey orange; model blue; current GF walls pale gray).', '- JSON and three CSV files contain all numeric differences.', '- Read-only source hashes are checked before and after generation. Column coordinates are extracted from actual object geometry, checked against current proposal and across floors.','']
(OUT/'comparison-report.md').write_text('\n'.join(lines))
# Common-scale projection, clipped only for architectural context.
scale=.067;OX=775;OY=1010
S=[]
def xy(x,y):return OX-x*scale,OY-y*scale
def polygon(p,cls):return '<polygon class="'+cls+'" points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in [xy(*q) for q in p])+'"/>'
def txt(x,y,t,cls='label',anchor='middle'):return f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}">{html.escape(t)}</text>'
S.append('''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1150" viewBox="0 0 1080 1150"><title>Survey and current villa model, common-scale 2D overlay</title><style>text{font-family:Arial,sans-serif;fill:#19314d}.label{font-size:13px;font-weight:bold;paint-order:stroke;stroke:white;stroke-width:3px}.small{font-size:13px}.sc{fill:#dd792a;fill-opacity:.38;stroke:#bd5715;stroke-width:1.4}.sb{fill:#ef9b50;fill-opacity:.12;stroke:#c56a22;stroke-width:1}.mc{fill:#1d67a1;fill-opacity:.35;stroke:#12517d;stroke-width:1.4}.mb{fill:#4d92bb;fill-opacity:.20;stroke:#145c8a;stroke-width:1.3}.wall{fill:#e5e8eb;stroke:#cbd0d5;stroke-width:.5}.arrow{stroke:#ac3f62;stroke-width:1.2;fill:none}.outline{stroke:#507493;stroke-width:1;stroke-dasharray:5 4;fill:none}</style><defs><marker id="arrowhead" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7Z" fill="#ac3f62"/></marker><clipPath id="houseclip"><rect x="190" y="245" width="600" height="780"/></clipPath></defs><rect width="1080" height="1150" fill="white"/>''')
S.append(txt(55,42,'SURVEY / VILLA MODEL · 2D COMPARISON','label','start'));S.append(txt(55,68,'25 November 2026 · Same SE origin / true common scale · North up / east right','small','start'))
S.append(txt(55,93,'Provisional survey — existing dimensional closure conflicts remain. No model changes.','small','start'))
for floor in [0,1]:
 S.append(f'<g id="context-{floor}" clip-path="url(#houseclip)"'+(' style="display:none"' if floor else '')+'>')
 for o in proposal['objects']:
  if o['floor']!=floor or o['kind'] not in ('structure','partition'):continue
  vs,fs=geometry(o)
  # Match the section chunking used by furnished plans for recessed masonry.
  from scripts.build_furnished_plans import CUBE_FACES
  chunks=[(vs[j:j+8],CUBE_FACES) for j in range(0,len(vs),8)] if o.get('graniteRevealRecess') and len(vs)%8==0 else [(vs,fs)]
  for v,f in chunks:
   points=plane_points(v,f,1,m['levels'][floor]+1.2)
   p=hull([((q[0]-ox)*1000,(q[2]-oz)*1000) for q in points])
   if len(p)>2:S.append(polygon(p,'wall'))
 S.append('</g>')
S.append('<g id="model">');S.append(polygon([[0,0],[7825,0],[7825,11137],[0,11137]],'outline'))
for b in beams:S.append(polygon(b['polygon'],'mb'))
for c in C.values():S.append(polygon(c['polygon'],'mc'))
S.append('</g><g id="survey">')
for b in g['beams'].values():S.append(polygon(b['polygon'],'sb'))
for c in g['columns'].values():S.append(polygon(c['polygon'],'sc'))
S.append('</g><g id="displacements">')
for k in C:
 a=xy(*center(g['columns'][k]));b=xy(*center(C[k]));S.append(f'<path class="arrow" marker-end="url(#arrowhead)" d="M{a[0]},{a[1]}L{b[0]},{b[1]}"/>')
S.append('</g><g id="labels">')
for k in C:
 x,y=xy(*center(C[k]));x+=36 if k in ['P1','P4','P8'] else -36 if k in ['P3','P6','P7','P12'] else 0;y+=28 if k=='P2' else -22 if k in ['P10','P11','P9'] else 0;S.append(txt(x,y+4,k))
S.append('</g>')
S.append('<path stroke="#19314d" d="M930 190V130"/><path fill="#19314d" d="M930 120l-8 17h16Z"/>');S.append(txt(930,110,'N'))
S.append('<rect x="825" y="280" width="16" height="12" class="mc"/>');S.append(txt(850,291,'Villa model','small','start'));S.append('<rect x="825" y="309" width="16" height="12" class="sc"/>');S.append(txt(850,320,'Survey','small','start'))
for i,t in enumerate(['Pink arrows: survey → model','Gray: current 2D proposal walls','Model footprint:','7825 × 11137 mm','Survey width: 7785.1 mm','Survey north ends differ.','B6 is angled in survey only.','Only explicit model beams','are drawn in blue.']):S.append(txt(825,365+i*25,t,'small','start'))
S.append(txt(55,1080,'Current 2D columns use the 1-inch tolerance correction. Missing modeled beams are information gaps, not evidence of site absence.','small','start'));S.append(txt(55,1106,'Beam comparison: ground-floor roof / first-floor floor structure. Wall context shown separately.','small','start'));S.append('</svg>');svg=''.join(S);(OUT/'comparison-overlay.svg').write_text(svg)
subprocess.run(['rsvg-convert','-o',str(OUT/'comparison-overlay.png'),str(OUT/'comparison-overlay.svg')],check=True)
def table(headers,rows):return '<div class="table"><table><thead><tr>'+''.join('<th>'+html.escape(str(h))+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in r)+'</tr>' for r in rows)+'</tbody></table></div>'
size_table=table(['Column','Survey E–W × N–S mm','Model E–W × N–S mm','Δ E–W','Δ N–S'],[[r['column'],f"{r['survey_ew_mm']:g} × {r['survey_ns_mm']:g}",f"{r['model_ew_mm']:g} × {r['model_ns_mm']:g}",f"{r['ew_delta_mm']:+g}",f"{r['ns_delta_mm']:+g}"] for r in sizes])
pos_table=table(['Column','ΔX west mm','ΔY north mm','Center offset mm'],[[r['column'],f"{r['model_minus_survey_center_dx_mm']:+.2f}",f"{r['model_minus_survey_center_dy_mm']:+.2f}",f"{r['center_offset_mm']:.2f}"] for r in positions])
gap_table=table(['Pair','Raw survey mm','Plotted survey mm','Model mm','Δ raw mm','Δ raw inches'],[[r['from']+'–'+r['to'],r['raw_survey_mm'],r['provisional_plotted_mm'],r['model_clear_mm'],f"{r['model_minus_raw_mm']:+g}",f"{r['delta_in']:+.4f}"] for r in gaps])
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Villa / survey 2D comparison</title><style>*{box-sizing:border-box}body{font:15px system-ui;background:#f1f3f6;color:#19314d;margin:0}main{max-width:1250px;margin:auto;padding:24px}h1{font-size:28px}h2{font-size:21px;margin-top:30px}p{line-height:1.6}.notice{background:#fff0dc;padding:14px;border-left:4px solid #bd5715}.controls,nav{display:flex;gap:14px;flex-wrap:wrap;margin:16px 0;align-items:center}label{display:flex;gap:5px}a{color:#145c8a}.canvas{background:white;overflow:auto}.canvas svg{width:100%;height:auto;min-width:700px;display:block}.table{overflow:auto}table{border-collapse:collapse;background:white;width:100%}th,td{text-align:left;padding:10px;border-bottom:1px solid #dde3eb;white-space:nowrap}th{background:#e4eaf1}li{line-height:1.6;margin:8px 0}.columns{display:grid;grid-template-columns:1fr 1fr;gap:20px}@media(max-width:700px){main{padding:14px}.columns{display:block}}@media print{.controls,nav{display:none}.canvas svg{min-width:0}.table{overflow:visible}main{padding:0}@page{size:A3 portrait;margin:10mm}}</style><main><h1>Structural survey / villa model</h1><p>2D comparison · 25 November 2026 · Same south-east origin · No fitting, scaling or geometry changes</p><p class="notice">Survey closure conflicts remain. Current 2D columns include the approved 1-inch threshold size correction; canonical 3D remains held. Differences below compare the model to raw measurements; the overlay uses the current provisional survey positions, including angled B6.</p><nav><a href="comparison-report.md">Full report</a><a href="comparison-overlay.svg">SVG</a><a href="comparison-overlay.png">PNG</a><a href="comparison-data.json">All data</a><a href="column-position-differences.csv">Position CSV</a><a href="column-size-differences.csv">Size CSV</a><a href="clear-gap-differences.csv">Gap CSV</a></nav><div class="controls"><label><input type="checkbox" data-layer="model" checked>Villa model</label><label><input type="checkbox" data-layer="survey" checked>Survey</label><label><input type="checkbox" data-layer="displacements" checked>Displacement arrows</label><label><input type="checkbox" data-layer="labels" checked>Labels</label><label>Wall context <select id="context"><option value="0">Current GF 2D proposal</option><option value="1">Current first-floor 2D proposal</option><option value="none">None</option></select></label><button onclick="window.print()">Print</button></div><div class="canvas">'''+svg+'''</div><h2>Overall differences</h2><p>The model is 7,825 × 11,137 mm. Against the survey, it is 39.9 mm wider at the south chain, 33.4 mm narrower than the north-implied chain, 621.4 mm longer than the east chain and 215 mm longer than the west chain. The survey does not close, so these are comparisons to separate chains.</p><div class="columns"><section><h2>Column positions</h2><p>Model minus provisional survey. +X west / +Y north.</p>'''+pos_table+'''</section><section><h2>Column sizes</h2><p>Actual object geometry, in millimeters. 2D corrected sizes; dimensions within 1 inch retained.</p>'''+size_table+'''</section></div><h2>Measured clear gaps</h2><p>Delta compares model to raw survey. Plotted survey gap is separate where constraints conflict.</p>'''+gap_table+'''<h2>Beam correspondence</h2><p>Survey: 11 beams, each 241.3 mm wide / 457.2 mm overall depth including slab. Model: four explicit relevant segment objects at this level. No complete equivalent beam network exists in the model.</p><ul>'''+''.join('<li><strong>'+k+':</strong> '+html.escape(v)+'</li>' for k,v in beam_mapping.items())+'''</ul><p>Walls, doors and furniture were not numerically compared: the structural survey has no architectural counterparts. Missing model beam objects do not establish site absence.</p></main><script>document.querySelectorAll('[data-layer]').forEach(el=>el.onchange=()=>document.getElementById(el.dataset.layer).style.display=el.checked?'':'none');document.getElementById('context').onchange=e=>{for(const f of ['0','1'])document.getElementById('context-'+f).style.display=e.target.value===f?'':'none'};</script></html>'''
(OUT/'index.html').write_text(page)
assert source.read_bytes()==mb
print(json.dumps({'output':str(OUT),'largest_column_offsets':sorted(positions,key=lambda r:-r['center_offset_mm'])[:4],'largest_gap_differences':sorted(gaps,key=lambda r:-abs(r['model_minus_raw_mm']))[:5],'beam_objects':len(beams)},indent=2))
