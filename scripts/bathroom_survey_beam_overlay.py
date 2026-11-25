"""Read-only cropped survey beam polygons for upper bathroom 2D overlays."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def clip(poly,axis,limit,keep_above):
    result=[]
    for i,Q in enumerate(poly):
        P=poly[i-1];p=P[axis]-limit;q=Q[axis]-limit
        ip=p>=-1e-8 if keep_above else p<=1e-8
        iq=q>=-1e-8 if keep_above else q<=1e-8
        if ip!=iq:
            t=p/(p-q);result.append([P[k]+t*(Q[k]-P[k]) for k in (0,1)])
        if iq:result.append(list(Q))
    return result

def load():
    path=ROOT/'output/structural-survey-2026-11-25/structural-geometry.json'
    data=path.read_bytes();survey=json.loads(data);B=survey['beams']
    # Omit B1/B2/B3: the 9-inch external-wall boundaries. Show only the
    # surveyed runs at internal 4-inch bathroom partitions, cropped to each bay.
    rear=[];west=[]
    for beam in ('B9','B10'):
        p=B[beam]['polygon'];p=clip(p,1,B['B10']['y_south_mm']+B['B10']['ns_extent_mm'],False)
        rear.append({'beam':beam,'bathroom':'Rear bathroom / ST1','polygon_mm':p,'label_local_m':{'B9':[2.85115,1.15],'B10':[1.55,1.84785]}[beam]})
    for beam in ('B7','B8','B11'):
        p=B[beam]['polygon']
        p=clip(p,0,B['B11']['x_east_mm'],True)
        p=clip(p,0,B['B3']['x_east_mm']+B['B3']['ew_extent_mm'],False)
        west.append({'beam':beam,'bathroom':'Bedroom 1 bathroom / ST2','polygon_mm':p,'label_local_m':{'B7':[6.2,7.28345],'B8':[6.2,6.0071],'B11':[4.87045,6.6]}[beam]})
    floors={1:[{**v,'reference_only':False} for v in rear+west],2:[{**v,'reference_only':True} for v in rear]}
    audit={'source':str(path.relative_to(ROOT)),'sourceSHA256':hashlib.sha256(data).hexdigest(),'scope':'SVG overlay only; no model geometry mutation','units':'mm','beamWidthMM':241.3,'registration':'Exact survey coordinates, same SE origin; no movement to fit bathroom walls. Cropped only along run length at bay junctions.','omittedExteriorWallBeams':['B1','B2','B3'],'floors':floors,'firstFloorStatus':'Survey reference at ground roof / first-floor floor structure; unresolved survey closure retained.','secondFloorStatus':'Repeated ST1 reference only; presence at this slab not survey-confirmed. Dashed outlines distinguish reference. ST2 omitted because no corresponding second-floor bathroom exists.'}
    return floors,audit
