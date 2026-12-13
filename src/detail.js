import * as T from 'three'
import {cam,cfg} from './core.js'
import {embedded} from './codec.js'
const lods=[]
export async function prepare(g){
 if(cfg.has('baseline'))return
 const el=document.getElementById('lod')
 if(!el)return
 const a=new Uint32Array(await embedded(el))
 const maps=new Map()
 for(let i=0;i<a.length;){
  const id=a[i++],len=a[i++]
  if(!len||len%3||i+len>a.length||maps.has(id))throw Error('Invalid LOD index block')
  maps.set(id,new T.BufferAttribute(a.subarray(i,i+len),1));i+=len
 }
 g.scene.traverse(o=>{
  const alt=maps.get(g.parser.associations.get(o)?.meshes)
  if(alt)o.geometry.userData.far=alt
 })
}
export function record(o){
 let g=o.geometry,far=g.userData.far
 if(!far)return
 const box=new T.Box3().setFromObject(o)
 lods.push({g,box,full:g.index,far})
}
export function detail(){
 for(let o of lods){
  const distance=o.box.distanceToPoint(cam.position)
  o.g.setIndex(distance>23?o.far:o.full)
 }
}
