
import {bake} from "./wire.mjs";
import {build} from "esbuild";
import {readFileSync} from "node:fs";

await build({entryPoints:["src/app.js"],bundle:true,minify:true,legalComments:"inline",outfile:"hangar.js"});

// Classic scripts work on file:// as well as HTTP. Keep the renderer out of the kit payloads.
for(const id of ["lifter","scout","assault","gunship"]){
  if(process.argv.length>2&&!process.argv.slice(2).includes(id))continue;
  const kit="kits/"+id;
  const catalog=JSON.parse(readFileSync(kit+"/manifest.json"));
  const assets=[...catalog.parts,...catalog.trims];
  await bake(kit,assets);
  if(id==="lifter")assets.push({id:"Corvid",asset:"Corvid.png"},{id:"Vanta",asset:"Vanta.png"});
  const imports=assets.map((p,i)=>'import p'+i+' from "./'+kit+'/'+p.asset+'";').join("\n");
  const entries=assets.map((p,i)=>JSON.stringify(p.id)+":p"+i).join(",");
  await build({
    stdin:{
      contents:imports+"\ndocument.currentScript.payload={catalog:"+JSON.stringify(catalog)+",assets:{"+entries+"}};",
      resolveDir:process.cwd()
    },
    bundle:true,minify:true,loader:{".glb":"binary",".png":"dataurl"},outfile:kit+"/hangar.js"
  });
}
