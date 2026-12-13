import {layout} from '../src/codec.js'
function check(ok,why){
 if(!ok)throw Error(why)
}
export function validate(bytes,lab){
 const parsed=layout(bytes)
 const {json:j,bin}=parsed
 const [buffer]=j.buffers
 check(j.buffers.length===1&&buffer.uri==null,'Expected one embedded buffer')
 check(buffer.byteLength<=bytes.length-bin&&bytes.length-bin-buffer.byteLength<=3,'BIN length mismatch')
 for(const v of j.bufferViews){
  const start=v.byteOffset??0
  check(v.buffer===0&&Number.isSafeInteger(start)&&start>=0&&Number.isSafeInteger(v.byteLength)&&v.byteLength>0&&start+v.byteLength<=buffer.byteLength,'Invalid buffer view')
 }
 for(const im of j.images??[])check(im.uri==null&&j.bufferViews[im.bufferView],'Image must be embedded')
 for(const a of j.accessors){
  const v=j.bufferViews[a.bufferView]
  const width={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a.componentType]
  const size=width*({SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type])
  const offset=a.byteOffset??0,stride=v?.byteStride??size
  check(v&&!a.sparse&&Number.isSafeInteger(a.count)&&a.count>0&&Number.isSafeInteger(offset)&&offset>=0&&stride>=size&&((v.byteOffset??0)+offset)%width===0&&offset+(a.count-1)*stride+size<=v.byteLength,'Invalid accessor')
 }
 for(const mesh of j.meshes){
  for(const p of mesh.primitives){
   const pos=j.accessors[p.attributes.POSITION]
   const idx=j.accessors[p.indices]
   check(j.materials[p.material]&&pos?.type==='VEC3'&&pos.componentType===5126,'Invalid mesh position or material')
   check(idx?.type==='SCALAR'&&[5123,5125].includes(idx.componentType)&&idx.count%3===0,'Invalid triangle indices')
   const v=j.bufferViews[idx.bufferView]
   check(!v.byteStride,'Interleaved indices')
   const Type=idx.componentType===5123?Uint16Array:Uint32Array
   const indices=new Type(bytes.buffer,bytes.byteOffset+bin+(v.byteOffset??0)+(idx.byteOffset??0),idx.count)
   for(const i of indices)if(i>=pos.count)throw Error('Index outside mesh')
   for(const id of Object.values(p.attributes))check(j.accessors[id]?.count===pos.count,'Vertex count mismatch')
  }
 }
 const materials=new Set(j.materials.map(m=>m.name))
 check(materials.has('M_Aurora'),'Missing wing glass')
 if(lab)return parsed
 for(const m of ['M_Cascade','M_Viola','M_Opal'])check(materials.has(m),'Missing '+m)
 const names=new Set(j.nodes.filter(n=>j.meshes[n.mesh]).map(n=>n.name?.split('_')[0]))
 for(let i=0;i<6;i++)for(const k of ['Low','Viola'])check(names.has(k+i),'Missing flower '+k+i)
 const anim=j.animations?.[0]
 check(anim?.channels?.length,'Missing flight animation')
 const tracks=new Set()
 for(const {target,sampler} of anim.channels){
  const track=anim.samplers[sampler]
  const n=j.nodes[target.node]
  check(n&&track&&j.accessors[track.input]&&j.accessors[track.output],'Invalid animation target')
  if(target.path==='rotation'&&j.accessors[track.output].type==='VEC4')tracks.add(n.name)
 }
 const wings=j.nodes.filter(n=>n.name?.startsWith('Flutter'))
 check(wings.length&&wings.every(n=>tracks.has(n.name)),'Missing wing rotation')
 return parsed
}
export function garden(g){
 const vec=a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite)
 const list=(a,f)=>Array.isArray(a)&&a.length>0&&a.every(f)
 check(Number.isFinite(g.period)&&g.period>0,'Invalid waterfall period')
 check(list(g.lamps,vec)&&list(g.falls,a=>a.length>=3&&list(a,vec)),'Invalid light or mist anchors')
 for(const k of ['main','side'])check(g.paths?.[k]?.length>=2&&list(g.paths[k],vec),'Invalid bridge '+k)
 check(list(g.blooms,b=>Array.isArray(b)&&b.length===6&&b.every(Number.isFinite)&&Number.isInteger(b[0])&&b[0]>=0&&b[0]<6&&b[5]>0),'Invalid flower placement')
}
