import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";
import {tune,badges,stencils,hasScreen,screenPitch} from "./src/settings.mjs";
import {marks} from "../v10.4/src/surface.js";

const read=path=>readFileSync(new URL(path,import.meta.url));
const profile=JSON.parse(read("profile.json"));
const rims=JSON.parse(read("rims/index.json"));
const roles=new Set([...profile.metals,...profile.painted,...profile.protected]);
const digest=data=>createHash("sha256").update(data).digest("hex");
const output={};
const stats={parts:0,trims:0,primitives:0,forge:0,edge:0};
for(const id of ["scout","gunship","assault","lifter"]){
  const folder="kits/"+id+"/";
  const kit=JSON.parse(read(folder+"manifest.json"));
  const files=output[id]={};
  for(const part of [...kit.parts,...kit.trims]){
    assert(!files[part.id]);
    stats[part.host?"trims":"parts"]++;
    const buf=read(folder+part.asset);
    const doc=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)));
    assert.equal(doc.nodes[0].extras.partId,part.id);
    assert.equal(doc.meshes.length,1);
    const recipe=profile.slots[part.slot];
    assert(profile.materials[recipe]);
    const primitives=doc.meshes[0].primitives.map(primitive=>{
      stats.primitives++;
      const mat=doc.materials[primitive.material];
      const name=mat.name, forge=!!mat.extras?.forge;
      assert(roles.has(name),name);
      const {metallicFactor:metalness,roughnessFactor:roughness}=mat.pbrMetallicRoughness;
      const props={name,metalness,roughness};
      tune(props,part,kit);
      if(forge){
        assert(id==="lifter"&&part.brand==="Corvid"&&["rotor","boost","wings"].includes(part.slot));
        stats.forge++;
      }
      const attributes=primitive.attributes;
      for(const attr of ["POSITION","TEXCOORD_0","NORMAL","COLOR_0"])assert(attr in attributes);
      if("_EDGE" in attributes)stats.edge++;
      return {...props,atlas:forge?part.brand:null,edge:"_EDGE" in attributes};
    });
    const record=files[part.id]={recipe,sha256:digest(buf),primitives};
    if(part.slot==="cab"&&part.materials.includes("glass")){
      assert.equal(rims[part.id].source,record.sha256);
      record.rim=part.id+".png";
    }
    // The rescue stencil is shared by all cockpit families in the viewer.
    if(part.brand==="Corvid"||part.slot==="cab"){
      const placement=stencils[part.id]??marks[part.sourceId??part.id];
      if(placement){
        record.stencil={placement,mask:part.slot+".png"};
        if(badges[part.id])record.stencil.badge=badges[part.id];
      }
      if(hasScreen(part))record.screenPitch=screenPitch;
    }
  }
}
assert.equal(stats.parts,140);
assert.equal(stats.trims,32);
console.log(stats);
writeFileSync(new URL("bindings.json",import.meta.url),JSON.stringify(output)+"\n");
