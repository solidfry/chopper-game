// Optional developer review sheet. Only this utility reads the original preview JPEGs.
import { chromium } from "playwright-core";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";

const reference = file => "data:image/jpeg;base64," + readFileSync(
  new URL("../../PartForge/previews/"+file,import.meta.url)).toString("base64");
const refs=[reference("WispV2/lance_hero.jpg"),reference("SwitchyardMkIII/thirdrail_mk3.jpg")];
const browser = await chromium.launch({channel:process.env.BROWSER_CHANNEL||"msedge",
  args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try {
  const page=await browser.newPage({viewport:{width:1490,height:900}});
  await page.goto(new URL("./index.html",import.meta.url).href);
  const shots=[];
  const capture=async (view,mode)=>{
    await page.selectOption('[aria-label="Review shading mode"]',mode);
    await page.click('[data-view="'+view+'"]');
    return page.locator("#viewport canvas").evaluate(async el=>{
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      return el.toDataURL();
    });
  };
  for(let n=0;n<3;n++){
    await page.selectOption('[aria-label="Build preset"]',n===0?"2":"3");
    if(n===2){
      for(const i of [1,2,3,4,6,7]){
        await page.locator(".slot").nth(i).click();
        await page.locator(".option").nth([2,4,7].includes(i)?2:0).click();
      }
    }
    const names=await page.locator(".slot strong").allTextContents();
    const orbit=await capture("Orbit","livery");
    const clay=await capture("Front","clay");
    const profile=await capture("Side","silhouette");
    assert.deepEqual(await page.locator(".slot strong").allTextContents(),names);
    assert.equal(new Set([orbit,clay,profile]).size,3);
    await page.click("#livery-open");
    await page.selectOption("[data-pattern]",["pinstripe","shard","rally"][n]);
    await page.selectOption("[data-trim]",["sport","utility","sport"][n]);
    await page.selectOption("[data-target]","cab");
    await page.selectOption("[data-finish]",n===1?"matte":"gloss");
    await page.click('[aria-label="'+["Arctic","Sand","Night"][n]+' paint scheme"]');
    await page.click("[data-close]");
    const custom=await capture("Orbit","livery");
    assert.notEqual(orbit===custom,true);
    shots.push({orbit,clay,profile,custom});
  }
  assert.equal(new Set(shots.map(s=>s.profile)).size,3);
  const sheet=await browser.newPage({viewport:{width:1716,height:920}});
  const titles=["Arcus  /  Swift","Switchyard  /  Hauler","Mixed  /  Third Rail core"];
  const cell=(src,label,cls="")=>'<section class="'+cls+'"><img src="'+src+'"><b>'+label+'</b></section>';
  await sheet.setContent(`<style>
    *{box-sizing:border-box}body{margin:0;background:#10151c;color:#eff4fb;font:18px Segoe UI, sans-serif;padding:30px 36px}
    header{font-size:30px;font-weight:650;display:flex;align-items:center;justify-content:space-between;margin-bottom:22px}
    span,b{font:600 15px Consolas,monospace;letter-spacing:1px;text-transform:uppercase;color:#ff8552}
    main{display:grid;gap:12px;grid-template-columns:repeat(3,1fr)}
    h3{margin:0 0 2px;font-size:21px}section{position:relative;overflow:hidden;height:310px;background:radial-gradient(#354453,#1b232d)}
    img{position:absolute;width:100%;height:100%;object-fit:cover}
    b{position:absolute;left:10px;bottom:8px;background:#10151ce8;color:#fff;padding:5px 8px;font-size:13px}
    .side{height:240px}.ref img{object-fit:contain}.ref{background:#171e28}
    footer{margin-top:18px;color:#b8c5d0}
  </style><header>Modular hangar &nbsp; / &nbsp; M2 <span>05 &nbsp; &nbsp; Skids and flight hardware</span></header>
  <main>${titles.map(t=>'<h3>'+t+'</h3>').join("")}
  ${refs.map(img=>cell(img,"PartForge reference","ref")).join("")}${cell(shots[2].clay,"M2  /  Front in clay")}
  ${shots.map((s,i)=>cell(s.orbit,["Reed skids  /  Trio  /  Kite  /  Ribbon","Trestle skids  /  Mill  /  Cleat  /  Twin Stack","Reed skids  /  Trio  /  Kite  /  Twin Stack"][i])).join("")}
  ${shots.map((s,i)=>cell(s.custom,["Pinstripe  /  Sport","Shard  /  Utility","Rally  /  Sport"][i])).join("")}
  ${shots.map(s=>cell(s.profile,"Factory trim  /  Side","side")).join("")}</main>
  <footer>The mixed build pairs a Third Rail chassis and Twin Stack boosters with Arcus parts in all six remaining slots. Views are framed individually.</footer>`);
  await sheet.screenshot({path:fileURLToPath(new URL("Comparison.jpg",import.meta.url)),fullPage:true,quality:94});
} finally { await browser.close() }
