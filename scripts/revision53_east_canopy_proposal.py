"""Review-only east canopy; no exception implemented in main villa until approved."""
can_s53=PZ+3.805;can_n53=house_n
can_e53=ne_e;can_w53=house_e
can_y53=lambda x:3.390-.070*(can_w53-x)
def can_member53(name,a,b,w,h,mat='trim'):
 member25('R53 '+name,a,b,w,h,mat);objects[-1]['kind']='east-canopy';objects[-1]['floor']=0
# Main bands / pillar-direction ties and conceptual outer posts.
for x in [can_e53+.060,can_w53-.060]:can_member53('East canopy longitudinal beam',(x,can_y53(x)-.120,can_s53),(x,can_y53(x)-.120,can_n53),.100,.240)
for z in [PZ+3.805,PZ+7.622,PZ+11.022]:
 x=can_e53+.060;top=can_y53(x)-.120
 box('R53 East canopy outer post',x,(deck_top+top)/2,z,.080,top-deck_top,.080,'trim',0,'east-canopy')
 can_member53('East canopy pillar-line cross beam',(can_e53+.060,can_y53(can_e53+.060)-.120,z),(can_w53-.060,can_y53(can_w53-.060)-.120,z),.100,.200)
count=math.ceil((can_n53-can_s53)/.650)
for i in range(count+1):
 z=can_s53+(can_n53-can_s53)*i/count
 can_member53('East canopy sloping rafter',(can_e53,can_y53(can_e53)-.070,z),(can_w53,can_y53(can_w53)-.070,z),.065,.140)
# Same decorative terracotta finish over waterproof substrate as north parking.
nz=math.ceil((can_n53-can_s53)/.250);nx=math.ceil((can_w53-can_e53)/.320)
for j in range(nz):
 za=can_s53+(can_n53-can_s53)*j/nz;zb=can_s53+(can_n53-can_s53)*(j+1)/nz;z=(za+zb)/2
 can_member53('East canopy waterproof substrate',(can_e53,can_y53(can_e53),z),(can_w53,can_y53(can_w53),z),zb-za-.004,.035,'roof27')
 for i in range(nx):
  a=can_e53+(can_w53-can_e53)*i/nx;b=can_e53+(can_w53-can_e53)*(i+1)/nx
  can_member53('East canopy terracotta finish',(a,can_y53(a)+.040,z),(b,can_y53(b)+.040,z),zb-za-.004,.040,'parkingClayLight48' if (j+3*i)%7==0 else 'parkingClay48')
can_member53('East canopy low-eave gutter',(can_e53,can_y53(can_e53)-.030,can_s53),(can_e53,can_y53(can_e53)-.030,can_n53),.120,.080,'roof27')
# Downpipe at south outer support; final drain connects to stormwater system.
x=can_e53+.060;top=can_y53(x)-.12;box('R53 East canopy downpipe',x+.060,(deck_top+top)/2,can_s53+.10,.055,top-deck_top,.055,'roof27',0,'east-canopy')
roof_top53=3.450
low_roof_top53=roof_top53-.070*(can_w53-can_e53)
lowest_under53=can_y53(can_e53+.060)-.240
r53={'status':'proposal; Vastu approval pending','footprintSite':[can_e53,can_s53,can_w53,can_n53],'deckWidth':can_w53-can_e53,'lengthIncludingP10EndEave':can_n53-can_s53,'supportLines':['P04','P08','P10'],'material':'parking-matched terracotta decorative finish / continuous waterproof substrate / conceptual steel','roofFall':'east, outward from house','slope':.070,'highRoofTop':roof_top53,'lowRoofTop':low_roof_top53,'minimumChajjaClearance':metadata['chajjaRevision52']['undersideAtWall']-.012-roof_top53,'lowestIndicativeBeamUnderside':lowest_under53,'minimumIndicativeHeadroomAboveDeck':lowest_under53-deck_top,'northDeckBeyondP10':'remains uncovered','vastuApprovalRequired':'Solid east/northeast canopy replaces part of approved open-to-sky deck; prior east chajja shading approval does not cover this full deck roof.','limits':'Conceptual posts, steel, roof load, attachment, notch/flashing under chajja, rainwater/drip details and door swings need engineering. Roof members are not structurally sized.'}
metadata['eastCanopyProposal53']=r53
metadata['eastDeckRevision53']['canopyStatus']='proposal only; shown in this separate review model'
metadata['revision']='53-east-canopy-proposal-not-applied'
metadata['notes'].insert(0,'REVIEW PROPOSAL ONLY: matching parking-style canopy over P04-P10 east deck, beneath existing chajja. Highest modeled roof surface +3.450 m, nominal minimum chajja gap 60.5 mm, outward east fall 7 percent. North forecourt remains open. Solid northeast covering needs explicit owner approval; do not treat this review model as the applied villa revision.')
