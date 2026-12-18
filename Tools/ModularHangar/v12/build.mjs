import {build} from "esbuild";
import {bake} from "../v10.4/wire.mjs";
import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {fileURLToPath} from "node:url";
process.chdir(fileURLToPath(new URL(".",import.meta.url)));
const maps={};
const fit=JSON.parse(readFileSync("joined/fit.json"));
for(const [key,record] of Object.entries(fit)){
  for(const [folder,hash] of [["joined",record.sha256],["../v11/kits/gunship/parts",record.source]]){
    if(createHash("sha256").update(readFileSync(folder+"/"+key+".glb")).digest("hex")!==hash)
      throw Error("Rebuild Harrow with harrow.py");
  }
}
await bake("joined",[{id:"harrow",asset:"harrow.glb",slot:"core"},{id:"harrowcab",asset:"harrowcab.glb",slot:"cab"}]);
for(const [name,spec] of Object.entries(JSON.parse(readFileSync("surfaces.json")))){
  const bytes=readFileSync("textures/"+name+".png");
  if(createHash("sha256").update(bytes).digest("hex")!==spec.sha256)throw Error("Rebake "+name);
  maps[name]="data:image/png;base64,"+bytes.toString("base64");
}
writeFileSync("tiles.json",JSON.stringify(maps));
writeFileSync("index.html",readFileSync("../v11/index.html","utf8").replace("review 11","review 12"));
await build({stdin:{contents:'import "./relief.js"; import "../v11/src/app.js";',resolveDir:process.cwd()},
  plugins:[{name:"stage-presets",setup(ctx){
    ctx.onResolve({filter:/v10\.4\/src\/review\.js$/},()=>({path:fileURLToPath(new URL("presets.js",import.meta.url))}));
  }}],
  bundle:true,minify:true,legalComments:"inline",loader:{".png":"dataurl",".glb":"binary",".bin":"binary"},outfile:"hangar.js"});
