"""R50 owner correction: clear old black facade upright and remove invented NE beams."""
removed50=[]
xa50=metadata['liftRevision49']['localBounds'][0]
# Charcoal facade frames are decorative; they must not project into the relocated shaft.
for o in list(objects):
 if o['name']!='Front elevation dark frame':continue
 x,y,z=o['p'];w,h,dp=o['s']
 if x+w/2<=PX+xa50-.050:continue
 if h>1:
  objects.remove(o);removed50.append(o['name']+' floor '+str(o['floor'])+' west upright')
 else:
  left=x-w/2;right=PX+xa50-.050
  assert right>left
  o['p'][0]=(left+right)/2;o['s'][0]=right-left
  removed50.append(o['name']+' floor '+str(o['floor'])+' horizontal trimmed')
# No continuous new north rim beam or invented P10/P11 balcony outriggers.
for o in list(objects):
 if not o['name'].startswith('R49 ') or o['kind']!='lift-beam':continue
 if 'balcony north rim beam' in o['name'] or 'balcony transverse beam' in o['name'] and o['p'][0]-PX<xa50-.2:
  objects.remove(o);removed50.append(o['name'])
# Retain only the short perimeter band under each NEW connection to the lift.
connections50=[]
for source in metadata['liftRevision49']['sourceBalconies']:
 f=source['floor'];left=source['length'];top=metadata['levels'][f]
 local('R50 '+str(f)+' short lift-connection outer beam | conceptual',(left+xa50)/2,top-.150,D+1.100,xa50-left,.300,.200,'liftBeam49',f,'lift-beam')
 connections50.append({'floor':f,'xInterval':[left,xa50],'length':xa50-left})
metadata['liftRevision50']={'status':'implemented','blackMember':'old decorative Front elevation dark frame west uprights, not a new pillar',
 'removedOverlappingUprights':[1,2],'horizontalFrameEndLocalX':xa50-.050,'fullNorthRimBeamRemoved':True,
 'northeastOutriggersRemoved':True,'retainedConnectionBeams':connections50,'P12AndLiftRingBeamsRetained':True,
 'removed':removed50,'vastuReview':'Removal of decorative overlap and invented north-edge members follows the approved lighter northern treatment; no new traditional Vastu exception identified.',
 'limits':'Balcony slabs, widening and short connection require engineer-designed support without relying on a fictitious continuous north-edge beam. Lift equipment fit remains unverified.'}
metadata['revision']='50-lift-facade-and-balcony-beam-correction'
metadata['notes'].insert(0,'Revision 50: removed old charcoal facade-frame west uprights overlapping the relocated lift and shortened upper horizontal facade frames to clear it. These decorative frames were not P12 or new lift pillars. Deleted invented full-length north balcony rim beams and NE/mid-balcony outriggers; only short outer bands under the new lift connections remain, with existing P12/ring beams preserved. Slab support remains conceptual and requires engineering without a continuous north-edge beam. Approved northern Vastu treatment retained; no new exception identified.')
