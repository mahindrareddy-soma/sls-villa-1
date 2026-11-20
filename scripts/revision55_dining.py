"""Dining shifted east; owner chose unchanged kitchen and a bent route."""
for o in objects:
 if o['floor']==0 and o['name']=='Dining table • rotated 90 degrees':o['p'][0]-=1.250
 elif o['floor']==0 and o['name']=='Dining chair':
  o['p'][0]=PX+(.375 if o['p'][0]-PX<2.4 else 1.925)
# Clear route specification only, not an added floor finish or built partition.
# 650 mm conservative planning envelope at kitchen pinch points, widening at doors.
route55=[[2.55,D],[2.55,4.50],[2.20,3.20],[2.20,2.65],[2.55,1.85],[2.55,0]]
metadata['diningRevision']['table'].update(centre=[1.150,5.700],eastTranslation=1.250)
metadata['diningRevision']['circulation']={'route':'main entrance to utility via west side of dining, bending east of fridge','centrelineLocalXZ':route55,'nominalDiningPassage':.750,'conservativeKitchenPlanningWidth':.650,'status':'planned route; existing divider crosses it until P10 direction is clarified','doorOpeningsRetained':True,'kitchenUnchanged':True,'chairCentresX':[.375,1.925],'limits':'Tucked-chair geometry only; occupied chairs, door swings and operational access require detailing.'}
metadata['diningRevision55']={'status':'dining implemented; P10 divider direction pending','kitchenDecision':'Owner rejected fridge/storage changes and chose a route with a bend. All kitchen objects preserved.','divider':'Existing screen retained pending reply to previously asked direction question.','vastuReview':'Bending route selected by owner; direct front/rear sightline exception not approved or implemented. Existing kitchen/utility approvals retained; dining remains within same room with lighter open treatment; no new directional exception identified.'}
metadata['revision']='55-dining-east-kitchen-retained'
metadata['notes'].insert(0,'Revision 55: dining table shifted 1250 mm east; six tucked chairs retained, east chair edges clear the wall. Kitchen, fridge, cupboards and doors unchanged by owner choice. Walking route uses 750 mm nominal dining passage and bends around fridge, with conservative 650 mm kitchen planning envelope. P10 divider direction still pending; existing screen retained until clarified. Tucked-chair access and door operations require detailed review.')
