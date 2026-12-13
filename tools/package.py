"""Build an offline source archive. Verify a fresh extraction before replacing the release."""
from pathlib import Path
from tempfile import TemporaryDirectory,mkdtemp
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib
R=Path(__file__).resolve().parent.parent
dest=R/'dist/蝶梦云庭-工程.zip'
include=['blender','src','assets','reference','tools','review/blockout','review/screenshots','review/materials','review/comparisons','review/controls-chrome','review/controls-msedge','review/logs','review/performance','review/optimization','node_modules','README.md','PROGRESS.md','build.mjs','package.json','package-lock.json','dist/蝶梦云庭.html','review/验收记录.md','review/性能.md','LICENSES.txt']
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def files():
 for name in include:
  p=R/name
  if not p.exists():raise FileNotFoundError(p)
  for q in sorted(p.rglob('*')) if p.is_dir() else [p]:
   if not q.is_file() or q.suffix in ('.blend1','.pyc','.stage','.partial'):continue
   if 'initial' in q.parts or q.name in ('early.html','assembly.html'):continue
   if not q.resolve().is_relative_to(R):raise ValueError('External path '+str(q))
   yield q
(R/'cache').mkdir(exist_ok=True)
out=Path(mkdtemp(prefix='unpack-',dir=R/'cache'))
content={}
with TemporaryDirectory(dir=dest.parent) as tmp:
 stage=Path(tmp)/dest.name
 with ZipFile(stage,'w',ZIP_DEFLATED,compresslevel=5) as z:
  for p in files():
   rel=p.relative_to(R).as_posix()
   z.write(p,rel)
   content[rel]=digest(p)
  z.writestr('SHA256.json',json.dumps(content,indent=1,ensure_ascii=False).encode())
 with ZipFile(stage) as z:
  if json.loads(z.read('SHA256.json'))!=content:raise ValueError('Manifest mismatch')
  z.extractall(out)
 for k,v in content.items():
  if digest(out/k)!=v:raise ValueError('Corrupt archive entry '+k)
 manifest=json.loads((out/'review/logs/main-build.json').read_text(encoding='utf8'))
 if manifest['sha256']!=content['dist/蝶梦云庭.html']:raise ValueError('Rebuild the HTML before packaging')
 stage.replace(dest)
print('Files',len(content),'bytes',dest.stat().st_size)
print(out)
(R/'cache/current-extract.txt').write_text(str(out),encoding='utf8')
(R/'review/package.json').write_text(json.dumps(dict(archive=digest(dest),entry=content['dist/蝶梦云庭.html'],bytes=dest.stat().st_size,files=len(content)),indent=1))
