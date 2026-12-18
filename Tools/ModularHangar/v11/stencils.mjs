// Refresh the Blender and interchange masks from the same canvas code used in the viewer.
import {build} from "esbuild";
import {chromium} from "playwright-core";
import {mkdirSync,writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
const root=fileURLToPath(new URL(".",import.meta.url));
const module=await build({stdin:{resolveDir:root,contents:`
  import {maskFor} from "../v10.4/src/surface.js";
  window.mask=slot=>maskFor({slot,brand:"Corvid",id:slot}).image.toDataURL();
`},write:false,bundle:true});
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage();
  await page.addScriptTag({content:module.outputFiles[0].text});
  const masks=await page.evaluate(()=>{
    const result={};
    for(const slot of ["cab","core","wings"])result[slot]=window.mask(slot);
    // One pitch horizontally and two staggered rows vertically. UV zero is bottom left.
    const c=document.createElement("canvas");
    c.width=128;c.height=222;
    const g=c.getContext("2d");
    g.fillStyle="white";g.fillRect(0,0,c.width,c.height);
    g.fillStyle="black";
    for(const [u,v] of [[.5,.25],[0,.75],[1,.75]]){
      g.beginPath();g.arc(u*c.width,(1-v)*c.height,.33*c.width,0,Math.PI*2);g.fill();
    }
    result.screen=c.toDataURL();
    return result;
  });
  mkdirSync(root+"stencils",{recursive:true});
  const hashes={};
  for(const [name,url] of Object.entries(masks)){
    const data=Buffer.from(url.split(",")[1],"base64");
    writeFileSync(root+"stencils/"+name+".png",data);
    hashes[name+".png"]=createHash("sha256").update(data).digest("hex");
  }
  writeFileSync(root+"stencils/masks.json",JSON.stringify(hashes,null,2)+"\n");
}finally{await browser.close()}
