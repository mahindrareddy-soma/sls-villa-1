"""Read-only architectural drawings from the current Villa model."""
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.opening_pin_dimensions import collect_pins, pin_lines
SOURCE = ROOT / 'output/villa-002-model.json'
MODEL = json.loads(SOURCE.read_text())
HASH = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
DATA = json.loads((ROOT / 'output/opening-plans/opening-plan-data.json').read_text())
assert DATA['sourceSHA256'] == HASH
OUT = ROOT / 'output/pdf/Villa-Complete-Architectural-Drawing-Set.pdf'
PW, PH = 1683.78, 2383.94
OX, OZ = MODEL['buildingOrigin']
LEVELS = MODEL['levels']
FLOORS = ['Ground floor', 'First floor', 'Second floor', 'Terrace']
CODES = ['G', 'F', 'S', 'T']
BLACK, GRAY, LIGHT = '#191919', '#737373', '#eeeeec'
RED, BLUE, ORANGE, GREEN = '#b72c26', '#1651bf', '#b76c20', '#44765b'
OBJECTS = MODEL['objects']
SHEETS = []
SHEET_LOG = []
c = canvas.Canvas(str(OUT), pagesize=(PW, PH), pageCompression=1)
c.setTitle('Villa 002 - Complete architectural drawing set')
c.setAuthor('Villa model extraction')
c.setSubject('Current owner layout - 20 November 2026')


def mm(value):
    value = round(value * 1000, 1)
    return f'{value:g}'


def feet(value):
    eighths = round(value / .0254 * 8)
    ft, rest = divmod(eighths, 96)
    inch, fraction = divmod(rest, 8)
    tail = ''
    if fraction:
        divisor = math.gcd(fraction, 8)
        tail = f' {fraction//divisor}/{8//divisor}'
    return f'{ft}\'-{inch}{tail}"'


def clean(value):
    return str(value).replace('×', 'x').replace('•', '/').replace('·', '/').replace('−', '-').replace('–', '-').replace('—', '-').replace('²', '2')


def text(x, y, value, size=12, color=BLACK, align='left', bold=False, angle=0):
    c.saveState()
    c.translate(x, y)
    if angle:
        c.rotate(angle)
    c.setFillColor(colors.HexColor(color))
    c.setFont('Helvetica-Bold' if bold else 'Helvetica', size)
    method = {'left': c.drawString, 'center': c.drawCentredString, 'right': c.drawRightString}[align]
    method(0, 0, clean(value))
    c.restoreState()


def line(a, b, color=BLACK, width=.6, dash=None):
    c.saveState()
    c.setStrokeColor(colors.HexColor(color))
    c.setLineWidth(width)
    c.setDash(dash or [])
    c.line(*a, *b)
    c.restoreState()


def polygon(points, fill=None, stroke=BLACK, width=.6, dash=None):
    if len(points) < 2:
        return
    c.saveState()
    path = c.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    if fill:
        c.setFillColor(colors.HexColor(fill))
    if stroke:
        c.setStrokeColor(colors.HexColor(stroke))
    c.setLineWidth(width)
    c.setDash(dash or [])
    c.drawPath(path, stroke=bool(stroke), fill=bool(fill))
    c.restoreState()


def rect(x, y, w, h, fill=None, stroke=BLACK, width=.6):
    polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill,stroke,width)


def paragraph(x, y, value, width, size=12, leading=18, color=BLACK):
    for row in simpleSplit(clean(value), 'Helvetica', size, width):
        text(x,y,row,size,color)
        y -= leading
    return y


def table(x, y, widths, headers, rows, size=11, rowheight=31):
    total = sum(widths)
    rect(x,y-rowheight,total,rowheight,'#ececea',BLACK,.6)
    cursor = x
    for name, width in zip(headers,widths):
        text(cursor+7,y-rowheight+10,name,size,BLACK,bold=True)
        cursor += width
    y -= rowheight
    for i,row in enumerate(rows):
        cells = [simpleSplit(clean(cell),'Helvetica',size,width-14) for cell,width in zip(row,widths)]
        height = max(rowheight, max(len(cell) for cell in cells)*(size+4)+12)
        if i%2==0:
            rect(x,y-height,total,height,'#f8f8f6',None)
        line((x,y-height),(x+total,y-height),'#bbbbbb',.35)
        cursor=x
        for cell,width in zip(cells,widths):
            for j,value in enumerate(cell):
                text(cursor+7,y-14-j*(size+4),value,size)
            cursor+=width
        y-=height
    return y


def hull(points):
    pts = sorted(set((round(p[0],8),round(p[1],8)) for p in points))
    if len(pts)<3:
        return pts
    def cross(a,b,d):
        return (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
    lower=[]
    for p in pts:
        while len(lower)>1 and cross(lower[-2],lower[-1],p)<=0:
            lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(pts):
        while len(upper)>1 and cross(upper[-2],upper[-1],p)<=0:
            upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]


CUBE_FACES = [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]
CUBE_SIGNS = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]


def geometry(obj):
    if 'vertices' in obj:
        return obj['vertices'], obj['faces']
    if 'poly' in obj:
        pts = obj['poly']
        n=len(pts)
        v=[[p[0],obj['y'],p[1]] for p in pts]+[[p[0],obj['y']+obj['h'],p[1]] for p in pts]
        faces=[list(range(n-1,-1,-1)),list(range(n,2*n))]
        faces += [[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
        return v,faces
    qx,qy,qz,qw = obj.get('quat',[0,math.sin(obj.get('rot',0)/2),0,math.cos(obj.get('rot',0)/2)])
    vertices=[]
    for signs in CUBE_SIGNS:
        v=[sign*size/2 for sign,size in zip(signs,obj['s'])]
        t=[2*(qy*v[2]-qz*v[1]),2*(qz*v[0]-qx*v[2]),2*(qx*v[1]-qy*v[0])]
        u=[qy*t[2]-qz*t[1],qz*t[0]-qx*t[2],qx*t[1]-qy*t[0]]
        vertices.append([obj['p'][i]+v[i]+qw*t[i]+u[i] for i in range(3)])
    return vertices,CUBE_FACES


GEOMETRY=[geometry(o) for o in OBJECTS]
BOUNDS=[[(min(v[i] for v in vs),max(v[i] for v in vs)) for i in range(3)] for vs,_ in GEOMETRY]


def plane_points(vertices, faces, axis, value):
    pts=[]
    for face in faces:
        for i,j in zip(face,face[1:]+face[:1]):
            a,b=vertices[i],vertices[j]
            if abs(a[axis]-value)<1e-8:
                pts.append(a)
            if (a[axis]-value)*(b[axis]-value)<-1e-12:
                factor=(value-a[axis])/(b[axis]-a[axis])
                pts.append([a[k]+factor*(b[k]-a[k]) for k in range(3)])
    return pts


def clip(points,axis,value,keep_positive=True):
    if not points:
        return []
    out=[]
    def inside(p):
        return (p[axis]-value)*(1 if keep_positive else -1)>=-1e-9
    for a,b in zip(points,points[1:]+points[:1]):
        ia,ib=inside(a),inside(b)
        if ia:
            out.append(a)
        if ia!=ib:
            t=(value-a[axis])/(b[axis]-a[axis])
            out.append([a[i]+t*(b[i]-a[i]) for i in range(3)])
    return out


def local_points(vertices):
    return [(v[0]-OX,v[2]-OZ) for v in vertices]


# The finished opening register is supplemented by the non-brick room openings
# and specialist lift entries, all recovered from current geometry.
OPENINGS=[dict(o) for o in DATA['openings']]
for aperture in MODEL['fourSideGraniteOpenings']['openings']:
    if not aperture['name'].startswith('R26 '):
        continue
    x,y,z=aperture['p']
    sill=y-aperture['height']/2-LEVELS[0]
    OPENINGS.append(dict(floor=0,name=aperture['name'].replace('R26 ',''),
        axis=2,fixed=x-OX,start=z-OZ-aperture['width']/2,end=z-OZ+aperture['width']/2,
        width=aperture['width'],height=aperture['height'],sill=sill,head=sill+aperture['height'],type='V'))
header=next(o for o in OBJECTS if o['name']=='R26 Powder hinged door frame head')
sill=MODEL['exteriorRevision26']['powderRoom']['thresholdAboveHouseFFL']
OPENINGS.append(dict(floor=0,name='Powder room hinged door',axis=0,fixed=header['p'][2]-OZ,
    start=header['p'][0]-header['s'][0]/2-OX,end=header['p'][0]+header['s'][0]/2-OX,
    width=header['s'][0],height=2.286-sill,sill=sill,head=2.286,type='D'))
jambs=sorted((o for o in OBJECTS if o['name']=='Pooja west double-door jamb'),key=lambda o:o['p'][2])
a,b=jambs
start=a['p'][2]+a['s'][2]/2-OZ
end=b['p'][2]-b['s'][2]/2-OZ
OPENINGS.append(dict(floor=0,name='Pooja paired doors - clear frame',axis=2,fixed=a['p'][0]-OX,
    start=start,end=end,width=end-start,height=2.286,sill=0,head=2.286,type='D'))
for floor in range(4):
    jambs=sorted((o for o in OBJECTS if o['floor']==floor and o['name']=='R90 lift door jamb'),key=lambda o:o['p'][2])
    a,b=jambs
    sill=a['p'][1]-a['s'][1]/2-LEVELS[floor]
    OPENINGS.append(dict(floor=floor,name='Lift landing door - nominal module',axis=2,fixed=a['p'][0]-OX,
        start=a['p'][2]-OZ,end=b['p'][2]-OZ,width=b['p'][2]-a['p'][2],height=2.286-sill,
        sill=sill,head=2.286,type='D',specialist=True))
counts=defaultdict(int)
OPENINGS.sort(key=lambda o:(o['floor'],o['type'],o['axis'],o['fixed'],o['start'],o['sill']))
for o in OPENINGS:
    key=o['floor'],o['type']
    counts[key]+=1
    o['tag']=f'{CODES[o["floor"]]}{o["type"]}{counts[key]:02}'


PIN_DIMENSIONS=collect_pins(MODEL,OPENINGS,DATA['walls'])


def add_sheet(code,title,kind,floor=None):
    SHEETS.append(dict(code=code,title=title,kind=kind,floor=floor))


add_sheet('A001','Site plan and drawing index','site')
for f in range(4):
    add_sheet(f'A10{f+1}',FLOORS[f]+' - furniture plan','furniture',f)
for f in range(4):
    add_sheet(f'A20{f+1}',FLOORS[f]+' - setting-out plan','setting',f)
add_sheet('A301','Roof plan','roof',3)
for i,direction in enumerate(('North','East','South','West'),1):
    add_sheet(f'A40{i}',direction+' elevation','elevation',direction)
for i,title in enumerate(('Longitudinal section A-A','Transverse section B-B','Lift and balcony section C-C'),1):
    add_sheet(f'A50{i}',title,'section',i-1)
JOINERY=[o for o in OPENINGS if o['type']!='O']
for i in range(math.ceil(len(JOINERY)/12)):
    add_sheet(f'A60{i+1}',f'Joinery - opening elevations and schedule {i+1}','joinery',i)
for f in range(3):
    add_sheet(f'A70{f+1}',FLOORS[f]+' - lintel and head plan','lintel',f)


def start_sheet(sheet,scale='1:30',subtitle=''):
    c.bookmarkPage(sheet['code'])
    c.addOutlineEntry(sheet['code']+' / '+sheet['title'],sheet['code'],level=0)
    rect(34,34,PW-68,PH-68,None,BLACK,1.1)
    rect(44,44,PW-88,PH-88,None,BLACK,.35)
    text(65,PH-77,'VILLA 002 / OWNER ARCHITECTURAL SET',15,BLACK,bold=True)
    text(PW-65,PH-77,sheet['code'],18,RED,'right',True)
    text(65,PH-116,sheet['title'].upper(),26,BLACK,bold=True)
    if subtitle:
        text(65,PH-141,subtitle,12,GRAY)
    # Ruled title block follows the structure of the supplied reference.
    bottom=64
    rect(64,bottom,PW-128,116,None,BLACK,.7)
    for x in (430,1080,1320):
        line((x,bottom),(x,bottom+116))
    line((64,bottom+48),(PW-64,bottom+48))
    text(75,bottom+95,'PROJECT',9,GRAY)
    text(75,bottom+72,'VILLA 002 / VILLA 001 PLOT',15,bold=True)
    text(75,bottom+29,'CURRENT OWNER LAYOUT',10)
    text(445,bottom+95,'SHEET TITLE',9,GRAY)
    text(445,bottom+72,sheet['title'].upper(),14,bold=True)
    text(445,bottom+29,'ARCHITECTURAL COORDINATION / 20 NOV 2026',11,RED)
    text(1094,bottom+95,'PRINT SCALE AT A1',9,GRAY)
    text(1094,bottom+72,scale,16,bold=True)
    text(1094,bottom+29,'ALL DIMENSIONS IN mm',10)
    text(1334,bottom+95,'DRAWING / SHEET',9,GRAY)
    text(1334,bottom+72,f'{sheet["code"]} / {len(SHEET_LOG)+1:02} OF {len(SHEETS):02}',16,bold=True)
    text(1334,bottom+29,'SOURCE '+HASH[:12],9,GRAY)
    text(65,205,'Dimensions come from the current model. Confirm site faces, frame allowances and construction details before execution.',11,GRAY)
    SHEET_LOG.append(dict(code=sheet['code'],title=sheet['title'],scale=scale))


def north(x=PW-130,y=PH-245):
    line((x,y-30),(x,y+30),BLACK,1)
    polygon([(x,y+35),(x-5,y+20),(x+5,y+20)],BLACK,BLACK)
    text(x,y+48,'N',14,align='center',bold=True)
    text(x+25,y-4,'E',10)
    text(x-25,y-4,'W',10,align='right')


def finish_sheet():
    c.showPage()


class Plan:
    def __init__(self, floor, site=False):
        self.floor=floor
        self.scale=72/25.4*1000/(60 if site else 30)
        self.region=(95,640,PW-95,PH-220)
        if site:
            self.bounds=(-OX-.5,-OZ-1.1,16.5-OX,24-OZ)
        else:
            self.bounds=(-.55,-1.70,10.15,14.0 if floor else 14.5)
        x0,z0,x1,z1=self.bounds
        left,bottom,right,top=self.region
        self.cx=(left+right)/2
        self.cy=(bottom+top)/2
        self.mx=(x0+x1)/2
        self.mz=(z0+z1)/2
        self.labels=[]
        self.stats=defaultdict(int)

    def pt(self,x,z):
        return self.cx+(self.mx-x)*self.scale,self.cy+(z-self.mz)*self.scale

    def shape(self,points,fill=None,stroke=BLACK,width=.5,dash=None):
        polygon([self.pt(*p) for p in points],fill,stroke,width,dash)

    def obj(self,index,fill=None,stroke=BLACK,width=.5,dash=None):
        self.shape(hull(local_points(GEOMETRY[index][0])),fill,stroke,width,dash)

    def label(self,x,z,rows,size=12,color=BLACK,width=185,opaque=True):
        px,py=self.pt(x,z)
        lines=[]
        for row in rows:
            lines.extend(simpleSplit(clean(row),'Helvetica',size,width))
        leading=size+5
        w=max(c.stringWidth(row,'Helvetica',size) for row in lines)+10
        h=leading*len(lines)+4
        if opaque:
            rect(px-w/2,py-h/2,w,h,'#ffffff',None)
        for i,row in enumerate(lines):
            text(px,py+h/2-leading*(i+1)+4,row,size,color,'center',i==0)
        self.labels.append((px-w/2,py-h/2,px+w/2,py+h/2))

    def dim(self,a,b,offset,label=None,metric=False):
        x1,y1=self.pt(*a)
        x2,y2=self.pt(*b)
        horizontal=abs(y1-y2)<.1
        value=math.dist(a,b)
        label=label or feet(value)
        if horizontal:
            y=y1+offset
            for x in (x1,x2):
                line((x,y1),(x,y+5),RED,.4)
                line((x-3,y-3),(x+3,y+3),RED,.7)
            line((x1,y),(x2,y),RED,.6)
            px,py=(x1+x2)/2,y+6
            text(px,py,label,10,RED,'center')
            if metric:
                text(px,py-19,mm(value),9,GRAY,'center')
        else:
            x=x1+offset
            for y in (y1,y2):
                line((x1,y),(x+5,y),RED,.4)
                line((x-3,y-3),(x+3,y+3),RED,.7)
            line((x,y1),(x,y2),RED,.6)
            text(x-5,(y1+y2)/2,label,10,RED,'center',angle=90)

    def tag(self,o,lane=0):
        along=(o['start']+o['end'])/2
        if o['axis']==0:
            x,z=along,o['fixed']
            direction=1 if z>7 else -1
            px,py=self.pt(x,z)
            label_y=py+direction*(25+lane*22)
            line((px,py),(px,label_y),BLUE,.4)
            baseline=label_y+(3 if direction>0 else -12)
            text(px,baseline,o['tag'],10,BLUE,'center',True)
            tw=c.stringWidth(o['tag'],'Helvetica-Bold',10)
            self.labels.append((px-tw/2-2,baseline-3,px+tw/2+2,baseline+11))
        else:
            x,z=o['fixed'],along
            px,py=self.pt(x,z)
            direction=-1 if x>4 else 1
            lx=px+direction*(30+lane*35)
            line((px,py),(lx,py),BLUE,.4)
            tx=lx+direction*3
            text(tx,py-3,o['tag'],10,BLUE,'left' if direction>0 else 'right',True)
            tw=c.stringWidth(o['tag'],'Helvetica-Bold',10)
            left=tx if direction>0 else tx-tw
            self.labels.append((left-2,py-6,left+tw+2,py+8))


def wall_chunks(index,height):
    obj=OBJECTS[index]
    vertices,faces=GEOMETRY[index]
    if obj.get('graniteRevealRecess') and len(vertices)%8==0:
        return [hull(local_points(plane_points(vertices[i:i+8],CUBE_FACES,1,height)))
                for i in range(0,len(vertices),8)]
    return [hull(local_points(plane_points(vertices,faces,1,height)))]


def draw_south_shaft(plan, annotate=True):
    shaft=MODEL['southBathroomPipeShaft']
    xa,xb=shaft['localX']
    zs,zn=shaft['localZ']
    footprint=[(xa,zs),(xb,zs),(xb,zn),(xa,zn)]
    floor=plan.floor
    if floor in (1,2):
        for i,obj in enumerate(OBJECTS):
            if obj['kind']=='south-pipe-shaft' and obj['floor']==floor:
                cut=LEVELS[floor]+1.2
                if BOUNDS[i][1][0]<=cut<=BOUNDS[i][1][1]:
                    for shape in wall_chunks(i,cut):
                        plan.shape(shape,'#d6dfe9','#3c516b',.8)
                    plan.stats['southShaftCutPieces']+=1
        plan.shape(footprint,None,'#3c516b',.8)
    else:
        plan.shape(footprint,None,'#3c516b',.8,[5,3])
    if not annotate:
        return
    # Keep the note clear of the opening dimensions along the south facade.
    center=(xa+xb)/2
    anchor=plan.pt(center,zs)
    note=plan.pt(center,-2.1)
    line(anchor,(note[0],note[1]+24),'#3c516b',.55)
    title=('SOUTH PIPE SHAFT ABOVE' if floor==0 else
           'SOUTH SHAFT CAP BELOW' if floor==3 else 'SOUTH TOILET PIPE SHAFT')
    for i,row in enumerate((title,mm(shaft['width'])+' x '+mm(shaft['depth'])+' mm')):
        text(note[0],note[1]+5-i*16,row,11,'#3c516b','center',i==0)
    if floor in (1,2):
        # Distinct service envelopes in the shaft, sliced at the plan cut.
        for i,obj in enumerate(OBJECTS):
            if obj['kind']!='bath-plumbing-exposed':
                continue
            bounds=BOUNDS[i]
            if not bounds[1][0]<=LEVELS[floor]+1.2<=bounds[1][1]:
                continue
            points=plane_points(*GEOMETRY[i],1,LEVELS[floor]+1.2)
            if not points:
                continue
            cx=sum(v[0] for v in points)/len(points)-OX
            cz=sum(v[2] for v in points)/len(points)-OZ
            if xa<=cx<=xb and zs<=cz<=zn:
                col='#875a3f' if obj['mat']=='bathSoil' else '#8a55a0' if obj['mat']=='bathGreywater' else BLUE
                plan.shape(hull(local_points(points)),None,col,.7)
                plan.stats['shaftPipeSections']+=1


def draw_base(plan,kind='furniture',site=False):
    f=plan.floor
    floor=LEVELS[f]
    for i,o in enumerate(OBJECTS):
        if o['floor']!=f:
            continue
        if not site and o['name']=='R25 Northeast north wing open to sky':
            continue
        if o['kind'] in ('slab','floor','exterior-deck','solid-ground-landing-concept'):
            plan.obj(i,'#f8f8f4','#adadad',.35)
    # Low perimeter guards remain visible in plan.
    for i,o in enumerate(OBJECTS):
        if o['floor']!=f:
            continue
        name=o['name'].lower()
        k=o['kind']
        if k in ('railing','terrace-grill','terrace-wall','terrace-screen') or (site and k=='exterior-edge' and 'wall' in name):
            plan.obj(i,'#eeeae4','#555555',.4)
    # The architectural plan uses a 1200 mm cut, with high windows represented above it.
    for i,o in enumerate(OBJECTS):
        if o['floor']!=f or o['kind'] not in ('structure','partition'):
            continue
        if 'roof closure' in o['name'].lower() or 'head' in o['name'].lower() or 'inlay' in o['name'].lower():
            continue
        if BOUNDS[i][1][0]<=floor+1.2<=BOUNDS[i][1][1]:
            for shape in wall_chunks(i,floor+1.2):
                plan.shape(shape,'#333333' if o['kind']=='structure' else '#bcb8ad',BLACK,.7)
            plan.stats['wallPieces']+=1
    for i,o in enumerate(OBJECTS):
        if o['floor']==f and o['kind'] in ('pillar','terrace-column','pillar-marker'):
            plan.obj(i,'#acacaa',BLACK,.8)
            if kind=='setting':
                mark=re.search(r'P\d{2}',o['name'])
                if not mark:
                    continue
                name=mark.group()
                x,y,z=o['p']
                px,py=plan.pt(x-OX,z-OZ)
                text(px+12,py+10,name,9,GRAY)
    if site:
        draw_south_shaft(plan,annotate=False)
    # Lift envelope, approach slabs and door assembly.
    box=MODEL['liftSteelRevision90']['localSteelBounds']
    xa,zs,xb,zn=box
    plan.shape([(xa,zs),(xb,zs),(xb,zn),(xa,zn)],'#f1f2f2',BLACK,.9)
    clear=MODEL['liftSteelRevision90']['localFinishedClearBounds']
    a,b,d,e=clear
    plan.shape([(a,b),(d,b),(d,e),(a,e)],'#ffffff',GRAY,.5)
    line(plan.pt(a,b),plan.pt(d,e),'#bbbbbb',.4)
    line(plan.pt(d,b),plan.pt(a,e),'#bbbbbb',.4)
    for o in OPENINGS:
        if o['floor']!=f:
            continue
        axis=o['axis']
        a,b=(o['start'],o['fixed']),(o['end'],o['fixed'])
        if axis==2:
            a,b=(o['fixed'],o['start']),(o['fixed'],o['end'])
        for off in (-.035,.035):
            aa=(a[0],a[1]+off) if axis==0 else (a[0]+off,a[1])
            bb=(b[0],b[1]+off) if axis==0 else (b[0]+off,b[1])
            line(plan.pt(*aa),plan.pt(*bb),BLUE,.85,[4,3] if o['sill']>1.2 else None)
        plan.stats['openings']+=1
        known_leaf = any(name in o['name'] for name in (
            'Pooja paired', 'Powder room hinged', 'Living garden',
            'Bedroom 1 vestibule', 'Sit-out north balcony'))
        if o['type']=='D' and not o.get('specialist') and not known_leaf and 'transom' not in o['name'].lower():
            # Repeated timber leaves have schematic handing in the source.
            p=plan.pt(*a)
            r=o['width']*plan.scale
            if 'Pooja' in o['name']:
                r/=2
            if axis==0:
                line(p,(p[0],p[1]-r),ORANGE,.65)
                c.saveState();c.setStrokeColor(colors.HexColor(ORANGE));c.setLineWidth(.55)
                c.arc(p[0]-r,p[1]-r,p[0]+r,p[1]+r,180,90);c.restoreState()
            else:
                line(p,(p[0]+r,p[1]),ORANGE,.65)
                c.saveState();c.setStrokeColor(colors.HexColor(ORANGE));c.setLineWidth(.55)
                c.arc(p[0]-r,p[1]-r,p[0]+r,p[1]+r,0,90);c.restoreState()
    # Known open leaves retain the exact footprint and handing in the model.
    for i,obj in enumerate(OBJECTS):
        if obj['floor'] != f:
            continue
        name=obj['name']
        if (name.startswith(('Pooja west hinged door leaf','Bedroom 1 entrance door |',
                             'Dining hinged glass door'))
                or name in ('R26 Powder north hinged door open',
                            'Living garden door outward-open leaf',
                            'North sit-out balcony door operable safety glass')):
            plan.obj(i,'#fff8ec',ORANGE,.7)
    # Stair treads follow the current steel / upper-flight geometry.
    if f==0:
        for surface in MODEL['groundStair']['surfaces']:
            a,b=surface['x']
            d,e=surface['z']
            plan.shape([(a,d),(b,d),(b,e),(a,e)],'#ffffff',BLUE,.65)
        plan.label(6.1,5.05,['UP','20 risers / 3270 rise'],9,BLUE,150)
    else:
        for i,o in enumerate(OBJECTS):
            if o['floor']==f and o['kind']=='stairs':
                plan.obj(i,'#ffffff',BLUE,.6)
        plan.label(5.6,4.8,['STAIR','UP / DN'],10,BLUE,150)
    if kind in ('furniture','site'):
        furniture=[]
        for i,o in enumerate(OBJECTS):
            if o['floor']!=f or o['kind']!='furniture':
                continue
            name=o['name'].lower()
            if any(t in name for t in ('leg','handle','pull','suspension','anchor','mirror','flue','wall mount','shower head','shower riser')):
                continue
            if BOUNDS[i][1][1] < floor+.03:
                continue
            furniture.append(i)
        # Lower pieces first preserves cushion and basin outlines.
        for i in sorted(furniture,key=lambda i: BOUNDS[i][1][1]):
            o=OBJECTS[i]
            name=o['name'].lower()
            fill='#f5f4ef'
            if any(t in name for t in ('cupboard','worktop','countertop','desk','console')):
                fill='#ebe8e0'
            if 'glass' in name or 'bowl inset' in name:
                fill='#e6eff6'
            plan.obj(i,fill,'#5e5e5e',.5)
            plan.stats['furnitureParts']+=1
    for o in OPENINGS:
        if o['floor']==f and kind!='site':
            repeated=[q for q in OPENINGS if q['floor']==f and q['axis']==o['axis']
                      and abs(q['fixed']-o['fixed'])<1e-7 and abs(q['start']-o['start'])<1e-7]
            lane=sorted(repeated,key=lambda q:q['sill']).index(o)
            plan.tag(o,lane)


def room_measure(room):
    parts=re.findall(r'[0-9.]+',room['dimensions'])
    w,d=map(float,parts[:2])
    x,z=room['x']-OX,room['z']-OZ
    edges=[x-w/2,x+w/2,z-d/2,z+d/2]
    # Resolve nearby wall faces against the room-zone rectangle. Open edges
    # retain their original zone dimension and are marked in the legend.
    for side in range(4):
        axis=0 if side<2 else 2
        normal=2-axis
        edge=edges[side]
        candidates=[]
        for i,o in enumerate(OBJECTS):
            if o['floor']!=room['floor'] or o['kind']!='structure' or 'p' not in o:
                continue
            p=o['p'];s=o['s']
            if s[axis]>.25 or s[normal]<.35:
                continue
            fixed=p[axis]-(OX if axis==0 else OZ)
            pos=p[normal]-(OX if normal==0 else OZ)
            center=z if axis==0 else x
            if abs(pos-center)>s[normal]/2+.1 or abs(fixed-edge)>.23:
                continue
            sign=1 if side in (0,2) else -1
            face=fixed+sign*s[axis]/2
            candidates.append((abs(face-edge),face))
        if candidates:
            edges[side]=min(candidates)[1]
    return edges[1]-edges[0],edges[3]-edges[2]


ROOM_POSITIONS={
 (0,'Kitchen'):(1.8,2.65),(0,'Guest bedroom'):(5.6,2.8),
 (0,'Dining'):(1.85,6.1),(0,'Drawing'):(1.7,8.45),(0,'Living room'):(5.7,8.2),
 (0,'Pooja room (4 × 4 ft)'):(.67,10.35),(0,'Utility'):(1.7,-.7),
 (0,'Guest bathroom'):(8.72,3.5),(0,'Powder room'):(8.72,5.62),
 (1,'Master bedroom'):(5.6,2.8),(2,'Bedroom 2'):(5.6,2.8),
 (1,'Walk-in wardrobe'):(1.3,2.85),(2,'Walk-in wardrobe'):(1.3,2.85),
 (1,'Rear toilet'):(1.45,1.0),(2,'Rear toilet'):(1.45,1.0),
 (1,'Lounge 1'):(1.6,6.25),(2,'Lounge 2'):(1.6,6.25),
 (1,'Sit-out'):(1.8,9.3),(2,'Sit-out'):(1.8,9.3),
 (1,'Bedroom 1'):(5.5,9.0),(2,'Open lounge'):(5.6,8.6),
 (1,'Bedroom 1 toilet'):(6.2,6.85),(1,'Bedroom 1 vestibule'):(4.12,7.25),
}


def rooms(plan,dimensioned=False):
    f=plan.floor
    for room in MODEL['rooms']:
        if room['floor']!=f:
            continue
        x,z=ROOM_POSITIONS.get((f,room['name']),(room['x']-OX,room['z']-OZ))
        title=room['name'].split(' (')[0].upper()
        w,d=room_measure(room)
        size=10 if any(t in title for t in ('TOILET','POWDER','POOJA','VESTIBULE')) else 12
        plan.label(x,z,[title,feet(w)+' x '+feet(d)],size,BLACK,190)
    if f==3:
        plan.label(1.8,9.3,['TERRACE','Kota finish / guarded edge'],13,BLACK,240)
        plan.label(5.5,4.8,['STAIR HEADROOM','Roof above shown dashed'],11,BLACK,220)
        plan.label(3.9,8.0,['SOLAR / ROOF ZONE','See roof plan A301'],11,BLACK,220)
    plan.label(6.82,12.33,['LIFT','1780 x 1500 clear'],10,BLACK,180)
    if f>0:
        plan.label(2.7,11.65,['NORTH BALCONY',f'FFL +{LEVELS[f]:.3f} m'],10,BLACK,200)


def dimension_chains(plan):
    f=plan.floor
    occupied=list(plan.labels)
    for i,obj in enumerate(OBJECTS):
        if obj['floor']!=f or obj['kind'] not in ('structure','pillar','partition','terrace-column'):
            continue
        bounds=BOUNDS[i]
        a=plan.pt(bounds[0][0]-OX,bounds[2][0]-OZ)
        b=plan.pt(bounds[0][1]-OX,bounds[2][1]-OZ)
        occupied.append((min(a[0],b[0])-3,min(a[1],b[1])-3,max(a[0],b[0])+3,max(a[1],b[1])+3))
    pins=[p for p in PIN_DIMENSIONS if p['floor']==f]
    for pin in pins:
        axis,fixed=pin['axis'],pin['fixed']
        pa,pb=((pin['start'],fixed),(pin['end'],fixed)) if axis==0 else ((fixed,pin['start']),(fixed,pin['end']))
        a,b=plan.pt(*pa),plan.pt(*pb)
        exterior=(axis==0 and (fixed<.3 or fixed>10.7)) or (axis==2 and (fixed<.3 or fixed>7.5))
        sign=(1 if fixed>6 else -1) if axis==0 else (1 if fixed<3 else -1)
        offset=sign*(38 if exterior else 21)
        da=(a[0],a[1]+offset) if axis==0 else (a[0]+offset,a[1])
        db=(b[0],b[1]+offset) if axis==0 else (b[0]+offset,b[1])
        for original,shifted in ((a,da),(b,db)):
            line(original,shifted,RED,.4)
            line((shifted[0]-2.5,shifted[1]-2.5),(shifted[0]+2.5,shifted[1]+2.5),RED,.65)
        line(da,db,RED,.6)
        anchor=((da[0]+db[0])/2,(da[1]+db[1])/2)
        rows=pin_lines(pin)
        size=10
        width=max(c.stringWidth(clean(row),'Helvetica',size) for row in rows)+12
        height=len(rows)*14+8
        preferred=(0,sign) if axis==0 else (sign,0)
        choices=[]
        for distance in (26,50,78,110,150,195,245,305):
            for lateral in (0,35,-35,75,-75,120,-120):
                dx,dy=preferred
                choices.append((anchor[0]+dx*distance+(lateral if axis==0 else 0),
                                anchor[1]+dy*distance+(lateral if axis==2 else 0)))
        for distance in (75,125,190,260,340):
            for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
                choices.append((anchor[0]+dx*distance,anchor[1]+dy*distance))
        chosen=None
        for x,y in choices:
            box=(x-width/2,y-height/2,x+width/2,y+height/2)
            if box[0]<72 or box[2]>PW-72 or box[1]<655 or box[3]>PH-190:
                continue
            if any(box[0]<p[2]+7 and box[2]>p[0]-7 and box[1]<p[3]+6 and box[3]>p[1]-6 for p in occupied):
                continue
            chosen=(x,y,box)
            break
        assert chosen,('Pin label has no clear space',f,pin)
        x,y,box=chosen
        edge=(min(max(anchor[0],box[0]),box[2]),min(max(anchor[1],box[1]),box[3]))
        line(anchor,edge,RED,.45)
        rect(box[0],box[1],width,height,'#ffffff',None)
        for i,row in enumerate(rows):
            text(x,box[3]-13-i*14,row,size,RED,'center',i==0)
        occupied.append(box)
    plan.stats['explicitPins']=len(pins)
    # Opening widths stay separate from the pin references. No column width is dimensioned.
    seen=set()
    for opening in OPENINGS:
        if opening['floor']!=f or opening.get('specialist'):
            continue
        key=(opening['axis'],opening['fixed'],opening['start'],opening['end'])
        if key in seen:
            continue
        seen.add(key)
        axis,fixed=opening['axis'],opening['fixed']
        a,b=((opening['start'],fixed),(opening['end'],fixed)) if axis==0 else ((fixed,opening['start']),(fixed,opening['end']))
        pa,pb=plan.pt(*a),plan.pt(*b)
        if axis==0:
            text((pa[0]+pb[0])/2,pa[1]+7,mm(opening['width']),8,BLUE,'center')
        else:
            text(pa[0]-7,(pa[1]+pb[1])/2,mm(opening['width']),8,BLUE,'center',angle=90)
    if f<3:
        plan.dim((-.0016,-.0016),(7.7516,-.0016),-150,feet(7.7532),True)
        plan.dim((7.7516,-.0016),(7.7516,11.0002),-150,feet(11.0018),True)


def section_marks(plan):
    # Actual cutting planes used on A501-A503.
    for tag,axis,fixed,a,b in [('A',0,5.6,-.8,13.2),('B',2,6.67,-.5,10.0),('C',2,12.327,5.4,8.5)]:
        p,q=((fixed,a),(fixed,b)) if axis==0 else ((a,fixed),(b,fixed))
        line(plan.pt(*p),plan.pt(*q),'#777777',.5,[8,4,2,4])
        for point in (p,q):
            x,y=plan.pt(*point)
            c.saveState();c.setFillColor(colors.white);c.setStrokeColor(colors.HexColor(BLACK))
            c.circle(x,y,12,fill=1,stroke=1);c.restoreState()
            text(x,y-4,tag,11,BLACK,'center',True)


def plan_notes(f,kind):
    rows=[['FFL above site datum',f'+{LEVELS[f]:.3f} m'],
          ['Drawing orientation','North up / east right'],
          ['Ordinary opening heads','2286 mm above FFL'],
          ['Dimension units','Written setting-out in mm / feet-inch room labels'],
          ['Opening tags',f'{CODES[f]} prefix refers to this floor; schedule A601-A605']]
    if f==0 and kind=='setting':
        gap=MODEL['groundOpeningNineInchPins']
        rows=[
            ['Powder entry / house-side return',mm(gap['powderDoorHouseSidePin'])+' mm'],
            ['Guest south window / east wall',mm(gap['guestSouthWindowEastWallPin'])+' mm'],
            ['Guest south window / P02',mm(gap['guestSouthWindowP02Pin'])+' mm'],
            ['Kitchen east window / P04',mm(gap['kitchenEastWindowP04Pin'])+' mm'],
            ['Kitchen south window / utility door',mm(gap['kitchenSouthWindowDoorGap'])+' mm'],
            ['Guest west window / bathroom door',mm(gap['guestWestWindowDoorGap'])+' mm'],
            ['Guest bathroom door / P06',mm(gap['guestBathroomDoorP06Pin'])+' mm'],
            ['West cupboard body / window aperture',mm(gap['cupboardToWindowGap'])+' mm'],
        ]
    if f in (1,2) and kind=='setting' and MODEL.get('upperOpeningNineInchPins'):
        pin=MODEL['upperOpeningNineInchPins']
        rows=[
            ['Rear south window / P02',mm(pin['masterSouthWindowP02Pin'])+' mm'],
            ['Rear south window / east wall',mm(pin['masterSouthWindowEastWallPin'])+' mm'],
            ['Rear bedroom entry / P05',mm(pin['rearBedroomEntryP05Pin'])+' mm'],
            ['North sit-out fixed window / P10',mm(pin['northSitoutWindowP10Pin'])+' mm'],
            ['Rear west window / P06',mm(pin['masterWestWindowP06Pin'])+' mm'],
            ['Dressing cupboard / rear door','50 mm'],
        ]
        if f==1:
            rows.append(['Bedroom 1 bathroom / north wall end',mm(pin['bedroom1BathroomNorthReturn'])+' mm'])
    table(75,550,[300,460],['BASIS','CURRENT MODEL'],rows,11,31)
    notes = [
        'PIN labels measure finished opening edges to column faces, wall corners/ends or adjacent openings. Pillar IDs identify reference faces.',
        'Orange open leaves follow modeled swings. Arcs on closed timber modules indicate provisional handing.',
        'Blue lines represent windows, vents and glazing. High vents and stair lights are shown dashed in plan.',
        'The latest entrance, pooja, bathroom, drainage and west canopy revisions are included. Site access extensions continue on A001.',
    ]
    if kind=='lintel':
        notes.insert(0,'Red lines mark opening heads; dashed blue outlines mark chajjas. Structural lintel sections and reinforcement require design.')
    if f==1:
        notes.append('Bedroom 1 includes the approved twin beds, 609.6 mm bed gap, 609.6 mm deep south cupboards and east study.')
    if f==2:
        notes.append('The former theatre is the current open lounge. Its former east partition and theatre furniture are absent.')
    if f==3:
        notes=['Terrace edges, stair arrival, lift entry, solar zone and roof outlines follow current modeled geometry.',
               'Roof coverings, screens, guarding and lift support are architectural coordination envelopes.']
    y=542
    for note in notes:
        y=paragraph(880,y,note,690,11,17,GRAY)-12


def plan_sheet(sheet):
    f=sheet['floor']
    kind=sheet['kind']
    start_sheet(sheet,'1:30',f'FFL +{LEVELS[f]:.3f} m / dimensions in mm / north up, east right')
    north()
    plan=Plan(f)
    c.saveState()
    path=c.beginPath()
    path.rect(70,620,PW-140,PH-820)
    c.clipPath(path,stroke=0,fill=0)
    draw_base(plan,kind)
    c.restoreState()
    rooms(plan,kind=='setting')
    if kind=='setting':
        dimension_chains(plan)
    if kind=='furniture':
        section_marks(plan)
    if kind=='lintel':
        draw_heads(plan)
    draw_south_shaft(plan)
    plan_notes(f,kind)
    SHEET_LOG[-1].update(floor=f,counts=dict(plan.stats))
    finish_sheet()


def draw_heads(plan):
    f=plan.floor
    for o in OPENINGS:
        if o['floor']!=f or o['type']=='O':
            continue
        a,b=((o['start'],o['fixed']),(o['end'],o['fixed'])) if o['axis']==0 else ((o['fixed'],o['start']),(o['fixed'],o['end']))
        line(plan.pt(*a),plan.pt(*b),RED,3.0)
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        px,py=plan.pt(*mid)
        if o['axis']==0:
            dy=60 if o['fixed']>6 else -60
            line((px,py),(px,py+dy),RED,.5)
            text(px,py+dy,o['tag']+' / H '+mm(o['head']),10,RED,'center',True)
        else:
            dx=65 if o['fixed']<3 else -65
            line((px,py),(px+dx,py),RED,.5)
            text(px+dx,py-14,'H '+mm(o['head']),10,RED,'center',True)
    for i,o in enumerate(OBJECTS):
        if o['floor']==f and o['kind']=='chajja':
            plan.obj(i,None,BLUE,.8,[5,3])


def roof_sheet(sheet):
    start_sheet(sheet,'1:40','Upper roofs, solar modules, parapets and the ground-floor canopy footprints')
    north()
    plan=Plan(3)
    plan.scale=72/25.4*1000/40
    for i,o in enumerate(OBJECTS):
        if o['kind'] in ('slab','terrace-wall','terrace-screen','terrace-grill','terrace-column') and o['floor']==3:
            plan.obj(i,'#f4f4f1','#777777',.4)
    for i,o in enumerate(OBJECTS):
        if o['kind']=='terrace-roof' and not any(t in o['name'].lower() for t in ('beam','post','rafter')):
            fill='#fff5ed' if 'tile' in o['name'].lower() else '#f0f3f7'
            plan.obj(i,fill,'#9c9c9c',.25)
    for i,o in enumerate(OBJECTS):
        if o['kind']=='chajja':
            plan.obj(i,None,BLUE,.5,[4,3])
        if o['kind'] in ('parking-canopy','east-canopy') and 'tile' in o['name'].lower():
            plan.obj(i,'#faf6f0','#bbbbbb',.2,[3,3])
        if o['name'].startswith('West wet-room canopy slab'):
            plan.obj(i,'#e2e4e5',BLACK,.5)
    draw_south_shaft(plan)
    plan.label(4.8,2.2,['SLOPING TERRACE ROOF','North fall / see model elevations'],12,BLACK,260)
    plan.label(1.5,7.5,['TERRACE CANOPY','North fall'],12,BLACK,250)
    plan.label(8.7,4.3,['WEST WET-ROOM CANOPY','Top +3.870 / soffit +3.670'],10,BLACK,260)
    plan.label(6.85,12.4,['LIFT / INDEPENDENT ROOF','Falls and drainage shown in model'],10,BLACK,260)
    plan.label(2.3,12.1,['OPEN BALCONY / BELOW'],10,GRAY,260)
    table(75,550,[420,700,410],['ITEM','MODELED CONDITION','DRAWING BASIS'],[
        ['Terrace finish','Kota stone / retained parapets and open guards','Terrace FFL +10.170 m'],
        ['Sloping roofs','Current roof planes and solar modules projected in plan','Support and drainage details pending'],
        ['West wet-room slab','200 mm architectural envelope / three pipe sleeves','Top +3.870 m / soffit +3.670 m'],
        ['Lower canopy outlines','Parking, east deck and south utility roofs','Dashed where below upper roofs'],
    ],11,40)
    finish_sheet()


def site_sheet(sheet):
    start_sheet(sheet,'Site 1:60 / index NTS','Current house on Villa 001 plot / road at north / local site datum Y = 0')
    north()
    plan=Plan(0,True)
    plan.region=(90,760,PW-90,PH-210)
    plan.cy=(plan.region[1]+plan.region[3])/2
    plot=[(x-OX,z-OZ) for x,z in MODEL['plot']]
    plan.shape(plot,'#fcfcf7',BLACK,1.4)
    draw_base(plan,'site',True)
    for i,o in enumerate(OBJECTS):
        if o['floor']==0 and o['kind'] in ('parking-vehicle','gate','landscape','access-path'):
            plan.obj(i,'#efefed','#777777',.35)
        if o['kind']=='bath-plumbing-buried':
            v,_=GEOMETRY[i]
            if len(v)>=24:
                a=[sum(p[k] for p in v[:12])/12 for k in range(3)]
                b=[sum(p[k] for p in v[12:24])/12 for k in range(3)]
                col='#875a3f' if 'soil' in o['name'].lower() else '#8a55a0' if 'greywater' in o['name'].lower() else BLUE
                line(plan.pt(a[0]-OX,a[2]-OZ),plan.pt(b[0]-OX,b[2]-OZ),col,.65,[4,3])
    plan.label(2.8,15.7,['NORTH ROAD','Width not dimensioned in current source'],12,BLACK,300)
    plan.label(5.0,1.8,['HOUSE FOOTPRINT','See A101-A104 for furnished layouts'],11,BLACK,280)
    plan.label(6.7,11.8,['LIFT + ACCESS'],10,BLUE,220)
    for i,(a,b) in enumerate(zip(plot,plot[1:]+plot[:1])):
        x,z=(a[0]+b[0])/2,(a[1]+b[1])/2
        plan.label(x,z,[f'BOUNDARY {math.dist(a,b):.3f} m'],11,RED,220)
    # The first sheet includes the full drawing index in two columns.
    entries=[(s['code'],s['title']) for s in SHEETS]
    half=math.ceil(len(entries)/2)
    table(75,695,[85,660],['SHEET','DRAWING INDEX'],entries[:half],10,28)
    table(860,695,[85,660],['SHEET','DRAWING INDEX'],entries[half:],10,28)
    text(75,252,'Site edges follow the traced plot. Buried service routes are model coordination envelopes.',11,GRAY)
    finish_sheet()


ELEVATION_KINDS={
 'structure','partition','pillar','slab','opening','terrace-roof','parking-canopy','east-canopy',
 'exterior-canopy','terrace-wall','terrace-screen','terrace-grill','railing','facade','exterior-finish',
 'lift-steel','lift-support-concept','cementboard-roof-lift-support-concept','waterproof-cover',
 'east-corner-support-concept','existing-house-beam','sloped-cementboard-fascia','chajja',
 'terrace-column','lift-beam','south-pipe-shaft','bath-plumbing-exposed','stairs','q01',
}


def projected_style(o,section=False):
    name=o['name'].lower()
    if o['kind'].startswith('bath-plumbing'):
        return ('#b7a497' if o['mat']=='bathSoil' else '#bdacd2' if 'grey' in o['mat'].lower() or 'waste' in o['mat'].lower() else '#8eaac7'),None,.25
    if o['kind']=='opening' and o['mat']=='glass':
        return '#edf4fc',BLUE,.55
    if o['kind']=='opening' and o['mat'] in ('wood','oak'):
        return '#f1e1c8',ORANGE,.55
    if o['mat'] in ('glass','solarCell36'):
        return '#e3edf7',BLUE,.4
    if o['kind'] in ('structure','slab','exterior-finish','terrace-wall'):
        return '#fafaf7','#666666',.35
    if 'tile' in name or 'terracotta' in o['mat'].lower():
        return '#f7eee3','#ad9984',.3
    if o['kind']=='south-pipe-shaft':
        return '#d6dfe9','#53667b',.4
    if 'granite' in name:
        return '#cccccc','#555555',.3
    return '#e6e6e2','#666666',.3


def projection(sheet,direction=None,cut_axis=None,cut_value=None,bounds_horizontal=None,caption=None):
    if direction:
        # Screen horizontal and near-side depth, using the model's west-positive X.
        options={'North':(0,-1,2,1),'South':(0,1,2,-1),'East':(2,1,0,-1),'West':(2,-1,0,1)}
        horizontal,sign,depth,near=options[direction]
    else:
        depth=cut_axis
        horizontal=2 if depth==0 else 0
        near=-1
        sign=1 if horizontal==2 else -1
    lower=0
    upper=15.3
    projected=[]
    cut_polys=[]
    for i,o in enumerate(OBJECTS):
        k=o['kind']
        if o['floor']<0:
            continue
        if k not in ELEVATION_KINDS and not (cut_axis is not None and k=='furniture'):
            continue
        if o.get('role')=='landing-frame':
            continue
        if k in ('partition',) and cut_axis is None:
            continue
        vertices,faces=GEOMETRY[i]
        if BOUNDS[i][1][1]<0 or BOUNDS[i][1][0]>15.3:
            continue
        if cut_axis is not None and BOUNDS[i][cut_axis][1]<cut_value-1e-8:
            continue
        if cut_axis is not None:
            points=plane_points(vertices,faces,cut_axis,cut_value)
            if points and k in ('structure','slab','pillar','terrace-wall','terrace-column'):
                p=hull([(sign*v[horizontal],v[1]) for v in points])
                if len(p)>2:
                    cut_polys.append(p)
        fill,stroke,lw=projected_style(o,cut_axis is not None)
        for face in faces:
            points=clip([vertices[j] for j in face],1,0)
            if cut_axis is not None:
                points=clip(points,cut_axis,cut_value)
            if len(points)<3:
                continue
            flat=[(sign*v[horizontal],v[1]) for v in points]
            area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(flat,flat[1:]+flat[:1])))/2
            if area<.00003:
                continue
            projected.append((near*sum(v[depth] for v in points)/len(points),flat,fill,stroke,lw))
    if bounds_horizontal:
        h0,h1=bounds_horizontal
    else:
        values=[p[0] for _,pts,*_ in projected for p in pts]
        h0,h1=min(values),max(values)
    scale=72/25.4*1000/(50 if direction in ('East','West') or cut_axis==0 else 40)
    xcenter=(PW-130)/2+25
    ybase=650
    def point(p):
        return xcenter+(p[0]-(h0+h1)/2)*scale,ybase+p[1]*scale
    for _,pts,fill,stroke,lw in sorted(projected,key=lambda row:row[0]):
        polygon([point(p) for p in pts],fill,stroke,lw)
    for pts in cut_polys:
        polygon([point(p) for p in pts],'#bfbfbd',BLACK,1.1)
    line(point((h0-.4,0)),point((h1+.4,0)),BLACK,1.2)
    for y,label in [(0,'SITE DATUM'),(.6,'GROUND FFL'),(3.87,'FIRST FFL'),(7.02,'SECOND FFL'),(10.17,'TERRACE FFL')]:
        px,py=point((h0-.6,y))
        line((px,py),point((h1+.3,y)),'#999999',.4,[7,5])
        text(px-8,py+5,f'{label} +{y:.3f}',11,RED,'right',True)
    for a,b in zip(LEVELS,LEVELS[1:]):
        px,py=point((h1+.65,a))
        _,qy=point((h1+.65,b))
        line((px,py),(px,qy),RED,.6)
        for yy in (py,qy):
            line((px-3,yy-3),(px+3,yy+3),RED,.7)
        text(px+8,(py+qy)/2,mm(b-a),11,RED,angle=90)
    if direction=='South':
        shaft=MODEL['southBathroomPipeShaft']
        center=OX+sum(shaft['localX'])/2
        px,py=point((center,6.6))
        labelx=px-180
        labely=py+60
        line((px,py),(labelx+65,labely-7),'#3c516b',.6)
        text(labelx,labely,'SOUTH TOILET PIPE SHAFT',11,'#3c516b','center',True)
        text(labelx,labely-17,'914.4 W x 450 D / +3.870 to +10.170 m',10,'#3c516b','center')
    text(PW/2,590,caption or sheet['title'].upper(),20,BLACK,'center',True)
    y=525
    notes=[
        'Orthographic projection of the current architectural model. Floor datums and existing openings are dimensioned from the source.',
        'Roof supports, steel connections, cladding, glazing, guarding, lintels and waterproofing require the relevant detailed design.',
    ]
    if cut_axis is not None:
        notes[0]='The cutting plane is located on the furniture plans. Gray filled faces are section cuts; lighter linework shows modeled elements beyond.'
    if direction=='South':
        notes.append('The upper bathroom pipe shaft, exposed utility drops and rear bathroom outlets are included.')
    if direction=='West':
        notes.append('The raised wet-room slab, separate waste stacks and four stair fixed lights are included.')
    for note in notes:
        y=paragraph(90,y,note,PW-180,12,20,GRAY)-12
    SHEET_LOG[-1].update(projectedFaces=len(projected),cutFaces=len(cut_polys))


def elevation_sheet(sheet):
    start_sheet(sheet,'1:50' if sheet['floor'] in ('East','West') else '1:40','Orthographic architectural elevation / levels above site datum')
    projection(sheet,direction=sheet['floor'])
    finish_sheet()


def section_sheet(sheet):
    i=sheet['floor']
    configs=[(0,OX+5.6,'A-A / local X = 5600 mm / looking west'),
             (2,OZ+6.67,'B-B / local Z = 6670 mm / looking north'),
             (2,OZ+12.327,'C-C / lift centerline Z = 12327 mm / looking north')]
    axis,value,label=configs[i]
    start_sheet(sheet,'1:50' if axis==0 else '1:40',label)
    projection(sheet,cut_axis=axis,cut_value=value,caption=label)
    finish_sheet()


def joinery_sheet(sheet):
    page=sheet['floor']
    batch=JOINERY[page*12:(page+1)*12]
    start_sheet(sheet,'1:40 / NTS','Finished apertures / each head and sill measured above the listed floor FFL')
    cols,rows=4,3
    left,top=85,PH-205
    cw,ch=380,420
    for i,o in enumerate(batch):
        gx=left+(i%cols)*cw
        gy=top-(i//cols)*ch
        text(gx,gy,o['tag']+' / '+FLOORS[o['floor']].upper(),12,BLUE,bold=True)
        paragraph(gx,gy-22,o['name'],cw-30,10,14,GRAY)
        s=72/25.4*1000/40
        w=o['width']*s
        h=o['height']*s
        # Very wide glazed bays use the same scale and fit the 350 pt cell.
        assert w<cw-35,(o['name'],w)
        x=gx+(cw-30-w)/2
        floor_y=gy-350
        y=floor_y+o['sill']*s
        rect(x,y,w,h,'#f4f7fc',BLUE,.8)
        if o['type']=='D':
            line((x,y),(x+w,y+h),ORANGE,.6)
        elif o['type']=='V':
            for k in range(1,6):
                yy=y+h*k/6
                line((x,yy),(x+w,yy),BLUE,.5)
        else:
            line((x+w/2,y),(x+w/2,y+h),BLUE,.5)
        if o.get('doorModuleHead'):
            line((x,floor_y+o['doorModuleHead']*s),(x+w,floor_y+o['doorModuleHead']*s),BLUE,.7)
        if o.get('components'):
            for part in o['components']:
                px=x+(part['start']-o['start'])*s
                if part is not o['components'][0]:
                    line((px,y),(px,y+h),BLUE,.7)
                if part['type']=='D':
                    line((px,floor_y+2.1*s),(px+part['width']*s,floor_y+2.1*s),BLUE,.7)
        line((gx+10,floor_y),(gx+cw-35,floor_y),'#888888',.5)
        text(gx+10,floor_y-15,'FFL 0',9,RED)
        text(x+w/2,y+h+12,feet(o['width']),10,RED,'center')
        text(gx+cw-30,y+h/2,feet(o['height']),10,RED,'center',angle=90)
        text(gx+10,floor_y-35,f'W {mm(o["width"])} x H {mm(o["height"])} / S {mm(o["sill"])} / Head {mm(o["head"])}',10,BLACK)
    schedule_rows=[[o['tag'],o['name'],mm(o['width'])+' x '+mm(o['height']),mm(o['sill']),mm(o['head'])] for o in batch]
    y=table(75,850,[90,780,280,180,180],['TAG','OPENING / LOCATION','W x H mm','SILL mm','HEAD mm'],schedule_rows,10,25)
    assert y>240,('Joinery schedule overflow',page,y)
    text(80,232,'Frame sections and operable panel splits are diagrammatic. Lift modules, pooja clear frame and balcony transoms are identified in the register.',10,GRAY)
    finish_sheet()


for sheet in SHEETS:
    kind=sheet['kind']
    if kind=='site':
        site_sheet(sheet)
    elif kind in ('furniture','setting','lintel'):
        plan_sheet(sheet)
    elif kind=='roof':
        roof_sheet(sheet)
    elif kind=='elevation':
        elevation_sheet(sheet)
    elif kind=='section':
        section_sheet(sheet)
    else:
        joinery_sheet(sheet)
c.save()
audit=dict(sourceSHA256=HASH,pdf=str(OUT),pageCount=len(SHEETS),paper='A1 portrait',
           reference='/Users/mahindrasoma/Downloads/TYPE-2(26-08-2024).pdf',
           openingCount=len(OPENINGS),sheets=SHEET_LOG,
           openingRegister=OPENINGS,pinDimensions=PIN_DIMENSIONS,pillarSizesDimensioned=False,
           basis='Read-only geometry extraction. Door handing and glazing splits schematic where absent from model.')
(ROOT/'output/pdf/full-house-drawing-set-validation.json').write_text(json.dumps(audit,indent=2))
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==HASH
print(json.dumps(dict(pdf=str(OUT),pages=len(SHEETS),openings=len(OPENINGS))))
