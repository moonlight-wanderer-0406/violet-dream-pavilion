from common import *
d=Path('review/materials');metrics={}
with sync_playwright() as pw:
 b,t,errors=start(pw,str(d/'lab.html'),960,540)
 paths=[]
 for kind in ['N','C','A','B','W']:
  for i in (range(10) if kind in ['N','C'] else [0,1,8,9] if kind!='W' else [9]):
   t.evaluate(f"view({i},'{kind}')");path=d/f'{kind}{i}.jpg';t.screenshot(path=path,quality=94);paths.append(path)
   if i not in [8,9] or kind in ['N','W']:continue
   metrics[kind+str(i)]=t.evaluate('''async()=>{let a=[],last;for(let i=0;i<39;i++){await new Promise(requestAnimationFrame);let now=performance.now();if(i>8)a.push(now-last);last=now;tick()}return a}''')
 b.close()
 print(errors,{k:round(sum(v)/len(v),2) for k,v in metrics.items()});(d/'timings.json').write_text(json.dumps(metrics))
 sheet(paths,d/'wing-sheet.jpg',350,4)
 if errors:raise RuntimeError(errors)
