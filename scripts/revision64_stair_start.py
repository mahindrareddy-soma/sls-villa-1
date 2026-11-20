"""Start GF stair exactly half a foot beyond guest-bedroom doorway opening."""
door_end64=metadata['wallFaceRevision']['door']['xInterval'][1] if 'wallFaceRevision' in metadata else 4.550
start64=door_end64+.1524
landing_start64=6.4606
going64=(landing_start64-start64)/6
for i,surface64 in enumerate(q01_surfaces[:6]):
 x64=start64+i*going64
 surface64['x']=[x64,x64+going64]
 tread64=next(o for o in objects if o['name'].startswith('Q01 Lower tread '+str(i+1)+' |'))
 tread64['p'][0]=PX+x64+going64/2
 tread64['s'][0]=going64
# Retain the existing engineered-design placeholders. Align the floating nose
# and lower spine junction with the third/fourth lower tread boundary.
old_joint64=5.6206
joint64=start64+3*going64
objects[:]=[o for o in objects if not o['name'].startswith(('Q01 N1 shallow floating nose allowance','Q01 S1 RHS 250 x 150 x 8 pricing envelope'))]
qmember('N1 shallow floating nose allowance',(start64+going64/2,.08,4.245),(joint64,low63,4.245),.15,.07)
qmember('S1 RHS 250 x 150 x 8 pricing envelope',(joint64,low63,4.245),(6.9178,spine63,4.245))
metadata['groundStair'].update(firstTreadStartX=start64,guestDoorX=[3.650,door_end64],guestDoorLateralGap=.1524,lowerGoingMetres=going64,upperGoingMetres=.280,doorGapReference='west end of 900 mm nominal bedroom doorway opening to east/start edge of first tread; excludes frame/hardware projections')
metadata['revision']='64-ground-stair-half-foot-door-gap'
metadata['notes'].insert(0,'Revision 64: GF first tread starts exactly 152.4 mm (half ft) west of bedroom opening end x=4.550 m, at x=4.7024 m, moved 78.2 mm toward door. Six equal lower goings become 293.0333 mm to retain landing and upper flight positions; upper goings remain 280 mm, width 1000 mm. All 18 risers remain 181.6667 mm, total 3270 mm, single landing unchanged. Gap measured to nominal opening jamb; frame, hardware and door swing require detailing. Initial westward ascent and clockwise turn unchanged; no new traditional Vastu exception identified.')
