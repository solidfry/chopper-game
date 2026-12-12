import './theme.mjs';
import {build} from "esbuild";
import {readFileSync} from "node:fs";
const catalog = JSON.parse(readFileSync("../v5/manifest.json"));
const assets = [...catalog.parts,...catalog.trims];
await build({
  entryPoints:["src/app.js"],bundle:true,minify:true,legalComments:"inline",outfile:"hangar.js",
  loader:{".glb":"binary"},
  plugins:[{name:"kit",setup(b){
    b.onResolve({filter:/^kit:assets$/},()=>({path:"assets",namespace:"kit"}));
    b.onLoad({filter:/.*/,namespace:"kit"},()=>({
      contents:assets.map((p,i)=>'import p'+i+' from "../v5/'+p.asset+'";').join("\n")+
        "export default {"+assets.map((p,i)=>JSON.stringify(p.id)+":p"+i).join(",")+"}",
      resolveDir:process.cwd()
    }));
  }}]
});
