import {build} from "esbuild";
import {readFileSync} from "node:fs";
const catalog = JSON.parse(readFileSync("manifest.json"));
await build({
  entryPoints:["src/app.js"],bundle:true,minify:true,legalComments:"inline",outfile:"hangar.js",
  loader:{".glb":"binary"},
  plugins:[{name:"kit",setup(b){
    b.onResolve({filter:/^kit:assets$/},()=>({path:"assets",namespace:"kit"}));
    b.onLoad({filter:/.*/,namespace:"kit"},()=>({
      contents:catalog.parts.map((p,i)=>'import p'+i+' from "./'+p.asset+'";').join("\n")+
        "export default {"+catalog.parts.map((p,i)=>JSON.stringify(p.id)+":p"+i).join(",")+"}",
      resolveDir:process.cwd()
    }));
  }}]
});
