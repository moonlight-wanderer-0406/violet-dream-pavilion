import * as T from 'three'
import D from '../assets/models/Garden.json'
// Occlusion and radiance around footprints in the lower garden, laid out in metres.
const c=document.createElement('canvas');c.width=c.height=1536
const ctx=c.getContext('2d'),s=16
ctx.fillStyle='#000';ctx.fillRect(0,0,1536,1536);ctx.globalCompositeOperation='lighter'
function paint(x,z,r,intensity,gold=false){
 x=(x+48)*s;z=(48-z)*s;r*=s
 const g=ctx.createRadialGradient(x,z,0,x,z,r)
 g.addColorStop(0,gold?'rgba(0,255,0,'+intensity+')':'rgba(255,0,0,'+intensity+')')
 g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(x-r,z-r,2*r,2*r)
}
for(let [,x,y,z,a,k] of D.blooms)if(y<2.7)paint(x,z,.52*k,.21)
for(let [x,y,z] of D.lamps){paint(x,z,2.41,.82,true);paint(x,z,.5,.67)}
for(let i=0;i<12;i++){
 let a=(i+.5)*Math.PI/6
 for(let r of [5.2,8.4])paint(Math.sin(a)*r,Math.cos(a)*r,.94,.91)
 for(let t of [-.2,.2])paint(Math.sin(a+t)*8.36,Math.cos(a+t)*8.36,.64,.76)
}
for(let k of [-1,1])for(let [x,z] of [[2.83,9.45],[8.6,6.05],[15,5.48],[16.7,2.6],[11,-1]])paint(k*x,z,1.14,.9)
for(let j=0;j<7;j++)paint(-12.42+.73*j,32-j*2.31,1.76,.23,true)
export const contact=new T.CanvasTexture(c)

