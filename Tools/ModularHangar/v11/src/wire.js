import * as T from "three";
import {readBundle} from "./kits.js";

const cache=new WeakMap();
const edge=new T.LineBasicMaterial({color:0x74e8c8,toneMapped:false,transparent:true,opacity:.77});
const selected=new T.LineBasicMaterial({color:0xffb33f,toneMapped:false});
// Display-only rim lighting keeps rounded canopies readable while the baked
// segment data continues to match the game's crease and boundary rules.
const surface=new T.ShaderMaterial({
  vertexShader:`
  varying vec3 face;
  void main(){
    face=normalMatrix*normal;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
  }`,
  fragmentShader:`
  varying vec3 face;
  void main(){
    vec3 n=normalize(face);
    float rim=pow(1.-abs(n.z),3.7);
    float facing=clamp(dot(n,normalize(vec3(-.47,.78,.36))),0.,1.);
    vec3 base=vec3(.003,.014,.018)+vec3(.004,.048,.048)*facing;
    gl_FragColor=vec4(base+vec3(.046,.40,.31)*rim,1.);
    #include <colorspace_fragment>
  }`
});
export function loadWires(catalog,models){
  if(cache.has(models))return cache.get(models);
  const ready=readBundle(catalog.classId,"wire").then(files=>{
    const geometries=new Map();
    function attach(node,record){
      if(!geometries.has(record.id)){
        const bytes=files[record.id];
        const geo=new T.BufferGeometry();
        geo.setAttribute("position",new T.BufferAttribute(new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4),3));
        geometries.set(record.id,geo);
      }
      const lines=new T.LineSegments(geometries.get(record.id),edge);
      const host=models[record.id];
      if(host?.joinWire){
        const joined=new T.BufferGeometry();
        const bytes=host.joinWire;
        joined.setAttribute("position",new T.BufferAttribute(new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4),3));
        host.updateWire=on=>{lines.geometry=on?joined:geometries.get(record.id)};
        host.updateWire(host.joined);
      }
      lines.name="wire/"+record.id;
      lines.layers.set(1);
      lines.userData.slot=record.slot;
      node.add(lines);
    }
    for(const part of catalog.parts){
      for(const body of models[part.id].children){
        for(const trim of catalog.trims.filter(t=>t.host===part.id)){
          attach(body.children.find(c=>c.userData.trimChoice===trim.style),trim);
        }
        attach(body,part);
      }
    }
  }).catch(err=>{cache.delete(models);throw err});
  cache.set(models,ready);
  return ready;
}
export function renderWire(renderer,scene,camera,craft,slot){
  // Keep solid depth between passes so hidden hardware stays behind the skin.
  craft.traverseVisible(o=>{
    if(o.isLineSegments)o.material=o.userData.slot===slot?selected:edge;
  });
  const saved=[renderer.autoClear,scene.overrideMaterial,camera.layers.mask];
  try{
    scene.overrideMaterial=surface;
    renderer.render(scene,camera);
    renderer.autoClear=false;
    scene.overrideMaterial=null;
    camera.layers.set(1);
    renderer.render(scene,camera);
  }finally{
    [renderer.autoClear,scene.overrideMaterial,camera.layers.mask]=saved;
  }
}
