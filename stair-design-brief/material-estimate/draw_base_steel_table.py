from pathlib import Path
import json,html
R=Path(__file__).resolve().parents[2]
d=json.loads((Path(__file__).parent/'takeoff.json').read_text());rows=d['rows'][:14]; d['net']=sum(r[3] for r in rows)
s=['<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="1574" viewBox="0 0 2000 1574">']
def rect(x,y,w,h,f):s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>')
def t(x,y,v,size=24,b=False,col='#203449'):
 for i,l in enumerate(str(v).split('\n')):s.append(f'<text x="{x}" y="{y+i*size*1.2}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{"bold" if b else "normal"}" fill="{col}">{html.escape(l)}</text>')
rect(0,0,2000,1574,'#f3f6f8');t(45,63,'VILLA STAIR — BASE STRUCTURE STEEL ONLY',39,True)
t(45,106,'Q01 quotation basis • 23 September 2026 • Excludes all railing steel • Dimensions in mm unless stated',24)
rect(45,132,1910,57,'#fff0de');t(63,168,'PROVISIONAL PRICING SIZES — structural verification required before purchase / fabrication.',24,True,'#a45326')
x=[45,405,835,1280,1455,1655,1955];y=214
rect(45,y,1910,58,'#193b50')
for a,v in zip(x,['Steel item','Section / dimensions','Quantity / length','Weight kg','Rate ₹/kg','Cost ₹']):t(a+15,y+37,v,24,True,'#fff')
for i,r in enumerate(rows):
 name,size,q,w,lo,hi,c1,c2=r
 if i==1:q='2 posts; 2.8 m total'
 if i==3:q='30 × 1000 + 2 × 914.4\n31.829 m total'
 if i==8:size='12 mm plate, 840 long\ntaper 70–250 deep'
 if i==7:size='250 × 150 × 8\ntriangular cleats'
 if i==9:size='840 × 150 × 8'
 if i==13:size='6–10 mm plate'
 if i==14:q='18 × 1100; 19.8 m'
 if i==15:q='2 × 16 m; 32 m'
 if i==16:q='145 × 1000; 145 m'
 if i==17:size='100 × 100 × 8 plate'
 size=size.replace('x',' × ').replace('RHS50','RHS 50').replace('SHS40','SHS 40')
 yy=y+58+i*64;rect(45,yy,1910,64,'#fff' if i%2==0 else '#e8eef2')
 vals=[name,size,q,f'{w:.1f}',f'{lo}–{hi}',f'{c1:,.0f}–{c2:,.0f}']
 for j,v in enumerate(vals):t(x[j]+15,yy+(26 if '\n' in v else 40),v,22,j==3)
 s.append(f'<path d="M45 {yy+64} H1955" stroke="#c9d3dc"/>')
yy=y+58+len(rows)*64
lo=sum(r[6] for r in rows);hi=sum(r[7] for r in rows)
rect(45,yy+10,1910,64,'#d7e9ed');t(62,yy+52,'TOTAL BEFORE WASTE',25,True);t(1295,yy+52,f'{d["net"]:,.1f}',25,True);t(1670,yy+52,f'{lo:,.0f}–{hi:,.0f}',24,True)
rect(45,yy+79,1910,64,'#c7e0e5');t(62,yy+120,'CUT-TO-SIZE BUDGET INCLUDING 10% WASTE',25,True);t(1295,yy+120,f'{d["net"]*1.1:,.1f}',25,True);t(1670,yy+120,f'{lo*1.1:,.0f}–{hi*1.1:,.0f}',24,True)
t(45,1366,'RHS = rectangular hollow section  •  SHS = square hollow section  •  Estimated material costs only',23)
t(45,1405,'Weights are theoretical allowances; confirm supplier-certified masses. Rates are budget estimates, not firm quotations.',23)
t(45,1444,'Excludes nuts/bolts, anchors, paint, labour, delivery and tax. Wedge weights are finished triangles, before cutting waste.',23)
t(45,1483,'Includes stringers, 2 main posts, landing frames, tread supports/pans and connections. No railing components.',23)
t(45,1529,'Steel grades for pricing: IS 4923 YSt 310 hollow sections; IS 2062 E250 plate. Final sections and connections by engineer.',22)
s.append('</svg>');(R/'output/images/Villa-Stair-Base-Steel-Only.svg').write_text('\n'.join(s))
