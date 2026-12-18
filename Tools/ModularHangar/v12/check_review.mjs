import {chromium} from "playwright-core";
import assert from "node:assert/strict";

const url=new URL("review.html",process.argv[2]||import.meta.url);
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage();
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("response",r=>{if(r.status()>=400)errors.push(r.url())});
  await page.goto(url.href);
  for(const width of [375,1280]){
    await page.setViewportSize({width,height:835});
    for(const angle of ["armour","mount","armour"]){
      await page.focus("#btn-"+angle);
      await page.keyboard.press("Enter");
      assert.equal(await page.locator(".toggle button[aria-pressed=true]").getAttribute("id"),"btn-"+angle);
      const images=await page.locator("img:visible").evaluateAll(elements=>Promise.all(elements.map(async img=>{
        await img.decode();
        return [img.src.split("/").pop(),img.naturalWidth,img.naturalHeight];
      })));
      assert.deepEqual(images,["kit02","v11","v12"].map(v=>[v+"-"+angle+".jpg",1152,648]));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
  }
  await page.click(".back");
  await page.waitForFunction(()=>document.querySelector("#title")?.textContent==="Gunship");
  await page.waitForSelector("#viewport canvas");
  assert.deepEqual(errors,[]);
  console.log("Two camera positions, three builds, narrow and desktop controls, Gunship link OK");
}finally{await browser.close()}
