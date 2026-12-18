import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {MeshoptDecoder as D} from 'meshoptimizer'
import data from './model.json'
const $=id=>document.getElementById(id), V=T.Vector3, box=$('stage')
const soma=[937216,732736,961240], voxel=[4,4,40], signs=[1,-1,-1]
const world=p=>new V(...p.map((x,i)=>(x-soma[i])*signs[i]/1000))
const toVoxel=p=>p.toArray().map((x,i)=>+((soma[i]+x*1000*signs[i])/voxel[i]).toFixed(2))
const names=['','Soma','Axon','Dendrite'],colors=['','#ffd269','#41e1b0','#74aaff']
const desc=['','The cell body contains the nucleus and integrates incoming signals. Follow the branches outward to see how they connect.','The axon carries electrical signals away from the cell body. Its thin branches can extend far beyond the dendrites.','Dendrites receive inputs from other cells. Look for smaller branches extending from a thicker trunk.']
function link(p){
 const dimensions={x:[4e-9,'m'],y:[4e-9,'m'],z:[4e-8,'m']}
 const state={dimensions,position:p,crossSectionScale:1,projectionScale:30000,
 projectionOrientation:[.13067777454853058,-.33999893069267273,.14291979372501373,.9202706217765808],
 layers:[{type:'image',source:'precomputed://https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/minnie65/em',name:'EM'},
 {type:'segmentation',source:{url:'graphene://middleauth+https://minnie.microns-daf.com/segmentation/table/minnie65_public',subsources:{default:true,graph:true,bounds:true,mesh:true},enableDefaultSubsources:false},segments:['864691135699487522'],name:'neuron'},
 {type:'annotation',source:{url:'local://annotations',transform:{outputDimensions:dimensions}},annotationColor:'#ffa500',annotations:[{type:'point',id:'0',point:p}],name:'marks'}],
 selectedLayer:{visible:true,layer:'neuron'},layout:'xy-3d'}
 return 'https://spelunker.cave-explorer.org/#!'+encodeURIComponent(JSON.stringify(state))
}
async function start(){
 await D.ready
 const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
 const raw=new Int16Array(data.n*4),idx=new Uint32Array(data.count),label=bytes(data.labels)
 D.decodeVertexBuffer(new Uint8Array(raw.buffer),data.n,8,bytes(data.v))
 D.decodeIndexBuffer(new Uint8Array(idx.buffer),data.count,4,bytes(data.f))
 const pos=new Float32Array(data.n*3),rgb=new Float32Array(pos.length),palette=colors.map(x=>new T.Color(x||'white'))
 for(let i=0;i<data.n;i++){
  for(let j=0;j<3;j++)pos[i*3+j]=raw[i*4+j]*.024*signs[j]
  palette[label[i]].toArray(rgb,3*i)
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.BufferAttribute(pos,3))
 geo.setAttribute('color',new T.BufferAttribute(rgb,3))
 geo.setIndex(new T.BufferAttribute(idx,1));geo.computeVertexNormals();geo.computeBoundingBox()
 const mesh=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.68}))
 const scene=new T.Scene(),light=new T.DirectionalLight(0xffffff,2)
 light.position.set(3,5,6);scene.add(mesh,light,new T.HemisphereLight(0xffffff,0x98afde,1.65))
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true}),canvas=renderer.domElement
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));box.append(canvas)
 const cam=new T.PerspectiveCamera(40,1,.01,20000),orbit=new OrbitControls(cam,canvas)
 orbit.minDistance=.2;orbit.maxDistance=3000
 let selected=new V(),down
 const sk=data.skeleton.map(([x,y,z,c])=>({point:new V(x,-y,-z).multiplyScalar(.001),c}))
 function draw(){
  const w=box.clientWidth,h=box.clientHeight
  renderer.render(scene,cam)
  const p=selected.clone().project(cam),pin=$('pin'),x=(p.x+1)*w/2
  pin.hidden=Math.max(Math.abs(p.x),Math.abs(p.y),Math.abs(p.z))>1
  pin.style.left=x+'px';pin.style.top=(1-p.y)*h/2+'px'
  pin.firstChild.style.left=x>w-120?'-90px':'20px'
  const step=2*orbit.getDistance()*Math.tan(Math.PI/9)/h
  const unit=[.01,.02,.05,.1,.2,.5,1,2,5,10,20,50,100,200,500,1000].filter(x=>x<=step*115).pop()||.01
  $('scale').style.width=unit/step+'px';$('scale').textContent=unit+' µm'
 }
 function resize(){
  cam.aspect=box.clientWidth/box.clientHeight;cam.updateProjectionMatrix()
  renderer.setSize(box.clientWidth,box.clientHeight);draw()
 }
 function focus(p,d){
  orbit.target.copy(p);cam.position.copy(p).add(new V(.22,.12,1).normalize().multiplyScalar(d))
  orbit.update();draw()
 }
 function select(p,source){
  selected=p.clone()
  let best=Infinity,k
  for(const s of sk){let d=p.distanceTo(s.point);if(d<best){best=d;k=s.c}}
  $('source').textContent=source;$('part').textContent=names[k];$('part').style.color=colors[k]
  $('pin').firstChild.textContent=names[k];$('why').textContent=desc[k]
  $('dist').textContent=best.toFixed(2)+' µm to nearest skeleton point · '+p.length().toFixed(1)+' µm from soma center'
  const xyz=toVoxel(p);$('xyz').textContent=xyz.join('  ·  ');$('open').href=link(xyz)
  $('message').textContent='';draw()
 }
 function landmark(k,distance,range){
  const item=sk.filter(s=>s.c===k).sort((a,b)=>Math.abs(a.point.length()-distance)-Math.abs(b.point.length()-distance))[0]
  select(item.point,'SKELETON LANDMARK');focus(item.point,range)
 }
 $('soma').onclick=()=>landmark(1,0,65)
 $('axon').onclick=()=>landmark(2,120,25)
 $('den').onclick=()=>landmark(3,38,35)
 $('mark').onclick=()=>{const p=world([933768,796920,947560]);select(p,'YOUR ORIGINAL ANNOTATION');focus(p,16)}
 $('all').onclick=()=>focus(geo.boundingBox.getCenter(new V()),Math.max(840,670/cam.aspect))
 $('wire').onchange=()=>{mesh.material.wireframe=$('wire').checked;draw()}
 canvas.addEventListener('pointerdown',e=>{down=e.button===0?[e.clientX,e.clientY]:null})
 canvas.addEventListener('click',e=>{
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
  const r=canvas.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),cam)
  const hit=ray.intersectObject(mesh)[0]
  if(hit)select(hit.point,'SELECTED SURFACE POINT')
  else $('message').textContent='No surface here. Zoom in and click a colored branch.'
 })
 orbit.addEventListener('change',draw);new ResizeObserver(resize).observe(box);resize();$('soma').click()
}
start().catch(e=>{$('message').textContent='Unable to load 3D. Open in a WebGL 2 browser. '+e.message})
