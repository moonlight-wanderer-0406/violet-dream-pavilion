import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import L from './layout.json'
import {embedded} from './codec.js'
export const H=L.home,scene=new T.Scene(),cam=new T.PerspectiveCamera(),r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
export const clock={value:H.time}, sun=new T.DirectionalLight(0xeeeaff,H.key),fill=new T.HemisphereLight(0xc1cfff,0x947da9,H.fill)
r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=H.exposure
document.body.prepend(r.domElement);sun.position.fromArray(H.sun);scene.add(sun,fill)
export const cfg=new URLSearchParams(location.search)
export function pose(p,t,f=H.fov){
 cam.position.fromArray(p);cam.rotation.order='YXZ';cam.lookAt(...t)
 cam.near=H.near;cam.far=H.far;cam.aspect=innerWidth/innerHeight;cam.fov=f;cam.updateProjectionMatrix()
}
export async function load(){
 const bytes=await embedded(document.getElementById('glb'))
 return new GLTFLoader().parseAsync(bytes,'')
}
// HDR sky dome for polished metal. Baked into a GGX reflection pyramid once.
export function studio(){
 let w=512,h=256,b=new Float32Array(w*h*4)
 const keys=new Float64Array(w),panes=new Float64Array(w)
 for(let x=0;x<w;x++){
  const a=x/w*Math.PI*2
  keys[x]=(.53+.47*Math.cos(3*a))**10
  panes[x]=(.5+.5*Math.cos(10*a))**32
 }
 for(let y=0;y<h;y++){
  const u=y/h,band=Math.exp(-(((u-.52)*11)**2))
  const keyRow=17*Math.exp(-(((u-.74)*17)**2)),paneRow=6*Math.exp(-(((u-.42)*19)**2))
  for(let x=0;x<w;x++){
   const i=4*(y*w+x),key=keyRow*keys[x],pane=paneRow*panes[x]
   b[i]=.105+band*.94+key+pane
   b[i+1]=.12+band*.83+key*.93+pane*.51
   b[i+2]=.31+band*1.18+key*1.16+pane*.22
   b[i+3]=1
  }
 }
 let env=new T.DataTexture(b,w,h,T.RGBAFormat,T.FloatType)
 env.mapping=T.EquirectangularReflectionMapping;env.needsUpdate=true
 scene.environment=env;scene.environmentIntensity=.62
}
export function stained(m,type='C'){
 const common={side:T.DoubleSide,vertexColors:true,roughness:.19,metalness:.19,envMapIntensity:.67}
 let mat
 if(type==='A')mat=new T.MeshPhysicalMaterial({...common,transmission:.72,ior:1.46,thickness:.38,iridescence:.57,attenuationDistance:2,attenuationColor:new T.Color(0x82acff)})
 if(type==='B')mat=new T.MeshStandardMaterial({...common,transparent:true,depthWrite:false,opacity:.77})
 if(!mat){
 mat=new T.MeshPhysicalMaterial({...common,side:T.FrontSide,transparent:true,depthWrite:true,opacity:.82,iridescence:.46,clearcoat:.38,ior:1.43})
 mat.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 vPane;\n'+s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvPane=uv;')
 s.fragmentShader=`
 varying vec2 vPane;
 float lattice(vec2 p){
 vec2 g=floor(p),uv=fract(p);
 vec2 a=vec2(122.8,318.71);
 vec4 h=fract(sin(dot(g,a)+vec4(0.,a.x,a.y,a.x+a.y))*1428.71);
 return mix(mix(h.x,h.y,uv.x),mix(h.z,h.w,uv.x),uv.y);
 }
 `+s.fragmentShader.replace('#include <opaque_fragment>',`
 float edge=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
 vec2 q=vPane*vec2(175.,108.);
 float grain=fract(sin(dot(floor(q*3.),vec2(41.235,74.77)))*451.115);
 float scallop=sin(6.28*(q.x+.26*cos(q.y*6.28)));
 float ripple=.5+.5*sin(q.y*.37+q.x*.32+sin(q.y*.86)*1.6);
 vec3 hue=.5+.5*cos(vec3(1.45,2.8,4.3)+ripple*2.+edge*3.);
 vec2 cells=vec2(q.x*.234,q.y*.185);
 float f=.55*lattice(cells)+.3*lattice(cells*2.31)+.15*lattice(cells*6.25);
 float cut=abs(fract(f*2.57+.08*ripple)-.5);
 float shards=smoothstep(.29,.82,f);
 vec3 transmit=diffuseColor.rgb*(.51+.38*ripple+.075*scallop+.19*grain+1.02*shards)+.054*hue*hue;
 float sheen=smoothstep(.65,.829,f)*(.58+.42*ripple);
 vec3 patina=mix(vec3(.22,.73,1.),vec3(.86,.58,1.),hue.r);
 outgoingLight=outgoingLight*.32+transmit*.63+patina*(.064*pow(1.-cut,8.)+.58*sheen)+vec3(.2,.52,1.)*edge*.51;
 diffuseColor.a=.77+.09*edge+.075*shards;
 #include <opaque_fragment>`)
 }}
 mat.name=m.name;return mat
}

