"""Narrow phase for near-parallel, sampled pairs. Use the actual Blender triangulation and test both planes."""
import bpy,bmesh,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
from qa_check import _point_in_tri
def inspect(names):
 verts=[];faces=[];normals=[];parts=[]
 for name in names:
  ob=bpy.data.objects[name];m=bmesh.new();m.from_mesh(ob.data);m.transform(ob.matrix_world);bmesh.ops.triangulate(m,faces=m.faces[:]);m.normal_update()
  m.verts.index_update();offset=len(verts);verts.extend(v.co.copy() for v in m.verts)
  for f in m.faces:
   faces.append(tuple(v.index+offset for v in f.verts));parts.append(name);normals.append(f.normal.copy())
  m.free()
 tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
 pairs=set();details=[]
 for i,f in enumerate(faces):
  a,b,c=tri=[verts[k] for k in f];center=(a+b+c)/3;n=normals[i]
  for p in (center,center.lerp(a,.6),center.lerp(b,.6),center.lerp(c,.6)):
   for _,_,j,dist in tree.find_nearest_range(p,.0002):
    if i==j or set(f)&set(faces[j]) or n.dot(normals[j])<.999:continue
    other=[verts[k] for k in faces[j]];n2=normals[j];q=p-n2*n2.dot(p-other[0]);key=tuple(sorted([i,j]))
    if key in pairs or not _point_in_tri(q,*other,n2):continue
    pairs.add(key)
    delta=max([abs(n2.dot(v-other[0])) for v in tri]+[abs(n.dot(v-a)) for v in other])
    # Both planes must be close over the entire triangle, not only at one sample
    details.append(dict(where=[parts[i],parts[j]],point=list(p),maximum_plane_distance_mm=delta*1000,normal_dot=n.dot(n2)))
 return sorted(details,key=lambda v:v['maximum_plane_distance_mm'])
results={}
for label in ['Left_Upper','Left_Lower','Right_Upper','Right_Lower','Viola']:
 names=[o.name for o in bpy.context.scene.objects if o.name.startswith(label)]
 results[label]=inspect(names)
 print(label,len(results[label]),len([d for d in results[label] if d['maximum_plane_distance_mm']<=.2]),results[label][:1],flush=True)
(root/'review/logs/contact-check.json').write_text(json.dumps(results,indent=2))
