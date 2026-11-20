"""Read-only R45 model extraction and A3 RFQ drawings. No model edits."""
import json, math, re, hashlib, zipfile
from pathlib import Path
from collections import defaultdict
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import simpleSplit

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/quotation-plans'; OUT.mkdir(exist_ok=True)
SOURCE=ROOT/'output/villa-002-model.json'
m=json.loads(SOURCE.read_text()); ox,oz=m['buildingOrigin']; levels=m['levels']
FLOORS=['Ground floor','First floor','Second floor','Terrace']; codes=['G','F','S','T']
opens=[]
def add(f,name,axis,fixed,start,w,h,sill,typ,notes='Operation / handing to be confirmed',basis='Nominal model opening'):
    opens.append(dict(floor=f,name=name,axis=axis,fixed=fixed,start=start,end=start+w,width=w,height=h,sill=sill,absolute_sill=levels[f]+sill,type=typ,notes=notes,basis=basis))
# Use final objects, not obsolete early wall() calls or rounded names.
for o in m['objects']:
    n=o['name'];f=o['floor']
    if o['kind']!='opening' or f<0 or 'p' not in o:continue
    if not ((' • ' in n and ' × ' in n) or re.match(r'R43 W\d west stair window',n)):continue
    x,y,z=o['p'];w,h,d=o['s'];axis='X' if w>d else 'Z'
    start=(x-ox-w/2) if axis=='X' else (z-oz-d/2)
    fixed=z-oz if axis=='X' else x-ox
    label=n.split(' • ')[0]
    typ='D' if label in ['MD','D1','D2','SD1'] else 'V' if label=='V1' else 'W'
    note='Sliding; track and panel split TBD' if label=='SD1' else 'Operation / handing to be confirmed'
    if label=='FW1':note='Full-height glazing; access/operable panel arrangement unresolved'
    if label.startswith('R43'):note='Stair glazing; see elevation. Safety glazing/guarding TBD'
    add(f,label,axis,fixed,start,max(w,d),h,y-h/2-levels[f],typ,note)
add(0,'Entrance casement','X',11.0886,1.5558,.45,1.524,.9144,'W','Single outward-hinged casement; shown 25 deg open')
add(0,'Living garden door','Z',7.7766,6.25,.94,2.1,0,'D','North-jamb hinge; outward. 900 between modeled jambs')
add(0,'Pooja paired doors','Z',1.4192,9.6878,1.2192,2.95,0,'D','Paired hinges; 1139.2 frame clear; 2 x 566.6 leaves, leaf H2860','Overall frame envelope, not leaf size')
add(0,'Pooja louvred vent','Z',.0484,9.8974,.8,.35,2.45,'V','Open louvres; no glass')
add(0,'Dining glazed doors + transom','Z',.075,5.8588,1.5382,2.95,0,'D','Pair outward; inner door opening 1400 x 2100; leaves 695 x 2050','Overall assembly envelope')
add(1,'Bedroom 1 entry','Z',3.475,6.4488,.8382,2.1,0,'D','North hinge beside P09; shown 80 deg open')
for f in range(4):add(f,'Lift landing doors','Z',.005 if f==3 else .075,4.6468,.9,2.1,0,'D','Two sliding leaves; specialist lift package; do not double count')
add(3,'Stair arrival open passage','Z',3.425,4.845,1.25,2.2,0,'O','Open passage beneath lintel; no door leaf specified','Clear modeled passage')
for title in ['Bathroom','Powder room']:
    obs=[o for o in m['objects'] if o['name']==f'R26 {title} high ventilation louvre']
    x,y,z=obs[0]['p']; add(0,title+' external vent','Z',x-ox,z-oz-.275,.55,.35,1.824,'V','Open louvres; sill 1800 above deck +624')
o=next(o for o in m['objects'] if o['name']=='R26 Powder north panel east jamb')
x,y,z=o['p'];add(0,'Powder room entry','X',z-oz,x+o['s'][0]/2-ox,.7,2.1,.024,'D','External surface slider; leaf 740 x 2080; threshold at deck +624','Clear modeled panel opening')
# Helpful contextual naming for repeated original tags.
for q in opens:
    f=q['floor']; n=q['name']
    if n=='D2':q['name']='Kitchen to utility' if f==0 else ('Bedroom 1 bathroom' if q['axis']=='Z' else 'Rear bathroom entry')
    if n=='D1':q['name']=('Guest to external bathroom' if q['axis']=='Z' else 'Guest bedroom entry') if f==0 else ('Theatre entry' if q['axis']=='Z' else 'Rear bedroom entry')
    if n=='MD':q['name']='Main entrance'
    if n=='KW':q['name']='Kitchen east window'
    if n=='V1':q['name']='Rear bathroom east vent' if q['fixed']<1 else 'Bedroom 1 bathroom west vent'
    if n=='FW1':q['name']='Sit-out north glazing'
    if n=='SD1':q['name']='Theatre / sit-out slider'
    if f==2:q['name']=q['name'].replace('Master','Bedroom 2')
opens.sort(key=lambda q:(q['floor'],q['type'],q['axis'],q['fixed'],q['start'],q['sill']))
counts=defaultdict(int)
for q in opens:
    key=(q['floor'],q['type']);counts[key]+=1;q['id']=f"{codes[q['floor']]}{q['type']}{counts[key]:02}"

def corners(o):
    x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0)
    return [(x-ox+xx*math.cos(a)+zz*math.sin(a),z-oz-xx*math.sin(a)+zz*math.cos(a)) for xx,zz in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
def bounds(o):
    cs=corners(o);return min(x for x,z in cs),min(z for x,z in cs),max(x for x,z in cs),max(z for x,z in cs)
groups=defaultdict(list)
def wallname(o):
    return re.sub(r' (south of vent|north of vent|below vent|above vent|east jamb|west jamb|door header)$','',o['name'])
# A narrow jamb may be shorter than wall thickness. Infer its run direction from
# the longest segment of that named wall, not the jamb's own aspect ratio.
orientations={}
for o in m['objects']:
    if o['floor']<0 or 'p' not in o or o['kind'] not in ['structure','terrace-wall']:continue
    a,b,c,d=bounds(o);key=(o['floor'],wallname(o));span=max(c-a,d-b)
    if key not in orientations or span>orientations[key][0]:orientations[key]=(span,'X' if c-a>d-b else 'Z')
for o in m['objects']:
    if o['floor']<0 or 'p' not in o or o['kind'] not in ['structure','terrace-wall']:continue
    if 'beam' in o['name'].lower() or 'roof closure' in o['name'].lower() or 'lintel' in o['name'].lower():continue
    a,b,c,d=bounds(o);axis=orientations[(o['floor'],wallname(o))][1]
    fixed=(b+d)/2 if axis=='X' else (a+c)/2;th=d-b if axis=='X' else c-a
    name=wallname(o)
    groups[(o['floor'],name,axis,round(fixed,7),round(th,7))].append(o)
connected_groups=[]
for key,obs in sorted(groups.items()):
    axis=key[2];i,j=(0,2) if axis=='X' else (1,3)
    segments=sorted(obs,key=lambda o:bounds(o)[i]);run=[];last=-1e10
    for o in segments:
        bb=bounds(o)
        if bb[i]>last+1e-6 and run:connected_groups.append((key,run));run=[]
        run.append(o);last=max(last,bb[j])
    if run:connected_groups.append((key,run))
walls=[]
for (f,n,axis,fixed,th),obs in connected_groups:
    bs=[bounds(o) for o in obs];start=min(v[0 if axis=='X' else 1] for v in bs);end=max(v[2 if axis=='X' else 3] for v in bs)
    low=min(o['p'][1]-o['s'][1]/2 for o in obs);high=max(o['p'][1]+o['s'][1]/2 for o in obs)
    note='Full run incl. openings; deduct scheduled openings. Height is modeled envelope.'
    if f==3:
        if 'parapet' in n:note='600 solid + 914.4 open SS grill; grill segmented at supports.'
        elif 'solid base' in n:note=f'{(high-low)*1000:.1f} solid + {914.4 if high-low>1 else 1828.8} open terracotta + 60 coping.'
        else:note='Stair masonry; sloping closure above to +13989.2 / +14365.2 at south/north.'
    walls.append(dict(floor=f,name=n,axis=axis,fixed=fixed,start=start,end=end,length=end-start,thickness=th,base=low,top=high,height=high-low,notes=note,objects=obs))
for f in range(4):
    for i,w in enumerate([w for w in walls if w['floor']==f],1):w['id']=f'{codes[f]}M{i:02}'

PDF=OUT/'Villa-R45-All-Floors-Quotation-Plans.pdf'
PW,PH=1190.551,841.89
c=canvas.Canvas(str(PDF),pagesize=(PW,PH));c.setTitle('Villa R45 - All floors dimensioned quotation plans')
INK='#203A42';MUTED='#5D6D73';BLUE='#007D97';RED='#AA563C';page=0
def text(x,y,s,size=9,color=INK):
    c.setFillColor(HexColor(color));c.setFont('Helvetica',size);c.drawString(x,y,str(s))
def lines(x,y,s,width=1060,size=10,leading=16):
    for ln in simpleSplit(s,'Helvetica',size,width):text(x,y,ln,size);y-=leading
    return y
def header(title,sub=''):
    global page
    page+=1;c.setFillColor(HexColor(INK));c.rect(0,PH-72,PW,72,fill=1,stroke=0)
    text(30,PH-32,title,21,'#FFFFFF');text(30,PH-54,sub,10,'#CFDEE2')
    c.setStrokeColor(HexColor('#BBC7CB'));c.line(30,36,PW-30,36)
    text(30,21,'VILLA 002  |  R45 / RFQ-01  |  21 SEP 2026  |  QUOTATION ONLY - NOT FOR CONSTRUCTION / FABRICATION',8)
    text(PW-105,21,f'SHEET {page:02}',9)
def finish():c.showPage()
def mm(v):
    v=round(v*1000,1);return str(int(v)) if v==int(v) else f'{v:.1f}'
def table(headers,rows,widths,x=32,y=735,size=9,rowheight=28):
    c.setFillColor(HexColor(INK));c.rect(x,y-rowheight,sum(widths),rowheight,fill=1,stroke=0)
    xx=x
    for h,w in zip(headers,widths):text(xx+5,y-17,h,size,'#FFFFFF');xx+=w
    y-=rowheight
    for idx,row in enumerate(rows):
        cells=[simpleSplit(str(v),'Helvetica',size,w-10) for v,w in zip(row,widths)]
        hh=max(rowheight,max(len(v) for v in cells)*(size+3)+10)
        c.setFillColor(HexColor('#EDF3F4' if idx%2==0 else '#FFFFFF'));c.rect(x,y-hh,sum(widths),hh,fill=1,stroke=0)
        xx=x
        for cell,w in zip(cells,widths):
            for k,ln in enumerate(cell):text(xx+5,y-14-k*(size+3),ln,size)
            xx+=w
        y-=hh
    return y
def label(x,y,s,size=8,col=INK):
    width=c.stringWidth(s,'Helvetica',size)+6;c.setFillColor(Color(1,1,1,.94));c.rect(x-width/2,y-3,width,size+5,fill=1,stroke=0)
    text(x-width/2+3,y,s,size,col)

header('VILLA / ALL-FLOOR QUOTATION SET','Dimensioned 2D plans, opening schedules, wall setting-out and west stair elevation')
y=735
for title,body in [
('01  SCOPE','Ground, first, second and terrace plans extracted from the current R45 model. Includes wall runs, nominal opening widths/heights, sill/head levels and coordinate locations; external bathroom/powder room; lift landing doors; terrace screens; site gates. No design geometry has been changed.'),
('02  DIMENSION BASIS','All dimensions are millimetres unless marked otherwise. Printed plans are 1:60 at A3 landscape, 100% / actual size. Use written dimensions; do not scale a reduced print. Coordinates are local model X and Z: X increases WEST, Z increases NORTH. North is up; west is left. Origin O is the southeast base reference (X=0, Z=0), not an external finished corner. Exterior faces may extend beyond this datum.'),
('03  HOW TO LOCATE AN OPENING','An X-axis opening runs east-west: fixed coordinate is Z and start/end are X jambs. A Z-axis opening runs south-north: fixed coordinate is X and start/end are Z jambs. Both jamb coordinates are supplied; nearest pillar-face offsets can be calculated from the pillar schedule. Floor sill/head values are relative to the listed FFL. Site and stair elevations use absolute Y above site datum.'),
('04  QUOTATION INSTRUCTIONS','Price one assembly per opening ID; quantity is one each. Lift doors are specialist supply items and should be excluded from general joinery unless specifically requested. Sizes are model openings or explicitly identified assembly envelopes, not production leaf/frame cut sizes. Quote material/system, glass specification, mesh/grills, frame depth, finish, hardware, seals, installation, taxes and delivery separately. Do not assume unknown handing or panel configuration.'),
('05  VERIFICATION BEFORE ORDER','Measured site dimensions and approved architectural/structural drawings are required before fabrication. Model wall/column/beam sizes are conceptual. Verify lintels, tall-door support, glazing safety and guarding, waterproofing, drainage, opening tolerances and lift supplier requirements. Wall schedules give gross run envelopes, not certified masonry quantities; openings, columns, intersections and roof closures require take-off adjustment.'),
('06  CURRENT SOURCE / REVIEW','Source: output/villa-002-model.json and build_model.py, including mainEntranceRevision45, stairWindowRevision44 and terraceRevision42. The JSON overall revision string still says 44; R45 geometry is present. Prior approved traditional Vastu exceptions are preserved. Documentation introduces no directional change; traditional Vastu beliefs are not scientific certification.')]:
    text(35,y,title,12);y=lines(35,y-22,body,1110,10,15)-25
text(35,y,'FLOOR DATUMS',12)
table(['Ground FFL','First FFL','Second FFL','Terrace FFL','External deck'],[[mm(v) for v in levels]+['624']], [220]*5,y=y-12,rowheight=29)
finish()

SCALE=72/25.4*1000/60
def plan(f,mode):
    header(f'{FLOORS[f].upper()} / '+('OPENINGS' if mode=='open' else 'WALL SETTING-OUT'),f'1:60 at A3 landscape  |  FFL +{mm(levels[f])}  |  X west / Z north  |  Dimensions in mm')
    # Fixed view for straightforward floor comparison; west left, east right.
    def pt(x,z):return 110+(10-x)*SCALE,100+(z+1.6)*SCALE
    def poly(pts,fill,stroke='#AAB5B7',lw=.35):
        p=c.beginPath();a,b=pt(*pts[0]);p.moveTo(a,b)
        for q in pts[1:]:p.lineTo(*pt(*q))
        p.close();c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke));c.setLineWidth(lw);c.drawPath(p,fill=1,stroke=1)
    # Slabs are final retained geometry, including west stair strip removal.
    for o in m['objects']:
        if o['floor']!=f:continue
        if o['kind']=='slab' and 'p' in o:poly(corners(o),'#F4F6F6')
    for o in m['objects']:
        if o['floor']!=f or 'p' not in o:continue
        k=o['kind'];lo=o['p'][1]-o['s'][1]/2;hi=o['p'][1]+o['s'][1]/2
        if k in ['structure','terrace-wall'] and lo<=levels[f]+1.15<=hi:poly(corners(o),'#ADB7BA',INK)
        elif k=='terrace-wall' and hi<=levels[f]+1.15:poly(corners(o),'#C2CCCF',INK)
        elif k in ['pillar','terrace-column']:poly(corners(o),'#596C73',INK)
        elif k in ['stairs','q01'] and any(t in o['name'].lower() for t in ['tread','landing','flight']):poly(corners(o),'#E4E9EB','#8B9B9F')
        elif k=='partition' and ('slat' in o['name'] or 'post' in o['name']):poly(corners(o),'#C9B99B')
        elif k=='lift' and ('glaz' in o['name'].lower() or 'post' in o['name'].lower()):poly(corners(o),'#DAEDF2')
    for q in opens:
        if q['floor']!=f:continue
        a=(q['start'],q['fixed']) if q['axis']=='X' else (q['fixed'],q['start'])
        b=(q['end'],q['fixed']) if q['axis']=='X' else (q['fixed'],q['end'])
        c.setStrokeColor(HexColor(BLUE if q['type']!='D' else RED));c.setLineWidth(2.5);c.line(*pt(*a),*pt(*b))
    for r in m['rooms']:
        if r['floor']!=f or mode=='wall':continue
        name=r['name'].replace('Pooja room (4 × 4 ft)','Pooja').replace('Walk-in wardrobe','Dressing').replace('Bedroom 1 vestibule','Vestibule')
        x,z=r['x']-ox,r['z']-oz
        if name=='Drawing':x,z=2.25,9.25
        if name=='Pooja':x,z=.76,10.4
        if name=='Living room':x,z=5.6,9.25
        if name=='Vestibule':x,z=4.1,7.1
        if name=='Bedroom 1 toilet':x,z=6.15,6.78
        if name=='Guest bathroom':name='Guest bath';x,z=8.75,3.7
        if name=='Powder room':name='Powder';x,z=8.72,5.55
        if name=='Utility':x,z=.65,-.90
        label(*pt(x,z),name,8)
    if f==3:
        label(*pt(4.5,9.4),'OPEN TERRACE / KOTA',10)
        label(*pt(1.8,1.9),'OPEN TO SKY',9)
        label(*pt(5.6,1.9),'COVERED BAY',9)
        label(*pt(5.4,4.9),'STAIR VOID',8)
    label(*pt(-.76,5.1),'LIFT',8)
    # Column IDs are provided on every sheet without adding large grid bubbles.
    for pid,x,z,w,d in m['pillars']['layout']:label(*pt(x,z+.20),pid,6)
    # Opening leaders: exterior items distributed in side lanes; internal tags beside opening.
    items=[q for q in opens if q['floor']==f] if mode=='open' else [q for q in walls if q['floor']==f]
    lanes=defaultdict(list)
    for q in items:
        mid=(q['start']+q['end'])/2;x,z=(mid,q['fixed']) if q['axis']=='X' else (q['fixed'],mid)
        side='west' if x>7.70 and q['axis']=='Z' else 'east' if x<.2 and q['axis']=='Z' else 'north' if z>10.9 and q['axis']=='X' else 'south' if z<.15 and q['axis']=='X' else 'inner'
        lanes[side].append((q,x,z))
    for side,rows in lanes.items():
        rows.sort(key=lambda v:v[2] if side in ['west','east','inner'] else v[1]);last=-1000
        for q,x,z in rows:
            a,b=pt(x,z);tx,ty=a,b
            if side in ['west','east']:
                tx=130 if side=='west' else 680;ty=max(b,last+18);last=ty
            elif side in ['north','south']:
                tx=a;ty=pt(0,11.137)[1]+33 if side=='north' else pt(0,0)[1]-35
                if abs(tx-last)<75:ty+=18 if side=='north' else -18
                last=tx
            else:tx=a+22;ty=b+12
            if mode=='open' and q['id']=='GD02':ty=b+28
            if mode=='open' and q['id']=='GD07':tx=a+30;ty=b-10
            caption=q['id'] if mode=='open' else f"{q['id']} {mm(q['length'])}"
            c.setStrokeColor(HexColor(MUTED));c.setLineWidth(.4);c.line(a,b,tx,ty);label(tx,ty,caption,7,BLUE if mode=='open' else INK)
    # Overall base-reference dimensions (not exterior rendered-face extents).
    x0,y0=pt(0,0);x1,y1=pt(7.825,11.137)
    c.setStrokeColor(HexColor(MUTED));c.setLineWidth(.5)
    yy=y0-67;c.line(x1,yy,x0,yy)
    for xx in [x0,x1]:c.line(xx,yy-4,xx,yy+4)
    label((x0+x1)/2,yy+4,'7825 base reference',8)
    xx=92;c.line(xx,y0,xx,y1)
    for yy2 in [y0,y1]:c.line(xx-4,yy2,xx+4,yy2)
    c.saveState();c.translate(xx-8,(y0+y1)/2);c.rotate(90);text(0,0,'11137 base reference',8);c.restoreState()
    label(*pt(0,-.20),'O (0,0)',7)
    c.setLineWidth(1.3);c.line(670,695,670,733);c.line(670,733,666,724);c.line(670,733,674,724);text(666,741,'N',11)
    text(620,672,'WEST <   > EAST',8)
    # Scale bar.
    for i in range(4):
        c.setFillColor(HexColor(INK if i%2==0 else '#FFFFFF'));c.rect(155+i*SCALE,84,SCALE,6,fill=1,stroke=1)
        text(153+i*SCALE,71,str(i*1000),7)
    text(153+4*SCALE,71,'4000 mm',7)
    if mode=='open':
        rows=[[q['id'],q['name'],f"{mm(q['width'])} x {mm(q['height'])}",mm(q['sill'])] for q in items]
        table(['ID','Opening / assembly','W x H','Sill'],rows,[43,174,105,52],x=782,y=748,size=7.5,rowheight=27)
        lines(782,173,'Blue: windows/vents/open passage. Rust: doors. Sills are above this floor FFL. High openings are projected. Stacked stair windows share the same plan position; see elevation.',374,8,12)
        lines(782,110,'Full position, head level, operation and size basis are in the opening schedules. Door swing is specified only where the model establishes it.',374,8,12)
    else:
        rows=[[q['id'],q['axis'],mm(q['length']),mm(q['thickness'])] for q in items]
        table(['Wall','Axis','Gross length','Thickness'],rows,[62,47,120,100],x=810,y=748,size=8,rowheight=23)
        lines(810,145,'Wall tags show overall runs including openings. Setting-out tables give both endpoints and fixed centreline coordinates. Heights and terrace screen build-ups are scheduled separately.',329,8,12)
        lines(810,76,'Columns P01-P12: see common pillar coordinate schedule. No structural certification is implied.',329,8,12)
    finish()
for f in range(4):
    plan(f,'open');plan(f,'wall')

for f in range(4):
    qs=[q for q in opens if q['floor']==f]
    for start in range(0,len(qs),11):
        header(f'{FLOORS[f].upper()} / OPENING POSITION SCHEDULE','All values mm  |  Quantity 1 per ID  |  Fixed = wall centreline coordinate; start/end = opening jamb coordinates')
        rows=[]
        for q in qs[start:start+11]:
            rows.append([q['id'],q['name'],q['axis'],mm(q['fixed']),mm(q['start'])+' / '+mm(q['end']),mm(q['width'])+' x '+mm(q['height']),mm(q['sill'])+' / '+mm(q['sill']+q['height']),q['basis']+'. '+q['notes']])
        y=table(['ID','Description','Axis','Fixed','Start / end','Width x height','Sill / head*','Size basis / operation'],rows,[44,166,35,66,111,113,110,381],size=9,rowheight=45)
        lines(35,min(y-25,160),'*Sill and head are above this floor FFL. Add FFL to obtain absolute Y. Negative/positive positions follow local model coordinates, not compass eastings. Start/end plus fixed coordinate locate each opening independently of ambiguous room labels.',1110,9,14)
        lines(35,90,'Frames, installation gaps, shutter divisions and hardware are not inferred from nominal sizes. FW sit-out glazing has no resolved balcony access panel; obtain a supplier proposal before ordering. No separate balcony door is added to the model.',1110,9,14)
        finish()
for f in range(4):
    ws=[w for w in walls if w['floor']==f]
    for st in range(0,len(ws),15):
        header(f'{FLOORS[f].upper()} / WALL POSITION & HEIGHT SCHEDULE','All values mm  |  Run lengths include openings and may overlap columns / intersecting walls  |  Heights from final modeled solids')
        rows=[]
        for w in ws[st:st+15]:
            rows.append([w['id'],w['name'].replace('R28 ','').replace('R26 ',''),w['axis'],mm(w['fixed']),mm(w['start'])+' / '+mm(w['end']),mm(w['length']),mm(w['thickness']),mm(w['base'])+' / '+mm(w['top']),mm(w['height'])])
        y=table(['ID','Wall run','Axis','Fixed C/L','Start / end','Length','Thick.','Base / top Y','Envelope H'],rows,[48,302,36,81,125,80,73,145,136],size=9,rowheight=32)
        lines(35,min(160,y-25),'X run: fixed Z, X endpoints. Z run: fixed X, Z endpoints. Base/top Y use site datum. Main GF wall envelope is generally 3070 high; upper internal/exterior walls generally 2950 high, subject to listed exceptions. Stair bay walls span different levels.',1100,9,14)
        if f==3:
            lines(35,102,'Terrace: 600 parapets carry 914.4 open SS grill. Perimeter solid bases 914.4 carry 1828.8 open terracotta; stair bases 1828.8 carry 914.4 open terracotta. Add 60 coping to terracotta screens. Block thickness 150; solid thickness 203.2. West headroom closes to sloping roof (see elevation).',1100,9,14)
        else:lines(35,102,'Wall names identify model runs. External bathroom/powder walls are 101.6 panel construction with separate sloping roof closures. Decorative oak screens and lift enclosure glazing are separate fabrication items, not masonry. Do not sum envelope areas as net wall quantities.',1100,9,14)
        finish()

header('COMMON SETTING-OUT / PILLARS & SPECIAL ASSEMBLIES','Local model datum O at southeast base reference  |  All coordinates and dimensions in mm')
table(['Pillar','Centre X','Centre Z','X size','Z size'],[[p,mm(x),mm(z),mm(w),mm(d)] for p,x,z,w,d in m['pillars']['layout']],[75,105,105,105,105],y=738,rowheight=30)
text(568,731,'SPECIAL FABRICATION / QUOTATION ITEMS',12)
yy=704
for s in [
'Lift: maximum overall 1524 x 1524; local X -1524 to 0, Z 4334.8 to 5858.8. Four 900 x 2100 landing openings. Shaft glazing, posts, lift, pit and overhead require specialist design.',
'Pooja south oak screen: overall 1319.2 long, 100 envelope thickness, 2950 high, centre Z 9637.8; X 150 to 1469.2. Slats are open. West paired-door frame is scheduled separately.',
'Drawing/dining oak divider: X 1450 to 3360, centre Z 7622; envelope 1910 long x 80 deep x 2400 high. Open slats; clear passage toward P08 remains.',
'Balcony guards (first and second): front run 5546, returns 915; modeled glass height 900 plus handrail. Guard safety, fixings and compliance need professional review.',
'Terrace canopy R42: support P02/P03/P04/P05/P06/P07/P08/P09. South fall 16%. Roof patches and solar equipment are schematic; use a separate engineered framing quotation.',
'Terrace north/open-edge SS grill: 914.4 above 600 parapet; vertical bars, top/bottom rails, conceptual 40 posts. Measure runs between columns from final model, allowing connections.',
'Wall junctions, column faces, frames and finish build-ups require coordinated details. Pillar sizes listed here are indicative and do not authorize structural construction.'
]:yy=lines(568,yy,s,570,10,15)-18
lines(35,280,'Pillar face coordinate = centre coordinate +/- half of listed size. Opening-to-pillar offsets can be calculated directly from the opening start/end coordinates. Example: main entrance west jamb X3325; P11 east face X3360; nominal opening gap 35 (modeled frame clearance 15).',500,10,16)
lines(35,170,'The project model was reconstructed from visible drawings and successive owner revisions. These schedules intentionally retain exact modeled values (to 0.1 mm for traceability); this precision does not represent site survey accuracy.',500,10,16)
finish()

header('WEST STAIR BAY / FOUR WINDOW ELEVATION','R44 centred windows  |  Absolute Y above site ground  |  Window centre Z4846; common jambs Z4236.4 / Z5455.6')
sx=115;sy=90;sc=43
def ep(z,y):return sx+(z-3.4)*110,sy+(y-3.5)*sc
c.setFillColor(HexColor('#EDF1F2'));a,b=ep(3.745,3.67);aa,bb=ep(6.095,14.3652);c.rect(a,b,aa-a,bb-b,fill=1,stroke=0)
for top in [3.87,5.445,8.595,10.17]:
    a,b=ep(3.745,top-.3);aa,bb=ep(6.095,top);c.setFillColor(HexColor('#7B8D93'));c.rect(a,b,aa-a,bb-b,fill=1,stroke=0);text(32,bb-3,f'Beam +{mm(top)}',9)
for q in [q for q in opens if q['name'].startswith('R43')]:
    a,b=ep(q['start'],q['absolute_sill']);aa,bb=ep(q['end'],q['absolute_sill']+q['height']);c.setFillColor(HexColor('#C5E8EE'));c.setStrokeColor(HexColor(BLUE));c.rect(a,b,aa-a,bb-b,fill=1,stroke=1)
    label((a+aa)/2,(b+bb)/2,q['id'],11,BLUE)
    text(425,b,f'Sill +{mm(q["absolute_sill"])}',9);text(425,bb-5,f'Head +{mm(q["absolute_sill"]+q["height"])}',9)
c.setStrokeColor(HexColor(INK));c.setLineWidth(2);c.line(*ep(3.745,13.9892),*ep(6.095,14.3652))
text(625,730,'STAIR WINDOW SCHEDULE',13)
table(['ID','W x H','Sill Y','Head Y'],[[q['id'],mm(q['width'])+' x '+mm(q['height']),mm(q['absolute_sill']),mm(q['absolute_sill']+q['height'])] for q in opens if q['name'].startswith('R43')],[65,175,115,115],x=625,y=710,rowheight=35)
yy=480
for s in ['All four windows are centered horizontally between P06/P07 inner faces. Their sill/head positions are final R44 values; do not use R43 pre-centering levels.',
'The second window crosses second-floor FFL +7020 in this stair bay. It is a single assembly, scheduled with the first-floor stair zone; do not duplicate it at second floor.',
'No slab crosses the removed western strip X6675-7825, Z3745-6095 at +7020 and +10170. Exposed stair geometry remains. Four beam tops are +3870 / +5445 / +8595 / +10170; provisional depth 300.',
'Top window is centered below the lowest sloping roof-beam underside over its width, +13887.824. Solid west headroom extends to the sloping roof; there are no west breeze blocks.',
'Schematic elevation for pricing and location. Engineer to verify beam/slab support, lintels, frame support, safety glass and fall protection. No structural sizes are approved for manufacture.']:
    yy=lines(625,yy,s,490,10,16)-24
text(120,62,'Elevation is diagrammatic; written dimensions govern.',9)
finish()

header('SITE / GATES & BOUNDARY REFERENCE','Site plan 1:100 at A3 landscape  |  Local model coordinates used for house; site ground Y0')
sp=72/25.4*10
def sitept(x,z):return 80+(16-x)*sp,82+z*sp
def sitepoly(pts,color):
    p=c.beginPath();p.moveTo(*sitept(*pts[0]));
    for v in pts[1:]:p.lineTo(*sitept(*v))
    p.close();c.setFillColor(HexColor(color));c.setStrokeColor(HexColor(INK));c.drawPath(p,fill=1,stroke=1)
sitepoly(m['plot'],'#F4F6F2');sitepoly([(ox,oz),(ox+7.825,oz),(ox+7.825,oz+11.137),(ox,oz+11.137)],'#D5DFE1')
for o in m['objects']:
    if o['kind'] in ['boundary','gate'] and 'p' in o:
        sitepoly([(x+ox,z+oz) for x,z in corners(o)],'#A8BAC0' if o['kind']=='boundary' else '#AA6849')
label(*sitept(ox+3.9,oz+6),'HOUSE',11);label(*sitept(6.1054,22.8),'GATE P',8);label(*sitept(9.65,22.1),'GATE V',8)
text(565,724,'N',13);c.line(570,675,570,715)
rows=[['Pedestrian gate','1200 nominal opening','1176 x 1150 leaf','Centre site X6105.4 / Z22226.9; aligned to main entrance'],['Vehicle folding gate','5400 nominal opening','4 leaves, each 1334 x 1150','West of pedestrian gate; leaf gaps/hinges to be detailed'],['South outer boundary','13142 edge length','150 thick / 3048 high','Height above site ground, not deck'],['West outer boundary','21075 edge length','150 thick / 3048 high','Sloping plot line; do not confuse with inner divider'],['East outer boundary','23286 edge length','150 thick / 600 high','Retained low east boundary'],['North outer boundary','16116 edge length','150 thick / 600 solid','Deduct gates/piers; individual runs in model'],['Inner west divider','South-to-north run','150 thick / top Y928.8','304.8 above deck Y624; separate from outer plot wall']]
table(['Item','Length / opening','Modeled section','Location / basis'],rows,[117,130,148,216],x=545,y=655,size=9,rowheight=42)
lines(545,240,'Gate leaf sizes are illustrative model envelopes. Quote the nominal site opening and obtain verified pier-to-pier measurements, ground clearances, hinge/track details and wind-load design before fabrication. Gate material shown in the model is not a selected procurement specification.',610,10,16)
lines(545,135,'Site polygon is reconstructed, not a cadastral survey. Edge lengths are source reference lengths. Setbacks, boundary ownership and actual ground levels need a measured survey before builder setting-out.',610,10,16)
finish()

header('RFQ RETURN / OUTSTANDING DETAILS','Use this sheet when requesting comparable quotations from builders and fabricators')
yy=733
for title,body in [
('Builder scope','Price wall runs by construction type, separately identifying 203.2 exterior masonry, 100 internal partitions, 101.6 external wet-area panels, terrace solids, open terracotta screens, coping and decorative joinery. Deduct openings/columns correctly. Include lintels, sills, plaster, waterproofing and making good as separate assumptions.'),
('Door / window scope','Return rates against every GD/GW/GV, FD/FW/FV, SD/SW/SV and TD/TW reference. List quantity, measured opening, proposed frame outer size, clear opening, number of leaves, handing, material/profile, glass thickness/type, finish, hardware, insect mesh, grills, installation and warranty. Lift doors must remain a distinct specialist allowance.'),
('Known unresolved fabrication choices','Generic window operation is not specified. Main door handing and tall-door hardware are unresolved. The 3005 x 2750 north sit-out glazing needs an explicit access/operable-panel proposal. Ground dining glazing contains a pair of doors and fixed transom: price as one complete assembly. Pooja leaf dimensions differ from the frame envelope. Threshold levels of external wet areas differ by 24 mm from GF FFL.'),
('Structural coordination','All floor/slab/beam/column modifications, terrace canopy support, tall terracotta screens, stair-bay slab removals, lintels, solar racks, balcony guards and lift structure require an engineer. This RFQ does not resolve those structural designs or authorize fabrication.'),
('Excluded from this measured schedule','Loose furniture, wardrobes/cabinetry, sanitary fixtures, electrical/plumbing, roof steel member take-off, tile quantities, solar electrical design and staircase fabrication are not included in the door/window and masonry schedules. Decorative screens, terrace treatment and gates have reference information only; request detailed shop drawings separately.'),
('Source traceability','All plans use final object geometry. Regular openings are extracted from unrounded object dimensions; special assemblies use the current model metadata and explicit source geometry. Window IDs are unique per physical opening, including stacked stair glazing. Wall envelopes may include offsets and columns and are not net bills of quantities.'),
('Quotation return fields','Supplier / contact: ____________________    Date: ____________________    Lead time: ____________________\nQuoted system / material: ____________________    Warranty: ____________________\nBase amount: ____________________    Tax: ____________________    Installation: ____________________\nSite measurement included: ____________________    Exclusions / deviations: ____________________')]:
    text(35,yy,title.upper(),12);yy=lines(35,yy-21,body,1110,10,16)-23
finish();c.save()

# Machine-readable dimensional record and CAD-compatible linework (model untouched).
data={'issue':'R45 RFQ-01','source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'units':'metres (PDF mm)','datum':'X west, Z north, Y up; local house origin','floor_levels':levels,'openings':opens,'walls':[{k:v for k,v in w.items() if k!='objects'} for w in walls],'pillars':m['pillars']['layout']}
(OUT/'Villa-R45-Dimensional-Register.json').write_text(json.dumps(data,indent=2))
dxf=['0','SECTION','2','HEADER','9','$INSUNITS','70','4','0','ENDSEC','0','SECTION','2','ENTITIES']
def dl(layer,a,b):
    dxf.extend(['0','LINE','8',layer,'10',str(a[0]),'20',str(a[1]),'30','0','11',str(b[0]),'21',str(b[1]),'31','0'])
def dt(layer,x,z,s,h=100):dxf.extend(['0','TEXT','8',layer,'10',str(x),'20',str(z),'30','0','40',str(h),'1',s])
for f in range(4):
    offset=f*15000
    for o in m['objects']:
        if o['floor']!=f or 'p' not in o:continue
        lo=o['p'][1]-o['s'][1]/2;hi=o['p'][1]+o['s'][1]/2
        if not (o['kind'] in ['pillar','terrace-column'] or o['kind'] in ['structure','terrace-wall'] and (lo<=levels[f]+1.15<=hi or o['kind']=='terrace-wall' and hi<=levels[f]+1.15)):continue
        cs=[(offset-x*1000,z*1000) for x,z in corners(o)]
        for a,b in zip(cs,cs[1:]+cs[:1]):dl(codes[f]+'_WALLS',a,b)
    for q in [q for q in opens if q['floor']==f]:
        a=(q['start'],q['fixed']) if q['axis']=='X' else (q['fixed'],q['start']);b=(q['end'],q['fixed']) if q['axis']=='X' else (q['fixed'],q['end'])
        dl(codes[f]+'_OPENINGS',(offset-a[0]*1000,a[1]*1000),(offset-b[0]*1000,b[1]*1000));dt(codes[f]+'_TAGS',offset-(a[0]+b[0])*500,(a[1]+b[1])*500+100,q['id'])
    dt(codes[f]+'_TITLE',offset-7800,12500,FLOORS[f].upper(),200)
dxf+=['0','ENDSEC','0','EOF'];(OUT/'Villa-R45-2D-Reference.dxf').write_text('\n'.join(dxf)+'\n')
(OUT/'README.txt').write_text('VILLA R45 / RFQ-01 / 21 September 2026\n\nPDF is the controlling quotation document. Print A3 landscape at actual size.\nDXF: millimetres, 2D reference wall/column linework and opening IDs; floors laid side by side, each origin 15000 mm apart. CAD X = -model X (west left), CAD Y = model Z (north up). Floor f origin = (f*15000,0). DXF is not a construction or shop drawing.\nJSON: full-precision dimensional register in metres, local model X west / Z north.\nQuote one assembly per ID. Lift doors are specialist items. Do not manufacture from model sizes without survey and approved shop drawings.\nNo existing design/model file was modified.\n')
with zipfile.ZipFile(OUT/'Villa-R45-Quotation-Package.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.suffix in ['.pdf','.dxf','.json','.txt']:z.write(p,p.name)
print(json.dumps({'pages':page,'openings':len(opens),'walls':len(walls),'by_floor':{FLOORS[f]:{'openings':sum(q['floor']==f for q in opens),'wall_runs':sum(w['floor']==f for w in walls)} for f in range(4)},'pdf':str(PDF)},indent=2))
