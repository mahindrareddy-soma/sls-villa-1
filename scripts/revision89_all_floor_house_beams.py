"""Continue owner-requested P11-P12 house-face beam across all four floor levels."""
beams89=[dict(metadata['firstBalconyRevision88']['P11P12Beam'],levelName='first',name='R88 P11-P12 first-floor house beam | conceptual shared lift rear band')]
removed89=[]
for f,label in [(0,'ground'),(2,'second'),(3,'terrace')]:
 top=metadata['levels'][f]
 old=[o for o in objects if o['name']=='R49 '+label+' rear beam covering P12 | conceptual']
 assert len(old)==1,(label,len(old))
 objects.remove(old[0]);removed89.append(old[0]['name'])
 name='R89 P11-P12 '+label+' house beam | conceptual shared lift rear band'
 local(name,(beam_a88+beam_b88)/2,top-.150,beam_z88,beam_b88-beam_a88,.300,.230,'houseBeam88',f,'lift-beam');objects[-1]['role']='house-beam'
 beams89.append({'name':name,'floor':f,'levelName':label,'top':top,'visualWidth':.230,'visualDepth':.300,'localX':[beam_a88,beam_b88],'localZ':beam_z88,'overallLength':beam_b88-beam_a88,'pillarCentreSpan':4.015,'replaces':old[0]['name']})
beams89.sort(key=lambda o:o['floor'])
metadata['houseBeamRevision89']={'status':'implemented','floors':['ground','first','second','terrace'],'beams':beams89,'removedDuplicateRearBands':removed89,'overhead':'Existing lift-only overhead ring retained at13.020 m; no P11 overhead extension or house span added.','display':'orange house members visible by default alongside P11/P12 in isolated lift view','vastuReview':'Same previously reviewed house north-wall/pillar line and approved northwest lift treatment; no new traditional directional exception identified. Traditional guidance is not scientific validation.','limits':'Visual230x300 mm beam section and4465 mm overall envelope are conceptual. P11/P12 capacity, reinforcement, supports, bearings, foundations and shared lift joints require structural design.'}
metadata['firstBalconyRevision88']['P11P12Beam']['continuedAtAllFloorLevelsBy']=89
metadata['liftRevision49']['rearBeamStatus']='R89 continuous P11-P12 house-face members at ground/first/second/terrace include lift rear bands. Lift-only overhead unchanged.'
metadata['revision']='89-P11-P12-house-beams-at-all-floor-levels'
metadata['notes'].insert(0,'Revision89: owner requested P11-P12 beam at all floors. First-floor R88 member retained; added matching ground+0.600,second+7.020,terrace+10.170 members, each230x300 mm visual section alongz11.022,x3.360-7.825. Single shared member replaces each former lift rear band to avoid duplicates. Orange display defaulton. Existing13.020 lift-only overhead retained; no unsupported P11 overhead span invented. Pillars, widened gold first balcony, other balconies, ground deck, shaft/doors, stairs, parking and canopy geometry unchanged. Same reviewed direction, no new traditional Vastu exception; structural engineering required.')
