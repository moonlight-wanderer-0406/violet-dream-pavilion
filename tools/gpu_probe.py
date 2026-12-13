"""Measure dynamic WebGL writes and idle rendering without changing the tested HTML."""
from pathlib import Path
import sys,json,hashlib
from playwright.sync_api import sync_playwright
entry=Path(sys.argv[1])
out=Path(sys.argv[2])
errors=[]
result={'sha256':hashlib.sha256(entry.read_bytes()).hexdigest()}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11','--disable-background-timer-throttling'])
 ctx=b.new_context(viewport={'width':1920,'height':1080},offline=True,device_scale_factor=1)
 ctx.add_init_script("""{
 const gl=WebGL2RenderingContext.prototype,write=gl.bufferSubData
 window.writes={bytes:0,calls:0}
 gl.bufferSubData=function(target,offset,src,first=0,len=0){
  writes.bytes+=len*src.BYTES_PER_ELEMENT||src.byteLength-first*(src.BYTES_PER_ELEMENT||1)
  writes.calls++
  return write.apply(this,arguments)
 }
}""")
 t=ctx.new_page()
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 t.goto(entry.resolve().as_uri()+'?still')
 t.wait_for_function('window.ready===true',timeout=60000)
 result.update(browser=b.version,backend=t.evaluate('vd.stats().backend'))
 for case in ['Home','Fly']:
  result[case]=t.evaluate("""async fly=>{
   vd.jump(0);vd.seek(2)
   const arr=[]
   for(let i=-8;i<80;i++){
    await new Promise(requestAnimationFrame)
    if(fly)vd.route(Math.max(0,i)/80)
    writes.bytes=writes.calls=0
    const start=performance.now()
    vd.seek(2+i/30)
    if(i>=0)arr.push({...writes,submit:performance.now()-start})
   }
   return arr
  }""",case=='Fly')
  a=result[case]
  print(case,{k:round(sum(x[k] for x in a)/len(a),3) for k in a[0]})
 t.goto(entry.resolve().as_uri())
 t.wait_for_function('window.ready===true',timeout=60000)
 t.keyboard.press('p')
 t.keyboard.press('Home')
 t.wait_for_timeout(450)
 def stats():return t.evaluate('vd.stats()')
 s=stats()
 t.wait_for_timeout(1200)
 end=stats()
 result['idle_frames']=end['frame']-s['frame']
 assert end['paused'] and end['time']==s['time']
 t.keyboard.down('w');t.wait_for_timeout(340);t.keyboard.up('w')
 m=stats()
 assert m['pos']!=s['pos'] and m['frame']>end['frame'] and m['time']==s['time']
 t.keyboard.press('p');t.wait_for_timeout(280)
 assert stats()['time']>s['time']
 result['errors']=errors
 b.close()
 out.write_text(json.dumps(result,indent=1),encoding='utf8')
 print('Paused frames / 1.2 s',result['idle_frames'],'errors',errors)
 assert not errors
