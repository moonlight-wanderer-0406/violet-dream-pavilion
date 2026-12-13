from common import *
with sync_playwright() as pw:
 b,t,e=start(pw,'dist/蝶梦云庭.html?still',1920,1080)
 for n in ['normal','flat']:
  t.evaluate("vd.option('"+n+"')")
  print(n,t.evaluate("""async()=>{let a=[],last;for(let i=0;i<28;i++){await new Promise(requestAnimationFrame);let now=performance.now();if(i>6)a.push(now-last);last=now;vd.seek(i/30)}return a}"""))
 b.close()
