"""Read-only, current-model wall/opening extraction. Four A2 pages, one per floor."""
import json, math, re, hashlib, copy
from pathlib import Path
from collections import defaultdict
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import simpleSplit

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
    typ='V' if ('vent' in name.lower() or name=='V1') else 'F' if ('fixed glass' in name or name=='FW1') else 'W'
    name={'KW':'Kitchen east','V1':'Ventilator','FW1':'North fixed glazing'}.get(name,name)
    add(f,name,axis,p[normal]-(OZ if normal==2 else OX),p[axis]-(OX if axis==0 else OZ)-g['width']/2,g['width'],g['height'],p[1]-g['height']/2-LEVELS[f],typ,True)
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
for f in range(4):
    obs=sorted([o for o in OPEN if o['floor']==f],key=lambda q:(q['axis'],q['fixed'],q['start'],q['sill']))
    counts=defaultdict(int)
    for o in obs:
        counts[o['type']]+=1;o['id']=o['type']+f'{counts[o["type"]]:02}'
        hosts=[w for w in WALLS if w['floor']==f and w['axis']==o['axis'] and abs(w['fixed']-o['fixed'])<.08 and w['start']-1e-5<=o['start'] and w['end']+1e-5>=o['end']]
        host=min(hosts,key=lambda w:abs(w['fixed']-o['fixed'])) if hosts else None
        o['host']=host['id'] if host else '--';o['offset']=o['start']-host['start'] if host else None
    OPEN=[o for o in OPEN if o['floor']!=f]+obs

c=canvas.Canvas(str(PDF),pagesize=(PW,PH));c.setTitle('Villa - Walls and Openings - Masonry Setting Out');c.setAuthor('Villa model extraction')
def txt(x,y,s,size=9,col=INK,bold=False):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(col));c.drawString(x,y,str(s))
def line(x1,y1,x2,y2,col=INK,width=.6):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x1,y1,x2,y2)
def wrapped(x,y,s,width,size=9,leading=13,col=MUTED):
    for ln in simpleSplit(s,'Helvetica',size,width):txt(x,y,ln,size,col);y-=leading
    return y

def simplify(n):
    n=n.replace('R26 ','').replace('R28 ','').replace('R43 ','').replace('R49 ','').replace(' solid base','').replace('Former east lift opening masonry','East closure').replace('West stair bay masonry','West stair bay').replace('Second-floor stair-side partition','Stair-side partition').replace('Stairwell ','Stair ').replace('exterior ','').replace('covered ','').replace('northeast','NE').replace('southeast','SE')
    return n

page_reports=[]
for f,title in enumerate(['GROUND FLOOR','FIRST FLOOR','SECOND FLOOR','TERRACE']):
    walls=[w for w in WALLS if w['floor']==f];ops=[o for o in OPEN if o['floor']==f]
    c.setFillColor(HexColor(INK));c.rect(0,PH-83,PW,83,fill=1,stroke=0)
    txt(38,PH-35,f'{title}  /  WALLS & OPENINGS',24,'#FFFFFF',True)
    txt(39,PH-59,f'Masonry setting-out extraction  |  20 OCT 2026  |  FFL site +{LEVELS[f]:.3f} m  |  All dimensions in mm',11,'#DCE8EC')
    txt(PW-224,PH-36,f'SHEET {f+1:02} / 04',15,'#FFFFFF',True)
    txt(PW-224,PH-58,'A2 LANDSCAPE  |  1:50',10,'#DCE8EC')
    # Plan uses the actual house coordinate orientation: +X west (right), +Z north (up).
    allb=[bb(o) for w in walls for o in w['objects']]
    xmin=min(b[0] for b in allb);xmax=max(b[2] for b in allb);zmin=min(b[1] for b in allb);zmax=max(b[3] for b in allb)
    mx=(xmin+xmax)/2;mz=(zmin+zmax)/2
    def xy(x,z):return 457+(x-mx)*SCALE,650+(z-mz)*SCALE
    def rect(x,z,w,d,fill,stroke=None,lw=.5):
        a,b=xy(x,z);c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke or fill));c.setLineWidth(lw);c.rect(a,b,w*SCALE,d*SCALE,fill=1,stroke=bool(stroke))
    # Project wall runs, including spandrels, then explicitly reveal every aperture.
    for w in walls:
        for o in w['objects']:
            a,b,d,e=bb(o);rect(a,b,d-a,e-b,GRAY)
    for o in ops:
        t=.28 if o['host']!='--' else .14
        if o['axis']==0:rect(o['start'],o['fixed']-t/2,o['width'],t,'#FFFFFF')
        else:rect(o['fixed']-t/2,o['start'],t,o['width'],'#FFFFFF')
        # Parallel lines identify an opening without furniture/door swings.
        for offset in [-.045,.045]:
            a,b=(xy(o['start'],o['fixed']+offset) if o['axis']==0 else xy(o['fixed']+offset,o['start']))
            d,e=(xy(o['end'],o['fixed']+offset) if o['axis']==0 else xy(o['fixed']+offset,o['end']))
            c.setDash(3,2) if o['sill']>1.4 else c.setDash()
            line(a,b,d,e,BLUE,1.1)
        c.setDash()
    # Readable leaders; reserve non-overlapping label rectangles.
    occupied=[]
    def tag(ax,ay,label,color,preferred=1,size=8.5):
        tw=c.stringWidth(label,'Helvetica-Bold',size)+9;th=size+7
        choices=[]
        for radius in [18,33,48,63,80,98]:
            for dx,dy in [(preferred*radius,0),(-preferred*radius,0),(0,radius),(0,-radius),(preferred*radius,radius/2),(-preferred*radius,-radius/2)]:choices.append((ax+dx,ay+dy))
        for cx,cy in choices:
            r=(cx-tw/2,cy-th/2,cx+tw/2,cy+th/2)
            if r[0]<45 or r[2]>920 or r[1]<240 or r[3]>1037:continue
            if not any(r[0]<p[2]+3 and r[2]>p[0]-3 and r[1]<p[3]+3 and r[3]>p[1]-3 for p in occupied):break
        occupied.append(r)
        line(ax,ay,cx,cy,color,.45);c.setFillColor(HexColor('#FFFFFF'));c.setStrokeColor(HexColor(color));c.setLineWidth(.55);c.roundRect(r[0],r[1],tw,th,3,fill=1,stroke=1)
        txt(r[0]+4.5,cy-size*.34,label,size,color,True)
    # Aperture IDs precede wall labels so openings have the clearest space.
    for o in ops:
        center=(o['start']+o['end'])/2
        x,z=(center,o['fixed']) if o['axis']==0 else (o['fixed'],center)
        ax,ay=xy(x,z)
        pref=-1 if x<3.5 else 1
        tag(ax,ay,f'{o["id"]}  {mm(o["width"])}',BLUE,pref,9)
    for w in walls:
        mid=(w['start']+w['end'])/2
        x,z=(mid,w['fixed']) if w['axis']==0 else (w['fixed'],mid)
        ax,ay=xy(x,z);tag(ax,ay,w['id'],MUTED,-1 if x<3.5 else 1,8)
    def dim(a,b,offset,label):
        x1,y1=xy(*a);x2,y2=xy(*b)
        if abs(y2-y1)<.1:
            dy=offset;line(x1,y1,x1,y1+dy,MUTED,.4);line(x2,y2,x2,y2+dy,MUTED,.4);line(x1,y1+dy,x2,y2+dy,MUTED,.5)
            for x in [x1,x2]:line(x-3,y1+dy-3,x+3,y1+dy+3,MUTED,.7)
            txt((x1+x2)/2-c.stringWidth(label,'Helvetica',9)/2,y1+dy+6,label,9,MUTED)
        else:
            dx=offset;line(x1,y1,x1+dx,y1,MUTED,.4);line(x2,y2,x2+dx,y2,MUTED,.4);line(x1+dx,y1,x2+dx,y2,MUTED,.5)
            for y in [y1,y2]:line(x1+dx-3,y-3,x1+dx+3,y+3,MUTED,.7)
            c.saveState();c.translate(x1+dx-7,(y1+y2)/2);c.rotate(90);txt(-c.stringWidth(label,'Helvetica',9)/2,0,label,9,MUTED);c.restoreState()
    dim((xmin,zmin),(xmax,zmin),-47,f'{mm(xmax-xmin)}  overall wall envelope')
    dim((xmin,zmin),(xmin,zmax),-54,mm(zmax-zmin))
    # Coordinate origin marker and scale bar stay outside wall graphics.
    ax,ay=xy(0,0);line(ax-7,ay,ax+7,ay,ORANGE,1);line(ax,ay-7,ax,ay+7,ORANGE,1)
    txt(ax+10,ay-16,'A = local X0 / Z0',9,ORANGE,True)
    txt(48,205,'PLAN  |  NORTH UP  |  1:50 AT 100% A2 PRINT',11,INK,True)
    for i in range(5):
        x=49+i*.5*SCALE;c.setFillColor(HexColor(INK if i%2==0 else '#FFFFFF'));c.setStrokeColor(HexColor(INK));c.rect(x,181,.5*SCALE,7,fill=1,stroke=1)
    for v in [0,1,2]:txt(49+v*SCALE-3,166,str(v)+' m',8,MUTED)
    # Compass in page corner: E is left because the model's +X direction is west.
    cx,cy=858,PH-150
    line(cx,cy-23,cx,cy+23,INK,1);line(cx-23,cy,cx+23,cy,INK,1)
    c.setFillColor(HexColor(INK));p=c.beginPath();p.moveTo(cx,cy+26);p.lineTo(cx-4,cy+15);p.lineTo(cx+4,cy+15);p.close();c.drawPath(p,fill=1,stroke=0)
    for t,x,y in [('N',cx-4,cy+32),('S',cx-3,cy-38),('E',cx-38,cy-3),('W',cx+30,cy-3)]:txt(x,y,t,11,INK,True)
    txt(cx-39,cy-59,'MODEL DIRECTIONS',7,MUTED)
    # Right-hand compact setting-out registers.
    RX=972;RW=PW-RX-38;y=PH-111
    txt(RX,y,'OPENINGS  /  IDs MATCH PLAN',13,BLUE,True);y-=20
    txt(RX,y,'W/H = retained finished aperture; sill/head above this floor FFL.',9,MUTED);y-=15
    txt(RX,y,'R = granite recess W/H; recess sill = sill -20, head = head +20 mm. Bedding excluded.',9,MUTED);y-=19
    widths=[36,202,58,58,58,58,125];heads=['ID / type','Opening','W','H','Sill','Head','R: W x H']
    x=RX;c.setFillColor(HexColor(INK));c.rect(RX,y-20,RW,20,fill=1,stroke=0)
    for h,w in zip(heads,widths):txt(x+4,y-14,h,8.5,'#FFFFFF',True);x+=w
    y-=20
    for i,o in enumerate(ops):
        c.setFillColor(HexColor(LIGHT if i%2==0 else '#FFFFFF'));c.rect(RX,y-27,RW,27,fill=1,stroke=0)
        name=o['name'].replace('R43 ','').replace('R49 ','').replace('R26 ','').replace(' • ',' ').replace(' window','').replace('fixed glass','fixed light').replace('high ventilation opening','vent')
        if len(name)>34:name=name[:33]+'.'
        recess=f'{mm(o["width"]+.04)} x {mm(o["height"]+.04)}' if o['granite'] else '--'
        vals=[o['id'],name,mm(o['width']),mm(o['height']),mm(o['sill']),mm(o['head']),recess]
        x=RX
        for val,w in zip(vals,widths):txt(x+4,y-11,val,8.5,BLUE if x==RX else INK,x==RX);x+=w
        x0,z0=(o['start'],o['fixed']) if o['axis']==0 else (o['fixed'],o['start'])
        x1,z1=(o['end'],o['fixed']) if o['axis']==0 else (o['fixed'],o['end'])
        location=f'X/Z {mm(x0)}/{mm(z0)} to {mm(x1)}/{mm(z1)}'
        host=f'  |  {o["host"]} +{mm(o["offset"])} along run' if o['offset'] is not None else '  |  frame/glazing or separate assembly'
        txt(RX+40,y-22,location+host,8,MUTED);y-=27
    y-=23;txt(RX,y,'WALL RUNS  /  INCLUDING OPENINGS',13,INK,True);y-=19
    widths2=[34,166,60,43,54,72,72,72,72]
    heads2=['ID','Wall','Length','T','H*','X start','Z start','X end','Z end']
    c.setFillColor(HexColor(INK));c.rect(RX,y-19,RW,19,fill=1,stroke=0);x=RX
    for h,w in zip(heads2,widths2):txt(x+3,y-13,h,8,'#FFFFFF',True);x+=w
    y-=19
    for i,w in enumerate(walls):
        c.setFillColor(HexColor(LIGHT if i%2==0 else '#FFFFFF'));c.rect(RX,y-18,RW,18,fill=1,stroke=0)
        x0,z0=(w['start'],w['fixed']) if w['axis']==0 else (w['fixed'],w['start'])
        x1,z1=(w['end'],w['fixed']) if w['axis']==0 else (w['fixed'],w['end'])
        name=simplify(w['name']);name=name if len(name)<=30 else name[:29]+'.'
        vals=[w['id'],name,mm(w['length']),mm(w['th']),mm(w['height']),mm(x0),mm(z0),mm(x1),mm(z1)]
        x=RX
        for val,width in zip(vals,widths2):txt(x+3,y-12,val,7.8,INK,x==RX);x+=width
        y-=18
    y-=12
    y=wrapped(RX,y,'Wall X/Z coordinates are run centre-lines; opening X/Z coordinates are aperture-edge points along the same line. +X = west/right; +Z = north/up. All from A (model origin), not a surveyed site benchmark.',RW,8.5,12)
    y-=6;y=wrapped(RX,y,'* H is the modeled solid-wall envelope, not a prescribed lintel/beam level. Terrace clay screen extensions and sloping closures are excluded. Openings at different heights share a plan position. Stair glazing can span storeys; use listed sill/head levels.',RW,8.5,12)
    assert y>65,(f,y,'Schedule overflow')
    # One concise site-use panel per sheet, never extra pages.
    txt(48,129,'BEFORE MARKING ON SITE',10,ORANGE,True)
    note='Use written dimensions; do not scale a resized print. Doors are nominal model openings: confirm actual frame and fitting allowances. R values show granite recess only; full-height fixed glazing sills use the floor-finish zone - no RCC cutting is specified.'
    wrapped(48,113,note,866,9,13)
    wrapped(48,65,'Verify wall support positions, actual RCC, lintels and the unresolved 25 mm source-depth closure before marking. RCC/supports, furniture, stairs, roof, slab, rails, site boundaries and lift steel/cement-board package are omitted. Blank gaps at structural supports are not scheduled openings.',866,8.5,12)
    line(38,26,PW-38,26,'#BFCBD0',.5)
    txt(39,12,'CURRENT MODEL EXTRACTION | WALLS + OPENINGS ONLY | Model-derived set-out; verify on site before execution',8,MUTED)
    txt(PW-340,12,f'Floor {f+1}/4  |  {len(walls)} wall runs / {len(ops)} openings',8,MUTED)
    page_reports.append(dict(floor=f,title=title,wallRuns=len(walls),openings=len(ops),lowestScheduleY=y))
    c.showPage()
c.save()
(OUT/'masonry-setting-out-data.json').write_text(json.dumps(dict(sourceSHA256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scale='1:50 at A2 100%',directions=dict(N='+Z',S='-Z',E='-X',W='+X'),walls=[{k:v for k,v in w.items() if k!='objects'} for w in WALLS],openings=OPEN,pages=page_reports),indent=2))
print(json.dumps(dict(pdf=str(PDF),pages=page_reports)))
