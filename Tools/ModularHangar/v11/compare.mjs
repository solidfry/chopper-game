// Verify each pair of model captures, including keyboard and deep-link navigation.
import {chromium} from "playwright-core";
import {strict as assert} from "node:assert";
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage();
  const errors=[];
  page.on("pageerror",error=>errors.push(error.message));
  const url=new URL("corvid-review.html",process.argv[2]||import.meta.url);
  page.on("response",r=>{if(r.status()>=400)errors.push(r.url())});
  await page.goto(url.href+"#armour");
  assert.equal(await page.locator("#models [aria-pressed=true]").getAttribute("value"),"armour");
  let pairs=0;
  for(const model of ["armour","gunship","assault","scout","lifter"]){
    await page.click('#models button[value="'+model+'"]');
    const decks=model==="armour",freight=model==="lifter";
    const views=decks?["scout","gunship","assault","lockgate","citadel","cargo"]:
      freight?["freightnose","freightglass","freightside","freightrail"]:["root","rootprofile","rootplan","rootbelow"];
    const size=decks?[864,490]:freight?[1024,1024]:[1060,640];
    assert.equal(await page.locator("#views button").count(),views.length);
    for(const view of views){
      await page.focus('#views button[value="'+view+'"]');
      await page.keyboard.press("Enter");
      const base=decks?view+"-deck.jpg":model+"-"+view+".jpg";
      const images=await page.evaluate(()=>Promise.all([...document.images].map(async image=>{
        await image.decode();
        return [image.getAttribute("src"),image.naturalWidth,image.naturalHeight];
      })));
      assert.deepEqual(images,["","before-"].map(prefix=>[prefix+base,...size]));
      const preset=decks?view:model;
      const cls=["citadel","lockgate"].includes(preset)?"assault":preset==="cargo"?"lifter":preset;
      assert.equal(await page.locator("#open").getAttribute("href"),"index.html?class="+cls+"#"+preset);
      pairs++;
    }
  }
  await page.goto(url.href+"#armour");
  await page.waitForSelector('#models [value="armour"][aria-pressed="true"]');
  for(const width of [360,1200]){
    await page.setViewportSize({width,height:850});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    for(const value of ["100","0","50"]){
      await page.click('[data-pos="'+value+'"]');
      assert.equal(await page.locator("figure").evaluate(f=>f.style.getPropertyValue("--cut")),value+"%");
    }
    await page.focus("input");
    await page.keyboard.press("ArrowRight");
    assert.equal(await page.inputValue("input"),"51");
  }
  if(process.argv[2]){
    for(const [cls,preset] of [["scout","scout"],["gunship","gunship"],["assault","assault"],
                               ["assault","lockgate"],["assault","citadel"],["lifter","cargo"]]){
      await page.goto(new URL("index.html?class="+cls+"#"+preset,url).href);
      await page.waitForSelector("#viewport canvas");
      await page.waitForFunction(id=>document.querySelector("#title")?.textContent.toLowerCase()===id,preset);
      await page.waitForSelector(".slot:last-child strong");
      console.log(preset,"loaded");
    }
  }
  assert.deepEqual(errors,[]);
  console.log(pairs,"pairs and viewer links passed, keyboard and divider controls OK");
}finally{await browser.close()}
