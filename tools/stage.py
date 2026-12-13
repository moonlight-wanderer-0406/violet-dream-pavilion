from common import *
d=Path('review/blockout')
with sync_playwright() as pw:
 b,t,errors=start(pw,'review/materials/assembly.html',1254,706)
 ps=[]
 for i in range(6):
  t.evaluate(f"view({i},'N')");path=d/f'assembly{i}.jpg';t.screenshot(path=path,quality=95);ps.append(path)
 t.evaluate("view(0,'C')");t.screenshot(path=d/'glazing.jpg',quality=96)
 b.close();print(errors);sheet(ps,d/'assembly.jpg',600,2)
