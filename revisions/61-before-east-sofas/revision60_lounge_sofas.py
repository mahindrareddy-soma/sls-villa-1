"""West-facing three-seat sofas on west side of both lounges."""
objects[:]=[o for o in objects if not(o['floor'] in [1,2] and 'single armchair' in o['name'] and o['name'].startswith(('Lounge 1 ','Lounge 2 ')))]
sofa_x60=2.450;sofa_z60=9.450;sofa_depth60=.850;sofa_width60=2.100
for f in [1,2]:
 y=metadata['levels'][f];prefix='Lounge '+str(f)+' three-seater '
 local(prefix+'base | west facing',sofa_x60,y+.225,sofa_z60,.850,.250,2.100,'wood',f,'furniture')
 # +X is west: seats open west, full back is at east (-X) edge.
 local(prefix+'east back',sofa_x60-.355,y+.580,sofa_z60,.140,.660,2.100,'fabric',f,'furniture')
 for i in range(3):
  z=sofa_z60-.650+i*.650
  local(prefix+'seat cushion '+str(i+1),sofa_x60+.060,y+.410,z,.630,.160,.635,'fabric',f,'furniture')
  local(prefix+'back cushion '+str(i+1),sofa_x60-.250,y+.660,z,.120,.450,.635,'fabric',f,'furniture')
 for z in [sofa_z60-.995,sofa_z60+.995]:local(prefix+'arm',sofa_x60,y+.550,z,.850,.240,.110,'fabric',f,'furniture')
 for x in [sofa_x60-.330,sofa_x60+.330]:
  for z in [sofa_z60-.930,sofa_z60+.930]:local(prefix+'leg',x,y+.055,z,.060,.110,.060,'wood',f,'furniture')
metadata['loungeFirstFloorRevision'].update(status='R60: west-facing three-seater replaces both armchairs',armchairs={'status':'removed by R60'},sofa={'centreLocalXZ':[sofa_x60,sofa_z60],'sizeWidthDepth':[sofa_width60,sofa_depth60],'facing':'west (+X)','back':'east (-X)','position':'west side, north of swing','seatCount':3})
metadata['loungeSofasRevision60']={'status':'implemented on first and second floors','floors':[1,2],'centreLocalXZ':[sofa_x60,sofa_z60],'widthNorthSouth':sofa_width60,'depthEastWest':sofa_depth60,'facing':'west (+X)','staticSwingPlatformGap':sofa_z60-sofa_width60/2-(swing_z+.4572),'northInternalWallGap':10.987-(sofa_z60+sofa_width60/2),'westWallGap':3.425-(sofa_x60+sofa_depth60/2),'locationReason':'North of swing and bedroom doorway; old west-chair position cannot accommodate full three-seat length without conflicts.','tableTVSwing':'retained','vastuReview':'West-facing seating with east back retains previously accepted lounge seating direction; same directions copied to second floor. No new directional exception identified. Traditional guidance is not scientific validation.','limits':'Furniture dimensions indicative. Swing moving envelope and occupied-seat access remain to be reviewed.'}
metadata['revision']='60-west-facing-three-seater-lounges'
metadata['notes'].insert(0,'Revision 60: single armchairs removed from both first/second-floor lounges. Each now has 2100 mm north-south long x850 mm deep three-seater on west side, facing west (+X), back east, centred local (2.450,9.450). Located north of unchanged swing to clear bedroom entry. Table, TV, swing, lift and all other furnishings retained; static swing-platform separation approximately 374 mm. Dynamic swing movement and occupied seating access require review.')
