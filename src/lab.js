import * as T from 'three'
import {scene,cam,r,studio,load,pose,stained} from './core.js'
r.setSize(innerWidth,innerHeight);studio()
scene.background=new T.Color(0x586794)
const views=[[[0,11,52],[0,11,0],36],[[0,11,-53],[0,11,0],36],[[-50,12,1],[0,11,2],41],[[50,12,1],[0,11,2],41],[[0,55,2],[0,10,1],41],[[0,-35,1],[0,11,2],41],[[-10,7.5,12],[-9.8,6.9,6],47],[[-23,16,7],[-23,15.7,1],48],[[-20,14,9],[-20,15,2],49],[[-12,8,17],[-12,8,4],45]]
load().then(g=>{
 scene.add(g.scene)
 const clay=new T.MeshStandardMaterial({color:0xbabaca,roughness:.58,side:T.DoubleSide})
 const wire=new T.MeshBasicMaterial({wireframe:true,color:0x231638})
 g.scene.traverse(o=>{if(o.isMesh)o.userData.base=o.material})
 const mats={}
 window.view=(id,kind)=>{
 g.scene.traverse(o=>{if(!o.isMesh)return;const m=o.userData.base
 o.material=m.name==='M_Aurora'?(mats[kind]??=stained(m,kind)):m})
 scene.overrideMaterial=kind==='N'?clay:kind==='W'?wire:null
 pose(...views[id]);r.render(scene,cam)}
 window.tick=()=>r.render(scene,cam)
 view(0,'N');window.ready=true
})
