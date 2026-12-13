"""Paired release builds. These records must not use the diagnostic ?baseline flag."""
from pathlib import Path
from statistics import mean
from math import ceil
from hashlib import sha256
import json
root=Path('review/optimization')
def read(p):return json.loads((root/(p+'.json')).read_text(encoding='utf8'))
runs={v:[read(v+str(i)) for i in [1,2]] for v in ['old','new']}
paired=read('paired-final')
active=Path('dist/蝶梦云庭.html')
assert sha256(active.read_bytes()).hexdigest()==paired['after']
assert len(paired['comparisons'])==34 and not paired['errors']
assert all(c['pixels']==0 for c in paired['comparisons'].values()),'Review visual differences in paired-final.json'
s=runs['old'][0]['scenarios']['Home']['samples'][0]
out={'browser':runs['old'][0]['browser'],'gpu':s['backend'],'old':{},'new':{}}
for key,entries in runs.items():
 dst=out[key]
 sha=paired['before' if key=='old' else 'after']
 assert all(r['file']==sha and not r['errors'] and r['browser']==out['browser'] for r in entries)
 probe=read('gpu-'+key)
 assert probe['sha256']==sha and not probe['errors'] and probe['backend']==out['gpu']
 dst.update(sha=sha,start=mean(p['startup_ms'] for p in entries),idle=probe['idle_frames'])
 for case in ['Home','Fly']:dst['write'+case]=mean(p['bytes'] for p in probe[case])
 for case in ['Home','Wing','Violets','Water','Fly']:
  chunks=[p['scenarios'][case] for p in entries]
  intervals=sorted(t for c in chunks for t in c['intervals'])
  samples=[x for c in chunks for x in c['samples']]
  assert len(intervals)==160 and len(samples)==16
  for x in samples:
   assert (x['w'],x['h'],x['dpr'],x['quality'],x['backend'])==(1920,1080,1,'high',out['gpu'])
  dst[case]=dict(fps=1000/mean(intervals),mean=mean(intervals),p95=intervals[ceil(.95*len(intervals))-1])
  for k in ('calls','triangles','geometries','textures'):dst[case][k]=mean(x[k] for x in samples)
for case in ['Home','Wing','Violets','Water','Fly']:
 for k in ['calls','triangles','geometries','textures']:
  # The reusable cloud atlas bake retains one extra quad for context restoration.
  expected=out['old'][case][k]+(1 if k=='geometries' else 0)
  assert expected==out['new'][case][k],(case,k)
 old,new=(out[k][case] for k in ('old','new'))
 print(case,*(f"{old[k]:.2f} to {new[k]:.2f}" for k in ('fps','mean','p95')))
(root/'summary.json').write_text(json.dumps(out,indent=1),encoding='utf8')
