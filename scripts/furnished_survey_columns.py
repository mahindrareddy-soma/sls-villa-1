"""Owner's dimension-wise 1-inch tolerance, applied only to private 2D model.
No measured position correction; adjust adjoining masonry ends only.
"""
import copy,json,re
from pathlib import Path
from scripts.build_furnished_plans import geometry
ROOT=Path(__file__).resolve().parents[1]

def apply(m,metadata):
    raw=json.loads((ROOT/'output/structural-survey-2026-11-25/survey-data.json').read_text())
    ox,oz=m['buildingOrigin'];origin=[ox,0,oz]
    def bounds(o,axis):
        vs,_=geometry(o);return min(v[axis] for v in vs)-origin[axis],max(v[axis] for v in vs)-origin[axis]
    before=copy.deepcopy(m['objects'])
    schedule=[];reference={}
    for row in m['pillars']['layout']:
        pid,x,z,ew,ns=row;key='P'+str(int(pid[1:]));measured=raw['columns'][key]
        dims=[ew,ns];target=[measured['ew_mm']/1000,measured['ns_mm']/1000]
        corrected=[target[i] if abs(dims[i]-target[i])>.0254+1e-9 else dims[i] for i in range(2)]
        if corrected!=dims:
            reference[pid]={'center':[x,z],'before':dims,'after':corrected}
        schedule.append({'column':pid,'centerLocalMM':[x*1000,z*1000],'beforeMM':[v*1000 for v in dims],'surveyMM':[v*1000 for v in target],'afterMM':[v*1000 for v in corrected],'changedAxes':[axis for i,axis in enumerate(['EW','NS']) if dims[i]!=corrected[i]],'rule':'Adjust each plan dimension only if absolute deviation exceeds 25.4 mm; retain center and other dimension.'})
        row[3:]=corrected
    columns=[]
    for i,o in enumerate(m['objects']):
        if o['kind'] not in ('pillar','pillar-cap','pillar-marker','terrace-column'):continue
        match=re.search(r'\bP(\d{1,2})\b',o['name'])
        if not match:continue
        pid=f'P{int(match[1]):02d}'
        if pid not in reference:continue
        # Exclude unrelated terrace objects even if a pillar number occurs in a note.
        r=reference[pid]
        if abs(o['p'][0]-ox-r['center'][0])>1e-7 or abs(o['p'][2]-oz-r['center'][1])>1e-7:continue
        old=list(o['s']);o['s'][0],o['s'][2]=r['after']
        columns.append({'index':i,'name':o['name'],'floor':o['floor'],'beforeMM':[old[0]*1000,old[2]*1000],'afterMM':[o['s'][0]*1000,o['s'][2]*1000]})
    wall_changes=[];covered=[]
    # Preserve interior mesh planes/reveals; move only the particular end plane.
    def move_end(o,axis,old,new):
        if 'vertices' in o:
            for v in o['vertices']:
                if abs(v[axis]-origin[axis]-old)<1e-7:v[axis]=origin[axis]+new
        elif 'poly' in o:
            for v in o['poly']:
                q=0 if axis==0 else 1
                if abs(v[q]-origin[axis]-old)<1e-7:v[q]=origin[axis]+new
        else:
            lo,hi=bounds(o,axis)
            if abs(lo-old)<1e-7:lo=new
            else:hi=new
            o['p'][axis]=origin[axis]+(lo+hi)/2;o['s'][axis]=hi-lo
    for i,o in enumerate(m['objects']):
        if o['kind'] not in ('structure','partition'):continue
        # Only actual brick wall runs; screen/door assemblies also use 'partition'.
        if not any(t in o['name'].lower() for t in ('wall','masonry','separation','partition','toilet rear')):continue
        vs,_=geometry(o)
        if not min(v[1] for v in vs)-1e-8<=m['levels'][o['floor']]+1.2<=max(v[1] for v in vs)+1e-8:continue
        bx,bz=bounds(o,0),bounds(o,2)
        if min(bx[1]-bx[0],bz[1]-bz[0])>.31:continue
        axis=0 if bx[1]-bx[0]>bz[1]-bz[0] else 2
        transverse=2-axis
        for pid,r in reference.items():
            idx=0 if axis==0 else 1;tid=1-idx
            if r['before'][idx]==r['after'][idx]:continue
            center=r['center'][idx];c0=center-r['before'][idx]/2;c1=center+r['before'][idx]/2
            n0=center-r['after'][idx]/2;n1=center+r['after'][idx]/2
            wall_t=bounds(o,transverse);ct=r['center'][tid];half=r['before'][tid]/2
            if min(wall_t[1],ct+half)-max(wall_t[0],ct-half)<=1e-7:continue
            a,b=bounds(o,axis)
            old=new=None
            if abs(a-c1)<1e-7:old,new=a,n1
            elif abs(b-c0)<1e-7:old,new=b,n0
            if old is not None:
                move_end(o,axis,old,new)
                wall_changes.append({'index':i,'name':o['name'],'floor':o['floor'],'column':pid,'axis':'X' if axis==0 else 'Z','beforeEndMM':old*1000,'afterEndMM':new*1000,'extensionMM':abs(new-old)*1000,'method':'Only wall end plane moved; all interior/jamb/reveal planes retained.'})
            elif min(b,c1)-max(a,c0)>1e-7:
                covered.append({'index':i,'name':o['name'],'floor':o['floor'],'column':pid,'method':'Wall already continues behind old column; new exposed strip filled by existing masonry.'})
    changed_ids={r['index'] for r in columns+wall_changes}
    unchanged=0
    for i,(old,new) in enumerate(zip(before,m['objects'])):
        if i not in changed_ids:assert old==new,(i,old['name']);unchanged+=1
        if i in {r['index'] for r in columns}:assert old['p']==new['p']
    metadata['columnSurveyRevision']={'date':'2026-11-25','scope':'Private furnished 2D proposal only; canonical model/3D/issued drawings held.','toleranceMM':25.4,'dimensionWise':True,'centersRetained':True,'schedule':schedule,'columnRepresentationChanges':columns,'wallEndChanges':wall_changes,'wallsAlreadyCoveringReleasedStrips':covered,'exactUnchangedObjectCount':unchanged,'changedColumnCount':len(reference),'changedDimensions':sum(len(r['changedAxes']) for r in schedule),'geometryChecks':'Passed: threshold applied per dimension, all column centers/heights retained, exact non-target objects retained; only matching masonry end planes adjusted.'}
    metadata['geometryChecks']=metadata.get('geometryChecks','').replace('retained columns/', 'retained column centers / subsequently survey-corrected sizes / ')
    metadata['retained']=[v for v in metadata.get('retained',[]) if v!='Columns']
    return m,metadata
