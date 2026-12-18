import * as T from "three";
import {featureLines,settings} from "./wire.mjs";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

// A pair of coplanar triangles split at a material seam needs four edges.
// Move the second triangle upright and the crease becomes a fifth line.
const a={positions:[0,0,0,1,0,0,0,1,0],indices:[0,1,2]};
const b={positions:[1,0,0,1,1,0,0,1,0],indices:[0,1,2]};
assert.equal(featureLines([a,b]).length,24);
assert(Math.abs(featureLines([a,b])[2]-.01)<.000001);
b.positions.splice(3,3,.5,.5,1);
assert.equal(featureLines([a,b]).length,30);
const v12=process.argv.includes("--v12");
const v11=v12||process.argv.includes("--v11");
const idsByClass={scout:[31,11,1,21],gunship:[32,12,2,22],assault:[33,13,3,23],lifter:[34,14,4,24]};
function assertScoutWidths({parts}){
  const cores=parts.filter(p=>p.slot==="core");
  const cabs=parts.filter(p=>p.slot==="cab");
  const width=p=>p.boundsUnity.max[0]-p.boundsUnity.min[0];
  assert.equal(cores.length,4);
  assert.equal(cabs.length,v11?5:4);
  for(const core of cores)for(const cab of cabs){
    assert(width(core)>=width(cab)*1.05,core.id+" too narrow for "+cab.id);
  }
}

async function validateKit(id){
const root=v11?"../v11/kits/":"./kits/";
const catalog=JSON.parse(readFileSync(new URL(root+id+"/catalog.json",import.meta.url)));
const manifest=JSON.parse(readFileSync(new URL(root+id+"/manifest.json",import.meta.url)));
const {slots,stats,parts}=manifest;
if(process.argv.includes('--compare-v103')){
  // Keep the viewer self-contained. Only the release comparison needs V10.3.
  const old=file=>readFileSync(new URL("../v10.3/kits/"+id+"/"+file,import.meta.url));
  assert.deepEqual(catalog,JSON.parse(old("catalog.json")));
  const base=JSON.parse(old("manifest.json"));
  assert.deepEqual(slots,base.slots);
  assert.deepEqual(stats,base.stats);
  const changed=[];
  for(const p of [...base.parts,...base.trims]){
    const current=readFileSync(new URL(root+id+"/"+p.asset,import.meta.url));
    if(!current.equals(old(p.asset)))changed.push(p.id);
  }
  if(id==="lifter"){
    for(const file of ["Corvid.png","Vanta.png"])
      assert(readFileSync(new URL(root+id+"/"+file,import.meta.url)).equals(old(file)),file+" atlas changed");
  }
  const revised=id==="lifter"?base.parts.filter(p=>["core","cab","boost","wings"].includes(p.slot)).map(p=>p.id):[];
  assert.deepEqual(changed.sort(),revised.sort());
  assert.deepEqual(manifest.validation,base.validation,"Mount, rotor and gear checks changed for "+id);
  // Check the approved skin, not just the extreme dimensions. Sharp edges
  // and material seams can split one source point into several GLB vertices.
  const readPoints=async bytes=>{
    const {scene}=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
    const keys=new Set();
    scene.traverse(o=>{
      if(!o.isMesh)return;
      const a=o.geometry.attributes.position.array;
      const uv=o.geometry.attributes.uv;
      for(let i=0;i<a.length;i+=3){
        const point=[a[i],a[i+1],a[i+2]].map(x=>Math.round(x*100000)).join(",");
        keys.add(point);
        // Compare the atlas coordinate at every split corner. Several
        // different UVs can legitimately share one physical location.
        if(o.material.userData.forge){
          const coords=[uv.getX(i/3),uv.getY(i/3)].map(v=>Math.round(v*1000000));
          keys.add("forge/"+o.material.name+"/"+point+"/"+coords.join(","));
        }
      }
    });
    return keys;
  };
  for(const p of base.parts.filter(p=>revised.includes(p.id))){
    const q=parts.find(q=>q.id===p.id);
    const source=await readPoints(old(p.asset));
    const current=await readPoints(readFileSync(new URL(root+id+"/"+q.asset,import.meta.url)));
    for(const point of source)assert(current.has(point),p.id+" changed source position or Forge mapping "+point);
    for(const edge of ["min","max"])p.boundsUnity[edge].forEach((v,i)=>{
      assert(Math.abs(v-q.boundsUnity[edge][i])<=.06,p.id+" outline changed by more than 6 cm");
    });
  }
}
const wireRoot=new URL(root+id+"/wire/",import.meta.url);
const index=JSON.parse(readFileSync(new URL("index.json",wireRoot)));
assert.deepEqual(index.settings,settings);
const game=readFileSync(new URL("../../../Assets/Chopper/Data/Hangar/HangarSettings.asset",import.meta.url),"utf8");
for(const k of ["creaseDegrees","linePush"])
  assert.equal(Number(game.split(k+": ")[1].split("\n")[0]),settings[k]);
const all=[...parts,...manifest.trims];
assert.equal(Object.keys(index.files).length,all.length);
for(const part of all){
  const wire=index.files[part.id];
  assert.equal(wire.slot,part.slot);
  assert.equal(wire.host,part.host);
  const bytes=readFileSync(new URL(wire.file,wireRoot));
  const points=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4);
  assert(points.length===wire.segments*6&&wire.segments>0&&points.every(Number.isFinite),part.id);
  if(part.id==="lance"){
    // The former pinch produced a fan of long transverse edges where
    // the raised wing root should blend into the flank on either side.
    for(let i=0;i<points.length;i+=6){
      const [x,y,z,u,v,w]=points.subarray(i,i+6);
      if(Math.min(x,u)>1.14 && Math.max(x,u)<1.58 && Math.min(y,v)>-.33 &&
          Math.max(y,v)<.14 && Math.min(Math.abs(z),Math.abs(w))>.35)
        assert(Math.abs(y-v)<.09,"Lance wing root has a transverse wire spike");
    }
  }
  const mount=slots.find(s=>s.id===part.slot).mountUnity;
  const {min,max}=part.boundsUnity;
  for(let i=0;i<points.length;i+=3){
    const pos=[-points[i+2],points[i+1],-points[i]];
    for(let k=0;k<3;k++){
      const x=pos[k]+mount[k];
      if(x<min[k]-.0101||x>max[k]+.0101)throw Error("Wire outside "+part.id);
    }
  }
}
console.log(all.length,"local wireframes checked");
const ids=new Set();
const loader=new GLTFLoader();
const mounted={};
for(const s of slots){
  assert(!ids.has(s.id));ids.add(s.id);
  const [x,y,z]=s.mount;
  assert(s.mount.every(Number.isFinite));
  assert.deepEqual(s.mountUnity.map(v=>v||0),[y,z,-x].map(v=>v||0));
  assert.deepEqual(s.mountGltf.map(v=>v||0),[x,z,-y].map(v=>v||0));
  const source=catalog.slots.find(a=>a.id===s.id);
  for(const k of Object.keys(source))assert.deepEqual(s[k],source[k]);
  for(const part of s.parts){
    assert(/^[a-z0-9]+$/.test(part.id)&&!ids.has(part.id));
    ids.add(part.id);
    assert.equal(part.stats.length,stats.length);
    const record=parts.find(p=>p.id===part.id);
    assert.equal(record.slot,s.id);
    assert.deepEqual(record.parents,part.parents??s.parents);
    const data=readFileSync(new URL(root+id+"/"+record.asset,import.meta.url));
    const {scene}=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),"");
    let triangles=0,volume=0;
    scene.traverse(o=>{
      if(!o.isMesh)return;
      const g=o.geometry;
      for(const k of ["position","normal","uv","color"])assert(g.attributes[k].array.every(Number.isFinite));
      assert(g.index.array.every(i=>i<g.attributes.position.count));
      if(["cab","core","boost","wings"].includes(s.id) && ["shell","dark","paint","trim"].includes(o.material.name)){
        const edge=g.getAttribute("_edge");
        assert(edge && edge.itemSize===3 && edge.count===g.attributes.position.count,part.id);
        assert(edge.array.every(x=>Number.isFinite(x)&&x>=0),part.id);
      }
      if(["lifter","scout","gunship"].includes(id)){
        const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
        for(let k=0;k<g.index.count;k+=3){
          a.fromBufferAttribute(g.attributes.position,g.index.getX(k));
          b.fromBufferAttribute(g.attributes.position,g.index.getX(k+1));
          c.fromBufferAttribute(g.attributes.position,g.index.getX(k+2));
          volume+=a.dot(b.cross(c))/6;
        }
      }
      triangles+=g.index.count/3;
    });
    if(["lifter","scout","gunship"].includes(id))assert(volume>0,part.id+" has inverted geometry");
    assert.equal(triangles*s.instances,record.triangles);
    const pair=new T.Group();
    pair.add(scene);
    if(s.paired){
      const mirror=scene.clone();
      mirror.scale.z=-1;
      pair.add(mirror);
      const bounds=new T.Box3().setFromObject(pair);
      assert(Math.abs(bounds.min.z+bounds.max.z)<1e-5);
    }
    assert.equal(pair.children.length,s.instances);
    pair.position.fromArray(s.mountGltf);
    if(id==="lifter" && ["core","gear"].includes(s.id)){
      pair.updateMatrixWorld(true);
      pair.traverse(o=>{if(o.isMesh)o.material.side=T.DoubleSide});
      mounted[part.id]=pair;
    }
    const {min,max}=new T.Box3().setFromObject(pair,true);
    for(const [edge,v] of [["min",[-max.z,min.y,-max.x]],["max",[-min.z,max.y,-min.x]]])
      assert(record.boundsUnity[edge].every((t,i)=>Math.abs(t-v[i])<.00001));
  }
}
if(id==="scout")assertScoutWidths(manifest);
if(id==="lifter"){
  // A mount can touch the host and still poke out through its tapered rear flank.
  // Cast from both sides over the buried portion of the upper shoe in glTF space.
  for(const body of ["halo","nightfreight","cargo","lifter"])for(const leg of ["halogear","nightfreightgear"]){
    for(const sign of [-1,1]){
      let tested=0;
      for(const y of body==="halo"?[.11,0,-.12,-.23]:[.11]){
        for(let step=0;step<21;step++){
          const aft=2.02+.04*step;
          const ray=new T.Raycaster(new T.Vector3(aft,y,sign*3),new T.Vector3(0,0,-sign));
          const shoe=ray.intersectObject(mounted[leg],true)[0];
          if(!shoe)continue;
          const hull=ray.intersectObject(mounted[body],true)[0];
          assert(hull && shoe.distance>hull.distance,body+" exposed "+leg+" at "+[sign,y,aft]);
          tested++;
        }
      }
      assert(tested>4,"Missing rear shoe on "+leg);
    }
  }
  console.log("Lifter rear mounts seated on both sides");
}
assert.equal(manifest.validation.rotorEnvelopes,{scout:4,gunship:7,assault:5,lifter:8}[id]);
for(const core of slots[0].parts){
  const unityName=core.name.replace("Third Rail","Thirdrail");
  const asset=readFileSync(new URL("../../../Assets/Chopper/Data/Loadout/Chassis_"+unityName+".asset",import.meta.url),"utf8");
  for(const [k,v] of Object.entries({id:core.unityChassisId,baseHealth:core.baseHealth,weightBudget:core.weightBudget}))
    assert.equal(Number(asset.match(new RegExp("^  "+k+": (\\d+)","m"))?.[1]),v,core.id+" "+k);
}
assert.equal(manifest.validation.trimFits,manifest.trims.length);
for(const part of parts.filter(p=>p.slot==="tail")){
  const kits=manifest.trims.filter(t=>t.host===part.id);
  assert.deepEqual(kits.map(t=>t.style).sort(),["sport","utility"]);
  for(const kit of kits){
    const data=readFileSync(new URL(root+id+"/"+kit.asset,import.meta.url));
    const {scene}=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),"");
    let triangles=0;
    scene.traverse(o=>{
      if(!o.isMesh)return;
      for(const a of Object.values(o.geometry.attributes))assert(a.array.every(Number.isFinite));
      triangles+=o.geometry.index.count/3;
    });
    assert.equal(triangles,kit.triangles);
    assert(triangles>0);
  }
}
console.log(manifest.trims.length,"trim meshes checked");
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
assert.equal(count,manifest.validation.configurations);
assert.equal(manifest.validation.skidFits??0,({scout:2,gunship:3})[id]??0);
assert.equal(manifest.classId,id);
if(id==="lifter" || id==="assault"){
  const gear=slots.find(s=>s.id==="gear");
  const expected=id==="lifter"?[3,8,6,4]:[3,3,4,3];
  assert.deepEqual(gear.parts.map(p=>p.wheelCount),expected);
  assert.deepEqual(gear.parts.map(p=>parts.find(r=>r.id===p.id).wheelCount),expected);
  assert.equal(manifest.validation.groundedTyres,expected.reduce((a,b)=>a+b));
  for(const part of gear.parts)
    assert.deepEqual(part.parents,part.id==="lockgategear"?["cab","tail"]:["cab","core"]);
}
assert.equal(manifest.validation.wheelFits+(manifest.validation.skidFits??0),id==="gunship"?6:4);
const expectedContacts=id==="gunship"?176:id==="lifter"?136:128;
const extraContacts=slots.flatMap(s=>s.parts.filter(p=>(p.parents??s.parents).includes("cab"))).length+4;
assert.equal(manifest.validation.contacts,expectedContacts+(v11?extraContacts:0));
assert.equal(count,(id==="gunship"?331776:65536)*(v11?1.25:1));
const brands=["Arcus","Switchyard","Corvid","Vanta"];
for(const slot of slots)assert.deepEqual([...new Set(slot.parts.map(p=>p.brand))],brands);
for(const [i,preset] of manifest.presets.filter(p=>p.group==="Factory").entries()){
  for(const slot of slots)assert.equal(slot.parts.find(p=>p.id===preset.build[slot.id])?.brand,brands[i]);
}
assert.deepEqual(slots[0].parts.map(p=>p.unityChassisId),idsByClass[id]);
assert.deepEqual(catalog.presets,manifest.presets);
console.log(parts.length,"meshes and",count,"stat combinations checked");

return manifest;
}
const kits={};
for(const id in idsByClass)kits[id]=await validateKit(id);
if(process.argv.includes('--geometry-only'))process.exit(0);
const manifest=kits.gunship,catalog=manifest,{slots}=manifest;
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try {
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];
  page.on("pageerror",e=>{console.error(e);errors.push(e.message)});
  page.on("console",m=>{if(m.type()==="error"){errors.push(m.text());console.error(m.text().slice(0,800))}});
  page.setDefaultTimeout(30000);
  const viewer=new URL(v12?"../v12/index.html":v11?"../v11/index.html":"./index.html",import.meta.url);
  await page.goto(viewer.href+"?class=gunship");
  const snap=async key=>{
    await page.waitForTimeout(350);
    await page.screenshot({path:join(tmpdir(),"gunship-v94-"+key+".jpg"),quality:88});
  };
  await page.waitForSelector("canvas");
  await snap("orbit");
  const color=()=>page.evaluate(()=>getComputedStyle(document.documentElement).getPropertyValue("--accent").trim());
  assert.equal(await color(),"#00ff94");
  assert(await page.evaluate(()=>["Karnivore","Kode Mono"].every(name=>
    [...document.fonts].some(face=>face.family.replaceAll('"',"")===name&&face.status==="loaded"))));
  const paintFrame=()=>page.locator("#viewport canvas").evaluate(el=>el.toDataURL());
  const initialRender=await paintFrame();
  for(const [palette,accent] of [["white","#f0fffb"],["violet","#be78ff"],["amber","#ffb000"]]){
    await page.selectOption("#terminal",palette);
    assert.equal(await color(),accent);
    assert.equal((await paintFrame())===initialRender,true,"Display colour changed the model");
  }
  await snap("amber");
  await page.reload();
  await page.waitForSelector("#viewport canvas");
  assert.equal(await page.inputValue("#terminal"),"amber");
  assert.equal(await color(),"#ffb000");
  await page.selectOption("#terminal","green");
  const loadPreset=async i=>{
    if(v12)await page.click('[data-preset="'+i+'"]');
    else await page.selectOption('[aria-label="Build preset"]',String(i));
    assert.deepEqual(await page.locator(".slot strong").allTextContents(),
      slots.map(s=>s.parts.find(p=>p.id===manifest.presets[i].build[s.id]).name));
  };
  await loadPreset(1);
  await snap("rail");
  for(const i of [2,3]){
    await loadPreset(i);
    await snap(manifest.presets[i].name.toLowerCase());
    await page.click('[data-view="Side"]');
    await snap("skid"+i);
  }
  await loadPreset(0);
  const click=selector=>page.locator(selector).click();
  const select=async (i,p)=>{
    await page.locator(".slot").nth(i).click();
    await page.locator(".option").nth(p).click();
  };
  const list=()=>page.locator(".slot strong").allTextContents();
  const mode=v=>page.selectOption('[aria-label="Review shading mode"]',v);
  const wireShot=async()=>{
    await page.waitForSelector('#viewport[data-wires="ready"]');
    return page.locator("#viewport canvas").evaluate(async el=>{
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      return el.toDataURL();
    });
  };
  await mode("wire");
  const tests=new Set([await wireShot()]);
  for(const idx of [3,4,7]){
    await page.locator(".slot").nth(idx).click();
    tests.add(await wireShot());
  }
  await select(3,1);
  tests.add(await wireShot());
  await click("#livery-open");
  for(const trim of ["sport","utility"]){
    await page.selectOption("[data-trim]",trim);
    tests.add(await wireShot());
  }
  await click("[data-close]");
  assert.equal(tests.size,7,"Wireframes should update with selection, swap and trim");
  for(const name of ["assault","lifter","scout","gunship"]){
    await click("#tab-"+name);
    await page.waitForSelector("#tab-"+name+"[aria-selected=true]");
    await wireShot();
  }
  await mode("livery");
  await loadPreset(0);
  for(let i=1;i<slots.length;i++)await select(i,1);
  const before=await list();
  await select(0,1);
  assert.deepEqual((await list()).slice(1),before.slice(1));
  assert.deepEqual(await list(),slots.map(s=>s.parts[1].name));
  await click('[data-view="Side"]');
  await snap("side");
  await click("#reset");
  await click("#livery-open");
  await page.selectOption("[data-factory]","1");
  await snap("factory");
  await page.selectOption("[data-target]","cab");
  await page.selectOption("[data-finish]","gloss");
  await page.selectOption("[data-target]","core");
  await page.selectOption("[data-finish]","matte");
  const frame=async()=>page.locator("#viewport canvas").evaluate(async el=>{
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    return el.toDataURL();
  });
  if(v11){
    const initial=await frame(), wear=await page.inputValue("[data-wear]");
    const previews=new Set([initial]);
    for(const name of ["Clean","Worn","As set"]){
      await page.getByRole("group",{name:"Wear preview"}).getByRole("button",{name}).click();
      const current=await frame();
      assert.equal(await page.inputValue("[data-wear]"),wear);
      if(name==="As set")assert.equal(current===initial,true,"Wear preview failed to restore");
      previews.add(current);
    }
    assert.equal(previews.size,3);
  }
  for(const [key,values] of [["pattern",["plain","pinstripe","shard","rally"]],["trim",["factory","utility","sport"]]]){
    const renders=new Set();
    for(const value of values){
      await page.selectOption("[data-"+key+"]",value);
      renders.add(await frame());
    }
    assert.equal(renders.size,values.length);
  }
  await snap("sport");
  await page.fill("[data-number]","309");
  await page.selectOption("[data-decal]","none");
  await page.fill("#override-tail","#f1cf50");
  await click("[data-close]");
  await select(1,0);
  await select(3,0);
  for(const i of [2,4,5,7]){
    for(const choice of [3,2]){
      const expected=await list();
      expected[i]=slots[i].parts[choice].name;
      await select(i,choice);
      assert.deepEqual(await list(),expected);
    }
  }
  await select(5,3);
  await click("#reset");
  await click("#explode");
  await page.waitForTimeout(1200);
  await snap("mixed");
  await click("#explode");
  await click('[title="Glacier"]');
  const mixed=await list();
  await click("#save");
  await page.fill("#modal input","Local test");
  await click("form button");
  await click("#random");
  await page.reload();
  await page.waitForSelector("#assembly[aria-busy=false]");
  await click("#library");
  assert.equal(await page.locator("[data-export]").count(),1);
  const [download]=await Promise.all([page.waitForEvent("download"),click("[data-export]")]);
  const payload=JSON.parse(readFileSync(await download.path()));
  assert.equal(payload.classId,catalog.classId);
  assert(!("terminal" in payload || "terminal" in payload.paint));
  assert.equal(payload.interface,catalog.interface);
  assert.equal(payload.schemaVersion,catalog.schemaVersion);
  assert.deepEqual(slots.map(s=>s.parts.find(p=>p.id===payload.build[s.id]).name),mixed);
  assert.equal(payload.paint.trim,"sport");
  assert.equal(payload.paint.pattern,"rally");
  assert.deepEqual(payload.paint.finishes,{cab:"gloss",core:"matte"});
  assert.equal(payload.paint.overrides.tail,"#f1cf50");
  await click(".row .primary");
  assert.deepEqual(await list(),mixed);
  assert.equal(await page.locator("#paint .selected").getAttribute("title"),"Glacier");
  await click("#livery-open");
  assert.equal(await page.inputValue("[data-pattern]"),"rally");
  assert.equal(await page.inputValue("[data-trim]"),"sport");
  await page.selectOption("[data-target]","cab");
  assert.equal(await page.inputValue("[data-finish]"),"gloss");
  assert.equal(await page.inputValue("[data-number]"),"309");
  assert.equal(await page.inputValue("[data-decal]"),"none");
  assert.equal(await page.inputValue("#override-tail"),"#f1cf50");
  await click("[data-close]");
  for(const view of ["Front","Top","Orbit"])await click('[data-view="'+view+'"]');
  await click("#plus");
  await click("#minus");
  await snap("custom");
  await page.setViewportSize({width:390,height:844});
  await loadPreset(3);
  for(const width of [390,320,375,620,720,721,901,1001,1024,1101,1190,1191,1201,1280,1381]){
    await page.setViewportSize({width,height:844});
    const heading=await page.locator(".heading").boundingBox();
    const toolbar=await page.locator(".rv-bar").boundingBox();
    assert(heading.y+heading.height<=toolbar.y,"Preset toolbar overlaps heading at "+width);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"Page overflow at "+width);
    const overflow=await page.evaluate(()=>Array.from(document.querySelectorAll("header,#family,#family button,#views,.toolbar,.slot,.option,.heading,.inspector,.performance,h2")).filter(el=>el.scrollWidth>el.clientWidth+2).map(el=>el.className+":"+el.innerText));
    assert.deepEqual(overflow,[],"Overflow at "+width+" "+overflow);
    if(width===901)await snap("laptop");
    if(width===390)await snap("mobile");
    if(width===320)await snap("narrow");
  }
  await page.setViewportSize({width:390,height:844});
  await click("#livery-open");
  for(const width of [320,390,901,1101,1440]){
    await page.setViewportSize({width,height:844});
    const excess=await page.locator(".inspector").evaluate(e=>e.scrollWidth-e.clientWidth);
    assert(excess<=2,"Livery panel overflow at "+width+" by "+excess);
  }
  await click("[data-close]");
  await select(7,2);
  assert.equal((await list())[7],"Reed skids");
  await page.setViewportSize({width:320,height:720});
  await page.goto(viewer.href+"?class=gunship#swift");
  await page.waitForFunction(()=>document.querySelector(".slot:last-child strong")?.textContent==="Reed skids" && document.querySelector("#title")?.textContent==="Lance");
  await page.goto(viewer.href+"?class=gunship#hauler");
  await page.waitForFunction(()=>document.querySelector(".slot:last-child strong")?.textContent==="Trestle skids");
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.setViewportSize({width:1440,height:900});
  await select(7,2);
  const canvas=await page.locator("#viewport canvas").elementHandle();
  await click('[data-view="Side"]');
  const changeClass=async id=>{
    await Promise.all([page.waitForURL(u=>u.searchParams.get("class")===id),click("#tab-"+id)]);
    await page.waitForSelector(".slot");
    assert.equal(await page.locator("#family [aria-selected=true]").getAttribute("data-class"),id);
    assert.equal(await page.locator("#views .current").getAttribute("data-view"),"Side");
    assert(await canvas.evaluate(el=>el===document.querySelector("#viewport canvas")));
  };
  for(const id of ["scout","assault","lifter"]){
    await changeClass(id);
    const kit=kits[id];
    assert.deepEqual(await list(),kit.slots.map(s=>s.parts[0].name));
    if(id==="scout"){
      await page.goBack();
      await page.waitForSelector("#tab-gunship[aria-selected=true]");
      assert.equal((await list())[7],"Reed skids");
      await page.goForward();
      await page.waitForSelector("#tab-scout[aria-selected=true]");
    }
    if(v12)await page.click('[data-preset="1"]');
    else await page.selectOption('[aria-label="Build preset"]',"1");
    assert.deepEqual(await list(),kit.slots.map(s=>s.parts[1].name));
    for(const width of [320,901,1440]){
      await page.setViewportSize({width,height:844});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      const heading=await page.locator(".heading").boundingBox();
      assert(heading.y+heading.height<=(await page.locator(".rv-bar").boundingBox()).y,id+" heading "+width);
    }
    for(const i of [1,3,4,7])await select(i,0);
    await click("#livery-open");
    await page.selectOption("[data-trim]","sport");
    await click("[data-close]");
    await click("#save");
    await click("form button");
    await click("#library");
    assert.equal(await page.locator(".row").count(),1);
    const [file]=await Promise.all([page.waitForEvent("download"),click("[data-export]")]);
    const out=JSON.parse(readFileSync(await file.path()));
    assert.equal(out.classId,id);
    assert.equal(out.unityChassisId,idsByClass[id][1]);
    assert.equal(out.paint.trim,"sport");
    assert.deepEqual(out.build,Object.fromEntries(kit.slots.map((s,i)=>[s.id,s.parts[[1,3,4,7].includes(i)?0:1].id])));
    await click("#close");
    await click('[data-view="Side"]');
  }
  await changeClass("scout");
  assert.equal((await list())[0],"Turnstile");
  assert.equal((await list())[1],"Panorama");
  await click("#livery-open");
  assert.equal(await page.inputValue("[data-trim]"),"sport");
  await click("[data-close]");
  await click("#tab-scout");
  assert.equal((await list())[0],"Turnstile");
  await page.keyboard.press("ArrowLeft");
  await page.waitForSelector("#tab-lifter[aria-selected=true]");
  await page.goBack();
  await page.waitForSelector("#tab-scout[aria-selected=true]");
  assert.equal((await list())[0],"Turnstile");
  for(const id of Object.keys(kits)){
    await click("#tab-"+id);
    await page.waitForSelector("#tab-"+id+"[aria-selected=true]");
    const kit=kits[id];
    await click("#livery-open");
    for(const i of [2,3]){
      await page.selectOption("[data-factory]",String(i));
      const core=kit.slots[0].parts[i];
      assert.deepEqual(await list(),kit.slots.map(s=>s.parts.find(p=>p.brand===core.brand).name));
      await click("[data-reset]");
      assert.equal(await page.inputValue('[data-color="primary"]'),"#"+kit.factoryColors[core.brand][0]);
    }
    await click("[data-close]");
    for(const [i,j] of [[0,2],[1,0],[3,1],[4,0],[7,1]])await select(i,j);
    await click("#save");await click("form button");await click("#library");
    const [file]=await Promise.all([page.waitForEvent("download"),page.locator("[data-export]").first().click()]);
    const mix=JSON.parse(readFileSync(await file.path()));
    assert.equal(mix.unityChassisId,idsByClass[id][2]);
    assert.equal(new Set(kit.slots.map(s=>s.parts.find(p=>p.id===mix.build[s.id]).brand)).size,4);
    await click("#close");
  }
  assert.deepEqual(errors,[]);
  console.log("Edge checks passed, previews in",tmpdir());
} finally { await browser.close() }
