"""Restore cropped owner drawing outlines, separating new lift-access infill.
Blue annotation dimensions are approximate decimal feet; printed room dimensions
are clear dimensions, not interchangeable with slab outer dimensions.
"""
FT87=.3048
xa87=metadata['liftRevision58']['localBounds'][0]
# Registered approximately to P10/P11 as visible in the two floor crops.
# First balcony begins at P10, rather than the old assumed x=0.
first_e87=.520
first_w87=first_e87+18.69*FT87
# Second main west end matches P10/P11 registration and earlier 5545 mm end.
# Outer 19.42-ft line includes wall widths beyond the printed 5545 clear length.
second_w87=5.545
second_e87=second_w87-19.42*FT87
recess_w87=second_w87+2.09*FT87
assert first_w87<xa87 and recess_w87<xa87
# Whole legacy strip, finishes, guards and connection beams are replaced only at upper stops.
removed87=[]
for o in list(objects):
 n=o['name']
 if o['floor'] not in [1,2,3]:continue
 if (n.startswith(('R49 1 balcony','R49 2 balcony','R49 3 balcony','R50 1 short lift-connection','R50 2 short lift-connection','R50 3 short lift-connection'))):
  objects.remove(o);removed87.append(n)
materials.update(balconyOriginal87=[.74,.72,.67,1],balconyConnection87=[.62,.69,.69,1])
def slab87(name,poly,f,role):
 top=metadata['levels'][f]
 prism('R87 '+str(f)+' '+name,[[PX+x,PZ+z] for x,z in poly],top-.2,.2,'balconyOriginal87' if role=='original-balcony' else 'balconyConnection87',f,'slab')
 objects[-1].update(role=role)
 # Thin matching visual finish follows each exact polygon instead of a uniform rectangle.
 prism('R87 '+str(f)+' '+name+' finish',[[PX+x,PZ+z] for x,z in poly],top+.001,.002,'kota34a' if f==3 else 'floor',f,'floor')
 objects[-1].update(role=role)
def edge87(f,label,a,b):
 y=metadata['levels'][f]
 seg('R87 '+str(f)+' balcony '+label+' open guard',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),y,1.1,.025,'glass',f,'railing')
 seg('R87 '+str(f)+' balcony '+label+' handrail',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),y+1.1,.04,.04,'trim',f,'railing')
 for x,z in [a,b]:local('R87 '+str(f)+' balcony '+label+' guard post',x,y+.55,z,.035,1.1,.035,'trim',f,'railing')
# Slab top outlines: north+Z, east-X. Adjacent polygons have shared edges, no overlaps.
first_poly87=[(first_e87,D),(first_w87,D),(first_w87,D+2*FT87),(first_e87,D+3.48*FT87)]
second_poly87=[(second_e87,D),(second_w87,D),(second_w87,D+3.60*FT87),(second_e87,D+3.60*FT87)]
recess_poly87=[(second_w87,D),(recess_w87,D),(recess_w87,D+2*FT87),(second_w87,D+2*FT87)]
# Owner explicitly assigned top crop to terrace; create its actual terrace outline.
terrace_poly87=[(second_e87,D),(second_w87,D),(second_w87,D+3.50*FT87),(second_e87,D+3.51*FT87)]
source_polys87={1:[first_poly87],2:[second_poly87,recess_poly87],3:[terrace_poly87]}
connector_polys87={
 1:[[(first_w87,D),(xa87,D),(xa87,D+1.2),(first_w87,D+1.2)]],
 2:[[(recess_w87,D),(xa87,D),(xa87,D+1.2),(recess_w87,D+1.2)],[(second_w87,D+2*FT87),(recess_w87,D+2*FT87),(recess_w87,D+1.2),(second_w87,D+1.2)]],
 3:[[(second_w87,D),(xa87,D),(xa87,D+1.2),(second_w87,D+1.2)]]}
# These local front transition infills join the old edge to the existing nominal 1200 landing.
# They do NOT widen the original balcony along its entire length.
for f,w,depth in [(1,first_w87,2*FT87),(2,second_w87,3.60*FT87),(3,second_w87,3.50*FT87)]:
 for i,p in enumerate(source_polys87[f]):slab87('drawing balcony'+(' west recess' if i else ''),p,f,'original-balcony')
 for i,p in enumerate(connector_polys87[f]):slab87('added lift connection '+str(i+1),p,f,'lift-connection')
 # Preserve existing rear house connection band; adjust only its short span to source end.
 rear_start=recess_w87 if f==2 else w
 top=metadata['levels'][f]
 local('R87 '+str(f)+' balcony rear connection beam | conceptual',(rear_start+xa87)/2,top-.15,11.022,xa87-rear_start,.3,.23,'liftBeam49',f,'lift-beam');objects[-1]['role']='lift-connection'
 local('R87 '+str(f)+' short lift-connection outer beam | conceptual',(w+xa87)/2,top-.15,D+1.1,xa87-w,.3,.2,'liftBeam49',f,'lift-beam');objects[-1]['role']='lift-connection'
 local('R87 '+str(f)+' balcony transverse beam | conceptual',xa87-.115,top-.15,D+.55,.23,.3,1.1,'liftBeam49',f,'lift-beam');objects[-1]['role']='lift-connection'
 p=source_polys87[f][0]
 east_front=p[-1];west_front=p[-2];east_rear=p[0]
 edge87(f,'original north',east_front,west_front)
 edge87(f,'east return',east_rear,east_front)
 edge87(f,'transition',west_front,(w,D+1.2))
 edge87(f,'connection north',(w,D+1.2),(xa87,D+1.2))
metadata['balconyOutlineRevision87']={
 'status':'implemented drawing-outline correction; crop registration provisional',
 'source':'source-balconies/owner-three-floor-balconies.png',
 'ownerFloorAssignment':{'top':'terrace actual balcony','middle':'second floor','bottom':'first floor'},
 'dimensionsBasis':'Printed labels describe nominal clear balcony sizes. Blue measurements describe approximate outer profiles in decimal feet; retained separately.',
 'printedClearSizes':{'first':[5.580,.900],'second':[5.545,.915]},
 'sourcePolygonsLocal':source_polys87,'addedConnectionPolygonsLocal':connector_polys87,
 'first':{'outerLength':18.69*FT87,'eastDepth':3.48*FT87,'westDepth':2*FT87,'eastStart':first_e87,'westEnd':first_w87,'alignment':'east slab end registered approximately at P10 centre shown in supplied crop'},
 'second':{'mainOuterLength':19.42*FT87,'mainOuterDepth':3.60*FT87,'eastStart':second_e87,'mainWestEnd':second_w87,'westRecessWidth':2.09*FT87,'westRecessDepth':2*FT87,'westRecessEnd':recess_w87,'otherBlueChecks':[2.13*FT87,1.43*FT87],'alignment':'main west end approx x=5.545 from visible P10/P11 centres and existing source registration'},
 'terrace':{'outerLength':19.42*FT87,'eastDepth':3.51*FT87,'westDepth':3.50*FT87,'eastStart':second_e87,'westEnd':second_w87,'alignment':'top crop shares main second-floor outer projection line; owner assigns actual balcony at terrace'},
 'removedUniform1200Widening':True,'connectionDepthRetained':1.2,
 'liftUnchanged':True,'removed':removed87,
 'vastuReview':'Smaller original northern profiles restored within previously approved lift/balcony access treatment. Same location, floor uses and east-facing entry retained; no new traditional Vastu exception identified. Traditional guidance is not scientific validation.',
 'limits':'Blue dimensions are approximate; crops lack a full dimension chain to P12. Shared pillar registration is architectural only. Clear access through narrow original west ends, guard offsets, equipment clearance, balcony/slab support, short beam bearings and joints require full-plan/manufacturer/structural verification.'}
metadata['liftRevision49'].update(sourceBalconyStatus='superseded by R87 drawing polygons; see separate approximate outer vs printed clear dimensions',balconyDepthStatus='Original profiles restored in R87; 1200 mm retained only in added lift connection',terraceBalconyInterpretation='Owner explicitly assigned top drawing crop to actual terrace balcony in R87')
metadata['liftRevision50']['retainedConnectionBeamsStatus']='short bands adjusted to R87 original balcony profiles; no full north house rim beam introduced'
metadata['revision']='87-original-balcony-outlines-and-separate-lift-connections'
metadata['notes'].insert(0,'Revision 87: owner supplied and assigned terrace/second/first balcony crops. Removed uniform 1200 mm balcony widening; restored first-floor tapered profile starting at P10, second-floor main profile and shallow west recess, and owner-defined actual terrace balcony. Printed clear sizes and blue approximate outer sizes stored separately. Local added connections remain 1200 mm nominal, visually separated in lift extraction. Lift columns/P12/rings/doors, ground deck/cars and other geometry unchanged. Full CAD registration and balcony access/support remain provisional.')
