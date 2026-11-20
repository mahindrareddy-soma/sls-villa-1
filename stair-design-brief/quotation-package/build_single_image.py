from pathlib import Path
import xml.etree.ElementTree as ET
from html import escape
R=Path('/Users/mahindrasoma/Documents/ChatGPT/Villa 3D Model')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1700" viewBox="0 0 1800 1700">']
def rect(x,y,w,h,f='#ffffff',stroke='#c6d3dc'):s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{stroke}"/>')
def txt(x,y,t,size=22,col='#193047',bold=False):
 for i,l in enumerate(t.split('\n')):s.append(f'<text x="{x}" y="{y+i*size*1.3}" font-family="Arial,sans-serif" font-size="{size}" fill="{col}" font-weight="{"bold" if bold else "normal"}">{escape(l)}</text>')
def embed(file,x,y,w,h,vb):
 root=ET.parse(file).getroot();inner=''.join(ET.tostring(c,encoding='unicode') for c in root)
 s.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" preserveAspectRatio="none" overflow="hidden">{inner}</svg>')
rect(0,0,1800,1700,'#f3f6f8')
txt(40,55,'VILLA / U-SHAPED FLOATING STEEL STAIR',36,bold=True)
txt(40,94,'FABRICATOR BUDGET QUOTE  |  Q01-S  |  15 SEP 2026  |  MOKILA, HYDERABAD  |  ALL DIMENSIONS IN mm',19)
rect(40,114,1720,57,'#fff0df','#d5a67a')
txt(57,150,'QUOTATION ONLY — steel sizes are provisional allowances; engineer approval required before fabrication.',22,'#a34f20',True)
embed(R/'stair-design-brief/20-riser-aligned-landing/01-support-diagram.svg',40,195,900,780,'35 120 1000 865')
embed(R/'stair-design-brief/20-riser-aligned-landing/02-position-and-fit.svg',960,195,800,780,'35 130 930 820')
rect(40,986,1720,103,'#dceef0')
txt(60,1018,'20 RISERS × 163.5 = 3270 TOTAL RISE  |  280 TREAD GOING  |  CLOCKWISE ASCENT',25,'#087f8c',True)
txt(60,1053,'6 lower treads → L1 (+1144.5) → one tread (+1308) → L2 (+1471.5) → 10 upper treads → floor (+3270)',21)
txt(40,1130,'PROVISIONAL STEEL SCHEDULE — PRICING BASIS, NOT CALCULATED MEMBER SIZES',23,bold=True)
rows=[('S1 / S2 / S3  Mono-stringers','RHS 250 × 150 × 8','Lower / upper / rising turn'),('C1 / C2  Main structural posts','SHS 150 × 150 × 8','Exactly 2; base alignment to survey'),('LF  Landing frames','RHS 150 × 75 × 6','Platforms 914.4 E–W × 1000 N–S'),('TA  Tread support arms','RHS 80 × 40 × 4','Two per standard tread'),('TP / LD  Tread pans / decks','6 mm plate','17 treads + 2 landings'),('TW  Steel wedge brackets','8 mm plate; 250 × 150 blanks','32 pieces; final profile engineered'),('N1  Floating nose allowance','12 mm webs + 8 mm flanges','840 long; tapered 70–250 depth'),('BP / CP  Connection plate stock','20 mm base / 16 mm end plates','Sizes, holes, anchors and welds TBD')]
ys=1148
for i,(a,b,c) in enumerate(rows):
 y=ys+i*40;rect(40,y,1720,40,'#ffffff' if i%2==0 else '#eaf0f4');txt(55,y+27,a,20);txt(640,y+27,b,20,bold=True);txt(1160,y+27,c,19)
txt(40,1505,'A1: verify guest-side RC support  •  A2: first-floor RC beam  •  C1: tread 3/4  •  C2: second landing',21,bold=True)
txt(40,1544,'No ground leg beneath first tread: tapered nose assembly requires design. Do not anchor into unverified masonry.',20)
txt(40,1577,'SITE CHECK: 2280 N–S envelope is 28 / 78 mm beyond modeled ground / upper-wall space; resolve before fabrication.',20,'#a34f20',True)
txt(40,1609,'Confirm clear widths, beam connections, door swing, post bearings and guards. Upper-stair clearance accepted per owner.',20)
txt(40,1655,'Use with Villa-Stair-RFQ-Q01.pdf for quantities, finish options and connection scope. Do not scale or cut from this image.',19)
s.append('</svg>')
(R/'output/images/Villa-Stair-Fabricator-Q01-S.svg').write_text('\n'.join(s))
