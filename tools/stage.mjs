import fs from 'node:fs'
import {build} from 'esbuild'
import {gzipSync} from 'node:zlib'
const views=[[[ -8.4,4.7,50],[-8.4,1.95,0],40],[[0,2.2,17],[0,4.8,7],62],[[39,11,9],[0,7,0],53],[[0,9,-47],[0,8,0],40],[[2,40,9],[0,5,1],53],[[-14,1.65,10],[-9,6,5],65]]
let code=fs.readFileSync('src/lab.js','utf8').replace(/const views=.*/, 'const views='+JSON.stringify(views))
let out=(await build({stdin:{contents:code,resolveDir:'src'},bundle:true,write:false,minify:true})).outputFiles[0].text
fs.writeFileSync('review/materials/assembly.html','<style>body{margin:0}</style><body><div hidden id=glb>'+gzipSync(fs.readFileSync('assets/models/Pavilion.glb')).toString('base64')+'</div><script>'+out+'</script>')
