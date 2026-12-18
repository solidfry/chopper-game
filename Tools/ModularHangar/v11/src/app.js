import {loadWires,renderWire} from "./wire.js";
import {setupWearPreview} from "./preview.js";
import {setupReview} from "../../v10.4/src/review.js";
import * as T from "three";
import {OrbitControls} from "three/examples/jsm/controls/OrbitControls.js";
import {kitLoader} from "./kits.js";
import {studio,factoryFinish as defaultPaint} from "./finish.js";
import {setupLivery} from "../../v10.4/src/livery.js";

async function start(){
const terminal=document.querySelector("#terminal");
const key="rotorlab:terminal";
try{
  const saved=localStorage.getItem(key);
  if([...terminal.options].some(o=>o.value===saved)) terminal.value=saved;
}catch{}
function applyDisplay(){
  document.documentElement.dataset.terminal=terminal.value;
}
applyDisplay();
terminal.addEventListener("change",()=>{
  applyDisplay();
  try{localStorage.setItem(key,terminal.value)}catch{}
});
await document.fonts.ready;

const $ = id => document.getElementById(id);
const icons = {
  parts:"M12 3 2 8l10 5 10-5-10-5ZM2 12l10 5 10-5M2 16l10 5 10-5",
  folder:"M3 5h7l2 3h9v12H3z",
  shuffle:"M3 6h3c6 0 6 12 12 12h3m-3-3 3 3-3 3M3 18h3q2 0 4-3m4-6q2-3 4-3h3m-3-3 3 3-3 3",
  save:"M4 3h13l4 4v14H3V3zm3 0v7h9V3M7 21v-7h10v7",
  cube:"M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5m-9 5v10",
  explode:"M9 3H3v6m12-6h6v6M3 15v6h6m6 0h6v-6M3 3l6 6m6 0 6-6M3 21l6-6m6 0 6 6",
  plus:"M4 12h16M12 4v16",minus:"M4 12h16",reset:"M3 11a9 9 0 1 1 2 7M3 4v7h7",
  close:"M5 5l14 14M5 19 19 5",next:"m9 6 6 6-6 6",check:"m5 12 5 5 9-10",
  Speed:"M3 18a10 10 0 1 1 18 0H3Zm9-4 5-6",
  Agility:"m13 2-10 12h8l-1 8 11-13h-9z",
  Armor:"m12 2 9 4c0 10-4 13-9 16C7 19 3 16 3 6z",
  Lift:"m4 11 8-7 8 7M4 18l8-7 8 7"
};
const icon = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
document.querySelectorAll("[data-icon]").forEach(el=>el.insertAdjacentHTML("afterbegin",icon(el.dataset.icon)));

const tabs=[...$("family").querySelectorAll("[role=tab]")];
function requestedClass(){
  const id=new URLSearchParams(location.search).get("class");
  return tabs.find(t=>t.dataset.class===id)?.dataset.class ?? "lifter";
}
function markTabs(id){
  for(const tab of tabs){
    const active=tab.dataset.class===id;
    tab.setAttribute("aria-selected",active);
    tab.tabIndex=active?0:-1;
  }
  $("assembly").setAttribute("aria-labelledby","tab-"+id);
}
markTabs(requestedClass());

// One WebGL context renders both the catalog thumbnails and the interactive stage.
const renderer = new T.WebGLRenderer({alpha:true, antialias:true, preserveDrawingBuffer:true,powerPreference:"high-performance"});
renderer.toneMapping=T.AgXToneMapping;
renderer.toneMappingExposure=1.03;
const scene = new T.Scene();
const camera = new T.OrthographicCamera(-2,2,2,-2,.1,100);
const V = T.Vector3;
const point = ([x,y,z])=>new V(x,z,-y);
studio(renderer,scene);
scene.add(new T.HemisphereLight(0xdceaff,0x8d99af,.74));
function keyLight(x,y,z,color,strength) {
  const light = new T.DirectionalLight(color,strength);
  light.position.set(x,y,z);
  scene.add(light);
  return light;
}
const sun=keyLight(-9,15,8,0xfff4e9,2.42);
keyLight(2,3,-5,0xbaddff,2.35);
keyLight(-4,1,-2,0x8bd3ff,.64);
const getKit=kitLoader(scene.environment);
let {catalog,models:parts,finish,thumbs}=await getKit(requestedClass());
const factoryFinish=brand=>defaultPaint(brand,catalog);
let {slots, stats} = catalog;
const colors = {Ember:"#ff5915", Gold:"#ffbb1f", Glacier:"#2edbfa", Cobalt:"#447aff", Orchid:"#b575ff", Mint:"#39e7a6"};
const initial = Object.fromEntries(slots.map(s=>[s.id,s.parts[0].id]));
let selected = slots[0], build = {...initial}, paint = factoryFinish(slots[0].parts[0].brand), exploded = false;
const equipped = s => s.parts.find(p=>p.id===build[s.id]);

// Fit projected geometry, including the actual blade tips, to the available space.
function fit(obj, direction, aspect, padding, usableHeight=1) {
  camera.position.copy(direction).normalize().multiplyScalar(20);
  camera.lookAt(0,0,0);
  camera.updateMatrixWorld();
  obj.updateMatrixWorld(true);
  const box = new T.Box3(), v = new V(), m = new T.Matrix4();
  obj.traverseVisible(o=>{
    if(!o.isMesh) return;
    m.multiplyMatrices(camera.matrixWorldInverse,o.matrixWorld);
    const a = o.geometry.attributes.position;
    for(let i=0;i<a.count;i++)box.expandByPoint(v.fromBufferAttribute(a,i).applyMatrix4(m));
  });
  const size = box.getSize(new V());
  const h = Math.max(size.y/usableHeight,size.x/aspect*padding,size.y*padding);
  const center = box.getCenter(new V()).applyMatrix4(camera.matrixWorld);
  camera.position.add(center);
  Object.assign(camera,{left:-h*aspect/2,right:h*aspect/2,top:h/2,bottom:-h/2});
  camera.updateProjectionMatrix();
  return center;
}
// Only the studio lights and environment belong in the part previews.
const studioScene=scene.clone();
// The main stage casts shadows across sockets. Keep thumbnail lighting independent.
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:5,far:36});
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias=-.00016;
sun.shadow.normalBias=.008;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
function ensureThumbs(){
  if(thumbs[slots[0].parts[0].id])return;
  const saved=camera.clone();
  const ratio=renderer.getPixelRatio();
  renderer.setPixelRatio(1);
  camera.zoom=1;
  renderer.setSize(320,212,false);
  for(const slot of slots) for(const part of slot.parts){
    finish(factoryFinish(part.brand));
    const obj = parts[part.id];
    studioScene.add(obj);
    // Separate paired items read best as a single unit at thumbnail size.
    const twin = slot.paired && obj.children[1];
    if(twin)obj.remove(twin);
    // Look down the length of the long wheelbase to show the front pair clearly.
    const angle=slot.id==="gear" && (part.parents??slot.parents).includes("tail") ? new V(-1,.21,.33)
        :new V(-.62,slot.id==="rotor"?.67:.39,slot.paired?-1:1);
    fit(obj,angle,320/212,1.09);
    renderer.render(studioScene,camera);
    thumbs[part.id]=renderer.domElement.toDataURL();
    studioScene.remove(obj);
    if(twin)obj.add(twin);
  }
  camera.copy(saved);
  renderer.setPixelRatio(ratio);
}
ensureThumbs();
const craft = new T.Group();
scene.add(craft);
const viewport = $("viewport");
viewport.append(renderer.domElement);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
const controls = new OrbitControls(camera,renderer.domElement);
controls.enablePan=false;
controls.minZoom=.45;
controls.maxZoom=4;
controls.zoomSpeed=.72;
const directions = {Orbit:new V(-.63,.405,1),Side:new V(0,0,1),Front:new V(-1,0,0),Top:new V(0,1,.0001)};
let view = "Orbit", dirty=true;
const redraw=()=>{dirty=true};
controls.addEventListener("change",redraw);
controls.addEventListener("start",()=>{
  if(view!=="Orbit") setViewLabel("Orbit");
});
function setViewLabel(name){
  view=name;
  for(const b of $("views").children)b.classList.toggle("current",b.dataset.view===name);
}
function frame(direction=camera.position.clone().sub(controls.target)){
  const {clientWidth:w,clientHeight:h}=viewport;
  if(renderer.domElement.clientWidth!==w || renderer.domElement.width!==Math.floor(w*renderer.getPixelRatio()) || renderer.domElement.height!==Math.floor(h*renderer.getPixelRatio())) renderer.setSize(w,h,false);
  const padding = Math.max(1.12,Math.min(1.32,1.1+Math.max(0,w/h-1)*.18));
  const center=fit(craft,direction,w/h,padding,h<440 ? .43 : Math.max(.48,1-288/h));
  // Reserve space above the model for its name and below for the toolbar.
  const fullHeight=Math.max(camera.top*2,3.8);
  const shift=h<440 ? -.024 : 0;
  camera.top=fullHeight*(.5-shift);
  camera.bottom=-fullHeight*(.5+shift);
  camera.updateProjectionMatrix();
  controls.target.copy(center);
  controls.update();
  redraw();
}
function preset(name){
  setViewLabel(name);
  camera.zoom=1;
  frame(directions[name]);
}
function zoom(factor){
  camera.zoom=T.MathUtils.clamp(camera.zoom*factor,controls.minZoom,controls.maxZoom);
  camera.updateProjectionMatrix();
  redraw();
}
$("plus").onclick=()=>zoom(1.18);
$("minus").onclick=()=>zoom(1/1.18);
$("reset").onclick=()=>preset("Orbit");
for(const b of $("views").children)b.onclick=()=>preset(b.dataset.view);

// Soft contact shadow and hangar grid.
const ground = new T.Group();
scene.add(ground);
const grid = new T.GridHelper(34,44,0x97bbcf,0x97bbcf);
grid.material.transparent = true;
grid.material.opacity = .13;
grid.material.depthWrite=false;
ground.add(grid);
const pad=document.createElement("canvas");
pad.width=pad.height=256;
const ctx=pad.getContext("2d");
const shade=ctx.createRadialGradient(128,128,1,128,128,128);
shade.addColorStop(0,"#04080ee6"); shade.addColorStop(.5,"#04080e88");shade.addColorStop(1,"#04080e00");
ctx.fillStyle=shade;ctx.fillRect(0,0,256,256);
const shadow=new T.Mesh(new T.PlaneGeometry(8,3.8),new T.MeshBasicMaterial({map:new T.CanvasTexture(pad),transparent:true,depthWrite:false}));
shadow.rotation.x=-Math.PI/2;
shadow.position.y=.012;
ground.add(shadow);
scene.fog=new T.Fog(0x222d39,29,40);

function pose(t){
  for(const s of slots){
    const obj=parts[build[s.id]];
    const [x,y,z]=s.explode;
    obj.position.fromArray(s.mountGltf).addScaledVector(point([x,0,z]),t);
    if(s.paired){
      obj.children[0].position.z=-y*t;
      obj.children[1].position.z=y*t;
    }
  }
  const groundY=catalog.parts.find(p=>p.id===build.gear).boundsUnity.min[1];
  ground.position.y=groundY-.006+slots.find(s=>s.id==="gear").explode[2]*t;
}
let spread=0;
function assemble(){
  craft.clear();
  for(const slot of slots) craft.add(parts[build[slot.id]]);
  applyPaint();
  syncLivery();
  pose(spread);
  frame();
}
function tick(){
  const target=Number(exploded);
  if(spread!==target){
    spread=T.MathUtils.lerp(spread,target,.2);
    if(Math.abs(target-spread)<.002)spread=target;
    pose(spread);
    frame();
  }
  if(dirty){
    ground.visible=review.mode==="livery" && camera.position.y>controls.target.y+.2;
    grid.material.opacity=.14*Math.min(1,(camera.position.y-controls.target.y)/4);
    if(review.mode==="wire")renderWire(renderer,scene,camera,craft,selected.id);
    else renderer.render(scene,camera);
    dirty=false;
  }
  requestAnimationFrame(tick);
}
$("explode").onclick=()=>{
  exploded=!exploded;
  $("explode").setAttribute("aria-pressed",exploded);
};

function showStats(preview=equipped(selected)){
  $("stats").innerHTML=stats.map((label,i)=>{
    const value=slots.reduce((total,s)=>total+equipped(s).stats[i],0);
    const delta=preview.stats[i]-equipped(selected).stats[i];
    return `<div class="stat">${icon(label)}${label}
        <span class="delta ${delta<0?"negative":""}">${delta ? (delta>0?"+":"")+delta : ""}</span>
        <span class="num">${value}</span></div><div class="track"><b style="width:${value}%"></b></div>`;
  }).join("");
}
function showChoice(item){
  $("ability").innerHTML=item.ability?icon("Agility")+item.ability:"";
  $("desc").textContent=item.description;
  showStats(item);
}
function ui(){
  redraw();
  const match=catalog.presets.find(p=>slots.every(s=>build[s.id]===p.build[s.id]));
  setPresets.active?.(catalog.presets.indexOf(match));
  const variant=match && match.name!==equipped(slots[0]).name ? match.name : catalog.classId;
  $("maker").textContent=equipped(slots[0]).brand+"  /  "+catalog.interface+" "+variant;
  document.querySelector(".rack small").textContent=slots.length+" / "+slots.length;
  $("title").textContent=equipped(slots[0]).name;
  $("title").classList.toggle("long",equipped(slots[0]).name.length>=10);
  $("category").innerHTML=selected.name+`<small>${selected.parts.length} options</small>`;
  $("slots").replaceChildren();
  for(const s of slots){
    const item=equipped(s);
    const button=document.createElement("button");
    button.className="slot"+(s===selected?" selected":"");
    button.setAttribute("aria-pressed",s===selected);
    button.innerHTML=`<img alt="" src="${thumbs[item.id]}"><span><span class="sub">${s.name}</span><strong>${item.name}</strong></span>${icon("next")}`;
    button.onclick=()=>{closePaint();selected=s;ui()};
    $("slots").append(button);
  }
  $("choices").replaceChildren();
  for(const item of selected.parts){
    const active=item===equipped(selected);
    const b=document.createElement("button");
    b.className="option"+(active?" selected":"");
    b.setAttribute("aria-pressed",active);
    b.innerHTML=`<img alt="" src="${thumbs[item.id]}"><span><span class="sub">${item.brand}</span><strong>${item.name}</strong></span><i>${active?icon("check"):""}</i>`;
    b.onmouseenter=b.onfocus=()=>showChoice(item);
    b.onmouseleave=b.onblur=()=>showChoice(equipped(selected));
    b.onclick=()=>{
      build[selected.id]=item.id;
      assemble();
      ui();
    };
    $("choices").append(b);
  }
  showChoice(equipped(selected));
  document.querySelectorAll("#paint button").forEach(b=>{
    b.classList.toggle("selected",colors[b.title]===paint.accent);
    b.setAttribute("aria-pressed",colors[b.title]===paint.accent);
  });
}
for(const [name,hex] of Object.entries(colors)){
  const b=document.createElement("button");
  b.style.setProperty("--swatch",hex);
  b.title=name;
  b.setAttribute("aria-label",name+" accent");
  b.onclick=()=>{paint={...paint,accent:hex};applyPaint();syncLivery();redraw();ui()};
  $("paint").append(b);
}
$("random").onclick=()=>{
  const pick=items=>items[Math.floor(Math.random()*items.length)];
  for(const s of slots)build[s.id]=pick(s.parts).id;
  paint={...paint,accent:pick(Object.values(colors))};
  assemble();
  ui();
};

let previewWear=null;
function applyPaint(){
  finish(previewWear===null?paint:{...paint,wear:previewWear},build);
}
const actions={
  slots, factoryFinish, get:()=>paint, maker:()=>equipped(slots[0]).brand,
  change:next=>{paint=next;applyPaint();redraw();ui()},
  factoryByMaker:i=>{
    const id=slots[0].parts[i].id;
    actions.factory(catalog.presets.findIndex(p=>p.group==="Factory"&&p.build.core===id));
  },
  factory:(index,keepView=false)=>{
    resetPreview();
    build={...catalog.presets[index].build};
    paint=factoryFinish(actions.maker());
    selected=slots.find(s=>s.id===(catalog.presets[index].group==="Factory"?"core":"gear"));
    assemble();ui();if(!keepView)preset("Orbit");
  }
};
const syncLivery=setupLivery(actions);
document.querySelector("[data-wear]").parentNode.firstChild.textContent="MaterialWorks wear ";
const resetPreview=setupWearPreview(value=>{
  previewWear=value;
  applyPaint();
  redraw();
});
const clay=new T.MeshStandardMaterial({color:0xc3c7cc,roughness:.71});
const ink=new T.MeshBasicMaterial({color:0x111920,toneMapped:false});
const review={mode:"livery"};
function setMode(mode){
  review.mode=mode;
  delete viewport.dataset.wires;
  if(mode==="wire"){
    const current=parts;
    loadWires(catalog,current).then(()=>{
      if(review.mode==="wire"&&parts===current){
        viewport.dataset.wires="ready";
        redraw();
      }
    }).catch(e=>{console.error(e);notify("Wireframe unavailable")});
  }
  scene.overrideMaterial=mode==="clay"?clay:mode==="silhouette"?ink:null;
  scene.background=mode==="silhouette"?new T.Color(0xb6c4d2):null;
  for(const model of Object.values(parts))model.traverse(o=>{
    if(o.userData.marking)o.visible=mode==="livery";
  });
  redraw();
}
const setPresets=setupReview(catalog.presets,(index,keepView)=>{closePaint();actions.factory(index,keepView)},setMode);
function closePaint(){
  if(!$("livery-panel").hidden)document.querySelector("[data-close]").click();
}
const storageKey=()=>"hangar:v11:"+catalog.classId;
const draftKey=()=>storageKey()+":draft";
let saves=[],timer;
function notify(text){
  clearTimeout(timer);
  $("notice").textContent=text;
  timer=setTimeout(()=>$("notice").textContent="",2700);
}
function compatible(entry){
  return entry?.classId===catalog.classId && entry.interface===catalog.interface && entry.paint?.overrides &&
    slots.every(s=>s.parts.some(p=>entry.build?.[s.id]===p.id));
}
function loadSaves(){
  saves=[];
  try{
    saves=JSON.parse(localStorage.getItem(storageKey())||"[]").filter(compatible);
  }catch{notify("Browser storage unavailable or unreadable.")}
  $("count").textContent=saves.length;
}
loadSaves();
function snapshot(name){
  return {name,build:{...build},paint:structuredClone(paint),classId:catalog.classId,
    interface:catalog.interface,schemaVersion:catalog.schemaVersion,unityChassisId:equipped(slots[0]).unityChassisId};
}
function download(entry){
  const file=new Blob([JSON.stringify(entry,null,2)],{type:"application/json"});
  const link=document.createElement("a");
  link.href=URL.createObjectURL(file);
  link.download=catalog.classId+"-"+entry.build.core+"-"+(entry.paint.number||"custom")+".json";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}
function persist(next){
  try{localStorage.setItem(storageKey(),JSON.stringify(next))}
  catch{notify("Could not save. Check browser storage.");return false}
  saves=next;
  $("count").textContent=saves.length;
  return true;
}
const modal=$("modal"),content=$("content");
$("close").onclick=()=>modal.close();
$("save").onclick=()=>{
  content.innerHTML='<h2>Save build</h2><form><label>Build name<input required maxlength="36" autocomplete="off"></label><button class="primary">Save build</button></form>';
  const input=content.querySelector("input");
  input.value=equipped(slots[0]).name+" "+String(saves.length+1).padStart(2,"0");
  content.querySelector("form").onsubmit=e=>{
    e.preventDefault();
    const name=input.value.trim();
    if(!name){input.focus();return}
    if(persist([snapshot(name),...saves])){
      modal.close();notify("Saved to My builds");
    }
  };
  modal.showModal();
  input.select();
};
function library(){
  content.innerHTML="<h2>My builds</h2>";
  if(!saves.length)content.innerHTML+="<p>Save a build to keep its parts and accent color in this browser.</p>";
  saves.forEach((entry,i)=>{
    const row=document.createElement("div");
    row.className="row";
    row.innerHTML='<div><strong></strong><small></small></div><button class="primary">Load</button><button data-export title="Export loadout as JSON">JSON</button><button title="Delete" aria-label="Delete">'+icon("close")+'</button>';
    row.querySelector("strong").textContent=entry.name;
    row.querySelector("small").textContent=entry.build.core+" / "+entry.paint.number;
    row.querySelector(".primary").onclick=()=>{
      build={...entry.build};paint=structuredClone(entry.paint);
      assemble();ui();modal.close();notify("Build loaded");
    };
    row.querySelector("[data-export]").onclick=()=>download(entry);
    row.lastChild.onclick=()=>{
      if(confirm("Delete "+entry.name+"?")&&persist(saves.filter((_,j)=>j!==i)))library();
    };
    content.append(row);
  });
  if(!modal.open)modal.showModal();
}
$("library").onclick=library;
function requestedPreset(){
  return catalog.presets.findIndex(p=>p.name.toLowerCase().replaceAll(" ","-")===location.hash.slice(1));
}
const drafts=new Map();
function restoreDraft(){
  let draft=drafts.get(catalog.classId);
  try{draft??=JSON.parse(sessionStorage.getItem(draftKey()))}catch{}
  if(!compatible(draft)||draft.schemaVersion!==catalog.schemaVersion)return false;
  build={...draft.build};
  paint=structuredClone(draft.paint);
  return true;
}
function loading(id){
  $("assembly").setAttribute("aria-busy",!!id);
  for(const tab of tabs)tab.classList.toggle("pending",tab.dataset.class===id);
}

let switchNumber=0;
async function switchClass(id,push=true){
  const request=++switchNumber;
  loading(id);
  try{
    if(id===catalog.classId){
      if(!push && requestedPreset()>=0){closePaint();actions.factory(requestedPreset())}
      return;
    }
    const kit=await getKit(id);
    // Later clicks win, even if an earlier kit is slower to load.
    if(request!==switchNumber)return;
    const draft=snapshot("Draft");
    drafts.set(catalog.classId,draft);
    try{sessionStorage.setItem(draftKey(),JSON.stringify(draft))}catch{}
    if(modal.open)modal.close();
    closePaint();
    ({catalog,models:parts,finish,thumbs}=kit);
    ({slots,stats}=catalog);
    selected=slots.find(s=>s.id===selected.id)??slots[0];
    loadSaves();
    ensureThumbs();
    setPresets(catalog.presets);
    setMode(review.mode);
    const index=push ? -1 : requestedPreset();
    if(!restoreDraft()){
      build={...catalog.presets[Math.max(0,index)].build};
      paint=factoryFinish(actions.maker());
    }
    assemble();
    ui();
    markTabs(id);
    if(push){
      const url=new URL(location.href);
      url.searchParams.set("class",id);
      url.searchParams.set("resume","1");
      url.hash="";
      history.pushState(null,"",url);
    }
  }catch(error){
    if(request===switchNumber)notify(error.message);
    console.error(error);
  }finally{
    if(request===switchNumber)loading();
  }
}
tabs.forEach((tab,i)=>{
  tab.onclick=()=>switchClass(tab.dataset.class);
  tab.onkeydown=e=>{
    const next={ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[e.key];
    if(next===undefined)return;
    e.preventDefault();
    tabs[next].focus();
    tabs[next].click();
  };
});
window.addEventListener("popstate",()=>switchClass(requestedClass(),false));
if(requestedPreset()<0 && new URLSearchParams(location.search).has("resume") && restoreDraft()){
  assemble();ui();preset("Orbit");
}else actions.factory(Math.max(0,requestedPreset()));
loading();
for(const button of document.querySelectorAll("header button:disabled"))button.disabled=false;
new ResizeObserver(()=>frame()).observe(viewport);
tick();
}
start().catch(e=>{
  console.error(e);
  document.getElementById("notice").textContent="The class kit failed to load. "+e.message;
});
