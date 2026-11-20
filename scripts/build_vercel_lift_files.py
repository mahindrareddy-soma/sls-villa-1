"""Export two standalone viewers, with no local source/assets/navigation links."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parent.parent
O=R/'Vercel';O.mkdir(exist_ok=True)
sources=[('output/lift-procurement-model/lift-balcony-procurement-viewer.html','villa1-steel-lift-shaft'),
         ('output/lift-rcc-aac-p12-option/rcc-aac-viewer.html','villa1-rcc-lift-shaft')]
# Keep renderer/inspection data only. Historical source records and filesystem hashes are not needed in public files.
fields=['name','p','s','rot','quat','vertices','faces','poly','h','y','mat','role','floor','note','procurementSpec100','procurementStatus100']
results=[]
for source,name in sources:
 s=(R/source).read_text();a=s.rindex('\nconst D=')+len('\nconst D=');b=s.index(';const levelsJS',a)
 old=json.loads(s[a:b]);d={k:old[k] for k in ['buildingOrigin','levels','materials']}
 d['objects']=[{k:o[k] for k in fields if k in o} for o in old['objects']]
 s=s[:a]+json.dumps(d,separators=(',',':'))+s[b:]
 # The last navigation paragraph in each viewer links local plans, notes, JSON or the other source folder.
 s=re.sub(r'<p\b[^>]*>(?:(?!</p>).)*<a\b(?:(?!</p>).)*</p>','',s,flags=re.S)
 s=re.sub(r'<title>.*?</title>',f'<title>{name}</title>',s,count=1,flags=re.S)
 assert not re.search(r'<a(?:\s|>)|(?:src|href)\s*=',s[:s.index('<script>')]),name
 assert not re.search(r'file://|/Users/|revisions/|output/',s),name
 (O/(name+'.html')).write_text(s)
 results.append({'file':name+'.html','objects':len(d['objects']),'bytes':len(s.encode()),'localLinks':0,'externalAssets':0})
(O/'vercel.json').write_text(json.dumps({'framework':None,'buildCommand':'','outputDirectory':'.','cleanUrls':True,
 'rewrites':[{'source':'/','destination':'/villa1-steel-lift-shaft'}]},indent=2)+'\n')
print(json.dumps(results))
