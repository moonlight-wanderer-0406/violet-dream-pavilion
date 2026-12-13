// Corrupt only in-memory copies. The CLI path uses a private, temporary file.
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
import {spawnSync} from 'node:child_process'
import {validate,garden} from './validate.mjs'
import {columns,layout} from '../src/codec.js'
const read=p=>fs.readFileSync(p)
const glb=read('assets/models/Pavilion.glb')
const input=JSON.parse(read('assets/models/Garden.json'))
const html='dist/蝶梦云庭.html'
const saved=read(html)
const {json,bin}=validate(glb,false)
const report={}
function reject(name,fn,regex){
 assert.throws(fn,regex,name)
 report[name]='rejected'
}
function corrupt(change){
 const copy=structuredClone(json)
 change(copy)
 const h=Buffer.from(JSON.stringify(copy).padEnd(bin-28,' '))
 const pad=(4-h.length%4)%4
 const b=Buffer.concat([glb.subarray(0,20),h,Buffer.alloc(pad,32),glb.subarray(bin-8)])
 b.writeUInt32LE(h.length+pad,12)
 b.writeUInt32LE(b.length,8)
 return b
}
for(const [name,edit,re] of [
 ['uri',j=>j.images[0].uri='https://invalid.example/image',/embedded/],
 ['buffer',j=>j.buffers[0].byteLength++,/BIN length/],
 ['view',j=>j.bufferViews[0].byteOffset=-1,/buffer view/],
 ['attr',j=>j.accessors[0].count*=100,/accessor/],
 ['material',j=>j.materials.find(m=>m.name==='M_Aurora').name='other',/glass/],
 ['prototype',j=>j.nodes.find(n=>n.name.startsWith('Low0')).name='other',/flower/],
 ['animation',j=>j.animations[0].channels.pop(),/wing rotation/]
])reject(name,()=>validate(corrupt(edit),false),re)
const idx=Buffer.from(glb)
const a=json.accessors[json.meshes[0].primitives[0].indices]
idx.writeUInt16LE(65535,bin+json.bufferViews[a.bufferView].byteOffset)
reject('index',()=>validate(idx,false),/outside mesh/)
for(const [name,edit,re] of [
 ['period',g=>g.period=0,/period/],
 ['path',g=>g.paths.main[0][2]=null,/bridge/],
 ['lamps',g=>g.lamps=[],/anchors/],
 ['water',g=>g.falls=[[]],/anchors/],
 ['species',g=>g.blooms[0][0]=6,/flower/],
 ['scale',g=>g.blooms[0][5]=0,/flower/]
]){
 const g=structuredClone(input)
 edit(g)
 reject(name,()=>garden(g),re)
}
for(const b of [glb,read('assets/models/Iris.glb')]){
 const spans=layout(b).spans
 const data=columns(Buffer.from(b),spans,false)
 assert.ok(columns(data,layout(data).spans,true).equals(b))
}
fs.mkdirSync('cache',{recursive:true})
const dir=fs.mkdtempSync('cache/reject-')
const broken=dir+'/incomplete.glb'
try{
 fs.writeFileSync(broken,glb.subarray(0,512))
 const p=spawnSync(process.execPath,['build.mjs'],{env:{...process.env,VIOLET_INPUT:broken},encoding:'utf8'})
 assert.equal(p.status,1)
 assert.match(p.stderr,/truncated GLB/)
 assert.ok(read(html).equals(saved))
 report.truncated='rejected and HTML preserved'
}finally{
 fs.rmSync(broken,{force:true})
 fs.rmdirSync(dir)
}
fs.mkdirSync('review/optimization',{recursive:true})
fs.writeFileSync('review/optimization/invalid-inputs.json',JSON.stringify(report,null,2))
console.log(Object.keys(report).length,'malformed fixtures rejected, GLB and Iris round-tripped')
