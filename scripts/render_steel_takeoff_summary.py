from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model';D=json.loads((O/'main-steel-takeoff.json').read_text())
im=Image.new('RGB',(1900,1000),'#eef2f5');dr=ImageDraw.Draw(im)
def tx(x,y,s,n=26,c='#253e50'):dr.text((x,y),s,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n),fill=c)
tx(55,40,'STEEL OPTION — TERRACE-ONLY S1 / SELECTED MAIN MEMBERS',35)
tx(55,100,'NET MODEL ESTIMATE ONLY · NOT A COMPLETE BOM OR FABRICATION / ORDER RELEASE',24,'#a34732')
for x,s in [(55,'Section'),(660,'Net length m'),(990,'Approx kg/m'),(1330,'Approx net kg')]:tx(x,175,s,27)
for i,r in enumerate(D['rows']):
 y=230+i*135;dr.rounded_rectangle((40,y-12,1855,y+92),8,fill='white')
 tx(55,y,r['profile']+' '+' × '.join(str(v) for v in r['sectionMM']),30)
 tx(660,y,f"{r['netCentrelineLengthM']:.3f}",30);tx(990,y,f"{r['approxKgPerM']:.2f}",30);tx(1330,y,f"{r['approxNetMassKg']:.1f}",30)
 tx(55,y+50,{'columns':'Terrace S1, S2/S3 and P12 extension','beams':'Lift rings / side beams and first-floor B1','braces':'North and west X-bracing'}[r['id']],23)
tx(55,680,f"Selected-section subtotal: {D['knownSectionsSubtotalKg']:.1f} kg / {D['knownSectionsSubtotalKg']/1000:.2f} tonnes",35)
tx(55,750,'Excludes new RCC connections, hardware, plates, weld metal, coatings, waste and all unselected support steel.',24)
tx(55,798,'Grating, guards, posts, arms/outriggers and rails remain TBD. Supplier certified masses and cut lists required.',24)
tx(55,846,'Lower beams now rely on designed direct RCC supports; red-brick wall is infill, not bearing support.',24,'#a34732')
tx(55,902,'Nominal sharp-corner steel area × 7850 kg/m³; current model lengths are not fabrication cuts.',24)
im.save(O/'main-steel-sections-and-weights.png')
