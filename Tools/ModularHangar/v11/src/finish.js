import {tune} from "./settings.mjs";
import {applySurface,loadSurfaces} from "./materialworks.js";
import profile from "../profile.json";
import {stencilOn} from "../../v10.4/src/surface.js";
import {setPattern} from "../../v10.4/src/pattern.js";
import * as T from "three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {DecalGeometry} from "three/examples/jsm/geometries/DecalGeometry.js";

const identity={
  Arcus:["47","bars"], Switchyard:["83","chevron"],
  Corvid:["12","bars"], Vanta:["09","chevron"]
};
export function factoryFinish(brand,kit) {
  const [primary,secondary,accent]=kit.factoryColors[brand].map(v=>"#"+v);
  const [number,decal]=identity[brand];
  const wear=(kit.classId==="lifter"?profile.lifterWear:profile.factoryWear)[brand];
  return {primary,secondary,accent,wear,number,decal,overrides:{},pattern:"plain",trim:"factory",finishes:{}};
}

export function studio(renderer,scene){
  const room = new RoomEnvironment();
  const generator = new T.PMREMGenerator(renderer);
  scene.environment=generator.fromScene(room,.04).texture;
  scene.environmentIntensity=.57;
  generator.dispose();
  room.dispose();
}

const wear={value:0};
const ink=document.createElement("canvas");
ink.width=384;ink.height=256;
const markings=new T.CanvasTexture(ink);
markings.colorSpace=T.SRGBColorSpace;
function stencil(state){
  const c=ink.getContext("2d");
  c.clearRect(0,0,384,256);
  c.fillStyle=new T.Color(state.primary).getHSL({}).l>.44?"#152128":"#f4f2dd";
  c.textAlign="center";
  c.font="italic 900 160px Arial";
  c.fillText(state.number,187,165,340);
  c.fillStyle=state.accent;
  for(let i=0;i<3&&state.decal!=="none";i++){
    const x=37+i*104;
    c.beginPath();
    c.moveTo(x,235);
    c.lineTo(x+31,191);
    if(state.decal==="bars"){c.lineTo(x+94,191);c.lineTo(x+63,235)}
    else{c.lineTo(x+59,191);c.lineTo(x+90,235);c.lineTo(x+64,235);c.lineTo(x+45,209);c.lineTo(x+26,235)}
    c.fill();
  }
  markings.needsUpdate=true;
}

export async function loadKit(catalog,environment,assets){
  const loader=new GLTFLoader();
  const models={};
  const textures=await loadSurfaces(assets);
  await Promise.all(catalog.parts.map(async record=>{
    const detailed=["cab","core","boost","wings"].includes(record.slot);
    const bytes=assets[record.id];
    const gltf=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
    const body=gltf.scene;
    const mount=catalog.slots.find(s=>s.id===record.slot).mountGltf;
    const pair=textures.joined?.[record.id];
    const joined=[],alternatives=[];
    if(pair){
      const bytes=pair.mesh;
      const fit=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
      fit.scene.traverse(o=>{if(o.isMesh)joined.push(o)});
    }
    for(const kit of catalog.trims.filter(t=>t.host===record.id)){
      const buffer=assets[kit.id];
      const trim=await loader.parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),"");
      trim.scene.userData.trimChoice=kit.style;
      body.add(trim.scene);
    }
    body.traverse(o=>{
      if(!o.isMesh)return;
      o.castShadow=o.receiveShadow=true;
      const m=o.material;
      tune(m,record,catalog,environment);
      applySurface(o,record,mount,textures,wear,detailed);
      if(pair){
        const match=joined.shift();
        if(match.material.name!==m.name)throw Error("Incompatible fit for "+record.id);
        applySurface(match,record,mount,textures,wear,detailed);
        alternatives.push([o,o.geometry,match.geometry]);
      }
    });
    textures.cabin?.(body,record);
    if(record.id==="pusher"){
      // The Lance fin's angled safety bands sit on the actual foil surface.
      const canvas=document.createElement("canvas");
      canvas.width=canvas.height=256;
      const ctx=canvas.getContext("2d");
      ctx.fillStyle="#ce9e46";
      for(let i=-5;i<10;i++){
        ctx.beginPath();
        ctx.moveTo(i*48,256);ctx.lineTo(i*48+144,0);
        ctx.lineTo(i*48+164,0);ctx.lineTo(i*48+20,256);ctx.fill();
      }
      const map=new T.CanvasTexture(canvas);
      map.colorSpace=T.SRGBColorSpace;
      const panels=[];
      body.traverse(o=>{if(o.isMesh && o.material.name==="shell")panels.push(o)});
      for(const side of [-1,1])for(const p of panels){
        const geo=new DecalGeometry(p,new T.Vector3(3.98,1.04,side*.06),
          new T.Euler(0,side>0?0:Math.PI,0),new T.Vector3(.56,1.04,.119));
        if(!geo.attributes.position.count)continue;
        const stripes=new T.Mesh(geo,new T.MeshBasicMaterial({map,transparent:true,
          depthWrite:false,polygonOffset:true,polygonOffsetUnits:-3,polygonOffsetFactor:-3}));
        stripes.userData.marking=true;
        body.add(stripes);
      }
    }
    if(record.slot==="tail"){
      for(const side of [-1,1]){
        // Keep the serial on the broad root before the new M2 booms taper.
        const forwardMark=["harrowtail","gunshiptail"].includes(record.id);
        const freight=catalog.classId==="lifter" && record.brand!=="Arcus";
        const [aft,height,extent,depth]=record.id==="cargotail"?[.973,.648,.524,.786]:freight?[.273,.367,.49,.892]:forwardMark ? [.382,.157,.303,.521] : {
          scout:[.328,.131,.304,.152], gunship:record.id==="duct"?[.721,.263,.344,.142]:[.465,.218,.354,.248],
          assault:[.384,.276,.391,.727],lifter:[.419,.382,.536,1.01]
        }[catalog.classId];
        const centre=new T.Vector3(aft,height,side*extent);
        const rotation=new T.Euler(0,side>0?0:Math.PI,0);
        const panels=[];
        body.traverse(o=>{
          if(o.isMesh && ["shell","dark"].includes(o.material.name))panels.push(o);
        });
        for(const panel of panels){
          const geo=new DecalGeometry(panel,centre,rotation,new T.Vector3(freight?.344:.53,freight?.174:.257,depth));
          if(!geo.attributes.position.count)continue;
          const sign=new T.Mesh(geo,new T.MeshBasicMaterial({map:markings,transparent:true,
            polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,depthWrite:false}));
          sign.userData.marking=true;
          body.add(sign);
        }
      }
    }
    const obj=models[record.id]=new T.Group();
    if(pair){
      obj.joinWire=pair.wire;
      obj.setJoined=on=>{
        obj.joined=on;
        for(const [mesh,standard,joined] of alternatives){
          mesh.geometry=on?joined:standard;
          for(const child of mesh.children)if(child.name==="Cabin lining")child.geometry=mesh.geometry;
        }
        obj.updateWire?.(on);
      };
    }
    obj.add(body);
    if(catalog.slots.find(s=>s.id===record.slot).paired){
      const twin=body.clone();
      twin.scale.z=-1;
      obj.add(twin);
    }
  }));
  function finish(state,build){
    const joined=build?.core==="harrow"&&build.cab==="harrowcab";
    models.harrow?.setJoined?.(joined);
    models.harrowcab?.setJoined?.(joined);
    setPattern(state);
    wear.value=state.wear;
    stencil(state);
    stencilOn.value=state.decal==="none"?0:1;
    for(const record of catalog.parts){
      const primary=state.overrides[record.slot]||state.primary;
      const palette={shell:primary,dark:state.secondary,paint:state.accent};
      models[record.id].children[0].traverse(o=>{
        if(o.userData.trimChoice)o.visible=state.trim===o.userData.trimChoice;
        if(!o.isMesh||o.userData.marking)return;
        const m=o.material;
        if(m.userData.stockRoughness!==undefined){
          m.color.setHex(m.userData.stockColor);
          m.roughness=({matte:.98,satin:.56,gloss:.21})[state.finishes[record.slot]]??m.userData.stockRoughness;
        }
        if(m.userData.finish)m.userData.finish.value=state.finishes[record.slot]?m.roughness:-1;
        const color=palette[o.material.name];
        if(color){
          m.color.set(color);
          if(m.userData.forge){
            // A unit multiplier restores the authored finish on a factory build.
            const index={shell:0,dark:1,paint:2}[m.name];
            const base=new T.Color("#"+catalog.factoryColors[record.brand][index]);
            for(const c of ["r","g","b"])m.color[c]=Math.min(12,m.color[c]/base[c]);
          }
        }
        if(o.material.name==="paint"&&record.brand==="Arcus")
          o.material.emissive.set(state.accent).multiplyScalar(.42);
        if(["dark","trim"].includes(o.material.name)&&!record.materials.includes("shell")&&state.overrides[record.slot])
          o.material.color.set(primary);
      });
    }
  }
  return {models,finish};
}
