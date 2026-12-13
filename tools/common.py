from playwright.sync_api import sync_playwright
from pathlib import Path
import json,os,time
from PIL import Image
def start(pw,entry,w,h,channel='chrome'):
 b=pw.chromium.launch(channel=channel,args=['--enable-gpu','--use-angle=d3d11','--disable-background-timer-throttling'])
 c=b.new_context(viewport={'width':w,'height':h},offline=True,device_scale_factor=1)
 t=c.new_page();errors=[];t.on('pageerror',lambda e:errors.append(str(e)) or print(e))
 t.on('console',lambda m:print(m.text[:1200]) if m.type=='error' and not errors.append(m.text) else None)
 t.on('request',lambda r:errors.append(r.url[:120]) if r.url.startswith('http') else None)
 t.goto(Path(entry.split('?')[0]).resolve().as_uri()+('?' + entry.split('?')[1] if '?' in entry else ''),timeout=100000)
 t.wait_for_function('window.ready===true',timeout=60000)
 return b,t,errors
def sheet(paths,out,w,cols=3):
 h=round(w*9/16)
 im=Image.new('RGB',(cols*w,h*((len(paths)+cols-1)//cols)))
 for i,p in enumerate(paths):
  with Image.open(p) as obj:im.paste(obj.resize((w,h),Image.Resampling.LANCZOS),(i%cols*w,i//cols*h))
 im.save(out,quality=94)

