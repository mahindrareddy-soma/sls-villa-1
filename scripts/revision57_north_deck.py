"""Join north deck and lift landing; retain main steps and open edge grill."""
join_e57=ne_end;join_w57=PX+xa49
join_s57=house_n;join_n57=PZ+D+1.200
old_steps_n57=house_n+1.100
# Deck joins main landing to original lift landing; all finished deck surfaces +624 mm.
for o in objects:
 if o['name']=='R49 Ground lift external landing':
  o['p'][1]=deck_top/2;o['s'][1]=deck_top;o['mat']='deck25';o['kind']='exterior-deck'
 elif o['name']=='R26 Solid main entrance landing':
  for q in o['poly']:
   if q[1]>house_n+.5:q[1]=join_n57
 elif o['name']=='R26 Main entrance steps outside deck':o['p'][2]+=join_n57-old_steps_n57
 elif o['floor']==0 and o['name']=='R49 Lift threshold':o['p'][1]=deck_top-o['s'][1]/2
 elif o['floor']==0 and o['name']=='R49 Lift indicative cabin floor':o['p'][1]=deck_top-o['s'][1]/2
objects[:]=[o for o in objects if o['name']!='R49 Ground lift east access step']
# Only add missing strip; avoid duplicate overlapping main and lift landing slabs.
fill_e57=ne_end+1.500;fill_w57=PX+xa49-landing_w49
prism('R57 Joined north deck to lift',[[fill_e57,join_s57],[fill_w57,join_s57],[fill_w57,join_n57],[fill_e57,join_n57]],0,deck_top,'deck25',0,'exterior-deck')
# A flush visual walking strip, 900 mm wide, leads from entrance to lift.
# Thin inlay sits within deck top, so no raised ridge is added.
entry_c57=PX+sum(metadata['mainEntranceRevision45']['door']['xInterval'])/2
path_s57=join_s57+.010;path_n57=path_s57+.900
prism('R57 Main door to lift walking path',[[entry_c57-.450,path_s57],[join_w57,path_s57],[join_w57,path_n57],[entry_c57-.450,path_n57]],deck_top-.001,.001,'paving',0,'access-path')
# North edge grill starts at west jamb of main steps; full 1.5 m step opening clear.
grill_e57=ne_end+1.500;grill_w57=join_w57-.030;grill_z57=join_n57-.030
height57=1.100
for y,h in [(deck_top+.040,.035),(deck_top+height57-.020,.040)]:
 seg('R57 North access grill rail',(grill_e57,grill_z57),(grill_w57,grill_z57),y,h,.040,'trim',0,'exterior-edge')
posts57=math.ceil((grill_w57-grill_e57)/1.2)
for i in range(posts57+1):
 x=grill_e57+.020+(grill_w57-grill_e57-.020)*i/posts57
 box('R57 North access grill post',x,deck_top+height57/2,grill_z57,.040,height57,.040,'trim',0,'exterior-edge')
bars57=math.ceil((grill_w57-grill_e57)/.100)
for i in range(1,bars57):
 x=grill_e57+(grill_w57-grill_e57)*i/bars57
 box('R57 North access grill vertical',x,deck_top+.550,grill_z57,.016,1.0,.016,'trim',0,'exterior-edge')
metadata['northDeckRevision57']={'status':'implemented','deckTop':deck_top,'liftLandingRaised':deck_top-gf49,'fillBoundsSite':[fill_e57,join_s57,fill_w57,join_n57],'pathWidth':.900,'walkingRoute':'main entrance landing west to lift east door on joined deck','grillHeightAboveDeck':height57,'grillNorthEdgeSiteZ':grill_z57,'grillSiteX':[grill_e57,grill_w57],'mainStepsClearOpening':1.500,'mainStepsShiftNorth':join_n57-old_steps_n57,'formerLiftApproachSteps':'removed where absorbed by joined deck; use retained main steps','parking':'both cars, gates and canopy preserved; joined deck edge remains south of parked-car body','vastuReview':'Low north deck with open grill follows existing approved deck treatment and approved northwest lift approach; no new directional exception identified. Traditional guidance is not scientific certification.','limits':'Deck foundation/support, guard anchorage, drainage, threshold flashing and clearances for occupied parking need detailed design.'}
metadata['liftRevision49']['groundAccessStepWidth']=1.500
metadata['liftRevision49']['groundAccess']='joined +624 mm north deck, reached from main entrance steps; old east lift steps absorbed'
metadata['revision']='57-joined-north-deck-lift-path-and-grill'
metadata['notes'].insert(0,'Revision 57: north deck/main landing and ground lift landing joined at +624 mm. Lift landing raised 24 mm; threshold and indicative cabin floor surface match deck. Missing strip filled; 900 mm flush walking inlay runs main door to lift. Open 1100 mm grill follows north deck edge from main steps west edge to lift, keeping full 1500 mm main-step opening. Main steps shifted 46.8 mm north to enlarged edge; former separate lift steps absorbed. Both cars, gates, canopy, rooms and upper floors retained. Deck/grill support, drainage and operational access need design.')
