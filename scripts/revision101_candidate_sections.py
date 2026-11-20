"""Owner-selected candidate sections, not a structural adequacy finding."""
profiles101={'columns':[150,150,6],'rings':[200,150,6],'b1':[200,150,6],'braces':[60,60,4]}
texts101={'columns':'SHS 150 × 150 × 6 mm — owner-selected candidate; engineering pending','rings':'RHS 200 × 150 × 6 mm (200 vertical) — candidate; engineering pending','b1':'RHS 200 × 150 × 6 mm (200 vertical) — B1 candidate; engineering pending','braces':'SHS 60 × 60 × 4 mm — owner-selected candidate; engineering pending'}
for o in objects:
 cat=o.get('procurementCategory100')
 if cat not in profiles101:continue
 o['candidateSection101']=profiles101[cat];o['procurementSpec100']=texts101[cat];o['procurementStatus100']='OWNER-SELECTED CANDIDATE — adequacy / grade / connections not verified'
 if cat=='columns':o['s'][0]=o['s'][2]=.15
 elif cat in ['rings','b1']:
  if 'vertices' in o:
   top=max(p[1] for p in o['vertices']);bottom=min(p[1] for p in o['vertices'])
   for p in o['vertices']:p[1]=top if abs(p[1]-top)<1e-7 else top-.20
  else:
   top=o['p'][1]+o['s'][1]/2;o['s'][0]=.15;o['s'][1]=.20;o['p'][1]=top-.10
 elif cat=='braces':
  vv=o['vertices']
  for start in [0,4]:
   centre=[sum(vv[i][k] for i in range(start,start+4))/4 for k in range(3)]
   for i in range(start,start+4):vv[i]=[centre[k]+(vv[i][k]-centre[k])*.8 for k in range(3)]
 o['name']=o['name'].replace('SHS 200x200x8','SHS 150x150x6').replace('RHS 300x150x8','RHS 200x150x6').replace('75x75x5','60x60x4')
 # B1 uses the same procurement profile/color as the other RHS beams.
 if cat=='b1':o['mat']='buy100_rings'
for c in catalog100:
 if c['id'] in texts101:
  c['specification']=texts101[c['id']];c['status']='Owner-selected candidate; not structurally verified';c['sectionMM']=profiles101[c['id']]
  if c['id']=='b1':c['color']=lookup100['rings']['color']

def memberlen101(o):
 if 'vertices' in o:
  v=o['vertices'];a=[sum(v[i][k] for i in range(4))/4 for k in range(3)];b=[sum(v[i][k] for i in range(4,8))/4 for k in range(3)];return math.dist(a,b)
 if o.get('procurementCategory100')=='columns':return o['s'][1]
 return o['s'][2]

def massperm101(s):
 h,b,t=s;return (h*b-(h-2*t)*(b-2*t))*.00785 # sharp-corner nominal approximation
rows101=[]
for id,cats,section,usage in [
 ('columns',['columns'],[150,150,6],'S1 segments, S2 / S3 full-height columns, steel extension above P12'),
 ('beams',['rings','b1'],[200,150,6],'North ring beams, S1–S2 / S3–P12 side beams, top tie and first-floor B1'),
 ('braces',['braces'],[60,60,4],'North and west X bracing across all four storeys'),
]:
 oo=[o for o in objects if o.get('procurementCategory100') in cats];L=sum(memberlen101(o) for o in oo);kgm=massperm101(section)
 byuse=[]
 for cat in cats:
  parts=[o for o in oo if o['procurementCategory100']==cat];ll=sum(memberlen101(o) for o in parts);byuse.append({'category':cat,'modeledPieces':len(parts),'lengthM':ll,'netMassKg':ll*kgm})
 rows101.append({'id':id,'sectionMM':section,'profile':'RHS' if id=='beams' else 'SHS','modelPieces':len(oo),'netCentrelineLengthM':L,'approxKgPerM':kgm,'approxNetMassKg':L*kgm,'fulfills':usage,'breakdown':byuse})
pending101=[]
for cat in ['arms','rails','posts','grating','guards']:
 oo=[o for o in objects if o.get('procurementCategory100')==cat]
 pending101.append({'category':cat,'section':'TBD / not selected','weightKg':None,'reason':'Illustrative envelopes / bar patterns cannot be used as selected steel specification','netLineLengthM':sum(memberlen101(o) for o in oo) if cat in ['arms','rails'] else None,'quantityStatus':'Model guide post count and grating bar graphics are not order quantities'})
metadata['revision']=101
metadata['mainSteelTakeoff101']={'status':'Preliminary net model takeoff of owner-selected candidate sections; NOT structural design or purchase approval','densityKgM3':7850,'unitMassMethod':'Sharp-corner nominal hollow-section area × density; supplier rounded-corner kg/m may differ. Coating and tolerances not included.','lengthMethod':'Modeled member centreline / vertical length; no fabrication end-cut / splice adjustment or stock optimization','excludes':['nuts','bolts','washers','anchors','plates','weld metal','coatings','cutting waste','unselected support sections','grating','guards','canopy-post guides','existing RCC'],'rows':rows101,'knownSectionsSubtotalKg':sum(q['approxNetMassKg'] for q in rows101),'pendingMainItems':pending101,'completeAssemblyWeightAvailable':False,'Vastu':'Same axes, finished levels and approved location; no new directional exception identified.'}
metadata['notes'].insert(0,'R101: owner requested candidate SHS150x150x6 columns, RHS200x150x6 lift/B1 beams, SHS60x60x4 bracing and main-steel weight image. Axes / beam tops retained. Hardware graphics unmodified and not valid connection details for new sections. Other supports, grating and canopy-post guide sizes remain TBD. Main steel subtotal is incomplete assembly weight and excludes hardware/waste/coatings.')
(ROOT/'output/lift-procurement-model/main-steel-takeoff.json').write_text(json.dumps(metadata['mainSteelTakeoff101'],indent=2))
(ROOT/'output/lift-procurement-model/procurement-catalog.json').write_text(json.dumps(catalog100,indent=2))
with (ROOT/'output/lift-procurement-model/procurement-catalog.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Category','Color','Specification / model reference','Status','Ready to order','Graphic object count (NOT order quantity)'])
 for c in catalog100:w.writerow([c['title'],c['color'],c['specification'],c['status'],False,c['modeledObjectCount']])
with (ROOT/'output/lift-procurement-model/main-steel-takeoff.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'])
 for q in rows101:w.writerow([q['profile']+' '+'x'.join(map(str,q['sectionMM'])),q['modelPieces'],round(q['netCentrelineLengthM'],3),round(q['approxKgPerM'],3),round(q['approxNetMassKg'],1),q['fulfills']])
