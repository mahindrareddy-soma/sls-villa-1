from pathlib import Path
import json, math, struct
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'output/villa-002-model.json').read_text());old=json.loads((root/'revisions/54-before-canopies/villa-002-model.json').read_text())
# Every existing object, including both cars, chajja, gates and all supports, preserved.
assert m['objects'][:len(old['objects'])]==old['objects']
new=m['objects'][len(old['objects']):]
assert new and all(o['kind'] in ['east-canopy','parking-canopy'] for o in new)
r=m['eastCanopyProposal53'];assert r['vastuExceptionApproved'] and r['minimumChajjaClearance']>=.060
assert m['northParkingRevision27']['bays']==old['northParkingRevision27']['bays']
assert m['northParkingRevision27']['canopy']['shaftNotch']==old['northParkingRevision27']['canopy']['shaftNotch']
r54=m['canopiesRevision54'];assert abs(r54['parkingEastEdgeSiteX']-3.685)<1e-9
# Parking extension stays east of the unchanged lift and north of chajja end.
px,pz=m['buildingOrigin'];assert r54['parkingEastEdgeSiteX'] < 6.846 < px+6.369-.1
assert r['footprintSite'][3] > pz+11.022
assert all(math.isfinite(n) and n>0 for o in new for n in o.get('s',[]))
b=(root/'output/villa-002-on-villa-001.glb').read_bytes();magic,ver,length=struct.unpack('<III',b[:12]);assert magic==0x46546c67 and ver==2 and length==len(b)
viewer=(root/'output/villa-002-viewer.html').read_text();assert '54-approved-east-and-parking-canopies' in viewer
print('PASS: all pre-existing objects, both cars, gates and lift notch preserved; canopy clearance >=60 mm; P10 extension and GLB/viewer verified.')
