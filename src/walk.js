import L from './layout.json'
import D from '../assets/models/Garden.json'
const len=Math.hypot,pi=Math.PI
const blockers=[]
function column(x,z,r){blockers.push([x,z,r+.225])}
for(let j=0;j<12;j++){
 let a=(j+.5)*pi/6
 for(let r of [5.2,8.46])column(r*Math.sin(a),r*Math.cos(a),.263)
 if(j%3)column(7.42*Math.sin(j*pi/6),7.42*Math.cos(j*pi/6),.85)
}
for(const s of [-1,1]){
 for(let [x,z,r] of [[8.6,6.05,.39],[15,5.48,.32],[16.7,2.6,.33],[11,-1,.32],[2.83,9.45,.29],[3.6,9,.58],[4.8,11.95,.58],[7,6.89,.56],[12.99,1.65,.57]])column(s*x,z,r)
}
for(let j=0;j<8;j++)column(-35.5+2.38*Math.sin((j+.5)*pi/4),-8+2.38*Math.cos((j+.5)*pi/4),.25)
function path(x,z,samples,w){
 let best=w*w,y=null
 for(let i=1;i<samples.length;i++){
  let [a,b,c]=samples[i-1],[d,e,f]=samples[i]
  const span=(d-a)**2+(f-c)**2
  if(!span)continue
  let u=Math.max(0,Math.min(1,((x-a)*(d-a)+(z-c)*(f-c))/span))
  let dist=(x-a-(d-a)*u)**2+(z-c-(f-c)*u)**2
  if(dist>=best)continue
  best=dist;y=b+(e-b)*u
 }
 return y
}
export function floor(x,z){
 const r=len(x,z)
 if(r<8.95){
  const axis=Math.max(Math.abs(x),Math.abs(z)),left=Math.min(Math.abs(x),Math.abs(z))
  if(axis>=7.41&&left>1.416)return null
  if(r>=7.32&&axis<7.41&&left>1.4)return null
 }
 if(z>9&&z<12.26&&Math.abs(Math.abs(x)-3.3-.051*(z-9)**2)<.42)return null
 if(blockers.some(([a,b,w])=>(x-a)**2+(z-b)**2<w*w))return null
 if(r<12.68)return Math.min(8,1+Math.floor((12.68-r)/.348))*.16
 if(r<14.85)return 0
 if(len(x+5,z-14.7)<5.62||len(x+9.9,z-43)<4.07)return 0
 for(let [a,b,rad] of L.terraces)if(len(x-a,z-b)<rad-.41)return .017
 if(len(x+35.5,z+8)<3.84)return 2.2
 return path(x,z,D.paths.main,2.06)??path(x,z,D.paths.side,1.135)
}
export function advance(p,x,z){
 if(x===0&&z===0)return floor(p.x,p.z)
 const count=Math.max(1,Math.ceil(len(x,z)/.065))
 for(let i=0;i<count;i++){
  let a=p.x+x/count,b=p.z+z/count
  if(floor(a,b)!==null){p.x=a;p.z=b;continue}
  if(floor(a,p.z)!==null)p.x=a
  if(floor(p.x,b)!==null)p.z=b
 }
 return floor(p.x,p.z)
}
