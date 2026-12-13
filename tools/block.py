from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
d=Path('review/blockout')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",args=['--enable-gpu','--use-angle=d3d11'])
 t=b.new_page(viewport={'width':1254,'height':706});t.add_script_tag(path="cache/block.js")
 for i,args in enumerate(['','[-8,6,42],[-8,3,0],45,.1,750','[-9,5,60],[-9,2,0],35,.06,900','[50,11,1],[0,6,0],57','[0,11,-54],[0,5,0],49','[-6,72,14],[-6,0,9],58','[10,-27,27],[0,0,0],63','[-9,1.65,22],[0,3,8],68']):
  t.evaluate('pose('+args+')');t.screenshot(path=d/f'{i}.jpg',quality=94)
 print('bridge',t.evaluate('route()')); b.close()
 out=Image.new('RGB',(1254,1412))
 for i in range(8):out.paste(Image.open(d/f'{i}.jpg').resize((627,353)),(627*(i%2),353*(i//2)))
 out.save(d/'grid.jpg',quality=94)
