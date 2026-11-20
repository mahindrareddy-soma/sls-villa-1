"""Correct east-wall three-seaters to lounge, outside northern sit-out."""
new_z62=5.550
for o in objects:
 if o['floor'] in [1,2] and o['name'].startswith(('Lounge 1 three-seater ','Lounge 2 three-seater ')):o['p'][2]+=new_z62-sofa_z60
swing_gap62=swing_z-.4572-(new_z62+1.050)
metadata['loungeFirstFloorRevision']['sofa'].update(centreLocalXZ=[.575,new_z62],position='lounge east wall, south of swing; not sit-out')
metadata['loungeSofasRevision60'].update(status='superseded location by R62',centreLocalXZ=[.575,new_z62])
metadata['loungeSofasRevision61'].update(status='east-wall direction retained; sit-out location superseded by R62',centreLocalXZ=[.575,new_z62],northSouthLocation='lounge south of swing')
metadata['loungeSofasRevision62']={'status':'implemented','floors':[1,2],'room':'Lounge 1 / Lounge 2; sit-out clear','centreLocalXZ':[.575,new_z62],'boundsLocalXZ':[.150,4.500,1.000,6.600],'sizeWidthDepth':[2.100,.850],'facing':'west (+X)','backEastWallGap':0,'staticSwingPlatformGap':swing_gap62,'TVConsoleGapSouth':4.500-4.145,'tableFrontGap':lounge_table_x-.400-1.000,'passageWestOfTable':3.425-(lounge_table_x+.400),'slabSupport':'existing continuous east lounge slab x=0–3.425, z=3.745–6.095 and north slab; does not enter stair void','retained':['swings','coffee tables','TVs','doors','all other furnishings'],'vastuReview':'Same east-backed west-facing seating and approved lounge window-back exception; no new directional exception identified.','limits':'Stationary furniture envelopes checked; dynamic swing clearance and occupied seating use require detailing.'}
metadata['revision']='62-east-wall-sofas-in-lounges'
metadata['notes'].insert(0,'Revision 62 corrects prior sit-out placement: both three-seaters now in lounges, east wall backed facing west, local bounds x=.150–1.000, z=4.500–6.600. Existing east lounge slab supports footprint clear of stair void; sofa north edge approximately 511 mm south of stationary swing platform, south edge 355 mm north of TV console. Table and bedroom/theatre routes retained. Sit-out sofas removed; other geometry unchanged.')
