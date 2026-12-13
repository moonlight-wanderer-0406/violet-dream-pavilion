import * as T from 'three'
import {cam,clock,scene,r,H,load,pose,studio,sun,fill,cfg} from './core.js'
import {skies,skyMode} from './sky.js'
import {assemble,animate,garden,variant} from './effects.js'
import {bind,state,update} from './controls.js'
import {advance,floor} from './walk.js'
import {prepare,detail} from './detail.js'
let quality='high',dirty=true,lastTime
const lastView=new T.Matrix4(),lastProjection=new T.Matrix4(),size=new T.Vector2()
function resize(){
 const a=innerWidth/Math.max(1,innerHeight)
 const ratio=Math.min(1,devicePixelRatio)*(quality==='high'?1:.72)
 if(r.getPixelRatio()!==ratio){r.setPixelRatio(ratio);dirty=true}
 r.getSize(size)
 if(size.x!==innerWidth||size.y!==innerHeight){r.setSize(innerWidth,innerHeight);dirty=true}
 cam.aspect=a;cam.fov=cam.userData.home?T.MathUtils.radToDeg(2*Math.atan(Math.tan(H.fov*Math.PI/360)*Math.max(1,H.aspect/a))):cam.userData.fov
 cam.updateProjectionMatrix()
}
const views=[
 [H.position,H.target,H.fov],[[-19,10.9,14],[-17,11,3],56],[[0,2.16,15.6],[0,3.56,7],58],[[-12.39,1.65,32],[-9,2.75,20],70],
 [[-11.98,8.67,10.83],[-3,6.15,5],57],[[-8,44,24],[-5,2,5],59],[[10,8,-52],[0,7,0],44],[[4,-13.5,30],[0,-2.6,2],57],
 [[42,13,8],[0,8,1],50],[[20,1.7,18],[11,-4,8],57],[[-11.36,1.67,38.6],[-13.58,1.18,37.46],59],[[0,2.93,6.8],[0,3.47,-1],78],[[-26,4.17,-6.9],[-35.5,4.52,-8],62],
 [[-12.2,1.6,9.9],[-9.3,5.8,5.71],62]
]
function jump(i){
 const [p,t,f]=views[i]
 pose(p,t,f);cam.userData={home:i===0,fov:f};resize()
}
const warm=[]
function light(){
 studio();scene.environmentIntensity=.27;fill.intensity=H.fill
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.shadowMap.autoUpdate=false;r.shadowMap.needsUpdate=true
 sun.castShadow=true;sun.shadow.mapSize.set(3072,3072)
 Object.assign(sun.shadow.camera,{left:-38,right:38,bottom:-36,top:36,near:1,far:126})
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.bias=-.00009;sun.shadow.normalBias=.015;sun.shadow.radius=2.2
 for(let p of [[0,3.31,5.6],[0,8.19,2],[0,12.61,1],[0,3.5,10.34]]){
 let a=new T.PointLight(0xffad65,23,11,1.7);a.position.fromArray(p);scene.add(a);warm.push(a)}
}
function render(force=false){
 cam.updateMatrixWorld()
 const changed=dirty||!lastView.equals(cam.matrixWorld)||!lastProjection.equals(cam.projectionMatrix)
 if(!force&&!changed&&lastTime===clock.value)return
 if(changed){
  detail();garden();skies()
  lastView.copy(cam.matrixWorld)
  lastProjection.copy(cam.projectionMatrix)
 }
 if(lastTime!==clock.value)animate()
 r.render(scene,cam)
 lastTime=clock.value
 dirty=false
}
function draw(){render(true)}
const gl=r.getContext()
const backend=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL??gl.RENDERER)
function stats(){
 const g=gl
 return {...state(),time:clock.value,pos:cam.position.toArray(),quat:cam.quaternion.toArray(),fov:cam.fov,projection:cam.projectionMatrix.toArray(),sun:sun.position.toArray(),exposure:r.toneMappingExposure,shadow:sun.castShadow,backend,...r.info.render,...r.info.memory,w:g.drawingBufferWidth,h:g.drawingBufferHeight,dpr:devicePixelRatio,quality,environment:scene.environmentIntensity,key:sun.intensity,fill:fill.intensity,lamps:warm[0].intensity}
}
function option(k){
 dirty=true
 skyMode(k==='A'?0:k==='B'?1:2);variant(k)
 r.toneMappingExposure=k==='bright'?1.42:H.exposure
 warm.forEach(o=>o.intensity=k==='warm'?48:23)
 sun.castShadow=k!=='flat';r.shadowMap.needsUpdate=true
}
async function init(){
 light()
 const gltf=await load();await prepare(gltf);assemble(gltf)
 bind(jump,()=>{quality=quality==='high'?'fast':'high';resize();return quality==='high'})
 document.body.classList.toggle('hide',cfg.has('still'))
 draw();document.getElementById('loading').hidden=true
 window.ready=true;window.vd={route(t){
  cam.position.set(-8.4-5*Math.sin(t*3.91),4.7+Math.sin(t*5)*2.4,50-37*t)
  cam.lookAt(0,4,5)
 },advance,floor,jump,draw,stats,option,views,seek(t){clock.value=t;draw()}}
 window.addEventListener('resize',resize)
 r.domElement.addEventListener('webglcontextrestored',()=>{
  dirty=true;r.shadowMap.needsUpdate=true
  if(cfg.has('still'))draw()
 })
 window.loaded=performance.now()
 let prev=performance.now()
 function loop(now){
  let dt=Math.min(.085,Math.max(0,(now-prev)*.001));prev=now
  if(!document.hidden){update(dt);render()}
  requestAnimationFrame(loop)
 }
 if(!cfg.has('still'))requestAnimationFrame(loop)
}
init().catch(e=>{console.error(e);document.getElementById('loading').textContent='加载失败 '+e.message})
