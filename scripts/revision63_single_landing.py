"""Merge the two GF turning landings and connector into one level landing."""
q_riser=3.27/18
objects[:]=[o for o in objects if o['kind']!='q01' or o['name'].startswith('Q01 first-floor receiving surface')]
q01_surfaces.clear()
for n in range(6):qsurface('Lower tread '+str(n+1),n+1,4.7806+n*.28,3.745,.28,1)
qsurface('Single landing 914.4 x 2280 mm',7,6.4606,3.745,.9144,2.28)
for n in range(10):qsurface('Upper tread '+str(n+1),8+n,6.4606-(n+1)*.28,5.025,.28,1)
qsurface('Arrival connection 235.6 mm | engineering required',18,3.425,5.025,.2356,1)
landing63=7*q_riser
# Indicative support envelopes follow the revised finished surfaces.
low63=.43*q_riser/.1635
spine63=landing63-.22
qmember('N1 shallow floating nose allowance',(4.9206,.08,4.245),(5.6206,low63,4.245),.15,.07)
qmember('S1 RHS 250 x 150 x 8 pricing envelope',(5.6206,low63,4.245),(6.9178,spine63,4.245))
qmember('S3 level single-landing spine',(6.9178,spine63,4.245),(6.9178,spine63,5.525))
qmember('S2 RHS 250 x 150 x 8 pricing envelope',(3.6606,3.05,5.525),(6.9178,spine63,5.525))
for name,x,z,top in [('C1',5.7606,4.245,low63),('C2',6.9178,5.525,spine63)]:
 bottom=-.1524
 local('Q01 '+name+' MS post SHS 150 x 150 x 8 | conceptual / base unverified',x,.6+(top+bottom)/2,z,.15,top-bottom,.15,'qsteel',0,'q01')
for name,x,z,level in [('A1 guest-side RC anchoring — not masonry',6.9178,3.745,landing63-.12),('A2 first-floor RC anchoring / arrival',3.425,5.525,3.15)]:
 local('Q01 '+name+' | conceptual zone, anchors not designed',x,.6+level,z,.3,.3,.3,'qanchor',0,'q01')
for x in [6.4981,7.3375]:local('Q01 single landing frame RHS 150 x 75 x 6 | conceptual',x,.6+landing63-.121,4.885,.075,.15,2.28,'qsteel',0,'q01')
for zz in [3.7825,4.885,5.9875]:local('Q01 single landing tie | conceptual',6.9178,.6+landing63-.121,zz,.7644,.15,.075,'qsteel',0,'q01')
qmember('A2 arrival transfer support',(3.425,3.05,5.525),(3.6606,3.05,5.525))
metadata['groundStair'].update(risers=18,riserMetres=q_riser,connectorTreads=0,landings=1,landingSize=[.9144,2.28],landingHeightMetres=landing63,surfaces=q01_surfaces)
metadata['levelRevision']['basis']='Owner-confirmed 3270 mm ground-to-first rise; R63 redistributes into 18 equal risers.'
metadata['revision']='63-ground-stair-single-landing'
metadata['notes'].insert(0,'Revision 63 supersedes R17/R19 ground stair step counts: two landings and connector replaced by one continuous 914.4 x 2280 mm level landing. 18 equal risers of 181.6667 mm give 3270 mm: six lower treads, landing at rise 7 (+1271.6667 mm), ten upper treads, arrival at rise 18. Main treads 280 x 1000 mm and footprint retained. Conceptual steel follows new levels, pending engineering; existing bay-fit, pillar, doorway, guarding and headroom limitations remain. Upper stairs and all unrelated geometry unchanged. Same westward/clockwise traditional Vastu direction; no new exception identified.')
