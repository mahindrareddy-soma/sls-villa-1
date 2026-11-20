"""Alternate landing lower stubs use100x150x4 RHS, retaining ends and color."""
prefix84='Q01 Alternative landing lower-branch support '
inds84=[i for i,o in enumerate(objects) if o['name'].startswith(prefix84)]
assert len(inds84)==8
for j,xx in enumerate([x0+.0625,x1-.0625]):
 # 100mm east-west,150mm north-south; vertical pipe, level ends.
 lo=landing_center67+.0625;hi=under76
 bands=[(-.050,.050,-.075,-.071),(-.050,.050,.071,.075),(-.050,-.046,-.071,.071),(.046,.050,-.071,.071)]
 for k,(xa,xb,za,zb) in enumerate(bands):
  v=[[xx+a,y,lower_cz66+b] for y in [lo,hi] for a,b in [(xa,za),(xb,za),(xb,zb),(xa,zb)]]
  mesh67('Alternative landing lower-branch support '+str(j+1)+' | wall '+str(k+1)+' | 100.0 x 150.0 x 4.0 mm',v,'highlight83Orange','landing-frame-alt')
  o=objects.pop();o.update(baseMat='steel67',highlightGroup='199.47 mm lower support stubs',landingVariant='metric',defaultVisible=False,tubeSection=[.100,.150,.004])
  objects[inds84[j*4+k]]=o
metadata['stairLandingAlternativeRevision76'].update(lowerStubSection=[.100,.150,.004],lowerStubOrientation='100mm east-west,150mm north-south',lowerStubHeight=under76-(landing_center67+.0625))
metadata['stairLowerStubRevision84']={'count':2,'section':[.100,.150,.004],'height':under76-(landing_center67+.0625),'preserved':'axes/end levels, alternate landing footprint andtop, orangehighlight','limits':'150mm post face overhangs125mm branch by12.5mm each side alongZ; bearing,weld andlocal wall capacity need detailing. No capacity approval inferred.'}
metadata['revision']='84-alternate-landing-lower-stubs-RHS100x150x4'
