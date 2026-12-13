"""Compare every image from the reproducible views, animations and optional effects."""
from pathlib import Path
from PIL import Image,ImageChops
import json,sys
def data(p):
 return json.loads((p/'manifest.json').read_text(encoding='utf8'))
a,b,out=map(Path,sys.argv[1:])
ma,mb=data(a),data(b)
assert not ma['errors'] and not mb['errors']
keys=[k for k,v in ma.items() if k!='html' and isinstance(v,str)]
assert len(keys)>=40
result=dict(before=ma['html'],after=mb['html'],images=len(keys),identical=0,changed={})
for k in keys:
 with Image.open(a/(k+'.png')) as left, Image.open(b/(k+'.png')) as right:
  assert left.size==right.size
  diff=ImageChops.difference(left.convert('RGB'),right.convert('RGB'))
  if diff.getbbox() is None:
   result['identical']+=1
   continue
  peak=max(i[1] for i in diff.getextrema())
  hits=sum(1 for rgb in diff.get_flattened_data() if any(rgb))
  result['changed'][k]=dict(pixels=hits,peak=peak,bbox=diff.getbbox())
out.write_text(json.dumps(result,indent=1))
print(result)
