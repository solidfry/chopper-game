import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {project} from "./project.mjs";

const file=name=>readFileSync(new URL(name,import.meta.url));
const json=name=>JSON.parse(file(name));
const plates=json("plates.json"), styles=json("surfaces.json");
const loader=new GLTFLoader();
async function load(path){
  const bytes=file(path);
  const {scene}=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
  return scene;
}
let indexed=0,expanded=0,source=0;
for(const cls of ["scout","gunship","assault","lifter"]){
  const folder="../v11/kits/"+cls+"/";
  const kit=json(folder+"manifest.json");
  for(const part of kit.parts){
    if(!plates[part.id])continue;
    const mount=kit.slots.find(s=>s.id===part.slot).mountGltf;
    const paths=[folder+part.asset];
    if(["harrow","harrowcab"].includes(part.id))paths.push("joined/"+part.id+".glb");
    for(const path of paths){
      const scene=await load(path);
      scene.traverse(o=>{
        if(!o.isMesh||o.material.userData.forge)return;
        const spec=plates[part.id][o.material.name];
        if(!spec)return;
        const [key,,faces,bits]=spec;
        const g=o.geometry;
        const uv=project(g,mount,styles[key],faces,bits);
        assert.equal(uv.index.count,g.index.count);
        if(path===paths[0]){
          indexed+=uv.attributes.position.count;
          expanded+=g.index.count;
          source+=g.attributes.position.count;
        }
        for(const [name,attr] of Object.entries(g.attributes)){
          const revised=uv.attributes[name];
          for(let i=0;i<g.index.count;i++){
            const a=g.index.array[i]*attr.itemSize,b=uv.index.array[i]*attr.itemSize;
            for(let j=0;j<attr.itemSize;j++)assert.equal(attr.array[a+j],revised.array[b+j]);
          }
        }
        assert(uv.attributes.uv1.array.every(Number.isFinite));
      });
    }
  }
}
assert(indexed<expanded);
console.log({source,indexed,expanded});
