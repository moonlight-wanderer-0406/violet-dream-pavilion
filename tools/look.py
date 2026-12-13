from common import *
import sys
d=Path('review')/sys.argv[1];d.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b,t,errors=start(pw,'dist/蝶梦云庭.html?still',int(sys.argv[2]),round(int(sys.argv[2])*9/16))
 print(t.evaluate("vd.stats()"))
 paths=[]
 for id in sys.argv[3:]:
  i=int(id);t.evaluate(f"vd.jump({i});vd.draw()");t.wait_for_timeout(90);path=d/f'{i:02d}.jpg';t.screenshot(path=path,quality=96);paths.append(path)
 b.close();print(errors[:2])
 if len(paths)>1:sheet(paths,d/'grid.jpg',537,2 if len(paths)<8 else 3)
