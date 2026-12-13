import fs from 'node:fs'
import {build} from 'esbuild'
const result=await build({entryPoints:['src/walk.js'],bundle:true,platform:'node',write:false,format:'esm'})
const {advance,floor}=await import('data:text/javascript;base64,'+Buffer.from(result.outputFiles[0].contents).toString('base64'))
const d=JSON.parse(fs.readFileSync('assets/models/Garden.json')).paths
const xz=p=>[p[0],p[2]]
const steps=[...d.main.slice(17).map(xz),[-5,14.7],[0,13.5],[0,6.35],[0,0],[0,6.12]]
for(let i=0;i<=36;i++)steps.push([Math.sin(i*Math.PI/24)*6.12,Math.cos(i*Math.PI/24)*6.12])
steps.push([-10,0],[-12.05,.2],[-12.05,4],[-14.27,4],[-14.35,-.42],...d.side.map(xz),[-35.5,-8])
let check={route:[],errors:[],collisions:[]}
function travel(path){
 let p={x:path[0][0],z:path[0][1]},before=floor(p.x,p.z)
 for(let [x,z] of path){
 let a=p.x,b=p.z,n=Math.max(1,Math.ceil(Math.hypot(x-a,z-b)/.075))
 for(let i=0;i<n;i++){
 let h=advance(p,(x-a)/n,(z-b)/n)
 if(Math.abs(h-before)>.19||h==null)check.errors.push(['step',p.x,p.z,before,h])
 before=h
 }
 if(Math.hypot(p.x-x,p.z-z)>.09)check.errors.push(['blocked',x,z,p.x,p.z])
 check.route.push([p.x,before,p.z])
 }
}
travel(steps);travel(steps.toReversed())
for(let [x,z,u,v,test] of [[4.24,4.24,3,3,'wall'],[-12.5,33,9,0,'rail'],[0,0,0,30,'edge'],[1.15,6.43,1.2,3,'slide']]){
 let p={x,z};advance(p,u,v);check.collisions.push([test,p])
}
const [[,wall],[,rail],[,edge],[,slide]]=check.collisions
if(Math.hypot(wall.x,wall.z)>7.33||floor(7.41,2)!==null)check.errors.push('wall')
if(rail.x>-10||edge.z>17.3||slide.z>7.25||slide.x<1.3)check.errors.push('bounds')
if(check.errors.length)process.exitCode=1
console.log('route',check.route.length,'errors',check.errors.length,check.errors.slice(0,5),check.collisions)
fs.writeFileSync('review/logs/route.json',JSON.stringify(check))
