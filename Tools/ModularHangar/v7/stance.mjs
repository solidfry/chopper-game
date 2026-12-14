// Orthographic checks. Align the ground plane within each row and crop to the underside.
import {chromium} from 'playwright-core';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
const browser=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
  const p=await browser.newPage({viewport:{width:1800,height:960}});
  const groups=[];
  for(const id of ['assault','lifter']){
    await p.goto(new URL('./index.html?class='+id,import.meta.url).href);
    await p.waitForSelector('.slot');
    for(const maker of [0,1]){
      await p.selectOption('[aria-label="Build preset"]',String(maker));
      await p.locator('.slot').last().click();
      const name=await p.locator('h1').textContent();
      for(const g of [0,1]){
        await p.locator('.option').nth(g).click();
        const gear=await p.locator('.slot strong').last().textContent();
        const shots=[];
        for(const view of ['Side','Front']){
          await p.click('[data-view="'+view+'"]');
          shots.push(await p.locator('#viewport canvas').evaluate(async (el,front)=>{
            await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
            const c=document.createElement('canvas');
            c.width=el.width;c.height=el.height;
            const ctx=c.getContext('2d');
            ctx.drawImage(el,0,0);
            const data=ctx.getImageData(0,0,c.width,c.height).data;
            let bottom=c.height-1;
            while(bottom>0 && !data.subarray(bottom*c.width*4,(bottom+1)*c.width*4).some((v,i)=>i%4===3&&v>128))bottom--;
            const cropped=document.createElement('canvas');
            cropped.width=front?428:c.width;
            cropped.height=202;
            cropped.getContext('2d').drawImage(c,(cropped.width-c.width)/2,185-bottom);
            return cropped.toDataURL();
          },view==='Front'));
        }
        groups.push('<article><b>'+name+'<br><span>'+gear+'</span></b>'+shots.map(src=>'<img src="'+src+'">').join('')+'</article>');
      }
    }
  }
  const sheet=await browser.newPage({viewport:{width:1510,height:910}});
  await sheet.setContent(`<style>
  *{box-sizing:border-box}body{background:#020806;color:#ccffea;font:18px Consolas;margin:12px}
  article{display:grid;grid-template-columns:174px 1fr 384px;align-items:center;background:linear-gradient(#1c3031,#3c5252 91%,#91c5b5 91.2%,#203836 92%);margin-bottom:7px}
  img{width:100%;height:180px;object-fit:contain;object-position:50% 100%}
  b{padding:14px;text-transform:uppercase}span{font-size:15px;color:#aff5d9;font-weight:normal}
  </style>${groups.join("")}`);
  await sheet.screenshot({path:process.argv.includes('--temp')?join(tmpdir(),'gunship-v7-stance0.jpg'):fileURLToPath(new URL('Stance.jpg',import.meta.url)),quality:94,fullPage:true});
}finally{await browser.close()}

