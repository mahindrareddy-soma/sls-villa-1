"""Read-only SVG furnished plans, projected from current villa geometry.
Geometry helpers follow the complete architectural drawing exporter.
"""
import hashlib, html, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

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


def build(proposal=True):
    source = ROOT/'output/villa-002-model.json'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    m = json.loads(source.read_text())
    approved_model = m
    proposal_notes = None
    if proposal:
        from scripts.furnished_wall_proposal import apply
        m, proposal_notes = apply(m)
    ox, oz = m['buildingOrigin']
    levels = m['levels']
    from scripts.bathroom_survey_beam_overlay import load as load_bathroom_beams
    bathroom_beams,beam_audit=load_bathroom_beams() if proposal else ({},{})
    names = ['Ground floor', 'First floor', 'Second floor', 'Terrace']
    geometry_cache = [geometry(o) for o in m['objects']]
    cards, audit = [], []
    projected_points = []
    def point(x,z):
        return ((10.4-x)*60, (13.6-z)*60)
    def shape(points, fill, stroke, name, cls='', dashed=False):
        if len(points)<3:return ''
        projected_points.extend(point(*p) for p in points)
        pts=' '.join(f'{x:.3f},{y:.3f}' for x,y in (point(*p) for p in points))
        dash = 'stroke-dasharray="4 3"' if dashed else ''
        return f'<polygon class="{cls}" points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width=".65" {dash}><title>{html.escape(name)}</title></polygon>'
    def dimension(a,b,caption):
        x,y=point(*a);u,v=point(*b)
        return f'<g stroke="#aa632e" fill="none" stroke-width=".8"><path d="M{x},{y}L{u},{v}M{x},{y-4}v8M{u},{v-4}v8"/></g><text x="{(x+u)/2}" y="{(y+v)/2-7}" text-anchor="middle" font-size="10" fill="#aa632e" class="room-label">{caption}</text>'
    def label(x,z,name,size=11):
        x,y=point(x,z)
        return f'<text class="room-label" x="{x}" y="{y}" text-anchor="middle" font-size="{size}">{html.escape(name)}</text>'
    for f,title in enumerate(names):
        layers = {k:[] for k in ('base','edge','bathroom-beams','furniture','walls','openings','stairs','columns','labels')}
        counts = {k:0 for k in layers}
        furniture = []
        for i,o in enumerate(m['objects']):
            if o['floor']!=f:continue
            vs,faces=geometry_cache[i]; low=min(v[1] for v in vs); high=max(v[1] for v in vs)
            k=o['kind']; n=o['name']; lower=n.lower(); layer=None; fill='#f5f3ed'; stroke='#b7b8af'; points=None; dashed=False
            if k in ('slab','floor','exterior-deck','solid-ground-landing-concept'):
                if 'open to sky' in lower:continue
                layer='base'
            elif k in ('railing','terrace-wall','terrace-screen','terrace-grill'):
                layer='edge';fill='#e8e5dd';stroke='#8b938a'
            elif k in ('pillar','pillar-marker','terrace-column'):
                layer='columns';fill='#929e94';stroke='#31483d'
                n += f' · {((max(v[0] for v in vs)-min(v[0] for v in vs))*1000):g} × {((max(v[2] for v in vs)-min(v[2] for v in vs))*1000):g} mm'
            elif k in ('structure','partition','south-pipe-shaft'):
                if not low<=levels[f]+1.2<=high:continue
                # Recessed wall meshes comprise independent boxes: section each box.
                chunks=[(vs[j:j+8],CUBE_FACES) for j in range(0,len(vs),8)] if o.get('graniteRevealRecess') and len(vs)%8==0 else [(vs,faces)]
                for vertices,fs in chunks:
                    pts=hull([(v[0]-ox,v[2]-oz) for v in plane_points(vertices,fs,1,levels[f]+1.2)])
                    layers['walls'].append(shape(pts,'#344b40' if k=='structure' else '#a9b3a7','#263d31',n))
                    counts['walls']+=1
                continue
            elif k=='opening':
                if any(t in lower for t in ('handle','hinge','head','sill','granite')):continue
                layer='openings';fill='#d8edf0' if 'glass' in o['mat'].lower() or 'window' in lower else '#ece1cd';stroke='#4a8190'
            elif k=='stairs':
                layer='stairs';fill='#f7f8f4';stroke='#779083'
            elif k=='furniture':
                if any(t in lower for t in ('leg','handle','pull','suspension','anchor','mirror','flue','wall mount','shower head','shower riser')):continue
                if high<levels[f]+.03:continue
                furniture.append((high,i));continue
            else:continue
            points=hull([(v[0]-ox,v[2]-oz) for v in vs])
            layers[layer].append(shape(points,fill,stroke,n,dashed=dashed));counts[layer]+=1
        for high,i in sorted(furniture):
            o=m['objects'][i];n=o['name']; lower=n.lower(); vs,_=geometry_cache[i]
            mat=o['mat']; color=m['materials'].get(mat,[.8,.8,.75,1])
            # Pale material tints keep outlines readable at overview size.
            color='#'+''.join(f'{round((v*.6+.4)*255):02x}' for v in color[:3])
            layers['furniture'].append(shape(hull([(v[0]-ox,v[2]-oz) for v in vs]),color,'#78746a',n,'furniture-item',high>levels[f]+2.1))
            counts['furniture']+=1
        if f==3:
            for i,o in enumerate(m['objects']):
                if o['floor']==2 and o['kind']=='stairs':
                    vs,_=geometry_cache[i]
                    layers['stairs'].append(shape(hull([(v[0]-ox,v[2]-oz) for v in vs]),'#f7f8f4','#779083','Stair below terrace · down',dashed=True))
        if f==0:
            for s in m['groundStair']['surfaces']:
                a,b=s['x'];c,d=s['z'];layers['stairs'].append(shape([(a,c),(b,c),(b,d),(a,d)],'#f7f8f4','#779083','Ground stair tread'))
        # The lift's actual finished envelope is clearer than hundreds of steel parts.
        a,b,c,d=m['liftSteelRevision90']['localSteelBounds']
        layers['edge'].append(shape([(a,b),(c,b),(c,d),(a,d)],'#edf0ec','#6c8072','Lift envelope'))
        layers['labels'].append(label((a+c)/2,(b+d)/2,'LIFT',10))
        for r in m['rooms']:
            if r['floor']!=f:continue
            x,z=ROOM_POSITIONS.get((f,r['name']),(r['x']-ox,r['z']-oz))
            layers['labels'].append(label(x,z,r['name'].split(' (')[0],9 if any(t in r['name'] for t in ('toilet','bathroom','vestibule','Powder','Pooja')) else 11))
        layers['labels'].append(label(6.2,5.35 if proposal_notes and f==0 else 4.9,'STAIR · DN' if f==3 else 'STAIR · UP' if f==0 else 'STAIR · UP / DN',10))
        if f==3:layers['labels'].append(label(3.9,8,'OPEN TERRACE',13))
        if proposal_notes and f==0:
            door=proposal_notes['utilityDoor'];window=proposal_notes['southKitchenWindow']
            layers['labels'].append(dimension((door['startXMM']/1000,-1.65),(door['endXMM']/1000,-1.65),'UTILITY DOOR 914.4 mm'))
            layers['labels'].append(dimension((window['startXMM']/1000,-2.05),(window['endXMM']/1000,-2.05),f"WINDOW {window['widthMM']:g} mm"))
            layers['labels'].append(dimension((3.65,-2.55),(4.1876,-2.55),'GUEST WINDOW 537.6 mm'))
            layers['labels'].append(label(5.7,4.835,'50 mm flight gap',9))
            x,y=point(4.619264+.1143,3.6957)
            layers['labels'].append(f'<g><circle cx="{x}" cy="{y}" r="14" fill="none" stroke="#aa632e" stroke-width="1.3"/><text x="{x-18}" y="{y-20}" text-anchor="end" font-size="10" fill="#aa632e">9 × 9 inch door joint</text></g>')
        for beam in bathroom_beams.get(f,[]):
            ref=' · UNCONFIRMED SECOND-FLOOR REFERENCE' if beam['reference_only'] else ' · first-floor survey reference'
            title_text=f"{beam['beam']} · {beam['bathroom']} · 241.3 mm wide{ref} · exact provisional survey position"
            points=[(x/1000,z/1000) for x,z in beam['polygon_mm']]
            layers['bathroom-beams'].append(shape(points,'#c5c8cd','#737b83',title_text,'survey-beam',beam['reference_only']))
            counts['bathroom-beams']+=1
            x,y=point(*beam['label_local_m'])
            layers['labels'].append(f'<text class="room-label survey-beam-label" x="{x}" y="{y+2.5}" text-anchor="middle" font-size="8">{beam["beam"]}</text>')
        content=''.join(f'<g data-layer="{k}">{"".join(layers[k])}</g>' for k in ('base','edge','bathroom-beams','furniture','walls','openings','stairs','columns','labels'))
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 960" role="img" aria-label="{title} furnished plan"><rect width="720" height="960" fill="#fffef9"/>{content}<g fill="#344b40"><path d="M650 100v-45m0 0-7 14m7-14 7 14" fill="none" stroke="#344b40" stroke-width="1.8"/><text x="650" y="43" text-anchor="middle" font-size="13">N</text><text x="677" y="81" font-size="10">E</text></g><path d="M55 920h180m-180-5v10m60-10v10m60-10v10m60-10v10" stroke="#344b40"/><g font-size="11" fill="#607364"><text x="55" y="944">0</text><text x="115" y="944">1</text><text x="175" y="944">2</text><text x="235" y="944">3 m</text></g></svg>'
        detail = '<div class="proposal-details"><b>Ground-floor proposal dimensions</b><br>Bedroom north wall: north face Z3810; body 100 mm; inside offset retained.<br>Opposite bedroom-door jamb: 228.6 × 228.6 mm; remaining north-wall run 100 mm thick. P05 stub retained at 225 × 100 mm.<br>Divider: bedroom face X3650; thickness 100 mm; offset on kitchen side.<br>Utility door: X1807–2721.4, aperture 914.4 mm; 228.6 mm to west cupboard body (176.6 mm to its handle).<br>Kitchen south window: X727.2–1578.4, width 851.2 mm; wall to door 228.6 mm.<br>TV unit: width 1542.136 mm, against the thickened jamb and bedroom wall. West kitchen cupboards: backs flush to divider; south counter stops 50 mm before door.<br>Lower stair flight starts at bedroom wall face Z3810 without overlap; flight gap reduced to 50 mm. Landing west edge meets wall X7596.4.<br>Guest south window: X3650–4187.6, reduced width 537.6 mm; other jamb retained. Divider/window junction resolved.</div>' if proposal_notes and f==0 else ''
        if f in bathroom_beams:
            status='First floor: surveyed slab-level beam references.' if f==1 else 'Second floor: dashed ST1 reference only; beams at this slab are unconfirmed.'
            detail += '<div class="proposal-details beam-notes"><b>Grey bathroom beams</b><br>'+status+' Width 241.3 mm. Survey positions retained, so offsets from existing 4-inch partitions remain visible. B1/B2/B3 at 9-inch external walls are omitted. Display layer only; wall/opening sizes unchanged.</div>'
        cards.append(f'<article data-floor="{f}"><div class="sheet-head"><h2>{title}</h2><span>FFL +{levels[f]:.3f} m</span></div><div class="drawing">{svg}</div><div class="sheet-foot">North up · East right <span>{counts["furniture"]} furniture parts</span></div>{detail}</article>')
        audit.append(dict(floor=f,name=title,counts=counts))
    xs, ys = zip(*projected_points)
    vx, vy = min(0,min(xs)-25), min(0,min(ys)-25)
    right, bottom = max(720,max(xs)+25), max(960,max(ys)+55)
    cards=[card.replace('viewBox="0 0 720 960"',f'viewBox="{vx:.2f} {vy:.2f} {right-vx:.2f} {bottom-vy:.2f}"').replace('<rect width="720" height="960" fill="#fffef9"/>','') for card in cards]
    template=(ROOT/'scripts/furnished-plan-template.html').read_text()
    out=template.replace('__CARDS__',''.join(cards)).replace('__SHA__',digest)
    if proposal_notes:
        banner='<aside class="proposal-banner"><strong>2D PROPOSAL · AWAITING YOUR CONFIRMATION</strong><br>3D model and drawings retain the approved layout. Exterior main-house walls: 228.6 mm on the retained footprint. Column centres retained; column sizes corrected per survey only where each dimension differs by more than 25.4 mm. Adjoining wall ends coordinated. Ground bedroom north wall: hall-side flush. Kitchen divider: bedroom-side flush. Utility door: 914.4 mm. South kitchen window: 851.2 mm, retaining 228.6 mm wall to door and 228.6 mm from door to west cupboard body.<br>Opposite bedroom-door jamb: 228.6 × 228.6 mm. Guest south window reduced to 537.6 mm with its other jamb retained. TV unit trimmed to jamb; west cupboards against wall; south cupboards coordinated. Ground stair flights: 50 mm gap, no bedroom-wall overlap. Separate wet-room panels and terrace parapets retained.<br><b>Column correction:</b> 10 columns resized in one direction each; P5/P9 retained. P1/P3/P4/P6/P8 N–S: 381 mm; P2/P7/P10 E–W: 381 mm; P11/P12 E–W: 393.7 mm. Each other dimension remains within the agreed 1-inch tolerance. Columns may now be recessed from the retained outside wall plane.</aside>'
        out=out.replace('<nav aria-label="Plan controls">',banner+'<nav aria-label="Plan controls">')
        out=out.replace('Current modeled layout ·','Proposed wall and door revision ·')
        out=out.replace('Projected directly from the current villa model. Furniture and fittings retain their modeled positions and sizes.','2D wall/door proposal derived from the current villa model. Specified column sizes, adjoining masonry ends, ground-floor furniture, kitchen openings and stair surfaces have been adjusted for review; other furniture retains its existing location.')
        (ROOT/'output/furnished-wall-proposal-validation.json').write_text(json.dumps(proposal_notes,indent=2))
    if proposal:
        (ROOT/'output/bathroom-survey-beam-overlay-validation.json').write_text(json.dumps(beam_audit,indent=2)+'\n')
    path=ROOT/'output/Villa-Furnished-Plans.html';path.write_text(out)
    (ROOT/'output/furnished-plans-validation.json').write_text(json.dumps(dict(sourceSHA256=digest,modelObjects=len(approved_model['objects']),projectedObjects=len(m['objects']),proposal=bool(proposal_notes),floors=audit),indent=2))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    return out

if __name__=='__main__':
    build()
    print(ROOT/'output/Villa-Furnished-Plans.html')
