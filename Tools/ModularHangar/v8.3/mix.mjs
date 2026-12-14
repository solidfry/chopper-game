import {chromium} from "playwright-core";
import {fileURLToPath} from "node:url";
const browser=await chromium.launch({channel:"msedge",args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try{
  const page=await browser.newPage({viewport:{width:1440,height:820}});
  for(const id of ["lifter","scout"]){
    await page.goto(new URL("./index.html?class="+id,import.meta.url).href);
    await page.waitForSelector(".slot");
    await page.selectOption('[aria-label="Review shading mode"]',"clay");
    const cells=[];
    for(const [i,j] of [[0,1],[1,2],[2,3],[3,0]]){
      await page.selectOption('[aria-label="Build preset"]',String(i));
      const swap=async (s,p)=>{
        await page.locator(".slot").nth(s).click();
        await page.locator(".option").nth(p).click();
      };
      await swap(1,j);
      if(id==="lifter")await swap(3,[3,0,1,2][i]);
      const names=await page.locator(".slot strong").allTextContents();
      for(const v of [id==="scout"?"Top":"Orbit","Side"]){
        await page.click('[data-view="'+v+'"]');
        const src=await page.locator("#viewport canvas").evaluate(async el=>{
          await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
          return el.toDataURL();
        });
        const label=[names[0],names[1],...(id==="lifter"?[names[3]]:[])].join(" / ");
        cells.push('<article><img src="'+src+'"><aside>'+label+'</aside></article>');
      }
    }
    const sheet=await browser.newPage({viewport:{width:1060,height:900}});
    await sheet.setContent('<style>body{background:#031211;color:#95ffcc;font:15px Consolas;margin:18px;display:grid;gap:10px;grid-template-columns:1fr 1fr}article{position:relative;background:radial-gradient(#223032,#0f1c1f)}img{width:100%;height:300px;object-fit:contain}aside{background:#031211cd;position:absolute;bottom:0;padding:6px}</style>'+cells.join(""));
    await sheet.screenshot({path:fileURLToPath(new URL("./"+id+"-mix.jpg",import.meta.url)),fullPage:true,quality:94});
    await sheet.close();
  }
}finally{await browser.close()}

