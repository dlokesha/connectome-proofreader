import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import data from './data.json'
import {MeshoptDecoder as decoder} from 'meshoptimizer'
import packed from './surface.json'
const $=id=>document.getElementById(id), box=$('stage'), scene=new T.Scene(), renderer=new T.WebGLRenderer({antialias:true,alpha:true})
box.append(renderer.domElement)
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
const V=T.Vector3, up=new V(0,1,0), mat=new T.Matrix4(), group=new T.Group()
scene.add(group,new T.HemisphereLight(0xffffff,0x94b6dd,1.7))
const light=new T.DirectionalLight(0xfff7df,2.2);light.position.set(3,5,6);scene.add(light)
let camera,control,span,markers=[],links=[],scale
function draw(){
 if(surface?.visible && control && $('choice').value==='0'){
  const extent=camera.isOrthographicCamera?span/camera.zoom:camera.position.distanceTo(control.target)*Math.tan(Math.PI/9)
  const size=Math.min(3.7,Math.max(.08,extent*.009))
  for(const marker of markers){
   const previous=marker.userData.radius||3.7
   if(size!==previous){
    const ratio=size/previous
    marker.geometry.scale(ratio,ratio,ratio)
    marker.userData.radius=size
   }
  }
 }
 renderer.render(scene,camera)
}
function resize(){
 let w=box.clientWidth,h=box.clientHeight,r=w/h
 renderer.setSize(w,h)
 if(camera.isPerspectiveCamera)camera.aspect=r
 else Object.assign(camera,{left:-span*r,right:span*r,top:span,bottom:-span})
 camera.updateProjectionMatrix();draw()
}
function view(reset=false){
 let target=reset?new V():control.target.clone(),dir=reset?new V(.23,.18,1).normalize():camera.position.clone().sub(target).normalize()
 let extent=reset?span:camera.isPerspectiveCamera?camera.position.distanceTo(target)*Math.tan(Math.PI/9):span/camera.zoom
 control?.dispose()
 camera=$('ortho').checked?new T.OrthographicCamera(-1,1,1,-1,.01,50000):new T.PerspectiveCamera(40,1,.01,50000)
 if(camera.isOrthographicCamera)camera.zoom=span/extent
 camera.position.copy(target).addScaledVector(dir,extent/Math.tan(Math.PI/9))
 control=new OrbitControls(camera,renderer.domElement);control.target.copy(target);control.addEventListener('change',draw);control.update();resize()
}
function mesh(geo,color,count){
 const m=new T.InstancedMesh(geo,new T.MeshStandardMaterial({color,roughness:.48}),count)
 group.add(m);return m
}
let surface
function decodeSurface(){
 const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
 const raw=new Int16Array(packed.n*4),idx=new Uint32Array(packed.count)
 decoder.decodeVertexBuffer(new Uint8Array(raw.buffer),packed.n,8,bytes(packed.v))
 decoder.decodeIndexBuffer(new Uint8Array(idx.buffer),packed.count,4,bytes(packed.f))
 const coords=new Float32Array(packed.n*3)
 for(let i=0;i<packed.n;i++)for(let j=0;j<3;j++)coords[i*3+j]=raw[i*4+j]*.024
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.BufferAttribute(coords,3))
 geo.setIndex(new T.BufferAttribute(idx,1));geo.computeVertexNormals()
 surface=new T.Mesh(geo,new T.MeshStandardMaterial({color:0x87cbe8,roughness:.58,side:T.DoubleSide}))
 surface.scale.set(1,-1,-1);scene.add(surface)
}
function focus(){
 control.target.copy(surface.position)
 camera.position.copy(control.target).add(new V(6,4,54))
 if(camera.isOrthographicCamera)camera.zoom=span/20
 camera.updateProjectionMatrix();control.update();draw()
}
function load(){
 group.children.forEach(m=>{m.dispose?.();m.geometry.dispose();m.material.dispose()});group.clear()
 const idx=+$('choice').value,d=data[idx],bounds=new T.Box3()
 for(const g of d.graphs)for(const v of g.v)bounds.expandByPoint(new V(...v))
 const origin=bounds.getCenter(new V()), size=bounds.getSize(new V())
 surface.position.set(-origin.x,origin.y,origin.z)
 $('mode').disabled=$('focus').disabled=!!idx
 const point=v=>new V(...v).sub(origin).multiply(new V(1,-1,-1))
 scale=idx?.14:1.12
 span=Math.max(size.y,size.z,size.x/Math.min(1.4,box.clientWidth/box.clientHeight))*.65
 links=d.graphs.map((g,i)=>{
 let m=mesh(new T.CylinderGeometry(1,1,1,idx?12:6),idx?[0x39c5c0,0xffb548][i]:0x95b6db,g.e.length)
 g.e.forEach(([a,b],j)=>{
 let x=point(g.v[a]),y=point(g.v[b]),delta=y.clone().sub(x)
 mat.compose(x.lerp(y,.5),new T.Quaternion().setFromUnitVectors(up,delta.clone().normalize()),new V(scale,delta.length()+scale*.55,scale));m.setMatrixAt(j,mat)
 });return m})
 markers=d.marks.map((pts,i)=>{
 let m=mesh(new T.SphereGeometry(1,14,10),idx?[0xffffff,0xff4988][i]:[0x2ae8c5,0xff905c][i],pts.length)
 pts.forEach((p,j)=>m.setMatrixAt(j,mat.makeTranslation(...point(p).toArray())))
 m.geometry.scale(...Array(3).fill(idx?(i?.27:.39):3.7))
 return m})
 if(idx){
 const ring=new T.Mesh(new T.TorusGeometry(.68,.075,8,48),new T.MeshBasicMaterial({color:0xff4988}))
 ring.position.copy(point(d.marks[1][0]));markers[1].add(ring)
 }
 $('intro').textContent=idx?'Pre-repair fragments · teal and amber · ring marks prediction':'Reconstructed surface · 997,782 triangles · 2,672 historical edits'
 $('one').textContent=idx?'Human repair':'Split errors · 1,375';$('two').textContent=idx?'Prediction':'Merge errors · 1,297'
 $('one').style.color=idx?'white':'#2ae8c5';$('two').style.color=idx?'#ff80ae':'#ff905c'
 $('note').textContent=idx?'Known pair from validation. Distances are measured in 3D. Marker sizes are illustrative.':'Mouse visual cortex · MICrONS v1300 · 864691135441799752'
 $('a').checked=$('b').checked=true;view(true);style()
}
function style(){
 const full=$('choice').value==='0'
 surface.visible=full && $('mode').value==='surface'
 surface.material.wireframe=$('wire').checked
 links.forEach(m=>m.visible=!surface.visible)
 if(full)$('intro').textContent=(surface.visible?'Reconstructed surface · 997,782 triangles':'Skeleton · 14,073 vertices')+' · 2,672 historical edits'
 markers[0].visible=$('a').checked;markers[1].visible=$('b').checked;links.forEach(m=>{m.material.wireframe=$('wire').checked});draw()}
data.forEach((d,i)=>$('choice').add(new Option(d.name,i)))
$('choice').onchange=load;$('ortho').onchange=()=>view();$('reset').onclick=()=>view(true)
for(let k of ['wire','a','b'])$(k).onchange=style
$('mode').onchange=style;$('focus').onclick=focus
decoder.ready.then(()=>{decodeSurface();load();new ResizeObserver(resize).observe(box);focus()})
