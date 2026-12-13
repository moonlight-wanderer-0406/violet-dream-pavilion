"""Traverse the actual entry with browser keyboard and drag events. No position injection."""
from common import *
from math import hypot,atan2,remainder,tau
import hashlib
entry='dist/蝶梦云庭.html'
out=Path('review/logs')
route=[(-12.43,33),(-12,28),(-10.4,23.4),(-7.3,19.5),(-5.2,16),(-3,14.3),(0,13.36),(0,10),(0,6.12),(0,0),(0,6.14),(-2.3,5.67),(-4.31,4.31),(-5.68,2.3),(-6.14,0),(-10,0),(-12.12,.04),(-12.08,4.02),(-14.14,4),(-14.35,-.43),(-20,-2),(-25,-5.8),(-30,-7.7),(-33,-8),(-35.5,-8)]
log=[]
with sync_playwright() as pw:
 b,t,e=start(pw,entry,1056,594)
 t.keyboard.press('b');t.keyboard.press('h')
 def look(target):
  for j in range(5):
   s=t.evaluate('vd.stats()')
   a,b,c=s['pos']
   x,y,z,w=s['quat']
   yaw=atan2(2*(x*z+w*y),1-2*(x*x+y*y))
   want=atan2(a-target[0],c-target[1]);delta=remainder(yaw-want,tau)
   if abs(delta)<.018:return
   t.mouse.move(525,297);t.mouse.down();t.mouse.move(525+max(-490,min(490,round(delta/.0032))),297);t.mouse.up()
 for idx,target in enumerate(route):
  look(target)
  t.keyboard.down('w');begin=time.time()
  while time.time()-begin<4.5:
   s=t.evaluate('vd.stats()')
   a,y,c=s['pos'];dist=hypot(target[0]-a,target[1]-c)
   if dist<.405:break
   t.wait_for_timeout(63)
  t.keyboard.up('w');t.wait_for_timeout(250)
  s=t.evaluate('vd.stats()')
  dist=hypot(target[0]-s['pos'][0],target[1]-s['pos'][2])
  log.append({'target':target,'position':s['pos'],'distance':dist})
  (out/'walk-input.json').write_text(json.dumps(dict(entry=hashlib.sha256(Path(entry).read_bytes()).hexdigest(),log=log,errors=e),indent=1))
  if idx in [0,4,7,9,12,17,21,24]:t.screenshot(path=out/f'walk-{idx:02d}.jpg',quality=91)
  if dist>.54:print('miss',idx,log[-1],flush=True);break
 print(len(log),'of',len(route),'hits. Errors:',e)
 b.close()
 if e or len(log)!=len(route) or any(p['distance']>.54 for p in log):raise RuntimeError('Walk incomplete')
 sheet(sorted(out.glob('walk-*.jpg')),out/'walk.jpg',408,3)
