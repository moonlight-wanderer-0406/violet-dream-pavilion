import * as T from 'three'
import {scene,cam,r,clock,cfg} from './core.js'
let seed=48075
export function random(){seed=seed*16807%2147483647;return seed/2147483647}
let pixels=new Uint8Array(256*256*4)
for(let i=0;i<pixels.length;i++)pixels[i]=random()*255
const noise=new T.DataTexture(pixels,256,256)
noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.magFilter=T.LinearFilter;noise.minFilter=T.LinearMipmapLinearFilter;noise.generateMipmaps=true;noise.needsUpdate=true
const uniforms={time:clock,grain:{value:noise},style:{value:cfg.get('sky')==='A'?0:cfg.get('sky')==='B'?1:2}}
const common=`
uniform sampler2D grain;
uniform float time;
uniform int style;
float n(vec2 p){return texture2D(grain,(p+.5)/256.).r;}
float cloud(vec2 p){
 float f=0.;
 for(int i=0;i<6;i++){f+=n(p)*exp2(-float(i)*.87);p=mat2(1.73,1.16,-1.16,1.73)*p;}
 return f*.469;
}
float star(vec2 p,float s){
 vec2 g=floor(p);
 vec4 a=texture2D(grain,(mod(g,256.)+.5)/256.);
 vec2 d=fract(p)-.14-.72*a.xy;
 return step(s,a.w)*(.54+.32*sin(a.y*72.+time*1.3)+.14*a.x)*(exp(-dot(d,d)*490.)+exp(-length(d)*12.)*.35);
}
`
const sky=new T.Mesh(new T.SphereGeometry(700,48,32),new T.ShaderMaterial({
 uniforms,side:T.BackSide,depthWrite:false,vertexShader:`
 varying vec3 dir;
 void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
 `,fragmentShader:common+`
 varying vec3 dir;
 void main(){
 vec3 d=normalize(dir);
 float glow=pow(max(0.,dot(d,normalize(vec3(-.66,.1,-1.)))),7.);
 float h=d.y;
 vec3 c=mix(vec3(.53,.52,.81),vec3(.095,.166,.38),smoothstep(-.096,.236,h));
 c=mix(c,vec3(.024,.052,.18),smoothstep(.21,.94,h));
 c+=glow*vec3(.286,.21,.245)*(1.-smoothstep(.08,.46,h));
 c+=vec3(.19,.08,.085)*exp(-abs(h+.016)*27.);
 vec2 q=vec2(atan(d.x,-d.z),asin(h));
 float seam=1.-smoothstep(2.90,3.142,abs(q.x));
 vec2 s=q*vec2(62.,64.);
 float st=star(s,.931)+.54*star(s*2.44,.945)+star(s*.481,.943);
 c+=vec3(.78,.89,1.15)*st*seam*smoothstep(.012,.17,h);
 float a=length(d-normalize(vec3(-.414,.247,-1.)));
 float b=length(d-normalize(vec3(-.408,.249,-1.)));
 c+=vec3(.7,.81,1.)*(1.-smoothstep(.0132,.0146,a))*smoothstep(.0134,.0146,b)+vec3(.18,.2,.32)*exp(-a*64.);
 vec2 wind=vec2(.005*time,0.);
 float f=cloud(q*vec2(5.,14.)+wind);
 float haze=cloud(q*vec2(13.,33.)+f*3.+wind);
 c+=vec3(.245,.21,.32)*smoothstep(.5,.79,haze)*smoothstep(.24,.69,f)*(.41+glow)*seam;
 vec2 plane=d.xz/max(.05,abs(h));
 float sea=cloud(plane*.86+wind);
 float light=cloud(plane*1.52+sea*2.4+wind);
 vec3 deep=mix(vec3(.274,.306,.573),vec3(.797,.686,.923),smoothstep(.17,.81,light+.07*sea));
 c=mix(c,deep,smoothstep(.005,.244,-h));
 if(style!=1){
 float mist=cloud(q*vec2(17.,36.)+wind+vec2(24.,sea*.6));
 c=mix(c,vec3(.87,.735,.95),.55*seam*smoothstep(.36,.81,mist)*(1.-smoothstep(-.04,.091,h)));}
 gl_FragColor=vec4(c,1.);
 }`
}))
sky.renderOrder=cfg.has("baseline")?-999:999;sky.frustumCulled=false;scene.add(sky)
// Integrate a shallow volume through a noisy ellipsoid. Cache 8 density/light projections.
function bank(){
 const rt=new T.WebGLRenderTarget(1024,512,{depthBuffer:false,generateMipmaps:true,minFilter:T.LinearMipMapLinearFilter})
 const temp=new T.Scene(),lens=new T.Camera()
 const shader=new T.ShaderMaterial({uniforms,vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:common+`
 varying vec2 v;
 void main(){
 vec2 tile=v*vec2(4.,2.);vec2 xy=fract(tile)*2.-1.;
 vec2 offset=floor(tile)*42.;
 float sum=0.,lum=0.;
 float grainy=n(gl_FragCoord.xy);
 for(int i=0;i<16;i++){
 float z=1.-(float(i)+grainy)*.125;
 vec3 p=vec3(xy,z);vec2 u=xy*3.5+offset;
 float f=cloud(u+.11*z);
 float bump=cloud(u*1.76+f*.89);
 float den=smoothstep(.0,.25,.41-dot(p,p)+1.46*(f-.46)+.84*(bump-.49));
 float shade=.28+dot(p,vec3(-.32,.52,.34))*.82+1.48*(f-cloud(u+vec2(-.21,.28)))+.87*(bump-.43);
 float layer=(1.-sum)*den*.38;lum+=layer*shade;sum+=layer;
 }
 gl_FragColor=vec4(lum/max(.001,sum),.0,.0,sum*(1.-smoothstep(.76,.99,length(xy))));
 }`})
 temp.add(new T.Mesh(new T.PlaneGeometry(2,2),shader))
 function bake(){
  r.setRenderTarget(rt);r.render(temp,lens);r.setRenderTarget(null)
 }
 bake()
 r.domElement.addEventListener('webglcontextrestored',bake)
 const mat=new T.ShaderMaterial({uniforms:{...uniforms,puffs:{value:rt.texture}},transparent:true,depthWrite:false,vertexShader:`
 varying vec2 v; varying float fog;varying float fade;
 uniform float time;
 void main(){
 vec3 world=instanceMatrix[3].xyz;float w=instanceMatrix[0][0],h=instanceMatrix[1][1];
 world.x+=.093*time;world.x=mod(world.x+245.,490.)-245.;
 vec4 p=viewMatrix*vec4(world,1.);
 float f=abs(normalize(cameraPosition-world).y);
 p.xy+=position.xy*vec2(w,mix(h,w*.76,f));
 gl_Position=projectionMatrix*p;
 v=(uv*.98+.01+vec2(mod(float(gl_InstanceID),4.),mod(floor(float(gl_InstanceID)/4.),2.)))/vec2(4.,2.);
 fog=smoothstep(18.,288.,-p.z);
 fade=smoothstep(15.,w*1.06,-p.z)*(1.-smoothstep(215.,242.,abs(world.x)));
 // Entirely faded billboards can cover the whole screen when flying through clouds.
 if(fade==0.)gl_Position=vec4(2.,2.,2.,1.);
 }`,fragmentShader:`
 varying vec2 v;varying float fade; varying float fog;uniform sampler2D puffs;
 void main(){
 vec4 f=texture2D(puffs,v);float l=smoothstep(.1,1.06,f.x);
 vec3 color=mix(vec3(.175,.202,.456),vec3(.887,.794,1.),l);
 color=mix(color,vec3(.692,.63,.898),fog*.38);
 gl_FragColor=vec4(color,f.a*fade*.95);
 }`})
 let m=new T.InstancedMesh(new T.PlaneGeometry(1,1),mat,319)
 m.renderOrder=-400;m.frustumCulled=false
 for(let i=0;i<m.count;i++){
  let a=random()*6.283,dist=20+201*(1-i/m.count)**.75
  let w=28+random()*47+dist*.18,h=w*(.29+random()*.23)
  let y=-26+random()*11+(dist>84?random()*13:0)
  m.setMatrixAt(i,new T.Matrix4().makeScale(w,h,1).setPosition(Math.sin(a)*dist,y,Math.cos(a)*dist))
 }
 scene.add(m)
 return m
}
let cloudBank=bank()
export function skyMode(n){uniforms.style.value=n;cloudBank.visible=n>0}
skyMode(uniforms.style.value)
export function skies(){sky.position.copy(cam.position)}
scene.fog=new T.FogExp2(0xa9a2e5,.0052)

