import {bakeLOD} from './tools/lod.mjs'
import {validate,garden} from './tools/validate.mjs'
import {embed} from './tools/pack.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
import {createHash} from 'node:crypto'
import {dirname} from 'node:path'
const lab=process.argv.includes('--lab'),entry=lab?'lab':'main',name=lab?'Iris':'Pavilion'
const path=lab?'review/materials/lab.html':'dist/蝶梦云庭.html'
const bytes=fs.readFileSync(process.env.VIOLET_INPUT||'assets/models/'+name+'.glb')
const digest=b=>createHash('sha256').update(b).digest('hex')
const {json,spans}=validate(bytes,lab)
if(!lab)garden(JSON.parse(fs.readFileSync('assets/models/Garden.json','utf8')))
const {outputFiles:[{text}]}=await build({entryPoints:['src/'+entry+'.js'],bundle:true,format:'iife',write:false,minify:true,target:'es2022',legalComments:'inline'})
const shell=lab?'<meta charset=utf-8><style>body{margin:0}</style><body>':fs.readFileSync('src/shell.html','utf8')
const html=shell+(lab?'':await bakeLOD(bytes,json))+embed('glb',bytes,spans)+'<script>'+text.replaceAll(/<\/script/gi,'<\\/script')+'</script></body></html>'
const manifest={path,glb:digest(bytes),size:Buffer.byteLength(html),sha256:digest(html),node:process.version}
fs.mkdirSync(dirname(path),{recursive:true})
fs.mkdirSync('review/logs',{recursive:true})
const stage=path+'.'+process.pid+'.stage'
try{
 fs.writeFileSync(stage,html,{flag:'wx'})
 fs.renameSync(stage,path)
}finally{
 fs.rmSync(stage,{force:true})
}
fs.writeFileSync('review/logs/'+entry+'-build.json',JSON.stringify(manifest,null,2))
console.log(manifest)
