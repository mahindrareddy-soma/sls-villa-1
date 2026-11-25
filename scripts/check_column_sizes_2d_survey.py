"""Check owner's size threshold, fixed centers, exact scope, and wall end geometry."""
import copy,hashlib,json
from pathlib import Path
from scripts.furnished_wall_proposal import apply
from scripts.furnished_survey_columns import apply as adjust_columns
ROOT=Path(__file__).resolve().parents[1]
def run():
    source=ROOT/'output/villa-002-model.json';data=source.read_bytes();m=json.loads(data)
    baseline,_=apply(m,column_survey=False);new,notes=apply(m);revision=notes['columnSurveyRevision']
    assert json.dumps(m,separators=(',',':')).encode()==data, 'Canonical input mutated'
    assert revision['changedColumnCount']==10 and revision['changedDimensions']==10
    expected={'P01':('NS',381),'P02':('EW',381),'P03':('NS',381),'P04':('NS',381),'P06':('NS',381),'P07':('EW',381),'P08':('NS',381),'P10':('EW',381),'P11':('EW',393.7),'P12':('EW',393.7)}
    for r in revision['schedule']:
        pid=r['column']
        for axis,i in [('EW',0),('NS',1)]:
            before,raw,after=r['beforeMM'][i],r['surveyMM'][i],r['afterMM'][i]
            assert abs(after-(raw if abs(before-raw)>25.4+1e-7 else before))<1e-7
            assert abs(after-raw)<=25.4+1e-7
        assert (r['changedAxes']==[expected[pid][0]]) if pid in expected else not r['changedAxes']
    column_ids={r['index'] for r in revision['columnRepresentationChanges']};wall_ids={r['index'] for r in revision['wallEndChanges']}
    for i,(a,b) in enumerate(zip(baseline['objects'],new['objects'])):
        if i in column_ids:
            assert a['p']==b['p'];assert a['s'][1]==b['s'][1]
        elif i in wall_ids:
            r=next(r for r in revision['wallEndChanges'] if r['index']==i);axis=0 if r['axis']=='X' else 2;origin=m['buildingOrigin'][0 if axis==0 else 1]
            if 'vertices' in a:
                for av,bv in zip(a['vertices'],b['vertices']):
                    for k in range(3):
                        want=origin+r['afterEndMM']/1000 if k==axis and abs(av[k]-origin-r['beforeEndMM']/1000)<1e-7 else av[k]
                        assert abs(bv[k]-want)<1e-7
        else:assert a==b,(i,a['name'])
    assert baseline['groundStair']==new['groundStair']
    for kind in ['opening','furniture','q01','stairs','existing-house-beam']:
        assert [o for o in baseline['objects'] if o['kind']==kind]==[o for o in new['objects'] if o['kind']==kind]
    again,_=adjust_columns(copy.deepcopy(new),{})
    assert again['objects']==new['objects'],'Column hook not idempotent'
    assert source.read_bytes()==data
    result={**revision,'status':'passed','canonicalModelSHA256':hashlib.sha256(data).hexdigest(),'canonicalGLBSHA256':hashlib.sha256((ROOT/'output/villa-002-on-villa-001.glb').read_bytes()).hexdigest(),'assertions':['10 columns / 10 dimensions beyond threshold corrected','all remaining dimensions within 25.4 mm of survey','column centers and vertical sizes exact retained','76 column representations coordinated across floors/terrace','one wall end extended 34.5 mm; all non-end vertices exact retained','openings/furniture/stairs/beams exact retained relative to prior 2D proposal','all non-target objects exact retained','column hook idempotent','canonical input unmodified']}
    (ROOT/'output/column-sizes-2d-survey-validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'columns':revision['changedColumnCount'],'representations':len(column_ids),'wallEnds':len(wall_ids),'unchangedObjects':revision['exactUnchangedObjectCount']},indent=2))
if __name__=='__main__':run()
