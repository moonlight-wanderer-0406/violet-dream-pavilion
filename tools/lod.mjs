import {MeshoptSimplifier as core} from 'meshoptimizer'
import {embed} from './pack.mjs'
export async function bakeLOD(glb,json){
 await core.ready
 const bin=28+glb.readUInt32LE(12)
 function attr(i){
  const a=json.accessors[i],b=json.bufferViews[a.bufferView]
  if(b.byteStride)throw Error('Rebuild using non-interleaved attributes')
  const type={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
  return new type(glb.buffer,glb.byteOffset+bin+(a.byteOffset||0)+(b.byteOffset||0),a.count*(a.type==='VEC3'?3:1))
 }
 let merged=[]
 for(let [id,m] of json.meshes.entries()){
  let p=m.primitives[0],name=json.materials[p.material].name
  if(/Aurora|Cascade|Quartz|Honey|Opal|Viola/.test(name)||/^(Left|Right|Flutter|Thorax|Main_|Pagoda|Portico)/.test(m.name))continue
  let idx=attr(p.indices)
  if(idx.length<2400)continue
  let xyz=attr(p.attributes.POSITION)
  let [data,err]=core.simplify(idx,xyz,3,Math.floor(idx.length*.32/3)*3,.026,['ErrorAbsolute','Permissive'])
  if(data.length>idx.length*.8||data.length<3)continue
  merged.push(Buffer.from(Uint32Array.of(id,data.length).buffer),Buffer.from(Uint32Array.from(data).buffer))
 }
 const block=Buffer.concat(merged)
 console.log('alternative index buffers',merged.length/2)
 return embed('lod',block,[[0,block.length,4]])
}
