import * as T from 'three'
import L from './layout.json'
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}),s=new T.Scene(),c=new T.PerspectiveCamera()
document.body.style.margin=0;document.body.append(r.domElement);r.setSize(1254,706);s.background=new T.Color(0x515975)
s.add(new T.HemisphereLight(0xffffff,0xb8a9da,1.65));let sun=new T.DirectionalLight(0xfffaff,2.3);sun.position.fromArray(L.home.sun);s.add(sun)
function add(g,x,y,z,m=0xb9b7c5){let o=new T.Mesh(g,new T.MeshStandardMaterial({color:m,side:T.DoubleSide}));s.add(o);o.position.set(x,y,z);return o}
function disc(x,y,z,a,b,h,n=48){add(new T.CylinderGeometry(a,b,h,n),x,y-h/2,z)}
function path(k,w){let line=new T.CatmullRomCurve3(k.map(([x,z],i)=>new T.Vector3(x,w<2?i*0.55:0,z)));let v=[],idx=[]
for(let i=0;i<=80;i++){let p=line.getPoint(i/80),n=line.getTangent(i/80),j=i*2
for(let d of [-w,w])v.push(p.x+d*n.z,p.y,p.z-d*n.x)
if(i)idx.push(j-2,j-1,j,j-1,j+1,j)}
let g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(v,3));g.setIndex(idx);g.computeVertexNormals();add(g,0,0,0)
return line}
let bridge=path(L.main,2.4);path(L.side,1.45)
for(let [x,z,a] of [...L.terraces,L.gazebo,L.court,[0,0,15.25]]){let h=x<-30?2.2:0;disc(x,h,z,a,a-.5,1);disc(x,h-1,z,a-.55,.8,a*.78,15)}
disc(-35.5,5.7,-8,2.3,2.5,3.5);disc(-35.5,7.9,-8,.1,3,2.2)
disc(0,1.35,0,10,12,1.35)
for(let [y,a,b,h] of [[5.9,8,8,4.55],[7,6,10,1.1],[10,6.5,6.5,3.7],[11.8,4.5,8.6,1.8],[14,4.8,4.8,3],[15.1,3.8,6.5,1.1],[17.4,1,4.25,2.3],[19.15,.05,.75,1.75]])disc(0,y,0,a,b,h)
for(let k of [-1,1]){for(let [x,z] of [[8.6,6],[15,5.4],[17,2.6]])disc(k*x,5.55,z,.32,.44,6.5)
for(let pts of [[[8.6,5.55,6],[9.2,10,5],[14,14,2],[21,16.8,-.5],[25,16.8,-1.85],[24,13,-1],[21,9,1],[17,7.6,2],[13,7.7,4]],[[8.6,5.55,6],[10.6,8.5,6.6],[14.5,8.3,6.8],[15,6,5.5],[14,5.7,5.8],[11,6.6,5.7]]]){
let g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(pts.map(([x,y,z])=>[k*x,y,z-k*2.5*(x-8.6)/16.4]).flat(),3));g.setIndex(pts.slice(2).flatMap((_,i)=>[0,i+1,i+2]));g.computeVertexNormals();add(g,0,0,0,0xe1e1ee)}}
window.pose=(p=L.home.position,t=L.home.target,f=L.home.fov,n=L.home.near,far=L.home.far)=>{c.position.fromArray(p);c.lookAt(...t);Object.assign(c,{fov:f,near:n,far,aspect:1254/706});c.updateProjectionMatrix();r.render(s,c)}
pose();window.route=()=>{for(let i=0;i<50;i++){let p=bridge.getPoint(i/49);pose([p.x,1.65,p.z],[0,3,8],66)}return bridge.getLength()}

