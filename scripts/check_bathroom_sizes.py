"""Read-only measurement audit: current proposal, actual faces, floor extents, survey beams."""
import json,hashlib,math
from pathlib import Path
from scripts.furnished_wall_proposal import apply
from scripts.build_furnished_plans import geometry
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/bathroom-size-check';OUT.mkdir(exist_ok=True)
source=ROOT/'output/villa-002-model.json';raw=source.read_bytes();base=json.loads(raw);m,_=apply(base);before,_=apply(base,column_survey=False);ox,oz=m['buildingOrigin']
def bounds(o):
 v,_=geometry(o);return [min(q[0] for q in v)-ox,max(q[0] for q in v)-ox,min(q[2] for q in v)-oz,max(q[2] for q in v)-oz]
def obj(name,f):return next(o for o in m['objects'] if o['floor']==f and o['name']==name)
def inch(mm):
 t=round(mm/25.4*8)/8;ft=int(t//12);n=t-ft*12;whole=int(n);fra=int(round((n-whole)*8));text=str(whole)
 if fra:
  div=math.gcd(fra,8);text+=f' {fra//div}/{8//div}'
 return f'{ft}′ {text}″'
def room(name,f,b,typ):
 w=(b[1]-b[0])*1000;d=(b[3]-b[2])*1000
 return {'name':name,'floor':f,'measurement_type':typ,'bounds_local_mm':[round(v*1000,4) for v in b],'ew_mm':round(w,4),'ns_mm':round(d,4),'ew_feet_inches_approx':inch(w),'ns_feet_inches_approx':inch(d),'area_m2':round(w*d/1e6,4)}
rooms=[]
for f in (1,2):
 south=bounds(obj('Rear wall',f))[3]
 east=bounds(next(o for o in m['objects'] if o['floor']==f and o['name']=='Left side wall' and bounds(o)[2]<.3<bounds(o)[3]))[1]
 west=bounds(obj('Rear bathroom side',f))[0];north=bounds(obj('Rear bathroom front',f))[2]
 rooms.append(room('Rear bathroom',f,[east,west,south,north],'Wall-face rectangle; local column projection listed separately'))
east=bounds(obj('Bedroom 1 toilet',1))[1]
west=bounds(next(o for o in m['objects'] if o['floor']==1 and o['name']=='Right side wall' and bounds(o)[2]<6.2<bounds(o)[3]))[0]
south=bounds(obj('Toilet rear wall',1))[3];north=bounds(obj('Bedroom 1 south wall',1))[2]
rooms.append(room('Bedroom 1 bathroom',1,[east,west,south,north],'Wall-face rectangle; P7 corner projection listed separately'))
for name,floor_name in [('Guest bathroom','R26 Guest bathroom waterproof floor'),('Powder room','R26 Powder room waterproof floor')]:
 b=bounds(obj(floor_name,0));r=room(name,0,b,'Modeled waterproof floor rectangle; east closure gap separately flagged')
 east_wall=bounds(next(o for o in m['objects'] if o['floor']==0 and o['name']=='West exterior south of stair bay' and bounds(o)[2]<3.3<bounds(o)[3]))[1]
 r['house_wall_face_local_x_mm']=east_wall*1000;r['unclosed_east_strip_mm']=round((b[0]-east_wall)*1000,4);r['house_wall_to_west_panel_mm']=round((b[1]-east_wall)*1000,4)
 rooms.append(r)
# Column projection is computed from exact resized column footprint intersections.
for r in rooms:
 x0,x1,z0,z1=[v/1000 for v in r['bounds_local_mm']];intrusions=[]
 for o in m['objects']:
  if o['floor']!=r['floor'] or o['kind']!='pillar':continue
  a,b,c,d=bounds(o);dx=max(0,min(x1,b)-max(x0,a));dz=max(0,min(z1,d)-max(z0,c))
  if dx*dz>1e-10:intrusions.append({'column':o['name'].split()[0],'projection_ew_mm':round(dx*1000,4),'projection_ns_mm':round(dz*1000,4),'area_m2':dx*dz})
 r['column_intrusions']=intrusions;r['area_after_column_projections_m2']=round(r['area_m2']-sum(v['area_m2'] for v in intrusions),4)
 # Confirm room wall/floor geometry is exactly retained by the last revision.
assert [o for o in before['objects'] if o['kind'] in ['structure','partition','floor'] and o['name']!='West stair-back wall P06–P07']==[o for o in m['objects'] if o['kind'] in ['structure','partition','floor'] and o['name']!='West stair-back wall P06–P07']
g=json.loads((ROOT/'output/structural-survey-2026-11-25/structural-geometry.json').read_text());comparisons=[]
for key,r in [('ST1',rooms[0]),('ST2',rooms[2])]:
 st=g['sunken_boundaries'][key];comparisons.append({'survey_boundary':key,'architectural_room':r['name'],'floor':r['floor'],'beam_clear_ew_mm':st['clear_ew_mm'],'beam_clear_ns_mm':st['clear_ns_mm'],'room_clear_ew_mm':r['ew_mm'],'room_clear_ns_mm':r['ns_mm'],'room_minus_beam_clear_ew_mm':round(r['ew_mm']-st['clear_ew_mm'],4),'room_minus_beam_clear_ns_mm':round(r['ns_mm']-st['clear_ns_mm'],4),'caution':'Beam-to-beam clear spans are not the same datum as finished room clear dimensions. Room walls may sit on beam widths. Survey coordinates remain provisional.'})
report={'date':'2026-11-25','source_sha256':hashlib.sha256(raw).hexdigest(),'scope':'Current private 2D proposal, after 1-inch column-size correction; no geometry changed by this audit.','units':'mm','dimension_order':'East–west × north–south','rounding':'Feet/inches rounded to nearest 1/8 inch; mm values authoritative.','rooms':rooms,'survey_sunken_comparison':comparisons,'findings':['No bathroom wall-to-wall rectangle changed in the column-size correction. P1/P7 local column intrusion reduced.','Ground wet-room floors/panel end planes start at local X7878.2; current house outer west face is X7825, leaving a 53.2 mm closure/floor strip to coordinate.','Upper rear room labels still state 2800 × 1725 mm and Bedroom 1 label 2800 × 1415 mm. These floor/nominal values exceed current face-to-face geometry; audit uses actual wall faces.','Survey has no corresponding measurements for the external ground guest bathroom/powder room. ST1/ST2 identify beam boundaries at ground roof / first floor, not ground wet-room sizes.','ST1 applicability at second-floor slab is unconfirmed; the second rear bathroom has matching architectural geometry but is not independently survey-verified.']}
(OUT/'bathroom-sizes.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Bathroom size check — 25 November 2026','',report['scope'],'','Dimensions below are **east–west × north–south**, in mm. Feet/inches rounded to nearest 1/8 inch. These are model/proposal measurements, not a site size certification.','', '| Floor | Bathroom | Width × depth mm | Approx. feet/inches | Rectangle area m² |','|---|---|---|---|---:|']
for r in rooms:lines.append(f'| {["Ground","First","Second"][r["floor"]]} | {r["name"]} | {r["ew_mm"]:.1f} × {r["ns_mm"]:.1f} | {r["ew_feet_inches_approx"]} × {r["ns_feet_inches_approx"]} | {r["area_m2"]:.3f} |')
lines+=['','## Actual geometry versus nominal labels','', 'Upper rear bathrooms: inner faces X228.6–2950 and Z228.6–1875. The old nominal room/floor label is 2800 ×1725 mm; actual current wall-face size is 2721.4 ×1646.4 mm.','', 'Bedroom 1 bathroom: inner faces X4875–7596.4 and Z6047–7462. Old label is 2800 ×1415 mm; actual width is 2721.4 mm.','', 'Ground sizes in the table describe the existing waterproof floor/panel-defined rectangles. The house wall west face is X7825, while floor and cross-panel east ends are X7878.2. That leaves a **53.2 mm unclosed/unfinished strip**. The full house-wall-to-west-panel span is **1670.35 mm**, rather than the **1617.15 mm** floored span. Do not claim the larger span is a fully enclosed finished room until the strip is coordinated. The strip predates the column correction; separate ground wet-room panels were intentionally held unchanged.','', 'No bathroom walls moved during the latest column correction. The only wall length edit was the ground stair-back wall outside these wet rooms.','', '## Local column projections','']
for r in rooms:
 if r['column_intrusions']:
  for v in r['column_intrusions']:lines.append(f'- {r["name"]}, floor {r["floor"]}: {v["column"]} occupies {v["projection_ew_mm"]:.1f} × {v["projection_ns_mm"]:.1f} mm at the room corner. Wall-face rectangle above excludes neither this column nor fixtures; free plan area after the column is approximately {r["area_after_column_projections_m2"]:.3f} m².')
lines+=['','The P7 projection reduces Bedroom 1 bathroom clear E–W span locally to 2534.5 mm over the southernmost 65 mm. Beyond the column, clear width is 2721.4 mm. Rear bathroom P1 projection is only 1.4 mm wide along the first 186.9 mm from the south inner wall. Fixture footprints are not deducted from the listed room areas.','', '## Survey sunken boundaries','', '| Survey boundary / corresponding first-floor room | Beam clear mm | Current room clear mm | Room minus beam clear mm |','|---|---|---|---|']
for c in comparisons:lines.append(f'| {c["survey_boundary"]} / {c["architectural_room"]} | {c["beam_clear_ew_mm"]:.2f} × {c["beam_clear_ns_mm"]:.2f} | {c["room_clear_ew_mm"]:.2f} × {c["room_clear_ns_mm"]:.2f} | {c["room_minus_beam_clear_ew_mm"]:+.2f} × {c["room_minus_beam_clear_ns_mm"]:+.2f} |')
lines+=['','These are different measurement references: beam-face internal spans versus wall-face room dimensions. Masonry may occupy beam widths, so a room larger than the beam-clear bay is not alone evidence of a clash. Wall/beam placement needs joint coordinate review using the still-provisional survey. ST1/ST2 do not describe the external ground bathrooms. Presence of the same sunken beam layout at other slab levels remains unconfirmed.','', '## Remaining coordination','']+[f'- {v}' for v in report['findings']]+['',f'Source model SHA-256: `{report["source_sha256"]}`. Read-only audit; source hash verified unchanged. Re-run `python3 -m scripts.check_bathroom_sizes`.','']
(OUT/'bathroom-sizes.md').write_text('\n'.join(lines));assert source.read_bytes()==raw
print(json.dumps(rooms,indent=2))
