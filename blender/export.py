import bpy,sys,json,struct,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
R=Path(__file__).resolve().parent.parent
s=bpy.context.scene;src=Path(bpy.data.filepath)
target=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else R/'assets/models'/(src.stem+'.glb')
isMain=src.stem=='Pavilion'
if isMain:
 garden=json.loads(bpy.data.texts['Garden.json'].as_string())
 garden['blooms']=[]
 for o in sorted(bpy.data.collections['FLORA_Planting'].objects,key=lambda o:o.name):
  x,y,z=o.location;garden['blooms'].append([o['species'],x,z,-y,o.rotation_euler.z,o.scale[0]])
  bpy.data.objects.remove(o,do_unlink=True)
 if not garden['blooms']:raise ValueError('Empty planting collection')
meshes=[o for o in s.objects if o.type=='MESH']
assert all(im.packed_file or im.source!='FILE' for im in bpy.data.images)
assert all(min(o.scale)>0 and o.data.uv_layers for o in meshes)
assert all(m.data.materials for m in meshes)
print('Reopened',len(meshes),len(bpy.data.collections),len(bpy.data.actions))
# Validate in the destination filesystem, then publish. Never save over the open .blend.
with TemporaryDirectory(dir=target.parent) as folder:
 staged=Path(folder)/target.name
 result=bpy.ops.export_scene.gltf(filepath=str(staged),export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_extras=True)
 if 'FINISHED' not in result:raise RuntimeError('Blender export did not finish')
 data=staged.read_bytes()
 if data[:4]!=b'glTF' or struct.unpack_from('<I',data,8)[0]!=len(data):raise ValueError('Incomplete GLB')
 j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
 if not all('COLOR_0' in p['attributes'] for m in j['meshes'] for p in m['primitives']):raise ValueError('Missing vertex colors')
 if isMain:
  if not j.get('animations'):raise ValueError('Missing wing animation')
  table=target.parent/'Garden.json'
  backup=Path(folder)/'previous.json'
  pending=Path(folder)/'Garden.json'
  pending.write_text(json.dumps(garden,separators=(',',':')),encoding='utf8')
  if table.exists():copyfile(table,backup)
  pending.replace(table)
 try:
  staged.replace(target)
 except OSError:
  if isMain and backup.exists():backup.replace(table)
  elif isMain:table.unlink()
  raise
print('size',len(data),'sha256',hashlib.sha256(data).hexdigest(),{k:len(j.get(k,[])) for k in ['meshes','images','materials','animations','nodes']})
(R/'review/logs'/(src.stem+'-inventory.json')).write_text(json.dumps(dict(objects={o.name:[sum(len(p.vertices)-2 for p in o.data.polygons),list(o.dimensions)] for o in meshes},collections=[c.name for c in bpy.data.collections],materials=[m['name'] for m in j['materials']],animations=[a['name'] for a in j.get('animations',[])],images=j.get('images',[])),indent=1))


