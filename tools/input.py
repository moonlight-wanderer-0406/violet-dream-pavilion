from common import *
import sys,math,hashlib
from PIL import ImageChops
entry=sys.argv[1] if len(sys.argv)>1 else 'dist/蝶梦云庭.html'
channel=sys.argv[2] if len(sys.argv)>2 else 'chrome'
d=Path('review')/('controls-'+channel);d.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b,t,errors=start(pw,entry,1280,720,channel)
 results={};checks={}
 def snapshot(k,ms=130):
  t.wait_for_timeout(ms)
  s=t.evaluate("vd.stats()");results[k]=s;return s
 def check(k,v):
  checks[k]=bool(v)
  if not v:print('CHECK',k,v)
 def hold(k,ms=340):
  t.keyboard.down(k);t.wait_for_timeout(ms);t.keyboard.up(k)
 def click(k):t.keyboard.press(k)
 def drag(x,y,r=False):
  m=t.mouse;btn='right' if r else 'left';m.move(527,370);m.down(button=btn);m.move(527+x,370+y,steps=9);m.up(button=btn)
 s=snapshot('loaded');t.screenshot(path=d/'interface.png')
 check('live time',snapshot('live')['time']>s['time'])
 click('p');click('h');click('Home');home=snapshot('home')
 check('pause+hide',home['paused'] and home['hide'] and home['time']==2)
 t.screenshot(path=d/'home.png')
 for k,i,sign in [('w',2,-1),('s',2,1),('a',0,-1),('d',0,1),('e',1,1),('q',1,-1)]:
  click('Home');t.wait_for_timeout(100);hold(k);m=snapshot(k,275)
  check('move '+k,(m['pos'][i]-home['pos'][i])*sign>1)
 for k in ['Shift','Control']:
  click('Home');t.keyboard.down(k);hold('e');t.keyboard.up(k);m=snapshot(k,290)
  check(k,(m['pos'][1]>results['e']['pos'][1]*1.22 if k=='Shift' else m['pos'][1]<results['e']['pos'][1]-.55))
 t.mouse.move(510,310);t.mouse.wheel(0,-260);check('wheel',snapshot('wheel')['speed']>7)
 drag(179,-72);check('drag',snapshot('look')['quat']!=home['quat'])
 t.mouse.dblclick(642,334);lock=snapshot('lock',300)
 check('lock',lock['pointer'])
 t.mouse.move(677,404,steps=7);check('pointer look',snapshot('lockedlook')['quat']!=lock['quat'])
 click('Escape');check('unlock',not snapshot('released')['pointer'])
 click('Home');click('o');a=snapshot('orbit')
 drag(107,72);q=snapshot('rotate')
 check('orbit',q['mode']=='orbit' and math.dist(a['pos'],q['pos'])>1 and abs(math.dist(q['pos'],q['center'])-q['distance'])<.001)
 drag(-60,22,True);check('pan',math.dist(snapshot('pan')['center'],q['center'])>.2)
 t.mouse.wheel(0,-240);check('orbit zoom',snapshot('zoom')['distance']<q['distance'])
 click('Home');click('o');t.mouse.dblclick(814,350);check('focus object',snapshot('target',500)['center']!=a['center'])
 click('Home');click('b');m=snapshot('walk');check('safe landing',m['mode']=='walk' and abs(m['pos'][1]-1.65)<.01 and m['pos'][2]<40)
 hold('w',720);check('walk',snapshot('on bridge')['pos'][2]<m['pos'][2]-1)
 hold('a',1000);a=snapshot('rail');hold('a',430);m=snapshot('rail again');check('rail',abs(m['pos'][0]-a['pos'][0])<.42)
 click('3');click('b');hold('w',3200);m=snapshot('door',350);check('through gate',abs(m['pos'][1]-2.93)<.1 and m['pos'][2]<7.5)
 click('v');check('fly',snapshot('fly')['mode']=='fly')
 session=t.context.new_cdp_session(t)
 session.send('Emulation.setFocusEmulationEnabled',dict(enabled=False))
 t.evaluate("()=>{window.focusEvents=[];for(let k of ['blur','focus'])window.addEventListener(k,()=>focusEvents.push([k,document.hasFocus()]))}")
 click('Home');t.keyboard.down('w');t.wait_for_timeout(290)
 other=t.context.new_page();other.bring_to_front();t.wait_for_timeout(260);t.bring_to_front();a=snapshot('focus',200);q=snapshot('recovered',450);t.keyboard.up('w');other.close()
 results['focusEvents']=t.evaluate('window.focusEvents')
 check('focus stop',len(results['focusEvents'])>=2 and a['keys']==[] and math.dist(q['pos'],a['pos'])<.001)
 click('f');check('fullscreen',snapshot('full',350)['full']);click('f');check('leave full',not snapshot('window',350)['full'])
 click('h');check('show',not snapshot('ui')['hide'])
 t.locator('#quality').click();check('quality',snapshot('fast')['w']==921);t.locator('#quality').click()
 t.set_viewport_size({'width':800,'height':800});click('Home');check('square',snapshot('square',450)['fov']>62)
 t.screenshot(path=d/'square.jpg');t.set_viewport_size({'width':1280,'height':720});t.wait_for_timeout(450)
 click('h')
 for i in range(1,10):
  click(str(i));check('preset '+str(i),snapshot('view'+str(i))['preset']==i-1)
 for i in range(2):
  click('Home');q=snapshot('reset'+str(i),420)
  check('matrices '+str(i),all(q[k]==home[k] for k in ['pos','quat','projection','fov','exposure','sun','time','shadow','w','h','environment','key','fill','lamps']))
  t.screenshot(path=d/f'reset{i}.png')
  diff=ImageChops.difference(Image.open(d/'home.png').convert('RGB'),Image.open(d/f'reset{i}.png').convert('RGB'))
  check('match '+str(i),diff.getbbox()==None)
  if diff.getbbox():print('pixel diff',diff.getbbox(),diff.getextrema())
  click('7');hold('w',180)
 check('no browser errors',not errors)
 report=dict(hash=hashlib.sha256(Path(entry).read_bytes()).hexdigest(),browser=b.version,checks=checks,events=results,errors=errors);(d/'test.json').write_text(json.dumps(report,indent=1));print(sum(checks.values()),'/',len(checks))
 b.close()
 if not all(checks.values()) or len(checks)<44:raise RuntimeError('Input checks failed')
