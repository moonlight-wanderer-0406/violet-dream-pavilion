import * as T from 'three'
import {cam,clock,H,scene,r} from './core.js'
import {floor,advance} from './walk.js'
const V=T.Vector3,keys=new Set(),vel=new V(),center=new V(),Y=new V(0,1,0),dir=new V(),side=new V(),step=new V()
let mode='fly',speed=7,drag=null,distance=18,paused=false,preset=0
const canvas=r.domElement
const $=id=>document.getElementById(id)
export function state(){return {mode,speed,paused,preset,keys:[...keys],center:center.toArray(),distance,pointer:!!document.pointerLockElement,full:!!document.fullscreenElement,hide:document.body.classList.contains('hide')}}
function stop(){keys.clear();vel.setScalar(0);drag=null}
function panel(){
 for(let b of document.querySelectorAll('[data-mode]'))b.classList.toggle('selected',b.dataset.mode===mode)
 $('speed').textContent=mode==='orbit'?'环绕 '+distance.toFixed(1)+' m':(mode==='walk'?Math.min(speed,3.2):speed).toFixed(1)+' m/s'
 $('tip').textContent=mode==='orbit'?'拖动环绕 · 右键平移 · 双击聚焦':mode==='walk'?'WASD 行走 · 拖动观察 · V 飞行':'WASD 移动 · QE 升降 · 拖动观察'
 $('pause').textContent=paused?'继续':'暂停'
 $('places').value=preset
}
function setMode(next){
 stop()
 if(next==='orbit'){
  document.exitPointerLock?.()
  center.copy(cam.position).addScaledVector(cam.getWorldDirection(dir),distance)
 }
 if(next==='walk'){
  const p=cam.position,y=floor(p.x,p.z)
  if(y==null||Math.abs(p.y-y-1.65)>3.8){p.set(-11.62,1.65,37.74);cam.lookAt(-12.36,1.84,31);preset=3}
  p.y=(floor(p.x,p.z)??0)+1.65
  cam.fov=68;cam.userData={home:false,fov:68};cam.updateProjectionMatrix()
 }
 mode=next;panel()
}
function orient(){
 cam.rotation.x=T.MathUtils.clamp(cam.rotation.x,-1.565,1.565)
 if(mode==='orbit')cam.position.copy(center).addScaledVector(cam.getWorldDirection(dir),-distance)
}
function dragBy(x,y,pan=false){
 if(pan&&mode==='orbit'){
  center.addScaledVector(side.set(1,0,0).applyQuaternion(cam.quaternion),-x*distance/innerHeight)
  center.addScaledVector(dir.set(0,1,0).applyQuaternion(cam.quaternion),y*distance/innerHeight)
  orient();return
 }
 cam.rotation.y-=x*.0032;cam.rotation.x-=y*.0032;orient()
}
export function update(dt){
 if(!paused)clock.value+=dt
 if(mode!=='walk'&&!keys.size&&!vel.lengthSq())return
 const f=k=>Number(keys.has('Key'+k))
 let scale=keys.has('ShiftLeft')||keys.has('ShiftRight')?3:keys.has('ControlLeft')||keys.has('ControlRight')||keys.has('Space')?.21:1
 cam.getWorldDirection(dir)
 if(mode==='walk'){dir.y=0;dir.normalize()}
 side.crossVectors(dir,Y).normalize()
 step.copy(dir).multiplyScalar(f('W')-f('S')).addScaledVector(side,f('D')-f('A'))
 if(mode!=='walk')step.y+=f('E')-f('Q')
 step.normalize().multiplyScalar((mode==='walk'?Math.min(speed,3.2):speed)*scale)
 vel.lerp(step,1-Math.exp(-dt*14))
 if(vel.lengthSq()<.00002)vel.setScalar(0)
 const p=cam.position
 if(mode==='walk'){
  const y=advance(p,vel.x*dt,vel.z*dt)
  p.y+=(y+1.65-p.y)*(1-Math.exp(-dt*22));return
 }
 p.addScaledVector(vel,dt)
 if(mode==='orbit')center.addScaledVector(vel,dt)
}
export function bind(jump,quality){
 const choose=i=>{
  stop();mode='fly';preset=i;speed=7;distance=[50,12,8,10,10,40,50,28,31,12,2.3,7,10,6][i]
  jump(i);if(i===0)clock.value=H.time;panel()
 }
 const full=async()=>{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
 const hide=()=>document.body.classList.toggle('hide')
 const pause=()=>{paused=!paused;panel()}
 const help=()=>$('help').toggleAttribute('hidden')
 const shortcuts={Home:()=>choose(0),KeyF:full,KeyH:hide,KeyP:pause,KeyV:()=>setMode('fly'),KeyB:()=>setMode('walk'),KeyO:()=>setMode('orbit'),Slash:help}
 for(let i=1;i<=9;i++)shortcuts['Digit'+i]=()=>choose(i-1)
 window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey)return
  if(e.code==='Escape'){document.exitPointerLock?.();$('help').hidden=true;stop();return}
  if(e.ctrlKey&&['KeyR','KeyL','KeyT'].includes(e.code))return
  if(shortcuts[e.code]&&!e.repeat){e.preventDefault();shortcuts[e.code]();return}
  if(!/^Key[WASDQE]$|^(Shift|Control|Space)/.test(e.code))return
  e.preventDefault();keys.add(e.code)
 })
 window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',stop)
 document.addEventListener('visibilitychange',stop);document.addEventListener('pointerlockchange',stop)
 canvas.onpointerdown=e=>{if(document.pointerLockElement)return;canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,e.button]}
 canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=()=>drag=null
 document.addEventListener('pointermove',e=>{
  if(document.pointerLockElement===canvas){dragBy(e.movementX,e.movementY);return}
  if(!drag)return
  dragBy(e.clientX-drag[0],e.clientY-drag[1],drag[2]===2)
  drag[0]=e.clientX;drag[1]=e.clientY
 })
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.ondblclick=async e=>{
  if(mode!=='orbit'){try{await canvas.requestPointerLock()}catch{}return}
  const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),cam)
  const hit=ray.intersectObjects(scene.children.filter(o=>o.isMesh&&o.visible&&!o.material.isShaderMaterial&&o.material.name!=='M_Viola'),false)[0]
  if(!hit)return
  center.copy(hit.point);distance=cam.position.distanceTo(center);cam.lookAt(center);panel()
 }
 canvas.onwheel=e=>{
  e.preventDefault()
  let a=Math.exp(T.MathUtils.clamp(e.deltaY*.001,-.5,.5))
  if(mode==='orbit'){distance=T.MathUtils.clamp(distance*a,.25,250);orient()}
  if(mode!=='orbit')speed=T.MathUtils.clamp(speed/a,.45,42)
  panel()
 }
 for(let b of document.querySelectorAll('[data-mode]'))b.onclick=()=>setMode(b.dataset.mode)
 $('places').onchange=e=>{choose(+e.target.value);e.target.blur()}
 $('reset').onclick=()=>choose(0);$('hide').onclick=hide;$('full').onclick=full;$('helpBtn').onclick=help
 $('pause').onclick=pause;$('quality').onclick=e=>e.target.textContent=quality()?'高画质':'流畅'
 choose(0)
}

