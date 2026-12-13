"""Run the previous and current offline entries in the same Chrome process."""
from common import *
import hashlib,sys,io
from PIL import ImageChops
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
old,new,out=sys.argv[1:]
result=dict(before=sha(old),after=sha(new),comparisons={})
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11','--disable-background-timer-throttling'])
 ctx=b.new_context(viewport={'width':1672,'height':941},offline=True,device_scale_factor=1)
 errors=[]
 result['browser']=b.version
 def open_entry(path):
  t=ctx.new_page()
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  t.goto(Path(path).resolve().as_uri()+'?still')
  t.wait_for_function('window.ready',timeout=60000)
  return t
 left,right=open_entry(old),open_entry(new)
 def capture(t,action):
  t.bring_to_front()
  t.evaluate(action)
  t.wait_for_timeout(95)
  raw=t.screenshot()
  return Image.open(io.BytesIO(raw)).convert('RGB'),hashlib.sha256(raw).hexdigest(),t.evaluate('vd.stats()')
 def compare(k,action):
  a,h,u=capture(left,action)
  b,g,v=capture(right,action)
  assert all(u[i]==v[i] for i in ('calls','triangles','pos','quat','time','w','h','backend','projection','shadow','exposure')),k
  diff=ImageChops.difference(a,b)
  pixels=0 if diff.getbbox() is None else sum(1 for rgb in diff.get_flattened_data() if any(rgb))
  result['comparisons'][k]=dict(before=h,after=g,pixels=pixels,peak=max(x[1] for x in diff.getextrema()),triangles=u['triangles'])
  if pixels:print(k,pixels,flush=True)
 for i in range(14):compare(str(i),f'vd.jump({i});vd.seek(2)')
 for i in range(9):compare('fly'+str(i),f'vd.jump(0);vd.route({i}/8);vd.seek(2+{i}/3)')
 for k in ['coarse','normal','warm','bright','flat','A','B','C','off','bloom']:
  compare(k,f'vd.jump(3);vd.option("{k}");vd.seek(2.9)')
 compare('home','vd.option("");vd.jump(0);vd.seek(2)')
 result['errors']=errors
 b.close()
 Path(out).write_text(json.dumps(result,indent=1),encoding='utf8')
 print('Paired',len(result['comparisons']),'frames, different pixels',sum(x['pixels'] for x in result['comparisons'].values()),'errors',errors)
 if errors:raise RuntimeError(errors)
