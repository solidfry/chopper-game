import {readFileSync} from "node:fs";
import { chromium } from "playwright-core";
import { fileURLToPath } from "node:url";
import { join, dirname } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));
const browser = await chromium.launch({ channel: "msedge", args: ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"] });

try {
  const page = await browser.newPage({ viewport: { width: 1520, height: 860 } });
  page.on("pageerror", e => console.error(e));

  const scout=process.argv.includes("scout");
  const id=scout?"scout":"lifter";
  const presets = scout?["Wisp","Turnstile","Scout","Needle"].map((label,i)=>({value:String(i),label})):[
    { value: "3", label: "Cargo" },
    { value: "1", label: "Nightfreight" },
    { value: "2", label: "Lifter" },
    { value: "0", label: "Halo" }
  ];

  const focus=process.argv.includes("focus");
  if(focus)presets[2]={value:"1",label:"Turnstile"};
  const versions = [
    { name: "V8.3", url: new URL("../v8.3/index.html?class="+id, import.meta.url).href },
    { name: "V8.4", url: new URL("./index.html?class="+id, import.meta.url).href }
  ];

  const views = focus?["Side"]:scout?["Top","Orbit","Side"]:["Orbit","Side"];
  const results = {};

  for (const view of views) {
    results[view] = [];
    for (const version of versions) {
      await page.goto(version.url);
      await page.waitForSelector(".slot");

      const shots = [];
      for (const preset of presets) {
        if(focus){
          const tab=preset.label==="Turnstile"?"#tab-scout":"#tab-lifter";
          await page.click(tab);
          await page.waitForSelector(tab+'[aria-selected="true"]');
        }
        await page.selectOption('[aria-label="Build preset"]', preset.value);
        if(await page.locator('#title').textContent()!==preset.label)throw Error('Unexpected factory aircraft');
        await page.click(`[data-view="${view}"]`);

        const dataUrl = await page.locator("#viewport canvas").evaluate(async el => {
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
          return el.toDataURL();
        });

        shots.push({ label: preset.label, version: version.name, dataUrl });
      }
      results[view].push(shots);
    }
  }

  for (const view of views) {
    const sheet = await browser.newPage({ viewport: { width: 1500, height: 900 } });

    const cells = [];
    for (let row = 0; row < 4; row++) {
      for (let col = 0; col < 2; col++) {
        const shot = results[view][col][row];
        cells.push(`
          <section>
            <img src="${shot.dataUrl}">
            <b>${shot.version} / ${shot.label}</b>
          </section>`);
      }
    }

    await sheet.setContent(`<style>
      * { box-sizing: border-box; margin: 0; padding: 0; }
      body { background: #0a0e0d; color: #c8ffe6; font: 15px Consolas, monospace; padding: 24px 28px; }
      header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 18px; border-bottom: 1px solid #1a3a2e; padding-bottom: 12px; }
      header h1 { font: 600 22px Segoe UI, sans-serif; color: #00ff94; letter-spacing: 1px; }
      header span { font: 400 15px Consolas, monospace; color: #4a8a6e; }
      .col-headers { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 8px; }
      .col-headers div { text-align: center; font: 600 14px Segoe UI, sans-serif; color: #00cc82; letter-spacing: 2px; text-transform: uppercase; padding: 6px 0; background: #0d1f18; border: 1px solid #1a3a2e; }
      main { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
      section { position: relative; height: 414px; overflow: hidden; background: radial-gradient(ellipse at center, #1a2e28, #0c1614); border: 1px solid #1e4035; }
      img { width: 100%; height: 100%; object-fit: cover; display: block; }
      b { position: absolute; bottom: 0; left: 0; color: #c8ffe6; background: rgba(5,28,18,0.92); padding: 5px 12px; font: 400 13px Consolas, monospace; text-transform: uppercase; letter-spacing: 1px; }
    </style>
    <header><h1>${focus?"PROFILE REVIEW":id.toUpperCase()} / ${view.toUpperCase()} VIEW</h1><span>V8.3 vs V8.4 / Factory Presets</span></header>
    <div class="col-headers"><div>V8.3</div><div>V8.4</div></div>
    <main>${cells.join("")}</main>`);

    await sheet.screenshot({
      path: join(__dirname, focus?"Profiles.jpg":`${scout?"Scout":""}${view}.jpg`),
      quality: 94,
      fullPage: true
    });
    await sheet.close();
  }
  if(!scout && !focus){
  // Include the unmodified production reference beside both generations.
  const forge = ["Blackline/materialworks/Cargo_three_quarter.jpg",
                 "Review/switchyard_mk3_lifter_q.jpg","Kit02/lifter_closeup.jpg"];
  const ref = await browser.newPage({viewport:{width:1848,height:760}});
  const grid=forge.map((file,i)=>{
    const url=new URL("../../PartForge/previews/"+file,import.meta.url);
    const original="data:image/jpeg;base64,"+readFileSync(url).toString("base64");
    return [original,results.Orbit[0][i].dataUrl,results.Orbit[1][i].dataUrl]
      .map((src,k)=>'<section class="v'+k+'"><img src="'+src+'"><b>'+presets[i].label+'</b></section>').join("");
  }).join("");
  await ref.setContent(`<style>
    *{box-sizing:border-box}body{margin:0;padding:24px;background:#030b09;color:#e6fff1;font:16px Consolas}
    h1{font:600 24px Segoe UI;color:#00ff94;margin:0 0 20px}
    main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
    section{position:relative;height:352px;overflow:hidden;border:1px solid #21483b;background:radial-gradient(#203e32,#0c1614)}
    img{width:100%;height:100%;object-fit:cover}.v0 img{object-fit:contain}.v0{background:#c8cbcb}
    b{position:absolute;bottom:0;left:0;background:#061914ea;color:#d6ffea;padding:6px 12px;text-transform:uppercase;letter-spacing:2px;font-weight:400}
  </style><h1>HANGAR//SYS &nbsp; M4 &nbsp; / &nbsp; LIFTER REVIEW</h1><main>
    <div>FORGE REFERENCE</div><div>V8.3</div><div>V8.4</div>${grid}</main>`);
  await ref.screenshot({path:join(__dirname,"Forge.jpg"),quality:94,fullPage:true});
  }
} finally {
  await browser.close();
}