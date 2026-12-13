// Compare lossless preprocessing on real GLB accessor data. Never writes an asset.
import fs from 'node:fs'
import {gzipSync,gunzipSync} from 'node:zlib'
const b=fs.readFileSync('assets/models/Pavilion.glb')
const j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)))
const start=b.readUInt32LE(12)+28
const result=[]
for(const [kind,level] of [['original',4],['original',9],['plane',4],['xor',4],['delta',4],['delta',6],['delta',9]]){
 const t=performance.now()
 const d=Buffer.from(b)
 function transform(src,dest,inv){
  if(kind==='original')return
  for(const a of j.accessors){
   const v=j.bufferViews[a.bufferView],n=a.count,s=v.byteLength/n,offset=start+(v.byteOffset||0)
   if(!Number.isInteger(s)||n<8)continue
   let i=offset
   for(let c=0;c<s;c++){
    let prev=0
    for(let row=0,p=offset+c;row<n;row++,p+=s){
     if(inv){
      const x=src[i++]
      prev=dest[p]=kind==='xor'?x^prev:kind==='delta'?(x+prev)&255:x
     }else{
      const x=src[p]
      dest[i++]=kind==='xor'?x^prev:kind==='delta'?(x-prev)&255:x
      prev=x
     }
    }
   }
  }
 }
 transform(b,d,false)
 const out=gzipSync(d,{level}),u=performance.now()
 const g=gunzipSync(out),r=Buffer.from(g)
 transform(g,r,true)
 const end=performance.now()
 if(!r.equals(b))throw Error('round trip')
 result.push({kind,level,bytes:out.length,packMs:Math.round(u-t),unpackMs:Math.round(end-u)})
 console.log(result.at(-1))
}
fs.writeFileSync('review/optimization/pack-trial.json',JSON.stringify(result,null,2))
