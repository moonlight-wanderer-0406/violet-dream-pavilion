import * as T from 'three'
import {scene,cam,clock,cfg,stained} from './core.js'
import {record} from './detail.js'
import {contact} from './contact.js'
import data from '../assets/models/Garden.json'
import {random} from './sky.js'
const scratch=new T.Object3D()
const lod={value:cfg.has('full')?1:0}
const flocks=[],plantings=[],kits=new Map()
const baseline=cfg.has('baseline')
function standard(m){
 m.side=T.DoubleSide;m.forceSinglePass=true
 const k=m.name.slice(2)
 if(k==='Moonstone')m.color.set(0xb2acc3)
 if(k==='Basalt')m.emissive.set(0x192344)
 if(k==='Glaze')m.color.set(0x7775af)
 if(k==='Antique')m.color.set(0x73513d)
 if(k==='Aurora')return stained(m)
 if(k==='Opal'){m.depthWrite=true;m.opacity=.86;m.emissive.set(0x210d54);m.roughness=.22}
 if(k==='Honey'){m.emissive.set(0xff9f53);m.emissiveIntensity=1.78;m.opacity=.68;m.depthWrite=false}
 if(k==='Quartz'){m.emissive.set(0x33146a);m.opacity=.9;m.roughness=.14;m.metalness=.42}
 if(k==='Champagne'){m.color.set(0xeac584);m.envMapIntensity=.62}
 if(k==='Moonstone'||k==='Glaze'||k==='Basalt'){
  m.onBeforeCompile=s=>{
   s.uniforms.contact={value:contact}
   s.vertexShader='varying vec3 site;\n'+s.vertexShader.replace('#include <project_vertex>',`
   vec4 w=vec4(transformed,1.);
   #ifdef USE_INSTANCING
   w=instanceMatrix*w;
   #endif
   site=(modelMatrix*w).xyz;
   #include <project_vertex>`)
   s.fragmentShader='uniform sampler2D contact; varying vec3 site;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   float rad=length(site.xz);
   float h=site.y;
   float ambient=.62+.38*smoothstep(0.,.6,abs(h-1.28));
   float hall=(1.-smoothstep(6.8,10.,rad))*smoothstep(.9,1.6,h);
   float inner=exp(-.137*length(site-vec3(0.,3.,7.3)));
   vec2 g=site.xz+site.y*vec2(.7,-.5);
   float w=sin(g.x*4.+g.y*2.5+1.25*sin(g.y*2.5))*.5+.5;
   float glassPatch=smoothstep(7.,11.,rad)*(1.-smoothstep(16.,18.,rad))*(1.-smoothstep(2.,6.,abs(g.y-4.)));
   vec3 tile=mix(vec3(.065,.21,.68),vec3(.34,.08,.67),w)*glassPatch*(.125+.5*w);
   float occlusion=.51+.49*smoothstep(.0,.48,abs(rad-8.25)+abs(h-1.28));
   float seam=min(abs(fract(site.x*.91)-.5),abs(fract(site.z*.91)-.5));
   float joints=(1.-smoothstep(.002,.005+fwidth(seam),seam))*(1.-smoothstep(.01,.09,abs(h-1.28)));
   outgoingLight=outgoingLight*ambient*occlusion*(1.-joints*.41)*(1.-hall*.49)+diffuseColor.rgb*(tile+vec3(1.,.427,.148)*(.41*inner+.37*hall));
   vec2 local=texture2D(contact,(site.xz+48.)/96.).rg;
   float floorMix=1.-smoothstep(1.56,3.34,h);
   float depthMix=smoothstep(-.6,.0,h)*floorMix;
   float mineral=sin(site.x*2.4+site.z*4.1+sin(site.x*3.4+h*4.)+sin(site.z*6.+site.x));
   float vein=pow(max(0.,mineral),8.);
   float shadow=local.r*depthMix*.61;
   outgoingLight*=.94+.044*mineral-.076*vein-shadow;
   outgoingLight+=vec3(.85,.32,.078)*local.g*(.25+.26*vein)*depthMix;
   outgoingLight+=vec3(.053,.091,.164)*floorMix*(1.-smoothstep(-2.,.01,h))*(.072+.12*vein);
   #include <opaque_fragment>`)
  }
 }
 if(k==='Viola'){
  m=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.61})
  m.onBeforeCompile=s=>{
   s.uniforms.tick=clock
   s.vertexShader='uniform float tick;\n'+s.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   #ifdef USE_INSTANCING
   vec3 a=instanceMatrix[3].xyz;
   transformed.x+=sin(a.z*3.+tick*1.41+a.x)*position.y*.047;
   transformed.z+=cos(tick*.97+a.z)*position.y*.035;
   #endif`)
   s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
   outgoingLight+=diffuseColor.rgb*(.11+.24*max(0.,-normal.z));
   #include <opaque_fragment>`)
  }
 }
 if(k==='Cascade'){
  m=new T.ShaderMaterial({uniforms:{tick:clock,duration:{value:data.period}},side:T.DoubleSide,transparent:true,depthWrite:false,vertexColors:true,forceSinglePass:true,vertexShader:`
  varying vec2 flow;varying vec3 mask,N,E;
  void main(){
   flow=vec2(uv.x,1.-uv.y);mask=color.rgb;vec4 p=modelViewMatrix*vec4(position,1.);
   N=normalMatrix*normal;E=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`
   varying vec2 flow;varying vec3 mask,N,E;uniform float tick,duration;
   void main(){
   float t=(flow.y-tick/duration)*6.283185;
   float x=flow.x*109.+sin(t*5.+flow.x*14.);
   float strand=.5+.25*cos(x+9.*t)+.25*cos(1.53*x+18.*t);
   float spray=.5+.5*sin(x*.31+t*3.+cos(x+.7));
   float f=pow(1.-abs(dot(normalize(N),normalize(E))),3.);
   float a=(.13+.46*strand+.31*spray+.14*f)*smoothstep(.13,.78,mask.r)*(1.-smoothstep(.44,.98,mask.g));
   a*=smoothstep(.12*mask.g,.28*mask.g+.02,strand);
   gl_FragColor=vec4(mix(vec3(.18,.32,.73),vec3(.83,.93,1.),.29*strand+.32*spray+.32*f),a*.74);
   #include <colorspace_fragment>
   }`})
 }
 m.name='M_'+k;return m
}
const flowerDistance=new T.ShaderMaterial({
 uniforms:{tick:clock},vertexColors:true,side:T.DoubleSide,
 vertexShader:`
 uniform float tick; varying vec3 tint;
 void main(){
 vec3 p=position,a=instanceMatrix[3].xyz;
 p.x+=sin(a.z*3.+tick*1.41+a.x)*p.y*.047;
 p.z+=cos(tick*.97+a.z)*p.y*.035;
 vec3 N=normalize(mat3(instanceMatrix)*normal);
 float key=.22+.46*abs(dot(N,normalize(vec3(-34.,44.,25.))));
 tint=color.rgb*key*(.69+.57*clamp(position.y*1.48,0.,1.))*vec3(.97,.94,1.15);
 gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(p,1.);}`,
 fragmentShader:`varying vec3 tint;
 void main(){
 gl_FragColor=vec4(tint,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`})
function group(geom,mat,count){
 let o=new T.InstancedMesh(geom,mat,count);o.receiveShadow=true;scene.add(o);return o
}
export function assemble(g){
 let batches=new Map(),materials=new Map(),bugs=[]
 g.scene.updateMatrixWorld()
 g.scene.traverse(o=>{
  if(!o.isMesh)return
  let key=o.material.name
  if(!materials.has(key))materials.set(key,standard(o.material))
  o.material=materials.get(key)
  if(/^(Low|Viola)\d/.test(o.name)){kits.set(o.name.split('_')[0],o);return}
  if(/^(Flutter|Thorax)/.test(o.name)){bugs.push(o);return}
  if(!batches.has(o.geometry))batches.set(o.geometry,[])
  batches.get(o.geometry).push(o)
 })
 for(let arr of batches.values()){
  const first=arr[0],m=first.material
  let obj=first
  if(arr.length>1){
   obj=group(first.geometry,m,arr.length)
   arr.forEach((a,i)=>obj.setMatrixAt(i,a.matrixWorld))
  }
  if(arr.length===1)scene.attach(obj)
  record(obj)
  obj.castShadow=!m.transparent&&m.name!=='M_Amber'&&m.name!=='M_Viola'
  obj.receiveShadow=!m.transparent
  if(m.name==='M_Cascade')obj.renderOrder=2
 }
 for(let i=0;i<6;i++){
  let high=kits.get('Viola'+i),low=kits.get('Low'+i)
  let positions=data.blooms.filter(b=>b[0]===i).map(([,x,y,z,a,size],j)=>{
   scratch.position.set(x,y,z);scratch.rotation.set(0,a,0);scratch.scale.setScalar(size);scratch.updateMatrix()
   return {id:j,p:scratch.position.clone(),matrix:scratch.matrix.clone()}
  })
  let meshes=[high,low].map(base=>group(base.geometry,base.material,positions.length))
  if(!baseline){meshes[1].material=flowerDistance;meshes[1].receiveShadow=false}
  meshes.forEach(m=>{m.frustumCulled=false;m.instanceMatrix.setUsage(T.DynamicDrawUsage)})
  const levels=meshes.map(mesh=>({mesh,ids:new Int32Array(positions.length).fill(-1),first:0}))
  plantings.push({positions,levels})
 }
 const tracks=new Map(g.animations[0].tracks.map(t=>[t.name.split('.')[0],t.createInterpolant()]))
 for(let o of bugs){let mesh=group(o.geometry,o.material,33);mesh.frustumCulled=false
  if(o.material.name==='M_Opal'){mesh.material=o.material.clone();mesh.material.emissive.setHex(0x162678)}
  flocks.push({mesh,key:tracks.get(o.name)})
 }
}
const frustum=new T.Frustum(),mat=new T.Matrix4()
function outside(p){
 for(const plane of frustum.planes)if(plane.distanceToPoint(p)<-2.1)return true
 return false
}
export function garden(){
 frustum.setFromProjectionMatrix(mat.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
 for(const {positions,levels} of plantings){
  for(const level of levels){
   level.first=positions.length
   level.last=-1
   level.mesh.count=0
  }
  for(const v of positions){
   if(outside(v.p))continue
   const ds=v.p.distanceToSquared(cam.position)
   const far=lod.value===2?ds>100:lod.value!==1&&ds>=222
   if(far&&ds>910&&v.id%3===0&&!baseline)continue
   const level=levels[far?1:0]
   const slot=level.mesh.count++
   if(level.ids[slot]===v.id)continue
   level.ids[slot]=v.id
   level.mesh.setMatrixAt(slot,v.matrix)
   level.first=Math.min(slot,level.first)
   level.last=slot
  }
  // The compacted prefix keeps planting order. A removed tail needs only a new count.
  for(const {mesh,first,last} of levels){
   mesh.visible=mesh.count>0
   if(last<first)continue
   mesh.instanceMatrix.clearUpdateRanges()
   mesh.instanceMatrix.addUpdateRange(first*16,(last-first+1)*16)
   mesh.instanceMatrix.needsUpdate=true
  }
 }
}
const starts=[[-13.42,3.11,40.91],[-11.93,1.52,39.72],[-17.9,1.84,29],[-17.6,1.68,25],[-7,1.4,21],[-3,1.5,15]]
for(let i=0;i<27;i++){let a=random()*6.28;starts.push([14.5*Math.cos(a),.8+random()*1.5,14.5*Math.sin(a)])}
const wing=new T.Quaternion(),rotation=new T.Matrix4()
function flight(t){
 starts.forEach((a,i)=>{
  let p=t*(.067+.022*(i%6))+i*2.37,u=(p%1),f=T.MathUtils.smoothstep(u,.12,.27)*(1-T.MathUtils.smoothstep(u,.81,.992))
  let k=2*Math.PI*u+i
  scratch.position.set(a[0]+f*(1.17*Math.sin(k)+.29*Math.cos(3*k)),a[1]+f*(.86+.39*Math.sin(3*k)),a[2]+f*Math.cos(k)*1.26)
  scratch.rotation.set(-.32+.21*Math.cos(k*2),1.68-k,.29*Math.sin(2*k),'YXZ');scratch.scale.setScalar(i===0?1.55:.51+(i%5)*.133)
  if(i<4){
   scratch.position.set(a[0]+.31*Math.sin(t*1.2+i),a[1]+.195*Math.cos(t*2+i),a[2]+.29*Math.sin(t*.66))
   scratch.rotation.set(-1.04-.13*Math.sin(k),-.45+.28*Math.sin(k),-.25+.56*Math.cos(k),'ZXY')
   scratch.scale.setScalar(i===0?1.31:i===1?.81:.95)
  }
  scratch.updateMatrix()
  let phase=(t*(3.1+(i%5)*.39)+i*.39+.32*Math.sin(t*3.1+i))%1
  let frame=i<4?.56+.094*Math.sin(t*8+i):.26+(phase-.26)*(.21+.79*f)
  if(u>.52&&u<.63)frame=.52
  for(let {mesh,key} of flocks){
   mat.copy(scratch.matrix)
   if(key)mat.multiply(rotation.makeRotationFromQuaternion(wing.fromArray(key.evaluate(frame))))
   mesh.setMatrixAt(i,mat)
  }
 })
 for(let {mesh} of flocks)mesh.instanceMatrix.needsUpdate=true
}
function points(count,color,size,opacity,glow=false){
 let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(count*3),3))
 let c=document.createElement('canvas');c.width=c.height=64;let ctx=c.getContext('2d'),grad=ctx.createRadialGradient(32,32,0,32,32,32)
 grad.addColorStop(0,'#fff');grad.addColorStop(.23,'#ffffff88');grad.addColorStop(1,'#ffffff00');ctx.fillStyle=grad;ctx.fillRect(0,0,64,64)
 let o=new T.Points(g,new T.PointsMaterial({color,size,transparent:true,opacity,map:new T.CanvasTexture(c),depthWrite:false,blending:glow?T.AdditiveBlending:T.NormalBlending}))
 scene.add(o);o.renderOrder=4;o.frustumCulled=false;return o
}
const falling=new T.InstancedMesh(new T.CircleGeometry(.054,8),new T.MeshStandardMaterial({color:0xb690ec,side:T.DoubleSide,emissive:0x2c0d63}),72)
falling.frustumCulled=false;scene.add(falling)
const mist=points(165,0xced9ff,1.6,.086)
const bloom=points(data.lamps.length,0xffb470,4.4,.49,true)
data.lamps.forEach((a,i)=>bloom.geometry.attributes.position.setXYZ(i,...a))
const petals=points(112,0xe5abff,.156,.89,true)
export function animate(){
 let t=clock.value;flight(t)
 for(let i=0;i<falling.count;i++){
  const p=data.blooms[(i*53+21)%data.blooms.length],u=(i*.131+t*(.114+.013*(i%5)))%1
  scratch.position.set(p[1]+u*(Math.sin(i)*1.14)+.19*Math.sin(t*2+i),p[2]+.81-u*(2.93+.1*(i%4)),p[3]+.63*Math.cos(i+t*.86))
  scratch.scale.set(.79,1.29,1).multiplyScalar(Math.min(1,13*u))
  scratch.rotation.set(i+2*t,u*7,i-t*.6);scratch.updateMatrix();falling.setMatrixAt(i,scratch.matrix)
 }
 falling.instanceMatrix.needsUpdate=true
 let a=mist.geometry.attributes.position
 for(let i=0;i<a.count;i++){
  let q=data.falls[i%data.falls.length][2];let u=(t*.33+i*.381966)%1
  a.setXYZ(i,q[0]+Math.cos(4*i)*u,q[1]-u*9,q[2]+Math.sin(i*3)*u)
 }
 a.needsUpdate=true
 let b=petals.geometry.attributes.position
 for(let i=0;i<b.count;i++){let p=data.blooms[(i*113)%data.blooms.length],u=(i*.732+t*.08)%1;b.setXYZ(i,p[1]+u*2+Math.sin(4*t+i)*.19,p[2]+1.3-u*3.1,p[3]+Math.cos(t+i)*.31)}
 b.needsUpdate=true
}
export function variant(k){
 lod.value=k==='dense'?1:k==='coarse'?2:0
 bloom.material.opacity=k==='bloom'?.95:k==='off'?0:.49
}

