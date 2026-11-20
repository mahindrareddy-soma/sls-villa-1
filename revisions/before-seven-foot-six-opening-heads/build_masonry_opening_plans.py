"""Read-only, current-model wall/opening extraction. Four A2 pages, one per floor."""
import json, math, re, hashlib, copy, sys
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf'; OUT.mkdir(exist_ok=True)
SOURCE=ROOT/'output/villa-002-model.json'
MODEL=json.loads(SOURCE.read_text()); OX,OZ=MODEL['buildingOrigin']; LEVELS=MODEL['levels']
PDF=OUT/'Villa-Walls-and-Opening-Setting-Out.pdf'
PW,PH=1683.78,1190.55
SCALE=72/25.4*1000/50
INK='#24343C'; BLUE='#086E92'; GRAY='#D5D9DB'; LIGHT='#EEF3F5'; MUTED='#556772'; ORANGE='#A45424'
def axis_aligned(o):
    o=copy.deepcopy(o)
    angle=o.get('rot',0)
    if abs(angle)>1e-8:
        assert abs(math.sin(2*angle))<1e-6, ('Non-orthogonal wall needs dedicated extraction',o['name'])
        w,h,d=o['s'];co=abs(math.cos(angle));si=abs(math.sin(angle))
        o['s']=[w*co+d*si,h,w*si+d*co];o['rot']=0
    return o

wall_objects=[]
for o in MODEL['objects']:
    if not o.get('wallSpecification') or o['floor'] not in range(4) or 'p' not in o:continue
    if o['name'].startswith(('R25 ','R27 ')) or 'roof closure' in o['name'].lower():continue
    if o['floor']==0 and (o['name'].startswith('R26 ') or o['name']=='Pooja front lining'):continue
    wall_objects.append(axis_aligned(o))

def wallname(name):
    return re.sub(r' (south of vent|north of vent|below vent|above vent|east jamb|west jamb|door header)$','',name)

def bb(o):
    x,y,z=o['p'];w,h,d=o['s']
    return [x-OX-w/2,z-OZ-d/2,x-OX+w/2,z-OZ+d/2]

def mm(v):
    n=round(v*1000,1)
    return str(int(n)) if n==int(n) else f'{n:.1f}'

# Wall run orientation follows geometry, never a directional word in its name.
orient={}
for o in wall_objects:
    k=(o['floor'],wallname(o['name']));w,d=o['s'][0],o['s'][2]
    if k not in orient or max(w,d)>orient[k][0]:orient[k]=(max(w,d),0 if w>d else 2)
groups=defaultdict(list)
for o in wall_objects:
    f=o['floor'];n=wallname(o['name']);axis=orient[(f,n)][1]
    normal=2 if axis==0 else 0
    fixed=o['p'][normal]-(OZ if normal==2 else OX)
    groups[(f,n,axis,round(fixed,6),round(o['s'][normal],6))].append(o)
WALLS=[]
for (f,n,axis,fixed,th),obs in sorted(groups.items()):
    def interval(o):
        org=OX if axis==0 else OZ
        return o['p'][axis]-org-o['s'][axis]/2,o['p'][axis]-org+o['s'][axis]/2
    runs=[];current=[];last=-1e6
    for o in sorted(obs,key=lambda o:interval(o)[0]):
        a,b=interval(o)
        if a>last+1e-5 and current:runs.append(current);current=[]
        current.append(o);last=max(last,b)
    if current:runs.append(current)
    for run in runs:
        a=min(interval(o)[0] for o in run);b=max(interval(o)[1] for o in run)
        lo=min(o['p'][1]-o['s'][1]/2 for o in run);hi=max(o['p'][1]+o['s'][1]/2 for o in run)
        WALLS.append(dict(floor=f,name=n,axis=axis,fixed=fixed,start=a,end=b,length=b-a,th=th,height=hi-lo,base=lo,objects=run))
for f in range(4):
    for i,w in enumerate([w for w in WALLS if w['floor']==f],1):w['id']=f'M{i:02}'

OPEN=[]
def add(f,name,axis,fixed,start,width,height,sill,typ,granite=False,source='current model'):
    OPEN.append(dict(floor=f,name=name,axis=axis,fixed=fixed,start=start,end=start+width,width=width,height=height,sill=sill,head=sill+height,type=typ,granite=granite,source=source))
# Granite metadata is the current finished-aperture register and includes vents,
# stationary casement bounds and all four stair fixed lights.
for g in MODEL['fourSideGraniteOpenings']['openings']:
    f=g['floor'];axis=g['axis'];normal=2 if axis==0 else 0;p=g['p'];name=g['name'].split(' • ')[0]
    typ='V' if ('vent' in name.lower() or name=='V1') else 'F' if ('fixed' in name.lower() or name=='FW1') else 'W'
    name={'KW':'Kitchen east','V1':'Ventilator','FW1':'North fixed glazing'}.get(name,name)
    add(f,name,axis,p[normal]-(OZ if normal==2 else OX),p[axis]-(OX if axis==0 else OZ)-g['width']/2,g['width'],g['height'],p[1]-g['height']/2-LEVELS[f],typ,True)
# North balcony doors have operable glass leaves: recover the stationary
# finished aperture from the coordinated registry, including fixed transom.
for row in MODEL.get('northSitoutBalconyEntrances',{}).get('floors',[]):
    d=row['door']
    add(row['floor'],d['name'],0,row['fixed'],d['start'],d['width'],d['height'],0,'D',False,
        source=f"Inward glazed door with shared side-window mullion. Door module head 2400 mm plus fixed transom to 2750 mm. Modeled frame clear {mm(d['frameClearWidth'])} mm, or {mm(d['modeledClearWidthAt90'])} mm with the leaf at 90 degrees.")
    OPEN[-1]['doorModuleHead']=d['doorModuleHead']
    OPEN[-1]['sharedBalconyFrame']=bool(row.get('sharedMullion'))
# Only extant nominal door panes; second-floor theater doors are absent.
for o in MODEL['objects']:
    n=o['name'];f=o['floor']
    if o['kind']!='opening' or o['mat']!='wood' or not (' • ' in n and ' × ' in n):continue
    axis=0 if o['s'][0]>o['s'][2] else 2;normal=2 if axis==0 else 0
    label=n.split(' • ')[0];x=o['p'][0]-OX;z=o['p'][2]-OZ
    if label=='MD':label='Main entrance'
    elif label=='D1':label='Guest bedroom entry' if f==0 and axis==0 else 'Guest / bathroom door' if f==0 else 'Rear bedroom entry'
    elif label=='D2':label='Kitchen / utility door' if f==0 else 'Bathroom door'
    add(f,label,axis,o['p'][normal]-(OZ if normal==2 else OX),o['p'][axis]-(OX if axis==0 else OZ)-o['s'][axis]/2,o['s'][axis],o['s'][1],o['p'][1]-o['s'][1]/2-LEVELS[f],'D')
    entry=MODEL['guestBedroomRevision'].get('entryDoor')
    if label=='Guest bedroom entry' and entry:
        OPEN[-1]['columnGap']=entry['gapToP05']
        OPEN[-1]['source']="Finished opening abuts the P05 face (0 mm)."
# Stationary frames recover the opening instead of the rotated door leaves.
frames=[o for o in MODEL['objects'] if o['name']=='Living garden door frame' and o['s'][1]>1]
zs=sorted(set(o['p'][2] for o in frames));assert len(zs)==2
add(0,'Living garden door',2,frames[0]['p'][0]-OX,zs[0]-OZ,zs[1]-zs[0],2.1,0,'D')
frames=[o for o in MODEL['objects'] if o['floor']==1 and o['name']=='D1 frame' and o['s'][1]>1 and abs(o['p'][0]-OX-3.475)<1e-6]
zs=sorted(set(o['p'][2] for o in frames));assert len(zs)==2
add(1,'Bedroom 1 entry',2,3.475,zs[0]-OZ,zs[1]-zs[0],2.1,0,'D')
jambs=[o for o in MODEL['objects'] if o['name']=='Pooja west double-door jamb'];zs=sorted(o['p'][2] for o in jambs)
# Jambs are inset 20 mm each side of the full assembly width.
add(0,'Pooja paired-door assembly',2,jambs[0]['p'][0]-OX,zs[0]-OZ-.020,zs[-1]-zs[0]+.040,2.95,0,'D',source='overall frame envelope; timber opening')
transom=next(o for o in MODEL['objects'] if o['name']=='R49 Dining full-bay door transom')
add(0,'Dining door + transom',2,transom['p'][0]-OX,transom['p'][2]-OZ-transom['s'][2]/2,transom['s'][2],2.97,0,'D',source='1400 door width / 2100 door head; transom above')
jamb=next(o for o in MODEL['objects'] if o['name']=='R26 Powder north panel east jamb')
add(0,'Powder sliding door',0,jamb['p'][2]-OZ,jamb['p'][0]+jamb['s'][0]/2-OX,.7,2.1,.024,'D',source='700 nominal clear; deck +24 above house FFL')
lintel=axis_aligned(next(o for o in MODEL['objects'] if o['name']=='R28 Headroom arrival lintel'))
add(3,'Headroom open passage',2,lintel['p'][0]-OX,lintel['p'][2]-OZ-lintel['s'][2]/2,lintel['s'][2],lintel['p'][1]-lintel['s'][1]/2-LEVELS[3],0,'O',source='underside of current modeled lintel')
OPEN=[o for o in OPEN if not (o['floor']==0 and (o['name'].startswith('R26 ') or o['name'] in ['Powder sliding door','Pooja paired-door assembly']))]
for f in range(4):
    obs=sorted([o for o in OPEN if o['floor']==f],key=lambda q:(q['axis'],q['fixed'],q['start'],q['sill']))
    counts=defaultdict(int)
    for o in obs:
        counts[o['type']]+=1;o['id']=o['type']+f'{counts[o["type"]]:02}'
        hosts=[w for w in WALLS if w['floor']==f and w['axis']==o['axis'] and abs(w['fixed']-o['fixed'])<.08 and w['start']-1e-5<=o['start'] and w['end']+1e-5>=o['end']]
        host=min(hosts,key=lambda w:abs(w['fixed']-o['fixed'])) if hosts else None
        o['host']=host['id'] if host else '--';o['offset']=o['start']-host['start'] if host else None
    OPEN=[o for o in OPEN if o['floor']!=f]+obs

# HTML source refresh can extract current data without rewriting the PDF.
if '--data-only' in sys.argv:
    data_path=OUT/'masonry-setting-out-data.json'
    previous=json.loads(data_path.read_text()) if data_path.exists() else {}
    current_walls=[{k:v for k,v in w.items() if k!='objects'} for w in WALLS]
    same_geometry=previous.get('walls')==current_walls and previous.get('openings')==OPEN
    data=dict(sourceSHA256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scale='1:50 at A2 100%',presentation='Horizontal mirror of model coordinates for owner-requested N up, E right, W left; source model unchanged',directions=dict(top='N',right='E',bottom='S',left='W'),idLabelsDisplayed=False,schedulesDisplayed=False,walls=current_walls,openings=OPEN,pages=previous.get('pages',[]) if same_geometry else [])
    data_path.write_text(json.dumps(data,indent=2))
    print(json.dumps(dict(data=str(data_path),wallRuns=len(WALLS),openings=len(OPEN),geometryUnchanged=same_geometry,pdfRewritten=False)))
    sys.exit(0)

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import simpleSplit

c=canvas.Canvas(str(PDF),pagesize=(PW,PH));c.setTitle('Villa - Direct Dimension Masonry Floor Plans');c.setAuthor('Villa model extraction')
def txt(x,y,s,size=10,col=INK,bold=False):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(col));c.drawString(x,y,str(s))
def line(x1,y1,x2,y2,col=INK,width=.6):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x1,y1,x2,y2)
def wrapped(x,y,s,width,size=9,leading=13,col=MUTED):
    for ln in simpleSplit(s,'Helvetica',size,width):txt(x,y,ln,size,col);y-=leading
    return y

reports=[]
for f,title in enumerate(['GROUND FLOOR','FIRST FLOOR','SECOND FLOOR','TERRACE']):
    walls=[w for w in WALLS if w['floor']==f];ops=[o for o in OPEN if o['floor']==f]
    c.setFillColor(HexColor(INK));c.rect(0,PH-78,PW,78,fill=1,stroke=0)
    txt(38,PH-34,title+' / MASONRY OPENINGS',23,'#FFFFFF',True)
    issue = '17 NOV 2026' if f < 3 else '20 OCT 2026'
    txt(39,PH-57,f'DIRECT DIMENSIONS IN mm  |  FFL site +{LEVELS[f]:.3f} m  |  {issue}',11,'#DCE8EC')
    txt(PW-234,PH-33,f'{f+1} / 4   A2 LANDSCAPE',12,'#FFFFFF',True)
    txt(PW-234,PH-56,'1:50 AT 100% PRINT SIZE',10,'#DCE8EC')
    allb=[bb(o) for w in walls for o in w['objects']]
    xmin=min(b[0] for b in allb);xmax=max(b[2] for b in allb);zmin=min(b[1] for b in allb);zmax=max(b[3] for b in allb)
    mx=(xmin+xmax)/2;mz=(zmin+zmax)/2
    # Owner's drawing convention: N up, E right, W left. Mirror presentation only.
    def xy(x,z):return PW/2-(x-mx)*SCALE,650+(z-mz)*SCALE
    def rect(x,z,w,d,fill,stroke=None,lw=.5):
        a,b=xy(x,z);a2,b2=xy(x+w,z+d)
        c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke or fill));c.setLineWidth(lw);c.rect(min(a,a2),min(b,b2),abs(a2-a),abs(b2-b),fill=1,stroke=bool(stroke))
    for w in walls:
        for o in w['objects']:
            a,b,d,e=bb(o);rect(a,b,d-a,e-b,GRAY)
    for o in ops:
        t=.28 if o['host']!='--' else .14
        if o['axis']==0:rect(o['start'],o['fixed']-t/2,o['width'],t,'#FFFFFF')
        else:rect(o['fixed']-t/2,o['start'],t,o['width'],'#FFFFFF')
        for offset in [-.045,.045]:
            a,b=xy(o['start'],o['fixed']+offset) if o['axis']==0 else xy(o['fixed']+offset,o['start'])
            d,e=xy(o['end'],o['fixed']+offset) if o['axis']==0 else xy(o['fixed']+offset,o['end'])
            c.setDash(3,2) if o['sill']>1.4 else c.setDash()
            line(a,b,d,e,BLUE,1.0)
        c.setDash()
    occupied=[];dimension_records=[]
    # Annotation backgrounds must never erase masonry or create apparent gaps.
    for w in walls:
        for o in w['objects']:
            a,b,d,e=bb(o);x0,y0=xy(a,b);x1,y1=xy(d,e)
            occupied.append((min(x0,x1)-2,min(y0,y1)-2,max(x0,x1)+2,max(y0,y1)+2))
    def plain_block(anchor,lines,color=INK,size=11,prefer=(1,0),radius=35):
        tw=max(c.stringWidth(s,'Helvetica',size) for s in lines)+12;th=len(lines)*(size+4)+5
        ax,ay=anchor
        candidates=[]
        for dist in [radius,radius+30,radius+65,radius+105,radius+155,radius+210,radius+270,radius+340]:
            dx,dy=prefer
            candidates.extend([(ax+dx*dist,ay+dy*dist),(ax+dx*dist,ay+dy*dist+32),(ax+dx*dist,ay+dy*dist-32)])
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:candidates.append((ax+dx*130,ay+dy*90))
        for dx in [-140,140,-230,230,-330,330,-430,430]:
            for dy in [0,45,-45,90,-90,140,-140]:candidates.append((ax+dx,ay+dy))
        chosen=None
        for cx,cy in candidates:
            rr=(cx-tw/2,cy-th/2,cx+tw/2,cy+th/2)
            if rr[0]<45 or rr[2]>PW-45 or rr[1]<180 or rr[3]>PH-94:continue
            if any(rr[0]<p[2]+10 and rr[2]>p[0]-10 and rr[1]<p[3]+8 and rr[3]>p[1]-8 for p in occupied):continue
            chosen=(cx,cy,rr);break
        assert chosen, ('No non-overlapping dimension annotation',f,lines)
        cx,cy,rr=chosen;occupied.append(rr)
        # Plain dimension text with a thin leader, no ID tags or boxed labels.
        edge_x=min(max(ax,rr[0]),rr[2]);edge_y=min(max(ay,rr[1]),rr[3])
        line(ax,ay,edge_x,edge_y,color,.45)
        c.setFillColor(HexColor('#FFFFFF'));c.rect(rr[0],rr[1],tw,th,fill=1,stroke=0)
        for j,s in enumerate(lines):
            width=c.stringWidth(s,'Helvetica',size)
            txt(cx-width/2,rr[3]-size-2-j*(size+4),s,size,color,j==0)
        dimension_records.append(dict(text=lines,rectangle=rr))
    def dim(a,b,offset,text=None,color=MUTED,size=9,write=True):
        x1,y1=xy(*a);x2,y2=xy(*b)
        horizontal=abs(y1-y2)<1e-5
        rr=None
        if write and text:
            width=c.stringWidth(text,'Helvetica',size)
            for step in range(20):
                if horizontal:
                    ax,ay=(x1+x2)/2,y1+offset
                    rr=(ax-width/2-3,ay+1,ax+width/2+3,ay+size+6)
                else:
                    ax,ay=x1+offset,(y1+y2)/2
                    rr=(ax-size-7,ay-width/2-3,ax+1,ay+width/2+3)
                if not any(rr[0]<r[2]+4 and rr[2]>r[0]-4 and rr[1]<r[3]+3 and rr[3]>r[1]-3 for r in occupied):break
                offset+=(1 if offset>=0 else -1)*16
            occupied.append(rr)
        if horizontal:
            ya=y1+offset;line(x1,y1,x1,ya,color,.4);line(x2,y2,x2,ya,color,.4);line(x1,ya,x2,ya,color,.55)
            for x in [x1,x2]:line(x-2.6,ya-2.6,x+2.6,ya+2.6,color,.65)
            ax,ay=(x1+x2)/2,ya
            if write and text:
                c.setFillColor(HexColor('#FFFFFF'));c.rect(rr[0],rr[1],rr[2]-rr[0],rr[3]-rr[1],fill=1,stroke=0);txt(ax-width/2,ay+4,text,size,color)
        else:
            xa=x1+offset;line(x1,y1,xa,y1,color,.4);line(x2,y2,xa,y2,color,.4);line(xa,y1,xa,y2,color,.55)
            for y in [y1,y2]:line(xa-2.6,y-2.6,xa+2.6,y+2.6,color,.65)
            ax,ay=xa,(y1+y2)/2
            if write and text:
                c.setFillColor(HexColor('#FFFFFF'));c.rect(rr[0],rr[1],rr[2]-rr[0],rr[3]-rr[1],fill=1,stroke=0)
                c.saveState();c.translate(xa-4,ay);c.rotate(90);txt(-width/2,2,text,size,color);c.restoreState()
        return ax,ay
    # Continuous brick/opening widths appear as setting-out chains along wall runs.
    for w in walls:
        exterior=(w['axis']==2 and (w['fixed']<.3 or w['fixed']>7.5)) or (w['axis']==0 and (w['fixed']<.3 or w['fixed']>10.7))
        host=[o for o in ops if o['host']==w['id']]
        edges=sorted(set(round(v,7) for v in [w['start'],w['end']]+[q for o in host for q in [o['start'],o['end']]]))
        if w['axis']==2:sign=1 if w['fixed']<mx else -1
        else:sign=1 if w['fixed']>mz else -1
        offset=sign*(58 if exterior else 25)
        for a,b in zip(edges,edges[1:]):
            if b-a<.035:continue
            # The wall extends into P05. Label this return from the column face
            # at the door, where the usable setting-out dimension is defined.
            if any('columnGap' in o and abs(a-w['start'])<1e-6 and abs(b-o['start'])<1e-6 for o in host):continue
            p,q=((a,w['fixed']),(b,w['fixed'])) if w['axis']==0 else ((w['fixed'],a),(w['fixed'],b))
            # Tiny masonry returns use a smaller font and a nearer auxiliary line.
            dim(p,q,offset,mm(b-a),size=8 if b-a<.35 else 10)
        p,q=((w['start'],w['fixed']),(w['end'],w['fixed'])) if w['axis']==0 else ((w['fixed'],w['start']),(w['fixed'],w['end']))
        if host:
            dim(p,q,sign*(91 if exterior else 47),mm(w['length']),size=10)
    # Each aperture gets dimensions/levels at its own position; no schedule IDs.
    # Coincident stair panels use one combined block with their distinct levels.
    bypos=defaultdict(list)
    for o in ops:bypos[(o['axis'],round(o['fixed'],6),round(o['start'],6),round(o['end'],6))].append(o)
    for key,group in bypos.items():
        o=group[0];center=(o['start']+o['end'])/2
        p,q=((o['start'],o['fixed']),(o['end'],o['fixed'])) if o['axis']==0 else ((o['fixed'],o['start']),(o['fixed'],o['end']))
        if o['axis']==2:
            sign=1 if o['fixed']<mx else -1;prefer=(sign,0)
        else:
            sign=1 if o['fixed']>mz else -1;prefer=(0,sign)
        anchor=dim(p,q,sign*16,None,BLUE,write=False)
        lines=[]
        for item in sorted(group,key=lambda v:v['sill']):
            lines.extend([f'{mm(item["width"])} x {mm(item["height"])}',f'Sill {mm(item["sill"])} / Head {mm(item["head"])}'])
            if item.get('doorModuleHead'):lines.append('Door head '+mm(item['doorModuleHead'])+' + transom')
            if 'columnGap' in item:lines.append(mm(item['columnGap'])+' from adjacent column face')
        plain_block(anchor,lines,BLUE,11,prefer,145 if o['axis']==2 and (o['fixed']<.3 or o['fixed']>7.5) else 46)
    # Wall thickness + solid height sit on the actual wall with direct leaders.
    for w in walls:
        mid=(w['start']+w['end'])/2
        p=(mid,w['fixed']) if w['axis']==0 else (w['fixed'],mid)
        sign=1 if w['fixed']<mx else -1
        pref=(sign,0) if w['axis']==2 else (0,1 if w['fixed']>mz else -1)
        plain_block(xy(*p),[f'T {mm(w["th"])} / Wall H {mm(w["height"])}'],MUTED,9,pref,22)
    # Overall envelope, outermost dimension strings.
    dim((xmin,zmin),(xmax,zmin),-145,mm(xmax-xmin)+' overall',INK,11)
    dim((xmax,zmin),(xmax,zmax),-235,mm(zmax-zmin)+' overall',INK,11)
    # Corrected compass, explicitly matching owner's north-facing convention.
    cx,cy=PW-120,PH-165
    line(cx,cy-25,cx,cy+25,INK,1);line(cx-25,cy,cx+25,cy,INK,1)
    path=c.beginPath();path.moveTo(cx,cy+29);path.lineTo(cx-4,cy+17);path.lineTo(cx+4,cy+17);path.close();c.setFillColor(HexColor(INK));c.drawPath(path,fill=1,stroke=0)
    for t,x,y in [('N',cx-4,cy+36),('S',cx-4,cy-43),('E',cx+36,cy-4),('W',cx-46,cy-4)]:txt(x,y,t,13,INK,True)
    txt(48,PH-111,'Opening: width x height',12,BLUE,True)
    txt(48,PH-130,'Sill / Head: above this floor FFL',10,BLUE)
    txt(48,PH-149,'T: wall thickness; Wall H: solid-wall envelope',10,MUTED)
    txt(48,128,'DIMENSION BASIS',10,ORANGE,True)
    notes='Opening width x height is the retained finished aperture. For granite-lined windows/vents, model masonry recess is width +40 and height +40; recess sill -20 / head +20 mm. Bedding and door-frame fitting allowances are additional and must be confirmed. No RCC cutting specified.'
    wrapped(48,111,notes,PW-96,10,14)
    exclusions='Ground-floor pooja inner partitions and external bathroom/powder-room panel walls are omitted as non-brick. Furniture, slabs, RCC, stairs, roof, guards, open screens, site boundaries and lift package are omitted. Gaps at supports are not extra openings.'
    wrapped(48,71,exclusions,PW-96,9,13)
    txt(48,35,'Verify on site before marking: actual support faces, lintels, frame allowances and unresolved 25 mm source-depth closure. Use written dimensions; do not scale a resized print.',9,MUTED)
    reports.append(dict(floor=f,title=title,wallRuns=len(walls),openings=len(ops),directDimensionBlocks=len(dimension_records),dimensionRectangles=[r['rectangle'] for r in dimension_records]))
    c.showPage()
c.save()
(OUT/'masonry-setting-out-data.json').write_text(json.dumps(dict(sourceSHA256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scale='1:50 at A2 100%',presentation='Horizontal mirror of model coordinates for owner-requested N up, E right, W left; source model unchanged',directions=dict(top='N',right='E',bottom='S',left='W'),idLabelsDisplayed=False,schedulesDisplayed=False,walls=[{k:v for k,v in w.items() if k!='objects'} for w in WALLS],openings=OPEN,pages=reports),indent=2))
print(json.dumps(dict(pdf=str(PDF),pages=[{k:v for k,v in r.items() if k!='dimensionRectangles'} for r in reports])))
