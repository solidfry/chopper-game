// Read-only snapshot of the four named display presets and unmodified game fonts.
import {readFileSync,writeFileSync,copyFileSync} from "node:fs";
const assets="../../../Assets/";
const theme=readFileSync(assets+"Chopper/UI/Theme/TerminalColours.uss","utf8");
let css="/* Built by theme.mjs. See KARNIVORE-LICENSE.txt and KODE-OFL.txt. */\n";
for(const [name,weight,file] of [
  ["Karnivore",400,"Karnivore/KARNIVOL"],
  ["Karnivore",700,"Karnivore/KARNIVOB"],
  ["Kode Mono",400,"KodeMono/KodeMono-Regular"]
]){
  const data=readFileSync(assets+"Fonts/"+file+".ttf").toString("base64");
  css+='@font-face{font-family:"'+name+'";font-weight:'+weight+';src:url(data:font/ttf;base64,'+data+') format("truetype")}\n';
}
copyFileSync(assets+"Fonts/Karnivore/LICENSE.txt","KARNIVORE-LICENSE.txt");
copyFileSync(assets+"Fonts/KodeMono/OFL.txt","KODE-OFL.txt");
for(const id of ["green","amber","violet","white"]){
  const section=theme.split(".terminal--"+id+" {")[1].split("}")[0];
  const token=name=>section.split("--chopper-"+name+":")[1].split(";")[0].trim();
  const vars={accent:"green",deep:"deep",panel:"green-dark",text:"text",line:"green-25",dim:"green-dim",faint:"green-08"};
  css+=(id==="green"?":root":":root[data-terminal="+id+"]")+"{\n";
  for(const [name,key] of Object.entries(vars))css+="  --"+name+": "+token(key)+";\n";
  css+="  --muted: color-mix(in srgb,var(--text) 72%,var(--panel));\n}\n";
}
writeFileSync("display.css",css);
