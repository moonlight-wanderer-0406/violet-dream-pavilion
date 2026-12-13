import {gzipSync,gunzipSync} from 'node:zlib'
import {columns} from '../src/codec.js'
export function embed(id,source,spans){
 const filtered=columns(Buffer.from(source),spans,false)
 const compressed=gzipSync(filtered,{level:6})
 const check=columns(gunzipSync(compressed),spans,true)
 if(!check.equals(source))throw Error('Round-trip mismatch in '+id)
 console.log(id,source.length,'to',compressed.length)
 return '<script type="application/octet-stream" data-filter="delta" id="'+id+'">'+compressed.toString('base64')+'</script>'
}
