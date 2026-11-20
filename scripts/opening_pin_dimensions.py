"""Finished opening-edge gaps to neighboring openings and reference faces."""
import re


def collect_pins(model, openings, walls):
    ox, oz = model['buildingOrigin']
    wall_runs = [dict(w) for w in walls]
    # The full drawing set also includes the freestanding wet-room panels.
    for name, axis in (
        ('R26 Powder north panel', 0),
        ('R26 Bathroom west panel', 2),
        ('R26 Powder room west panel', 2),
    ):
        parts = [o for o in model['objects'] if o['floor']==0 and o['name'].startswith(name)]
        if not parts:
            continue
        normal = 2-axis
        origin = ox if axis==0 else oz
        normal_origin = oz if axis==0 else ox
        wall_runs.append(dict(floor=0, name=name, axis=axis,
            fixed=parts[0]['p'][normal]-normal_origin,
            start=min(o['p'][axis]-o['s'][axis]/2-origin for o in parts),
            end=max(o['p'][axis]+o['s'][axis]/2-origin for o in parts),
            th=parts[0]['s'][normal]))
    columns=[]
    for o in model['objects']:
        mark=re.search(r'P\d{2}',o['name'])
        if o['kind'] in ('pillar','terrace-column') and 'p' in o and mark:
            columns.append(dict(floor=o['floor'],name=mark.group(),
                                x=o['p'][0]-ox,z=o['p'][2]-oz,w=o['s'][0],d=o['s'][2]))
    # Coincident stair lights share the same pin dimensions in plan.
    groups={}
    for o in openings:
        if o.get('specialist') or 'Pooja paired' in o['name'] or 'Lift landing' in o['name']:
            continue
        key=(o['floor'],o['axis'],round(o['fixed'],6),round(o['start'],6),round(o['end'],6))
        if key not in groups:
            groups[key]=dict(o, names=[], tags=[])
        groups[key]['names'].append(o['name'])
        if o.get('tag'):
            groups[key]['tags'].append(o['tag'])
    grouped=list(groups.values())
    # Dining panes and the transom form a single uninterrupted masonry aperture.
    for floor in range(4):
        parts=[o for o in grouped if o['floor']==floor and 'Dining' in o['name']]
        if len(parts)>1:
            merged=dict(parts[0])
            merged.update(start=min(o['start'] for o in parts),end=max(o['end'] for o in parts),
                          name='Dining continuous glazed opening + door',
                          names=['Dining continuous glazed opening + door'],
                          tags=[tag for o in parts for tag in o['tags']])
            merged['width']=merged['end']-merged['start']
            grouped=[o for o in grouped if not (o['floor']==floor and 'Dining' in o['name'])]
            grouped.append(merged)
    result={}
    for opening in grouped:
        f, axis, fixed = (opening[k] for k in ('floor','axis','fixed'))
        along,normal,span,thick = ('x','z','w','d') if axis==0 else ('z','x','d','w')
        same=[w for w in wall_runs if w['floor']==f and w['axis']==axis and abs(w['fixed']-fixed)<.08]
        host_th=max((w['th'] for w in same),default=.2032)
        features=[]
        for col in columns:
            if col['floor']==f and abs(col[normal]-fixed)<=col[thick]/2+1e-7:
                features.append((col[along]-col[span]/2,col[along]+col[span]/2,'column',col['name']))
        for other in grouped:
            if other is opening:
                continue
            if other['floor']==f and other['axis']==axis and abs(other['fixed']-fixed)<.08:
                features.append((other['start'],other['end'],'opening',' / '.join(other['names'])))
        for wall in wall_runs:
            if wall['floor']!=f or wall['axis']==axis:
                continue
            if wall['start']-host_th/2-1e-7<=fixed<=wall['end']+host_th/2+1e-7:
                features.append((wall['fixed']-wall['th']/2,wall['fixed']+wall['th']/2,
                                 'corner',wall['name']))
        if same:
            features.extend([
                (min(w['start'] for w in same),)*2+('wall end','Wall end'),
                (max(w['end'] for w in same),)*2+('wall end','Wall end')])
        for side in ('start','end'):
            candidates=[]
            for lo,hi,kind,name in features:
                if side=='start' and hi<=opening['start']+1e-7:
                    a,b=hi,opening['start']
                elif side=='end' and lo>=opening['end']-1e-7:
                    a,b=opening['end'],lo
                else:
                    continue
                if b-a<-1e-7:
                    continue
                priority={'column':0,'corner':1,'opening':2,'wall end':3}[kind]
                candidates.append((max(0,b-a),priority,a,b,kind,name))
            if not candidates:
                continue
            gap,_,a,b,kind,name=min(candidates,key=lambda item:(round(item[0],7),item[1]))
            # Use the actual RCC face as the primary pin reference when a
            # perpendicular finishing wall lies just in front of that face.
            if kind=='corner':
                corner_spans=[(lo,hi) for lo,hi,feature_kind,feature_name in features
                              if feature_kind=='corner' and feature_name==name]
                nearby_columns=[]
                for candidate in candidates:
                    if candidate[4]!='column':
                        continue
                    column_spans=[(lo,hi) for lo,hi,feature_kind,feature_name in features
                                  if feature_kind=='column' and feature_name==candidate[5]]
                    if any(min(hi,ch)>=max(lo,cl)-1e-7
                           for lo,hi in column_spans for cl,ch in corner_spans):
                        nearby_columns.append(candidate)
                if nearby_columns:
                    gap,_,a,b,kind,name=min(nearby_columns,key=lambda item:item[0])
            key=(f,axis,round(fixed,2),round(a,6),round(b,6))
            # Neighbor apertures at a common mullion have zero masonry between.
            shared=(gap<1e-7 and kind=='opening'
                    and 'Sit-out north' in opening['name'] and 'Sit-out north' in name)
            record=dict(floor=f,axis=axis,fixed=fixed,start=a,end=b,gap=gap,
                        referenceKind=kind,reference=name,openingNames=opening['names'][:],
                        tags=opening['tags'][:],sharedMullion=shared)
            if key in result:
                existing=result[key]
                existing['openingNames']=sorted(set(existing['openingNames']+record['openingNames']))
                existing['tags']=sorted(set(existing['tags']+record['tags']))
            else:
                result[key]=record
    return sorted(result.values(),key=lambda p:(p['floor'],p['axis'],p['fixed'],p['start'],p['end']))


def pin_lines(pin):
    if pin['sharedMullion']:
        return ['SHARED MULLION','0 mm masonry']
    value=pin['gap']*1000
    number=f'{value:.1f}'.rstrip('0').rstrip('.') if abs(value)>=.05 else '0'
    inches=pin['gap']/.0254
    inch_text=f'{inches:.2f}'.rstrip('0').rstrip('.')
    lines=[f'PIN {number} mm', 'FLUSH' if value<.05 else f'{inch_text} in']
    if pin['referenceKind']=='column':
        lines[-1]+=' / '+pin['reference']
    elif pin['referenceKind']=='corner':
        lines[-1]+=' / wall corner'
    elif pin['referenceKind']=='wall end':
        lines[-1]+=' / wall end'
    return lines
