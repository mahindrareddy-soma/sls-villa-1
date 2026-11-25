"""Furniture, utility openings and stair surfaces in the private 2D proposal only."""
from scripts.build_furnished_plans import geometry


def apply(m, notes):
    ox,oz=m['buildingOrigin'];origin=[ox,0,oz]
    changed=[]
    def bounds(o,axis):
        vs,_=geometry(o)
        return min(v[axis] for v in vs)-origin[axis],max(v[axis] for v in vs)-origin[axis]
    def remap(o,axis,fn):
        if 'vertices' in o:
            for v in o['vertices']:v[axis]=origin[axis]+fn(v[axis]-origin[axis])
        elif 'poly' in o:
            idx=0 if axis==0 else 1
            for p in o['poly']:p[idx]=origin[axis]+fn(p[idx]-origin[axis])
        else:
            a,b=bounds(o,axis);a,b=fn(a),fn(b)
            o['p'][axis]=origin[axis]+(a+b)/2;o['s'][axis]=b-a
    def shift(o,axis,delta):remap(o,axis,lambda v:v+delta)
    def stretch(o,axis,a,b):
        lo,hi=bounds(o,axis)
        remap(o,axis,lambda v:a+(v-lo)*(b-a)/(hi-lo))
    jamb=4.619264+.2286
    tv_end=6.39
    cupboard_front=3.55-.6
    door_end=cupboard_front-.2286
    door_start=door_end-.9144
    window_end=door_start-.2286
    window_start=.7272
    for o in m['objects']:
        if o['floor']!=0:continue
        n=o['name'];low=n.lower()
        if o['kind']=='furniture':
            if n.startswith('Guest TV'):
                if 'console' in low:
                    remap(o,0,lambda v:jamb+(v-4.79)*(tv_end-jamb)/1.6)
                else:
                    shift(o,0,(jamb+tv_end)/2-5.59)
                shift(o,2,.116)
            elif n.startswith('Guest north cupboard'):
                shift(o,2,.116)
            elif n.startswith('Kitchen west'):
                shift(o,0,.125)
                shift(o,2,.2286-.152)
            elif n in ('Kitchen rear counter','Kitchen rear worktop'):
                stretch(o,0,.8286,door_start-.05)
                shift(o,2,.2286-.15)
            elif n=='Kitchen high cabinet over south window 350 deep':
                stretch(o,0,.8286,door_start-.05)
                shift(o,2,.2286-.202)
            elif n in ('Kitchen east base cupboards','Kitchen continuous east worktop'):
                shift(o,0,.0786)
                a,b=bounds(o,2);stretch(o,2,.2286,b)
            elif n.startswith('Kitchen upper wall cabinet (east wall)'):
                shift(o,0,.2286-.202)
            elif n.startswith(('Kitchen base cupboard front','Kitchen stove','Kitchen chimney','Kitchen sink')):
                shift(o,0,.0786)
                if n=='Kitchen base cupboard front':
                    a,b=bounds(o,2)
                    if a<.2286:stretch(o,2,.2486,b)
            else:continue
            changed.append(n)
        elif o['kind']=='opening':
            if n.startswith('South kitchen utility door') or n.startswith('D2 frame'):
                shift(o,0,door_end-2.6202)
            elif n.startswith('Kitchen south window'):
                # Keep the current outside jamb, and enlarge toward the door.
                remap(o,0,lambda v:window_start+(v-window_start)*(window_end-window_start)/.75)
                if 'PROPOSED' in n:o['name']=f'Kitchen south window • PROPOSED {window_end-window_start:.4f} × 1.186 m'
        elif n=='Rear wall':
            a,b=bounds(o,0)
            if a<1.48 and b>1.47 and b<1.5:
                # Window sill/head/reveal pieces; preserve the 20 mm reveal profile.
                remap(o,0,lambda v:v if v<=.7472 else v+(window_end-1.4772)*(v-.7472)/(.73))
            elif a>1.47 and b<1.71:
                shift(o,0,door_end-2.6202)
            elif a>=2.62-.00001 and a<2.621 and b>3.6:
                remap(o,0,lambda v:v+(door_end-2.6202)*max(0,min(1,(3.63-v)/(3.63-2.6202))))
            elif abs(a-1.7058)<.001 and abs(b-2.6202)<.001:
                shift(o,0,door_end-2.6202)
    # Projected stair surfaces are intentionally separate from unchanged steel meshes.
    surfaces=m['groundStair']['surfaces']
    lower=[s for s in surfaces if s['mark'].startswith('Lower tread')]
    upper=[s for s in surfaces if s['mark'].startswith(('Upper tread','Arrival connection'))]
    for s in lower:s['z']=[z+.065 for z in s['z']]
    for s in upper:s['z']=[z-.024 for z in s['z']]
    landing=next(s for s in surfaces if s['mark'].startswith('Single landing'))
    landing['x'][1]=7.5964
    landing['mark']='2D proposed landing · west edge flush with wall'
    notes.update(
        utilityDoor=dict(widthMM=914.4,startXMM=round(door_start*1000,4),endXMM=round(door_end*1000,4),shiftWestMM=101.2,cupboardBodyGapMM=228.6,nearestHandleGapMM=176.6),
        southKitchenWindow=dict(widthMM=round((window_end-window_start)*1000,4),startXMM=727.2,endXMM=round(window_end*1000,4),doorGapMM=228.6),
        tvUnit=dict(startXMM=round(jamb*1000,4),endXMM=6390,widthMM=round((tv_end-jamb)*1000,4),reductionMM=57.864,rearFaceZMM=3710),
        kitchenCupboards=dict(westBackXMM=3550,westBodyFrontXMM=2950,southBackZMM=228.6,rearCounterStartXMM=828.6,rearCounterEndXMM=round((door_start-.05)*1000,4),counterToDoorMM=50),
        groundStairProposal=dict(lowerFlightZMM=[3810,4810],upperFlightZMM=[4860,5860],flightGapMM=50,previousFlightGapMM=139,bedroomWallOverlapMM=0,landingWestEdgeXMM=7596.4,landingWidthMM=915.8,remainingSteelMeshes='Unchanged; only 2D surfaces revised'),
        changedFurnitureNames=changed,
        retained=['Canonical 3D model','Columns','3D stair steel meshes','Furniture outside specified ground-floor groups','Opening drawings','Separate wet-room panels and terrace parapets'])
    def close(a,b):assert abs(a-b)<1e-7,(a,b)
    close(min(s['z'][0] for s in upper)-max(s['z'][1] for s in lower),.05)
    close(min(s['z'][0] for s in lower),3.81)
    close(landing['x'][1],7.825-.2286)
    unit=next(o for o in m['objects'] if o['name']=='Guest TV console')
    close(bounds(unit,0)[0],jamb);close(bounds(unit,2)[1],3.71)
    cabinet=next(o for o in m['objects'] if o['name']=='Kitchen west full-height cupboard 1')
    close(bounds(cabinet,0)[1],3.55)
    close(bounds(cabinet,0)[0]-door_end,.2286)
    close(door_start-window_end,.2286)
    return m,notes
