from common import *
from PIL import ImageChops
import hashlib,sys
entry=str(Path('dist/蝶梦云庭.html'))
channel='chrome'
d=Path('review/screenshots')
compare=Path('review/comparisons')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest={'html':digest(entry)}
with sync_playwright() as pw:
 b,t,errors=start(pw,entry+'?still',1672,941,channel)
 def shot(name,view=0,opt=None,time=2):
  if opt:t.evaluate("vd.option("+repr(opt)+")")
  t.evaluate(f"vd.jump({view});vd.seek({time})")
  t.wait_for_timeout(103)
  p=d/(name+'.png');t.screenshot(path=p)
  manifest[name]=digest(p)
  return p
 names=['Home','Wings','Entrance','Bridge','Balcony','Above','Rear','Under','Side','Falls','Flowers','Hall','Gazebo','Joint']
 paths=[shot(name,i) for i,name in enumerate(names)]
 sheet(paths[1:7],d/'details-1.jpg',618,2)
 sheet(paths[7:],d/'details-2.jpg',559,2)
 sheet(['reference/concept.png',paths[0]],compare/'compare.jpg',1672,2)
 sheet(['reference/concept.png',paths[0]],compare/'small.jpg',806,2)
 manifest['initial']=t.evaluate('vd.stats()')
 extra=[shot('Time'+str(k),view,time=time) for k,(view,time) in enumerate([(9,2.22),(9,2.43),(9,4.75),(3,2.12),(3,3.2),(3,6)])]
 sheet(extra,compare/'motion.jpg',502,3)
 manifest['time_changes']=[ImageChops.difference(Image.open(a),Image.open(b)).convert('RGB').getbbox() for a,b in zip(extra,extra[1:])]
 tests=[];timings={}
 for opt,ids in [('A',[0,5,7]),('B',[0,5,7]),('C',[0,5,7]),('warm',[0,2]),('bright',[0]),('bloom',[0]),('off',[0]),('flat',[0]),('coarse',[3,10]),('normal',[3,10])]:
  for i in ids:
   tests.append(shot(opt+str(i),i,opt))
   timings[opt+str(i)]=t.evaluate("""async()=>{let last,a=[];for(let j=0;j<26;j++){
    await new Promise(requestAnimationFrame);let n=performance.now();if(j>5)a.push(n-last);last=n;vd.seek(2+Math.max(0,j-5)/30)
   }return a}""")
 sheet(tests[:9],compare/'sky.jpg',462,3);sheet(tests[9:15],compare/'light.jpg',465,3);sheet(tests[15:],compare/'plant.jpg',547,2)
 manifest['errors']=errors
 (compare/'options.json').write_text(json.dumps(timings));b.close()
 print({k:round(sum(v)/len(v),2) for k,v in timings.items()})
 b,t,errors=start(pw,entry+'?still&baseline',1672,941,channel)
 base=shot('Baseline');sheet([base,paths[0]],compare/'optimization.jpg',749,2)
 manifest['errors'].extend(errors)
 b.close()
 print(manifest['errors'][:1])
 (d/'manifest.json').write_text(json.dumps(manifest,indent=1))
 if manifest['errors'] or not all(manifest['time_changes']):raise RuntimeError('Rendering failed or motion stopped')
