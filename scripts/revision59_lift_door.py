"""Centered 800 x 2100 mm doors at all four lift stops."""
# Ground deck is 24 mm above original ground FFL; door assembly follows joined deck.
for o in objects:
 if o['floor']!=0:continue
 if o['name'] in ['R49 Lift landing jamb','R49 Lift landing sliding door','R49 Lift landing header']:o['p'][1]+=deck_top-gf49
 elif o['name']=='R49 Lift east over-door enclosure':
  top=o['p'][1]+o['s'][1]/2;bottom=deck_top+2.100
  o['p'][1]=(top+bottom)/2;o['s'][1]=top-bottom
metadata['liftRevision49'].update(doorWidthIndicative=.800,doorHeight=2.100,doorLocalZ=[door_s49,door_n49],doorCentered=True)
metadata['liftRevision58']['doors']='Superseded by R59: centered 800 x 2100 mm landing opening at all stops.'
metadata['liftRevision59']={'status':'implemented','openingWidth':.800,'openingHeight':2.100,'centreLocalZ':door_c49,'zInterval':[door_s49,door_n49],'sideReservationEach':(1.780-.800)/2,'centeringReference':'overall 1780 mm north-south east entrance face','stops':['ground','first','second','terrace'],'groundDoorSill':deck_top,'vastuReview':'Existing approved east-facing doors retained and centered within approved shaft; no new directional exception identified.','limits':'Opening dimensions are nominal; frame/leaf/manufacturer clear opening, equipment and structural supports require detailing.'}
metadata['revision']='59-centered-800x2100-lift-doors'
metadata['notes'].insert(0,'Revision 59: all four lift landing openings are 800 mm wide x 2100 mm high, centered across overall 1780 mm entrance face, local z=11.797 m. Nominal side reservations 490 mm each; P12/support/cladding reduce actual equipment space. Ground door assembly follows +624 mm joined deck; upper floors retain levels. Door frame/leaf/product fit remains to be detailed.')
