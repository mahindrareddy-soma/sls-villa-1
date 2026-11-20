"""Owner requested even first balcony at lift entry and visible P11-P12 beam."""
f88=1;top88=metadata['levels'][f88];edge88=D+1.200
r88=metadata['balconyOutlineRevision87']['first'];east88=r88['eastStart'];west88=r88['westEnd']
old_e88=D+r88['eastDepth'];old_w88=D+r88['westDepth']
added88=[(east88,old_e88),(west88,old_w88),(west88,edge88),(east88,edge88)]
materials.update(balconyAdjustment88=[1.0,.72,.12,1],houseBeam88=[.74,.48,.27,1])
prism('R88 First balcony widening to even lift-entry edge',[[PX+x,PZ+z]for x,z in added88],top88-.2,.2,'balconyAdjustment88',1,'slab');objects[-1]['role']='balcony-adjustment'
prism('R88 First balcony widening highlighted finish',[[PX+x,PZ+z]for x,z in added88],top88+.001,.002,'balconyAdjustment88',1,'floor');objects[-1]['role']='balcony-adjustment'
# Preserve the existing source polygon as the orange portion; gold is the added strip.
# Remove former sloping guard, short end jog and east return; north connection guard unchanged.
removed88=[]
for o in list(objects):
 if o['floor']==1 and o['name'].startswith(('R87 1 balcony original north','R87 1 balcony transition','R87 1 balcony east return')):
  objects.remove(o);removed88.append(o['name'])
edge87(1,'even north',(east88,edge88),(west88,edge88))
edge87(1,'east return',(east88,D),(east88,edge88))
# A SINGLE continuous house-face member includes the former first lift rear band.
# This prevents double modeled beams where the new P11-P12 beam meets the shaft.
old_rear88=[o for o in objects if o['name']=='R49 first rear beam covering P12 | conceptual']
assert len(old_rear88)==1
objects.remove(old_rear88[0]);removed88.append(old_rear88[0]['name'])
p11_88=next(o for o in objects if o['floor']==1 and o['kind']=='pillar' and o['name'].startswith('P11 •'))
p12_88=next(o for o in objects if o['floor']==1 and o['kind']=='pillar' and o['name'].startswith('P12 •'))
beam_a88=p11_88['p'][0]-p11_88['s'][0]/2-PX
beam_b88=p12_88['p'][0]+p12_88['s'][0]/2-PX
beam_z88=p11_88['p'][2]-PZ
assert abs(beam_z88-(p12_88['p'][2]-PZ))<1e-8
local('R88 P11-P12 first-floor house beam | conceptual shared lift rear band',(beam_a88+beam_b88)/2,top88-.150,beam_z88,beam_b88-beam_a88,.300,.230,'houseBeam88',1,'lift-beam');objects[-1]['role']='house-beam'
metadata['firstBalconyRevision88']={
 'status':'implemented','floor':1,'uniformDepth':1.2,'northEdgeLocalZ':edge88,
 'originalSpanLocalX':[east88,west88],'fullSpanToLiftLocalX':[east88,xa87],
 'additionPolygonLocal':added88,'addedDepthEast':1.2-r88['eastDepth'],'addedDepthWest':1.2-r88['westDepth'],
 'highlight':'gold added slab/finish; orange original outline; teal prior local lift connection',
 'P11P12Beam':{'floor':1,'top':top88,'visualWidth':.230,'visualDepth':.300,'localX':[beam_a88,beam_b88],'localZ':beam_z88,'pillarCentreSpan':p12_88['p'][0]-p11_88['p'][0],'overallLength':beam_b88-beam_a88,'replaces':'R49 first rear beam covering P12 | conceptual','reason':'single house-face beam across existing pillars includes lift rear band without overlapping duplicate beam geometry'},
 'removed':removed88,
 'vastuReview':'Restores previously approved R49 1200 mm northern balcony projection at first floor. House-face beam remains along existing pillar/wall line; no new traditional directional exception identified. Previous approved northwest lift treatment retained. Traditional guidance is not scientific validation.',
 'limits':'Slab widening, reinforcement, drainage, guarding and occupied lift access need detailed design. 230 x300 mm beam is a modeling assumption matching existing lift beam envelopes, not a designed section; load, bearing, joints and P11/P12 capacity require structural design.'}
metadata['balconyOutlineRevision87']['first']['supersededBy']=88
metadata['liftRevision49']['balconyDepthStatus']='R88 first balcony even at1200 mm projection; second/terrace original R87 profiles and local1200 mm lift connections retained'
metadata['liftRevision49']['firstRearBeamStatus']='R88 continuous P11-P12 house-face beam includes former first-floor lift rear band'
metadata['revision']='88-even-first-balcony-highlight-and-P11-P12-beam'
metadata['notes'].insert(0,'Revision 88: first-floor balcony north edge straightened to localz12.337, matching lift-entry landing;1200 mm nominal projection throughout. Gold highlights added139.296 mm east /590.4 mm west strip over unchanged original tapered area. Guards follow straight edge. Visible P11-P12 beam at first-floor+3.870m, conceptual230x300 mm; replaces first lift rear band as one continuous house-face member. Other floors, columns, doors, ground deck and parking retained. Prior northern projection approval applies; no new traditional directional exception identified.')
