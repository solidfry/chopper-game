import {build} from "esbuild";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
process.chdir(fileURLToPath(new URL(".",import.meta.url)));

const profile=JSON.parse(readFileSync("profile.json"));
const rims=JSON.parse(readFileSync("rims/index.json"));
const atlases={};
for(const [file,digest] of Object.entries(profile.sha256)){
  const bytes=readFileSync("textures/"+file);
  if(createHash("sha256").update(bytes).digest("hex")!==digest)throw Error("Stale texture "+file);
  if(file!=="wear.png")atlases[file.slice(0,-4)]="data:image/png;base64,"+bytes.toString("base64");
}
// Classic scripts keep the viewer usable offline. Load the 2K maps only with M4.
writeFileSync("lifter.js","document.currentScript.maps="+JSON.stringify(atlases)+";\n");
await build({entryPoints:["src/app.js"],bundle:true,minify:true,legalComments:"inline",
  loader:{".png":"dataurl"},outfile:"hangar.js"});

import {mkdirSync,copyFileSync} from "node:fs";
import {bake} from "../v10.4/wire.mjs";

// Stage the exact authoring and export kit. Offline builds reuse the existing
// V10.4 geometry payloads and replace just the revised mesh and wire streams.
for(const id of ["scout","gunship","assault","lifter"]){
  const base="../v10.4/kits/"+id+"/", dest="kits/"+id+"/";
  const delta=JSON.parse(readFileSync("parts/"+id+".json"));
  const catalog=JSON.parse(readFileSync(base+"manifest.json"));
  catalog.validation=delta.validation;
  catalog.slots[1]=delta.cab;
  catalog.presets=delta.presets;
  catalog.parts=catalog.parts.map(p=>delta.parts[p.id]??p);
  catalog.parts.push(...Object.values(delta.parts).filter(p=>p.sourceId));
  mkdirSync(dest+"parts",{recursive:true});
  writeFileSync(dest+"manifest.json",JSON.stringify(catalog,null,2));
  const {factoryColors,parts,trims,validation,...spec}=catalog;
  writeFileSync(dest+"catalog.json",JSON.stringify(spec,null,2));
  const all=[...catalog.parts,...catalog.trims];
  for(const part of all)copyFileSync((delta.parts[part.id]?"":base)+part.asset,dest+part.asset);
  await bake(dest,all);
  const imports=[],assets=[],wire=[];
  const gaskets={};
  for(const [i,part] of Object.values(delta.parts).entries()){
    const key=JSON.stringify(part.id);
    if(part.slot==="cab"&&part.materials.includes("glass")){
      const {source,sha256,...uv}=rims[part.id];
      const image=readFileSync("rims/"+part.id+".png");
      for(const [bytes,hash] of [[image,sha256],[readFileSync(part.asset),source]])
        if(createHash("sha256").update(bytes).digest("hex")!==hash)throw Error("Rebake rims.py for "+key);
      gaskets[part.id]={...uv,url:"data:image/png;base64,"+image.toString("base64")};
    }
    imports.push('import p'+i+' from "./'+part.asset+'";import w'+i+' from "./'+dest+'wire/'+part.id+'.bin";');
    assets.push(key+':p'+i);
    wire.push(key+':w'+i);
  }
  await build({stdin:{contents:imports.join("\n")+"\ndocument.currentScript.payload={catalog:"+
    JSON.stringify(catalog)+",assets:{rims:"+JSON.stringify(gaskets)+","+assets+"},wire:{"+wire+"}};",resolveDir:process.cwd()},
    bundle:true,minify:true,loader:{".glb":"binary",".bin":"binary"},outfile:"parts/"+id+".js"});
}
await import("./bindings.mjs");
