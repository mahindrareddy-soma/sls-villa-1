"""Shareable tube-section quote image without quantities or weights."""
from pathlib import Path
import csv,html
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';rows=list(csv.DictReader((O/'quote-section-totals.csv').open()))
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1190" viewBox="0 0 1400 1190"><rect width="1400" height="1190" fill="#f5f7fa"/>']
def text(x,y,s,size=28,fill='#243a49',weight='400'):
 svg.append(f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}">{html.escape(s)}</text>')
text(70,92,'STAIRCASE • TUBE MATERIAL QUOTATION',43,weight='700');text(70,139,'Consolidated sections and total required lengths',27,fill='#61727e')
labels=[['S1 / S2 — lower and upper stringers','L1 / L2 — landing branches; LB — P06–P07 beam','C1 / CP posts; vertical link; upper landing standoffs'],['Lower and upper tread-frame perimeter rails','Tread-frame middle rails','Alternate landing perimeter and middle rails'],['Lower and upper tread-support pipes','Alternate landing lower support stubs','150 mm side along stringer / north–south at stubs']]
names=['125 × 125 × 6 mm SHS','20 × 40 × 3 mm RHS','100 × 150 × 4 mm RHS'];aliases=['Metric square section • 6 mm wall','20 × 40 mm • 3 mm wall','Metric rectangular section • 4 mm wall']
for i,r in enumerate(rows):
 y=182+i*282;svg.append(f'<rect x="60" y="{y}" width="1280" height="256" rx="15" fill="white" stroke="#d6e0e7"/>');svg.append(f'<rect x="60" y="{y}" width="8" height="256" rx="4" fill="#28738c"/>')
 text(94,y+51,names[i],35,weight='700');text(94,y+88,aliases[i],24,fill='#61727e')
 text(950,y+54,f'{float(r["total_length_m"]):.3f} m',38,weight='700');text(950,y+94,f'{float(r["total_length_ft"]):.2f} ft',30,fill='#28738c',weight='700')
 text(94,y+133,'COVERS',19,fill='#61727e',weight='700')
 for j,s in enumerate(labels[i]):text(94,y+168+j*32,s,25)
text(70,1083,'Excludes original landing frame and CU upper support.',25,weight='700');text(70,1124,'Net modeled lengths • add cutting / trimming allowance separately.',24,fill='#61727e');text(70,1160,'Feet shown as decimal feet. Steel grade to be confirmed.',23,fill='#61727e')
svg.append('</svg>');(O/'tube-sections-quote.svg').write_text('\n'.join(svg))
