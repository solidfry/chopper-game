import {chromium} from "playwright-core";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text().slice(0,250))});
  await page.goto(new URL("index.html?class=gunship#harrow",process.argv[2]||import.meta.url).href);
  const active=page.locator("[data-preset][aria-pressed=true]");
  await active.waitFor();
  assert.equal(await active.textContent(),"Harrow");
  for(const width of [1440,1024,901,390,320]){
    await page.setViewportSize({width,height:844});
    const stage=page.locator("#stage");
    await stage.screenshot({path:join(tmpdir(),"stage-"+width+".jpg")});
    assert(await page.evaluate(()=>{
      const stage=document.querySelector("#stage").getBoundingClientRect();
      const heading=document.querySelector(".heading").getBoundingClientRect();
      return [...document.querySelectorAll(".rv-bar > *")].every(e=>{
        const r=e.getBoundingClientRect();
        return r.left>=stage.left&&r.right<=stage.right&&r.top>=heading.bottom;
      });
    }),"Stage overlap at "+width);
  }
  await page.setViewportSize({width:1440,height:900});
  for(const cls of ["gunship","scout","assault","lifter"]){
    await page.click("#tab-"+cls);
    await page.waitForSelector("#tab-"+cls+"[aria-selected=true]");
    const kit=JSON.parse(readFileSync(new URL("../v11/kits/"+cls+"/catalog.json",import.meta.url)));
    assert.equal(await page.locator("[data-preset]").count(),kit.presets.length);
    await page.click('[data-view="Side"]');
    for(const [i,p] of kit.presets.entries()){
      await page.focus('[data-preset="'+i+'"]');
      await page.keyboard.press("Enter");
      assert.equal(await active.textContent(),p.name);
      assert.deepEqual(await page.locator(".slot strong").allTextContents(),
        kit.slots.map(s=>s.parts.find(opt=>opt.id===p.build[s.id]).name));
      assert.equal(await page.locator("#views .current").textContent(),"Side");
    }
    await page.locator(".slot").nth(1).click();
    await page.locator(".option").nth(0).click();
    assert.equal(await active.count(),0);
    console.log(cls,kit.presets.length,"presets checked");
  }
  assert.deepEqual(errors,[]);
}finally{await browser.close()}
