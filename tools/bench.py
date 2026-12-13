from common import *
import sys,hashlib
d=Path('review/performance')
entry=sys.argv[1];name=sys.argv[2]
with sync_playwright() as pw:
 b,t,e=start(pw,entry+'?still'+('&baseline' if 'base' in name else ''),1920,1080)
 report={'file':hashlib.sha256(Path(entry).read_bytes()).hexdigest(),'browser':b.version,'startup_ms':t.evaluate("window.loaded"),'resolution':[1920,1080],'scenarios':{}}
 for case,i in [('Home',0),('Wing',1),('Violets',10),('Water',9),('Fly',0)]:
  t.evaluate(f"vd.jump({i});vd.seek(2)")
  result=t.evaluate("""async fly=>{
   const intervals=[],samples=[],N=80
   let start,last
   for(let j=-16;j<=N;j++){
    await new Promise(requestAnimationFrame)
    let now=performance.now()
    if(j===0)start=now
    if(j>0){intervals.push(now-last);if(j%10===0)samples.push(vd.stats())}
    last=now
    if(j===N)break
    if(fly)vd.route(Math.max(0,j)/N)
    vd.seek(2+Math.max(0,j)/30)
   }
   return {fps:1000*N/(last-start),mean:(last-start)/N,p95:[...intervals].sort((a,b)=>a-b)[Math.ceil(.95*N)-1],intervals,samples}
  }""",case=='Fly')
  report['scenarios'][case]=result;print(case,result['fps'],result['mean'],result['p95'],result['samples'][0]['triangles'],flush=True)
  (d/(name+'.json')).write_text(json.dumps(report,indent=1))
 report['errors']=e;(d/(name+'.json')).write_text(json.dumps(report,indent=1))
 b.close()
 if e:raise RuntimeError(e)
