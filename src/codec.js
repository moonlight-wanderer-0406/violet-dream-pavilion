// Lossless prefilter for Blender's tightly packed views. Only the BIN chunk changes.
// The original GLB JSON doubles as the decoding table. No extra frame-time decoder.
export function layout(bytes){
 const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 const u=i=>d.getUint32(i,true)
 if(bytes.length<28||u(0)!==0x46546c67||u(4)!==2||u(8)!==bytes.length)throw Error('Invalid or truncated GLB')
 const end=20+u(12)
 if(end+8>bytes.length||end%4||u(16)!==0x4e4f534a||u(end+4)!==0x004e4942||end+8+u(end)!==bytes.length)throw Error('Invalid GLB chunks')
 const json=JSON.parse(new TextDecoder().decode(bytes.subarray(20,end)))
 const bin=end+8
 const spans=[]
 const seen=new Set()
 for(const a of json.accessors){
  const v=json.bufferViews[a.bufferView]
  if(!v||v.byteStride||a.byteOffset||a.sparse||a.count<8||seen.has(a.bufferView))continue
  const stride=v.byteLength/a.count
  if(!Number.isInteger(stride)||stride<1||stride>64)continue
  seen.add(a.bufferView)
  spans.push([bin+(v.byteOffset??0),v.byteLength,stride])
 }
 return {json,spans,bin}
}
export function columns(bytes,spans,decode){
 let tmp=new Uint8Array()
 for(const [offset,length,stride] of spans){
  if(tmp.length<length)tmp=new Uint8Array(length)
  tmp.set(bytes.subarray(offset,offset+length))
  let k=0
  for(let c=0;c<stride;c++){
   let previous=0
   if(decode){
    for(let p=c;p<length;p+=stride){
     previous=(previous+tmp[k++])&255
     bytes[offset+p]=previous
    }
    continue
   }
   for(let p=c;p<length;p+=stride){
    const x=tmp[p]
    bytes[offset+k++]=x-previous
    previous=x
   }
  }
 }
 return bytes
}
export async function embedded(el){
 const raw=el.textContent.trim()
 const compressed=Uint8Array.fromBase64?Uint8Array.fromBase64(raw):Uint8Array.from(atob(raw),a=>a.charCodeAt(0))
 const packed=el.dataset.filter==='delta'
 el.remove()
 const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))
 const buffer=await new Response(stream).arrayBuffer()
 if(!packed)return buffer
 const bytes=new Uint8Array(buffer)
 const spans=el.id==='glb'?layout(bytes).spans:[[0,bytes.length,4]]
 columns(bytes,spans,true)
 return buffer
}
