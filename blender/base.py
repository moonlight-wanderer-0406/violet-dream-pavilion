import bpy, bmesh, os, sys, json, random, math, time, struct
from mathutils import Vector as V
from math import sin,cos,pi,sqrt,atan2,tau,exp
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent
L=json.loads((R/'src/layout.json').read_text(encoding='utf-8-sig'))
rng=random.Random(410)
rand=rng.uniform
U=V((0,1,0));X=V((1,0,0));Z=V((0,0,1))
def polar(t):return V((sin(t),0,cos(t)))
def xyz(p):return (p[0],-p[2],p[1])
def mix(a,b,t):return a+(b-a)*t
def bez(a,b,c,d,t):return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def cr(seq,t):
 t=min(len(seq)-1,max(0,t*(len(seq)-1)))
 i=min(len(seq)-2,int(t));f=t-i
 a,b,c,d=seq[max(0,i-1)],seq[i],seq[i+1],seq[min(i+2,len(seq)-1)]
 return bez(b,b+(c-a)/6,c-(d-b)/6,c,f)
def col(h):
 if type(h)==str:return V(tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)))
 if isinstance(h,(int,float)):return V((h,h,h))
 return V(h)
def init():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.unit_settings.system='METRIC'
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.scene.render.fps=30
 bpy.context.scene.frame_end=31
def material(name,h,met=0,rough=.46,alpha=1,glow=0):
 m=bpy.data.materials.new('M_'+name);m.use_nodes=True;m.diffuse_color=(*col(h),alpha);m.metallic=met;m.roughness=rough
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 for k,val in {'Base Color':m.diffuse_color,'Metallic':met,'Roughness':rough,'Alpha':alpha,'Emission Color':m.diffuse_color,'Emission Strength':glow}.items():p[k].default_value=val
 m.use_backface_culling=False
 return m
def materials():
 global stone,gold,brass,roof,rock,glass,light,window,flora,wing,pearl,crystal,water
 stone=material('Moonstone','eee6fa',.07,.52);gold=material('Champagne','ffd994',.79,.25);brass=material('Antique','ae7d58',.68,.31)
 roof=material('Glaze','FFFFFF',.27,.28);rock=material('Basalt','ffffff',.09,.72);glass=material('Opal','ffffff',.14,.21,.81)
 light=material('Amber','ffba65',.04,.19,1,2.6);window=material('Honey','ffbb7e',.18,.26,.69,.72)
 flora=material('Viola','ffffff',0,.55);wing=material('Aurora','ffffff',.08,.19,.82)
 pearl=material('Inlay','ffffff',.4,.24);crystal=material('Quartz','ffffff',.22,.15,.84)
 water=material('Cascade','a5dbff',.15,.2,.67)
 # Periodic micro-relief. Separate scratch, grain and veining frequencies.
 n=512;q=np.random.default_rng(51);y,x=np.mgrid[0:n,0:n]/n*tau
 a=np.zeros_like(x)
 for f in [2,5,11,26,54,127,215]:
  for i in range(8):
   a+=np.sin(q.integers(-f,f+1)*x+q.integers(-f,f+1)*y+q.random()*tau)/f**.62
 d=np.exp(-abs(np.sin(x*2+y+a*.94))*18)
 h=a*.5-d*.1
 def tex(name,r,g,b):
  im=bpy.data.images.new('T_'+name,width=n,height=n,alpha=False);im.colorspace_settings.name='Non-Color'
  im.pixels.foreach_set(np.stack([r,g,b,np.ones_like(x)],2).clip(0,1).astype('f').ravel());im.filepath_raw=str(R/'assets/textures'/(name+'.png'));im.file_format='PNG';im.save();im.pack();return im
 normal=tex('Mineral',.5+(np.roll(h,1,1)-h)*.8,.5+(np.roll(h,1,0)-h)*.8,np.ones_like(x))
 orm=tex('Strata',1-d*.18,.66+.09*a-.12*d,np.full_like(x,.055))
 for m in [stone,rock,roof,gold]:
  nd=m.node_tree.nodes;link=m.node_tree.links.new;p=nd.get('Principled BSDF').inputs
  t=nd.new('ShaderNodeTexImage');t.image=normal;nm=nd.new('ShaderNodeNormalMap');nm.inputs[0].default_value=.24 if m!=rock else 1.12
  link(t.outputs[0],nm.inputs[1]);link(nm.outputs[0],p['Normal'])
  if m!=stone:continue
  t=nd.new('ShaderNodeTexImage');t.image=orm;sep=nd.new('ShaderNodeSeparateColor');link(t.outputs[0],sep.inputs[0]);link(sep.outputs[1],p['Roughness']);link(sep.outputs[2],p['Metallic'])
def coll(n):
 if n in bpy.data.collections:return bpy.data.collections[n]
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
class Part:
 def __init__(self):self.v=[];self.f=[];self.uv=[];self.c=[];self.sm=[]
 def vert(self,p,color=1,uv=None):
  self.v.append(xyz(p));self.c.append((*col(color),1))
  self.uv.append(uv if uv!=None else (p[0]*.42+p[2]*.19,p[1]*.39-p[2]*.35))
 def face(self,ids,smooth=True):
  self.f.append(ids);self.sm.append(smooth)
 def obj(self,name,mat,collection,origin):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.materials.append(mat)
  me.polygons.foreach_set('use_smooth',np.asarray(self.sm,dtype=bool))
  me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.array(self.c,dtype='f').ravel())
  ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
  me.uv_layers.new().data.foreach_set('uv',np.array(self.uv,dtype='f')[ids].ravel())
  bm=bmesh.new();bm.from_mesh(me)
  if mat==wing:bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00001)
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
  if mat==rock:
   seen=set()
   for face in bm.faces:
    if face in seen:continue
    group=[];todo=[face];volume=0;anchor=face.verts[0].co.copy()
    while todo:
     f=todo.pop()
     if f in seen:continue
     seen.add(f);group.append(f)
     for e in f.edges:todo.extend(e.link_faces)
     p0=f.verts[0].co-anchor
     for j in range(2,len(f.verts)):
      volume+=p0.dot((f.verts[j-1].co-anchor).cross(f.verts[j].co-anchor))
    if volume<0:bmesh.ops.reverse_faces(bm,faces=group)
  bm.to_mesh(me);bm.free();me.update()
  ob=bpy.data.objects.new(name,me);collection.objects.link(ob);ob.location=xyz(origin)
  return ob
parts={}
def part(m):
 if m not in parts:parts[m]=Part()
 return parts[m]
def flush(group,name,origin=(0,0,0)):
 c=coll(group)
 obs=[p.obj(name+'_'+m.name[2:],m,c,origin) for m,p in parts.items()];parts.clear()
 return obs
def copy(obs,label,p,angle=0):
 for ob in obs:
  o=ob.copy();o.name=label+'_'+ob.data.materials[0].name[2:];ob.users_collection[0].objects.link(o);o.location=xyz(p);o.rotation_euler.z=angle
def grid(m,nu,nv,fn,tint=1,wrap=False,smooth=True,uv=None,closed=False):
 b=part(m);start=len(b.v);w=nu if wrap else nu+1
 for j in range(nv+1):
  v=j/nv
  for i in range(w):
   u=i/nu;b.vert(fn(u,v),tint(u,v) if callable(tint) else tint,uv(u,v) if uv else None)
 for j in range(nv):
  for i in range(nu):
   k=start+j*w+i;l=start+j*w+(i+1)%w
   b.face((k,l,l+w,k+w),smooth)
 if closed:
  for j in [0,nv]:
   ids=[start+j*w+i for i in range(w)]
   b.face(tuple(ids if j else reversed(ids)),False)
def tube(m,pts,r,tint=1,n=6,loop=False,flat=1):
 pts=[V(p) for p in pts];b=part(m);base=len(b.v);N=len(pts);a=None
 for j,p in enumerate(pts):
  t=j/(N if loop else N-1);d=(pts[(j+1)%N if loop else min(j+1,N-1)]-pts[j-1 if loop or j else 0]).normalized()
  if a==None:a=Z if abs(d.z)<.88 else X
  e=d.cross(a).normalized();a=e.cross(d).normalized();rad=r(t) if callable(r) else r
  for i in range(n):
   c=tau*i/n;b.vert(p+(a*(cos(c)*flat)+e*sin(c))*rad,tint(t) if callable(tint) else tint)
 for j in range(N if loop else N-1):
  for i in range(n):
   k=base+j*n;l=base+((j+1)%N)*n;ii=(i+1)%n;b.face((k+i,k+ii,l+ii,l+i))
 if not loop:
  b.face(tuple(reversed(range(base,base+n))),False);b.face(tuple(range(base+n*(N-1),base+n*N)),False)
def sweep(m,fn,r,tint=1,res=12,n=6,loop=False,flat=1):tube(m,[fn(i/res) for i in range(res+(not loop))],r,tint,n,loop,flat)
def ring(m,p,r,th,tint=1,n=64,k=6):sweep(m,lambda t:p+polar(t*tau)*r,th,tint,n,k,True)
def lathe(m,p,profile,tint=1,n=32,sm=True):
 def section(u,v):
  h,r=profile[round(v*(len(profile)-1))]
  return p+U*h+polar(tau*u)*r
 grid(m,n,len(profile)-1,section,tint,True,sm,closed=True)
def disc(m,p,r,h,tint=1,n=64):
 b=min(.045,h*.18,r*.06)
 lathe(m,p,[(-h,r-b),(-h+b,r),(-b,r),(0,r-b)],tint,n,False)
def gem(m,p,r,tint=1,n=10,k=6):
 rr=V((r,r,r) if isinstance(r,(int,float)) else r)
 def shape(u,v):
  a=(v-.5)*3.06;return p+(polar(u*tau)*cos(a)+U*sin(a))*rr
 grid(m,n,k,shape,tint,True,True,closed=True)
def prism(m,front,back,tint=1):
 b=part(m);k=len(b.v);l=len(front)
 for p in [*front,*back]:b.vert(p,tint)
 b.face(tuple(range(k,k+l)),False);b.face(tuple(reversed(range(k+l,k+2*l))),False)
 for i in range(l):
  j=(i+1)%l;b.face((k+j,k+i,k+i+l,k+j+l),False)
def petal(m,a,b,w,bend,tint=1,res=9,nu=6):
 def f(u,t):
  q=2*u-1
  return mix(a,b,t)+w*q*(.035+sin(pi*t**1.24)**.55)+bend*(sin(t*pi)*(.78+.38*q*q)+t*.14)
 grid(m,nu,res,f,tint)
def flower(p,x,y,z,r,m=None,tint='9160ed',detail=True):
 floor=z==U
 if floor:z=U*.019
 for i in range(5):
  a=tau*i/5;e=(x*sin(a)+y*cos(a))*r;w=(x*cos(a)-y*sin(a))*r*.43
  petal(m or pearl,p+z*.012,p+e,w,z*r*.19,lambda u,t:mix(col('ffdfac'),col(tint),min(1,t*2))*(1-.38*cos(t*pi)),6,4)
  if detail:sweep(gold,lambda t:p+e*(.01+.49*(1-cos(t*tau)))+w*sin(t*tau)*.97+z*(.025+r*.19*sin(pi*t)**2),min(r*.036,.021),1,18,5,True)
 gem(gold,p+z*.05,(r*.14,.014,r*.14) if floor else r*.144,1,8,4)
def save(name):
 s=bpy.context.scene;s.frame_set(1)
 cam=bpy.data.cameras.new("Home");ob=bpy.data.objects.new("Home",cam);s.collection.objects.link(ob);s.camera=ob
 h=L['home'];ob.location=xyz(h['position']);ob.rotation_euler=(V(xyz(h['target']))-ob.location).to_track_quat('-Z','Y').to_euler()
 cam.sensor_fit='VERTICAL';cam.angle=math.radians(h['fov']);cam.clip_end=h['far'];cam.clip_start=h['near']
 s.render.resolution_x=1672;s.render.resolution_y=941
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='VERTEX'
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'blender'/(name+'.blend')),compress=True)


