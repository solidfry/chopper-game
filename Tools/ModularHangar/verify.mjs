import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const {slots, stats} = JSON.parse(readFileSync(new URL("./catalog.json",import.meta.url)));
const {models, colors} = JSON.parse(readFileSync(new URL("./meshes.json",import.meta.url)));
const ids=new Set();
for(const slot of slots) for(const part of slot.parts){
  assert(!ids.has(part.id));
  ids.add(part.id);
  assert.equal(part.stats.length,stats.length);
  const mesh=models[part.id];
  assert(Object.keys(mesh).length);
  for(const [key,[coords,idx]] of Object.entries(mesh)){
    assert(colors[key] && coords.every(Number.isFinite) && coords.length%3===0);
    assert(idx.length && idx.length%3===0 && idx.every(i=>Number.isInteger(i)&&i>=0&&i<coords.length/3));
  }
}
let count=0;
function combinations(i,totals){
  if(i===slots.length){
    assert(totals.every(n=>n>=0&&n<=100));
    count++;
    return;
  }
  for(const p of slots[i].parts)combinations(i+1,totals.map((x,k)=>x+p.stats[k]));
}
combinations(0,stats.map(()=>0));
console.log(ids.size,"meshes and",count,"stat combinations checked");

const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||"msedge",headless:true,
  args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try {
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];
  page.on("pageerror",e=>{console.error(e);errors.push(e.message)});
  page.on("console",m=>{if(m.type()==="error")console.error(m.text())});
  page.setDefaultTimeout(9000);
  await page.goto(new URL("./index.html",import.meta.url).href);
  const snap=async key=>{
    await page.waitForTimeout(350);
    await page.screenshot({path:join(tmpdir(),"m1-"+key+".jpg"),quality:88});
  };
  await page.waitForSelector("canvas");
  await snap("orbit");
  const click=selector=>page.locator(selector).click();
  const select=async (i,p)=>{
    await page.locator(".slot").nth(i).click();
    await page.locator(".option").nth(p).click();
  };
  const list=()=>page.locator(".slot strong").allTextContents();
  for(let i=1;i<slots.length;i++)await select(i,1);
  const before=await list();
  await select(0,1);
  assert.deepEqual((await list()).slice(1),before.slice(1));
  assert.deepEqual(await list(),slots.map(s=>s.parts[1].name));
  await click('[data-view="Side"]');
  await snap("side");
  await select(1,0);
  await select(3,0);
  await click("#reset");
  await click("#explode");
  await page.waitForTimeout(1200);
  await snap("mixed");
  await click("#explode");
  await click('[title="Glacier"]');
  const mixed=await list();
  await click("#save");
  await page.fill("input","Local test");
  await click("form button");
  await click("#random");
  await page.reload();
  await click("#library");
  await click(".row .primary");
  assert.deepEqual(await list(),mixed);
  assert.equal(await page.locator("#paint .selected").getAttribute("title"),"Glacier");
  for(const view of ["Front","Top","Orbit"])await click('[data-view="'+view+'"]');
  await click("#plus");
  await click("#minus");
  await page.setViewportSize({width:390,height:844});
  await snap("mobile");
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  console.log("Edge checks passed, previews in",tmpdir());
} finally { await browser.close() }
