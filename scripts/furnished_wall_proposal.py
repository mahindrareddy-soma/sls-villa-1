"""Owner's wall/door proposal: modify only a private copy used for 2D projection."""
import copy
from scripts.build_furnished_plans import geometry

T = .2286

def apply(source, column_survey=True):
    m=copy.deepcopy(source)
    ox,oz=m['buildingOrigin']; origin=[ox,0,oz]
    changes=[]
    def bounds(o,axis):
        vs,_=geometry(o)
        return min(v[axis] for v in vs)-origin[axis],max(v[axis] for v in vs)-origin[axis]
    def stretch(o,axis,a,b):
        lo,hi=bounds(o,axis)
        def move(v):return origin[axis]+a+(v-origin[axis]-lo)*(b-a)/(hi-lo)
        if 'vertices' in o:
            for v in o['vertices']:v[axis]=move(v[axis])
        elif 'poly'in o:
            idx=0 if axis==0 else 1
            for p in o['poly']:p[idx]=move(p[idx])
        else:
            o['p'][axis]=origin[axis]+(a+b)/2;o['s'][axis]=b-a
    def translate(o,axis,delta):
        a,b=bounds(o,axis);stretch(o,axis,a+delta,b+delta)
    facades={
        'Rear wall':(2,0,T),
        'Left side wall':(0,0,T),
        'R49 Former east lift opening masonry':(0,0,T),
        'Right side wall':(0,7.825-T,7.825),
        'West exterior south of stair bay':(0,7.825-T,7.825),
        'West exterior north of stair bay':(0,7.825-T,7.825),
        'West stair-back wall P06–P07':(0,7.825-T,7.825),
        'R43 West stair bay masonry':(0,7.825-T,7.825),
        'Entrance wall':(2,11.137-T,11.137),
        'Front glazed facade':(2,11.137-T,11.137),
    }
    added=[]
    for o in m['objects']:
        name=o['name'];f=o['floor']
        if o['kind']=='structure' and name in facades:
            axis,a,b=facades[name]; old=bounds(o,axis)
            stretch(o,axis,a,b)
            # Extend wall corners to the adjoining facade's outside plane.
            tangent=2-axis;lo,hi=bounds(o,tangent)
            if axis==2:
                if abs(lo)<.01:lo=0
                if abs(hi-7.7516)<.01:hi=7.825
            else:
                if abs(lo-.2)<.01:lo=0
                if abs(hi-11.0386)<.01:hi=11.137
            stretch(o,tangent,lo,hi)
            changes.append(dict(name=name,floor=f,axis=axis,before=old,after=[a,b]))
        elif f==0 and name=='Kitchen / guest bedroom separation':
            stretch(o,0,3.55,3.65)
            # Meet the relocated bedroom front wall and revised rear-wall inner face.
            stretch(o,2,T,3.81)
        elif f==0 and name=='Guest bedroom front wall':
            x0,x1=bounds(o,0)
            # Thicken the opposite (west) door jamb, as clarified by the owner.
            stretch(o,2,3.71,3.81)
            if x0>4:
                joint=copy.deepcopy(o)
                stretch(joint,0,x0,x0+T)
                stretch(joint,2,3.81-T,3.81)
                joint['name']='2D proposal · Bedroom door west jamb 228.6 x 228.6'
                added.append(joint)
                stretch(o,0,x0+T,7.825-T)
        elif o['kind']=='opening' and f>=0:
            # Move opening assemblies onto their associated revised wall planes.
            x0,x1=bounds(o,0);z0,z1=bounds(o,2)
            x=(x0+x1)/2;z=(z0+z1)/2
            if abs(z-.1)<.06:translate(o,2,T/2-.1)
            elif abs(z-10.937)<.06:translate(o,2,11.137-T/2-10.937)
            elif abs(x-.1)<.06:translate(o,0,T/2-.1)
            elif abs(x-7.65)<.06:translate(o,0,7.825-T/2-7.65)
            if f==0 and name.startswith('D1') and x0<4.7 and x1>3.6 and abs(z-3.644)<.08:
                translate(o,2,(3.81-.05)-3.644)
            if f==0 and name.startswith('D2'):
                # Keep cupboard-side jamb at X2620.2; widen toward the east window.
                x0,x1=bounds(o,0)
                if abs((x0+x1)/2-1.8702)<.03:translate(o,0,-.1644)
                elif x1-x0>.5:stretch(o,0,1.7058,2.6202)
            if f==0 and name.startswith('Kitchen south window'):
                # Map all glazing/frame members to the narrower aperture.
                x0,x1=bounds(o,0)
                scale=.75/.9144
                stretch(o,0,.7272+(x0-.7272)*scale,.7272+(x1-.7272)*scale)
            if f==0 and name.startswith('Guest south window'):
                x0,x1=bounds(o,0)
                scale=.5376/.6626
                stretch(o,0,4.1876+(x0-4.1876)*scale,4.1876+(x1-4.1876)*scale)
    for o in m['objects']:
        if o['floor']==0 and o['kind']=='opening':
            if o['name'].startswith('D2 •'):o['name']='South kitchen utility door • PROPOSED 0.9144 × 2.286 m'
            elif o['name'].startswith('Kitchen south window •'):o['name']='Kitchen south window • PROPOSED 0.750 × 1.186 m'
            elif o['name'].startswith('Guest south window •'):o['name']='Guest south window • PROPOSED 0.5376 × 1.386 m'
    m['objects'].extend(added)
    # The rear masonry bay must match the enlarged door aperture at all heights.
    for o in m['objects']:
        if o['floor']!=0 or o['name']!='Rear wall':continue
        x0,x1=bounds(o,0)
        if abs(x1-1.8702)<.025:translate(o,0,-.1644)
        if abs(x1-3.525)<.025:stretch(o,0,x0,3.65)
        if abs(x0-3.525)<.025 and abs(x1-4.1876)<.025:stretch(o,0,3.65,x1)
        # Window sill/head pieces and reveal mesh need the reduced window span.
        if x0<1.65 and x1>1.64 and x1<1.67:
            stretch(o,0,x0,x1-.1644)
    metadata=dict(status='2D PROPOSAL — awaiting owner confirmation',thicknessMM=228.6,
        outerPlanesMM=dict(eastX=0,westX=7825,southZ=0,northZ=11137),
        bedroomNorthWall=dict(northFaceMM=3810,bodyThicknessMM=100,shortDoorStubLengthMM=225,shortDoorStubThicknessMM=100,oppositeJambLengthMM=228.6,oppositeJambThicknessMM=228.6),
        kitchenDivider=dict(bedroomFaceXMM=3650,thicknessMM=100),
        utilityDoor=dict(widthMM=914.4,startXMM=1705.8,endXMM=2620.2),
        southKitchenWindow=dict(widthMM=750,startXMM=727.2,endXMM=1477.2,doorGapMM=228.6),
        guestSouthWindow=dict(widthMM=537.6,startXMM=3650,endXMM=4187.6),
        retained=['Canonical 3D model','Columns','Stairs','Furniture','Opening drawings','Separate wet-room panels and terrace parapets'],
        ownerClarifications=['Opposite bedroom-door jamb thickened to 228.6 x 228.6 mm','Separate wet-room panels retained','Guest south window reduced to 537.6 mm, west jamb retained'],
        exteriorWallChanges=changes)
    from scripts.furnished_layout_refinements import apply as refine_layout
    m,metadata=refine_layout(m,metadata)
    def close(a,b):assert abs(a-b)<1e-7,(a,b)
    for o in m['objects']:
        if o['kind']=='structure' and o['name'] in facades:
            axis,a,b=facades[o['name']];lo,hi=bounds(o,axis)
            close(lo,a);close(hi,b);close(hi-lo,T)
    for name,width in [('South kitchen utility door • PROPOSED',.9144),('Kitchen south window • PROPOSED',metadata['southKitchenWindow']['widthMM']/1000),('Guest south window • PROPOSED',.5376)]:
        o=next(o for o in m['objects'] if o['floor']==0 and o['name'].startswith(name))
        a,b=bounds(o,0);close(b-a,width)
    joint=next(o for o in added if 'door west jamb' in o['name'])
    for axis in (0,2):
        a,b=bounds(joint,axis);close(b-a,T)
    for old,new in zip(source['objects'],m['objects']):
        if old['kind'] in ('pillar','stairs','q01','furniture') and old['name'] not in metadata['changedFurnitureNames']:
            assert old==new,old['name']
    metadata['geometryChecks']='passed: outer-face alignment, exterior thickness, opening widths, square jamb, retained columns/3D stair meshes/unaffected furniture; TV/jamb fit, cupboard/wall fit, 9 inch door gaps, 50 mm flight gap and zero wall overlap'
    if column_survey:
        from scripts.furnished_survey_columns import apply as adjust_survey_columns
        m,metadata=adjust_survey_columns(m,metadata)
    return m,metadata
