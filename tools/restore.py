"""Exercise GL restoration with the auto-draw loop paused."""
from common import *
from PIL import ImageChops
import io,hashlib,sys
with sync_playwright() as pw:
 b,t,e=start(pw,'dist/蝶梦云庭.html',1280,720)
 for key in ['p','h','Home']:t.keyboard.press(key)
 t.wait_for_timeout(400)
 before=t.screenshot()
 t.evaluate("""async()=>{
  const c=document.querySelector('canvas')
  const ext=c.getContext('webgl2').getExtension('WEBGL_lose_context')
  if(!ext)throw Error('WEBGL_lose_context unavailable')
  await new Promise((resolve,reject)=>{
   setTimeout(()=>reject(Error('restore timeout')),15000)
   c.addEventListener('webglcontextlost',e=>{e.preventDefault();setTimeout(()=>ext.restoreContext(),200)},{once:true})
   c.addEventListener('webglcontextrestored',()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())),{once:true})
   ext.loseContext()
  })
 }""")
 t.wait_for_timeout(500)
 after=t.screenshot()
 delta=ImageChops.difference(*[Image.open(io.BytesIO(i)).convert('RGB') for i in [before,after]])
 count=sum(1 for rgb in delta.get_flattened_data() if any(rgb))
 t.keyboard.press('p');t.wait_for_timeout(310)
 r=dict(browser=b.version,errors=e,changed=count,playing=t.evaluate('vd.stats().time>2'),hash=hashlib.sha256(Path('dist/蝶梦云庭.html').read_bytes()).hexdigest())
 print(r)
 Path(sys.argv[1]).write_text(json.dumps(r,indent=1))
 b.close()
 if e or count or not r['playing']:raise RuntimeError('restore mismatch')
