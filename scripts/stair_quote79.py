"""Supplier quote quantities, alternate landing and no CU, without weights."""
from pathlib import Path
import csv,html
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';src=list(csv.DictReader((O/'alternate-landing-materials.csv').open()));cuts=[]
for r in src:
 if r['section'].startswith(('SHS','RHS')) and not r['item'].startswith('CU '):
  cuts.append(dict(section=r['section'],quantity=int(r['quantity']),each_length_m=float(r['cut_length_mm'])/1000,each_length_ft=float(r['cut_length_mm'])/304.8,total_length_m=float(r['total_length_m']),total_length_ft=float(r['total_length_m'])/.3048))
# Consolidate duplicate support/standoff lengths.
groups={}
for r in cuts:
 key=(r['section'],r['each_length_m']);g=groups.setdefault(key,dict(r,quantity=0,total_length_m=0,total_length_ft=0));g['quantity']+=r['quantity'];g['total_length_m']+=r['total_length_m'];g['total_length_ft']+=r['total_length_ft']
cutlist=list(groups.values());summary=[]
for sec in ['SHS 125 x125 x6 mm','RHS 20 x40 x3 mm','RHS 100 x150 x4 mm']:
 rr=[r for r in cuts if r['section']==sec];length=sum(r['total_length_m'] for r in rr);summary.append(dict(section=sec,quantity=sum(r['quantity'] for r in rr),total_length_m=round(length,3),total_length_ft=round(length/.3048,2)))
plates=[('250 x250 x16 mm; 4 holes diameter22 mm',5,.250,.250)]
plate_rows=[dict(section='MS plate 16 mm',size_mm=s,quantity=q,size_m=f'{a:.3f} x{b:.3f}',size_ft=f'{a/.3048:.3f} x{b/.3048:.3f}') for s,q,a,b in plates]
for name,rr in [('quote-section-totals',summary),('quote-cut-lengths',cutlist)]:
 with (O/(name+'.csv')).open('w',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(rr[0]));wr.writeheader();wr.writerows(rr)
intro='Please quote the following steel materials for the staircase with the alternate 20 ×40 ×3 mm landing frame. Excludes the original landing option and CU upper support, its base plate and hardware. Lengths are net modeled longest blanks/perimeter long points, before kerf, trimming and wastage. Please state supplied stock lengths and cutting charges separately. Feet are decimal feet; 1 ft =0.3048 m.'
def table(rr):
 keys=list(rr[0]);return '<table><tr>'+''.join('<th>'+html.escape(k.replace('_',' '))+'</th>' for k in keys)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(f'{r[k]:.4f}' if isinstance(r[k],float) else str(r[k]))+'</td>' for k in keys)+'</tr>' for r in rr)+'</table>'
page='<!doctype html><meta charset="utf-8"><title>Stair steel quote quantities</title><style>body{font:15px system-ui;color:#203646;margin:32px}table{border-collapse:collapse;width:100%;margin:20px 0}th,td{border:1px solid #cbd6dc;padding:9px;text-align:left}th{background:#edf3f6}p{line-height:1.6;max-width:1000px}@media print{button{display:none}}</style><h1>Staircase steel — quotation list</h1><button onclick="window.print()">Print / save PDF</button><p>'+html.escape(intro)+'</p><h2>Consolidated tube sections</h2>'+table(summary)+'<h2>Plates</h2>'+table(plate_rows)+'<p>Anchor hardware: 20 bolt/nut/washer sets; final sizes and lengths to match the selected anchor system and Ø22 plate holes. Common plate size is for quotation, subject to connection checks. Hole centre spacing is not specified; confirm before drilling. Some concrete/plinth members are modeled only 230 mm wide, so a 250 mm plate has 10 mm overhang each side when centered. Plate hole size is not the concrete drilling size. Anchor diameter, washers, embedment and concrete edge distances require final selection. Steel grade not yet specified.</p><h2>Grouped individual cut lengths</h2>'+table(cutlist)
(O/'staircase-quote.html').write_text(page)
text=['# Staircase steel — quotation list','',intro,'','| Section | Pieces | Total length (m) | Total length (ft) |','|---|---:|---:|---:|']
for r in summary:text.append(f'| {r["section"]} | {r["quantity"]} | {r["total_length_m"]:.3f} | {r["total_length_ft"]:.2f} |')
text+=['','| Plate size | Qty | Size (m) | Size (ft) |','|---|---:|---|---|']
for r in plate_rows:text.append(f'| {r["size_mm"]} | {r["quantity"]} | {r["size_m"]} | {r["size_ft"]} |')
text+=['','Anchor hardware: 20 bolt/nut/washer sets, final sizes/lengths to match the anchor system and Ø22 plate holes. Common plate size for quotation only; hole centre spacing, bearing, concrete edge distances and connections require checking before fabrication. Some reference concrete/plinth members are 230 mm wide, so a centered 250 mm plate overhangs by 10 mm each side. Do not use the plate hole diameter as the concrete drilling size. Steel grade not yet specified.','','| Tube section | Qty | Each length (m) | Each length (ft) |','|---|---:|---:|---:|']
for r in cutlist:text.append(f'| {r["section"]} | {r["quantity"]} | {r["each_length_m"]:.5f} | {r["each_length_ft"]:.4f} |')
(O/'staircase-quote.md').write_text('\n'.join(text)+'\n');print(summary)
