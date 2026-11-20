"""One-sheet dimensional image of current stairs; never edits model geometry."""
from pathlib import Path
import json,re,html
R=Path(__file__).resolve().parents[1];O=R/'output/staircase-only';m=json.loads((R/'output/villa-002-model.json').read_text());st=m['groundStair'];ft=.3048
surfs=st['surfaces'];first_depth=st['firstTreadGoingMetres']/ft;lower_run=first_depth+5*st['lowerGoingMetres']/ft;ris=st['riserMetres']/ft;lower=st['lowerGoingMetres']/ft;upper=st['upperGoingMetres']/ft;lw,ld=[v/ft for v in st['landingSize']]
xmin=min(s['x'][0] for s in surfs);xmax=max(s['x'][1] for s in surfs);zmin=min(s['z'][0] for s in surfs);zmax=max(s['z'][1] for s in surfs)
W,H=2300,1740
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '<defs><marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="#237c92"/></marker></defs>',f'<rect width="{W}" height="{H}" fill="#f2f5f7"/>']
def text(x,y,t,size=23,col='#233e50',anchor='start',weight=400):svg.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{html.escape(str(t))}</text>')
def line(x,y,X,Y,col='#35566b',width=2,extra=''):svg.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{col}" stroke-width="{width}" {extra}/>')
def rect(x,y,w,h,fill='#fff',stroke='#d8e1e7',radius=0):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
def hdim(x,X,y,label,ext_y):
 line(x,ext_y,x,y+8,'#9bb8c4',1);line(X,ext_y,X,y+8,'#9bb8c4',1)
 line(x,y,X,y,'#237c92',2,'marker-start="url(#arrow)" marker-end="url(#arrow)"')
 mid=(x+X)/2;rect(mid-len(label)*6.6,y-17,len(label)*13.2,30,'#fff','#fff');text(mid,y+6,label,21,'#237c92','middle')
def vdim(x,y,Y,label,ext_x):
 line(ext_x,y,x+8,y,'#9bb8c4',1);line(ext_x,Y,x+8,Y,'#9bb8c4',1)
 line(x,y,x,Y,'#237c92',2,'marker-start="url(#arrow)" marker-end="url(#arrow)"')
 svg.append(f'<text transform="translate({x-13},{(y+Y)/2}) rotate(-90)" font-family="Arial,sans-serif" font-size="21" fill="#237c92" text-anchor="middle">{html.escape(label)}</text>')
text(55,60,'VILLA 01 | STAIR DESIGN & DIMENSIONS',40,weight=700)
text(55,104,'All walking dimensions in decimal feet • first step extended for the 3 ft gap from P05',23,col='#587181')
# Exact current mesh axonometric, extracted from the existing renderer output.
rect(45,145,1000,885,radius=12);text(75,189,'01  STEEL ASSEMBLY',27,weight=700)
a=(O/'steel-assembly-metric.svg').read_text();poly='\n'.join(re.findall(r'<polygon\b[^>]*/>',a));svg.append('<g transform="translate(55,235) scale(.83)">'+poly+'</g>')
text(75,228,'Steel frame shown with the extended first tread.',21,col='#587181')
# Plan from every current walking-surface reference.
rect(1075,145,1180,885,radius=12);text(1105,189,'02  PLAN | STEP NUMBERS FOLLOW THE ASCENT',27,weight=700)
sc=70/ft;ox=1170;oy=290
pt=lambda x,z:(ox+(x-xmin)*sc,oy+(zmax-z)*sc)
for sf in surfs:
 x0,x1=sf['x'];z0,z1=sf['z'];x,y=pt(x0,z1);w=(x1-x0)*sc;d=(z1-z0)*sc
 is_land=sf['rise']==7;fill='#fff0d6' if is_land else '#e7f1f6' if sf['rise']<7 else '#e8f1eb' if sf['rise']<18 else '#e9e5f3'
 rect(x,y,w,d,fill,'#557a8e')
 if is_land:
  text(x+w/2,y+d/2-8,'7',26,anchor='middle',weight=700);text(x+w/2,y+d/2+20,'LANDING',17,anchor='middle')
 else:text(x+w/2,y+d/2+7,sf['rise'],22,anchor='middle',weight=700)
plx,pby=pt(xmin,zmin);prx,pty=pt(xmax,zmax)
hdim(plx,prx,pty-60,f'{(xmax-xmin)/ft:.3f} ft overall walking footprint',pty)
vdim(prx+65,pty,pby,f'{(zmax-zmin)/ft:.3f} ft overall',prx)
# Main going runs, landing width, and flight width dimensions.
l0,l1=pt(surfs[0]['x'][0],zmin),pt(surfs[5]['x'][1],zmin)
hdim(l0[0],l1[0],pby+54,f'Lower run = {lower_run:.3f} ft',pby)
land=surfs[6];a0,_=pt(land['x'][0],zmin);a1,_=pt(land['x'][1],zmin)
hdim(a0,a1,pby+54,'3.000 ft',pby)
u0,_=pt(surfs[7]['x'][0],zmax);u1,_=pt(surfs[16]['x'][1],zmax)
hdim(u1,u0,pty-17,f'10 upper goings = {10*upper:.3f} ft',pty)
# Direction arrows at clear mid-flight positions.
yl=pt(0,(surfs[0]['z'][0]+surfs[0]['z'][1])/2)[1]+43
line(l0[0]+80,yl,l1[0]-45,yl,'#ad7424',3,'marker-end="url(#arrow)"')
yu=pt(0,(surfs[7]['z'][0]+surfs[7]['z'][1])/2)[1]+43
line(u0-70,yu,u1+45,yu,'#337d68',3,'marker-end="url(#arrow)"')
text(1220,650,'N ↑',20);text(1220,681,'E ←  W →',16)
text(1110,885,f'First step: 3.281 × {first_depth:.3f} ft | Steps 2–6: 3.281 × {lower:.3f} ft',23)
text(1110,922,f'Each upper step: 3.281 ft wide × {upper:.3f} ft deep',23)
text(1110,959,f'Landing: {lw:.3f} × {ld:.3f} ft | Arrival: 3.281 × {(surfs[-1]["x"][1]-surfs[-1]["x"][0])/ft:.3f} ft',23)
text(1110,998,'Blue: steps 1–6   Gold: landing 7   Green: steps 8–17   Violet: arrival 18',19,col='#587181')
# Developed profile is explicitly unfolded; it is not a physical side elevation.
rect(45,1060,1410,595,radius=12);text(75,1104,'03  UNFOLDED ASCENT | BOTH FLIGHTS IN TRAVEL ORDER',27,weight=700)
text(75,1140,'Profile is unfolded for reading rise/run; the actual stair returns at the landing.',20,col='#587181')
sx=150;base=1580;scale=35;cum=0;profile=[]
for sf in surfs:
 r=sf['rise'];going=first_depth if r==1 else lower if r<7 else lw if r==7 else upper if r<18 else (sf['x'][1]-sf['x'][0])/ft
 y=base-r*ris*scale;x=sx+cum*scale
 line(x,base-(r-1)*ris*scale,x,y,'#527387',3);line(x,y,x+going*scale,y,'#527387',3)
 text(x+going*scale/2,y-10,str(r),16,anchor='middle');cum+=going
line(sx-30,base,sx+cum*scale+10,base,'#a2b6c0',1)
vdim(112,base-18*ris*scale,base,f'Total rise {18*ris:.3f} ft',sx)
hdim(sx,sx+lower_run*scale,base+37,f'Lower run {lower_run:.3f} ft',base)
hdim(sx+(lower_run+lw)*scale,sx+(lower_run+lw+10*upper)*scale,base+37,f'Upper run {10*upper:.3f} ft',base)
text(1020,1200,f'18 equal rises',25,weight=700);text(1020,1240,f'{ris:.3f} ft each',25);text(1020,1274,'≈ 7.15 in each',22,col='#587181');text(1020,1360,f'Landing top',22);text(1020,1395,f'+{7*ris:.3f} ft',25,weight=700);text(1020,1460,'Arrival top',22);text(1020,1495,f'+{18*ris:.3f} ft',25,weight=700)
# Step dimensions schedule.
rect(1485,1060,770,595,radius=12);text(1515,1104,'04  STEP DIMENSIONS | FEET',27,weight=700)
cols=[1515,1760,1925,2100]
for x,t in zip(cols,['STEPS','WIDTH','DEPTH','RISE']):text(x,1160,t,20,col='#587181',weight=700)
rows=[('1','3.281',f'{first_depth:.3f}',f'{ris:.3f}'),('2–6 (each)','3.281',f'{lower:.3f}',f'{ris:.3f}'),('7 landing',f'{lw:.3f}',f'{ld:.3f}',f'{ris:.3f}'),('8–17 (each)','3.281',f'{upper:.3f}',f'{ris:.3f}'),('18 arrival','3.281',f'{(surfs[-1]["x"][1]-surfs[-1]["x"][0])/ft:.3f}',f'{ris:.3f}')]
for i,row in enumerate(rows):
 y=1215+i*52;line(1515,y+16,2225,y+16,'#dce5ea',1)
 for x,t in zip(cols,row):text(x,y,t,23)
text(1515,1455,'SUPPORT POSITIONS',21,col='#587181',weight=700)
for i,(label,x,z) in enumerate([('C1',*m['stairSteelRevision67']['C1PostXZ']),('CP',*m['stairSteelRevision67']['centralPostXZ'])]):text(1515,1498+38*i,f'{label}: local X {x/ft:.3f} ft; Z {z/ft:.3f} ft',22)
text(1515,1598,'Coordinates use the house local origin, not a step edge.',18,col='#587181')
text(55,1703,'Model coordination image • dimensions rounded to 0.001 ft • source millimetres govern • connection/anchorage design remains pending',22,col='#587181')
svg.append('</svg>');(O/'stair-design-dimensions-feet.svg').write_text('\n'.join(svg))
(O/'stair-design-dimensions-feet.json').write_text(json.dumps({'riserFeet':ris,'totalRiseFeet':18*ris,'firstTreadGoingFeet':first_depth,'firstTreadP05GapFeet':st['firstTreadP05GapMetres']/ft,'lowerGoingFeet':lower,'upperGoingFeet':upper,'landingFeet':[lw,ld],'footprintFeet':[(xmax-xmin)/ft,(zmax-zmin)/ft],'source':'output/villa-002-model.json','modelEdited':False},indent=2))
print('Saved dimensioned stair sheet SVG')
