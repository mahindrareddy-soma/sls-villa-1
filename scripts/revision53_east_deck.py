"""R53 authorized east deck extension; canopy handled separately pending Vastu approval."""
new_s53=PZ+3.805
old_s53=ne_s
for o in objects:
 if o['name']=='R25 Northeast east wing open to sky':
  o['poly'][0][1]=new_s53;o['poly'][1][1]=new_s53
 elif o['name']=='R25 East planting strip 3 ft clear':
  o['poly'][0][1]=new_s53;o['poly'][1][1]=new_s53
 elif o['name'] in ['R26 Garden steps south of NE deck beside lift','R26 Garden stair guard upright']:
  o['p'][2]+=new_s53-old_s53
objects[:]=[o for o in objects if not o['name'].startswith('R25 NE south end')]
light_guard('R53 East deck added south segment',(ne_e+.05,new_s53),(ne_e+.05,old_s53))
light_guard('R53 East deck relocated south end',(stair26_right+.045,new_s53+.05),(house_e-.05,new_s53+.05))
metadata['eastDeckRevision53']={'status':'implemented deck extension; canopy pending explicit Vastu approval','southLocalZ':3.805,'extensionLength':old_s53-new_s53,'width':house_e-ne_e,'deckTop':deck_top,'eastPlantingClearWidth':3*FT,'canopyStatus':'proposal only','vastuReview':'Retains existing approved low/open deck treatment; no new exception for deck extension. Covering east/northeast deck needs separate approval as a change from approved open-to-sky treatment.'}
metadata['revision']='53-east-deck-to-p04'
metadata['notes'].insert(0,'Revision 53: east deck extended south 2053.8 mm to P04 centreline at local z=3.805 m, keeping 624 mm deck level and 3 ft east planting. South steps/guard relocated and east guard extended. New east canopy prepared separately for approval of its east/northeast covered treatment; current deck remains open to sky.')
