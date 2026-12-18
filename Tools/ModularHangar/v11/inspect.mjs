import {chromium} from "playwright-core";
import {writeFileSync} from "node:fs";
import assert from "node:assert/strict";

import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage({viewport:{width:1760,height:980}});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error"){errors.push(m.text());console.error(m.text().slice(0,600))}});
  for(const id of process.argv.slice(2).length?process.argv.slice(2):["gunship","assault","lifter","scout"]){
    await page.goto(new URL("./index.html?class="+id,import.meta.url).href);
    await page.waitForSelector(".slot");
    await page.addStyleTag({content:"#viewport{position:fixed!important;inset:0!important;width:1700px!important;height:910px!important;pointer-events:none!important}"});
    for(const i of id==="scout"?[3]:[3,2]){
      const option=page.locator('[aria-label="Build preset"] optgroup[label=Factory] option').nth(i);
      await page.selectOption('[aria-label="Build preset"]',await option.getAttribute("value"));
      const name=await option.textContent();
      const wing=i===2&&id!=="lifter";
      const view=wing?"Top":"Side";
      await page.click('[data-view="'+view+'"]');
      const zoom=wing?4:id==="lifter"?0:1;
      for(let j=0;j<zoom;j++)await page.click("#plus");
      const img=await page.locator("#viewport canvas").evaluate(async(el,wing)=>{
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
        const c=document.createElement("canvas");
        c.width=1440;c.height=wing?452:626;
        const x=(el.width-c.width)*.5;
        const y=wing?el.height-c.height:Math.round((el.height-c.height)*.46);
        c.getContext("2d").drawImage(el,x,y,c.width,c.height,0,0,c.width,c.height);
        return c.toDataURL();
      },wing);
      assert.deepEqual(errors,[]);
      const jpg=await page.evaluate(async data=>{
        const im=new Image();im.src=data;await im.decode();
        const c=document.createElement("canvas");c.width=im.width;c.height=im.height;
        const ctx=c.getContext("2d");ctx.fillStyle="#152023";ctx.fillRect(0,0,c.width,c.height);
        ctx.drawImage(im,0,0);
        return c.toDataURL("image/jpeg",.96);
      },img);
      writeFileSync(new URL(name.toLowerCase()+".jpg",import.meta.url),Buffer.from(jpg.split(",")[1],"base64"));
      console.log("Checked",name,view);
    }
  }
}finally{await browser.close()}
