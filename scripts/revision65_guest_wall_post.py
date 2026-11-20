"""Add owner-selected C3 at guest north wall aligned north-south to C2."""
c2_65=next(o for o in objects if o['name'].startswith('Q01 C2 MS post'))
x65=c2_65['p'][0]-PX
z65=3.695
# Use C2's provisional plinth bearing level; no surveyed beam top is available.
base65=c2_65['p'][1]-c2_65['s'][1]/2
top65=.6+landing63-.196 # underside of existing 150 mm landing frame
local('Q01 C3 guest north-wall MS post SHS 150 x 150 x 8 | conceptual plinth-beam bearing',x65,(base65+top65)/2,z65,.150,top65-base65,.150,'qsteel',0,'q01')
metadata['groundStair']['posts']=3
metadata['groundStair']['guestWallPost']={'id':'C3','alignedWith':'C2','alignment':'same east-west centreline; north-south alignment','centreLocalXZ':[x65,z65],'sectionEnvelope':[.150,.150],'indicativeWallThickness':.008,'baseSiteY':base65,'topSiteY':top65,'height':top65-base65,'bearing':'guest-bedroom north-wall plinth beam; top elevation assumed from C2, actual beam not separately surveyed/modeled','topConnection':'landing frame underside; overlap/bearing and connection require engineering'}
metadata['revision']='65-guest-north-wall-steel-post'
metadata['notes'].insert(0,'Revision 65: owner chose C2 alignment. New C3 steel post at local x=6.9178, z=3.695 on guest-bedroom north-wall line, directly south of C2 at z=5.525. Indicative SHS 150 x 150 x 8 matches existing post quotation envelope; base +447.6 mm site datum is assumed from C2, top +1675.6667 mm at landing-frame underside. Plinth beam level, capacity, base plate and landing connection unverified. C1/C2 and all stair surfaces preserved, including half-foot doorway start. Traditional stair zone/directions unchanged; no new exception identified.')
