from common import *
import hashlib
p=Path(Path('cache/current-extract.txt').read_text(encoding='utf-8'))
entry=p/'dist/蝶梦云庭.html'
sha=hashlib.sha256(entry.read_bytes()).hexdigest()
result=json.loads(Path('review/package.json').read_text(encoding='utf8'))
assert sha==result['entry']
assert hashlib.sha256(Path('dist/蝶梦云庭.html').read_bytes()).hexdigest()==sha
with Path('dist/蝶梦云庭-工程.zip').open('rb') as archive:
 assert hashlib.file_digest(archive,'sha256').hexdigest()==result['archive']
with sync_playwright() as pw:
 b,t,e=start(pw,str(entry),1366,768)
 s=t.evaluate('vd.stats()');t.keyboard.down('w');t.wait_for_timeout(650);t.keyboard.up('w')
 m=t.evaluate('vd.stats()')
 t.keyboard.press('Home');t.keyboard.press('h');t.wait_for_timeout(320);v=t.evaluate('vd.stats()')
 t.screenshot(path='review/archive.jpg',quality=94)
 result.update(browser=b.version,offline=True,errors=e,start=s,moved=m,returned=v)
 b.close()
 assert not e and m['time']!=s['time'] and s['pos']!=m['pos'] and s['pos']==v['pos']
 Path('review/package.json').write_text(json.dumps(result,indent=1))
 print(sha,'offline launch, motion, controls and Home passed')
