"""Owner confirms P11–P12 RCC beams already cast on every floor."""
removed93=[o['name'] for o in objects if 'P11–P12 trial steel house-face beam' in o['name'] or (o.get('liftSteelRevision90') and o['name'].startswith('R90 J5'))]
assert sum('P11–P12 trial steel house-face beam' in n for n in removed93)==4
objects[:]=[o for o in objects if o['name'] not in removed93]
materials['existingRCC93']=[.74,.74,.70,1]
beams93=[]
for f,top in enumerate(metadata['levels']):
 local('R93 Existing P11–P12 RCC beam | owner confirmed; dimensions provisional',5.5925,top-.15,11.022,4.465,.30,.23,'existingRCC93',f,'existing-house-beam')
 objects[-1].update(role='house-beam',existingHouseRevision93=True,note='Owner confirmed existing cast RCC beam. Visual230x300 mm envelope is provisional, not measured or a reinforcement specification. No additional parallel steel beam.');beams93.append(objects[-1]['name'])
metadata['existingP11P12BeamRevision93']={'status':'existing RCC beam shown once per floor','ownerConfirmation':'Yes, the RCC beam already exists at all floors','visualSectionMM':[230,300],'dimensionsStatus':'provisional reference from earlier drawing; actual section/reinforcement must be surveyed','beams':beams93,'removed':removed93,'P12Reuse':'Separate conditional study, not applied. Verify RCC column/beam/footing and steel connections; main independent S4 retained.'}
metadata['houseBeamDisplayRevision92']['supersededBy']=93
metadata['revision']='93-existing-P11-P12-RCC-beams-no-duplicate-steel'
metadata['notes'].insert(0,'Revision93: owner confirmed P11–P12 RCC beam already cast at every floor. Removed four redundant proposed steel house-face beams and their J5 example attachment hardware. Existing RCC beam shown once at ground/first/second/terrace, reference230x300 mm dimensions unmeasured. Main S4 retained; separate conditional S3–P12 reuse study updated with existing RCC beams. P12/beam/footing capacity and joints require engineering. Existing approved footprint/directions retained; no new traditional Vastu exception.')
