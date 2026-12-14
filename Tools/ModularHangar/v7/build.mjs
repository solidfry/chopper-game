import './theme.mjs';
import {build} from "esbuild";
import {readFileSync} from "node:fs";

await build({entryPoints:["src/app.js"],bundle:true,minify:true,legalComments:"inline",outfile:"hangar.js"});

// Classic scripts work on file:// as well as HTTP. Keep the renderer out of the kit payloads.
for(const id of process.argv.length>2 ? process.argv.slice(2) : ["scout","gunship","assault","lifter"]){
  const kit="kits/"+id;
  const catalog=JSON.parse(readFileSync(kit+"/manifest.json"));
  const assets=[...catalog.parts,...catalog.trims];
  const imports=assets.map((p,i)=>'import p'+i+' from "./'+kit+'/'+p.asset+'";').join("\n");
  const entries=assets.map((p,i)=>JSON.stringify(p.id)+":p"+i).join(",");
  await build({
    stdin:{
      contents:imports+"\ndocument.currentScript.payload={catalog:"+JSON.stringify(catalog)+",assets:{"+entries+"}};",
      resolveDir:process.cwd()
    },
    bundle:true,minify:true,loader:{".glb":"binary"},outfile:kit+"/hangar.js"
  });
}
