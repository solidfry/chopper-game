import * as T from "three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import assets from "kit:assets";

export const factoryFinish = index=>({
  primary:index?"#788376":"#cfdae3", secondary:index?"#394140":"#293453",
  accent:index?"#ffad48":"#ff5915", wear:index ? .46 : .2, number:index?"83":"47", decal:index?"chevron":"bars",overrides:{}
});

export function studio(renderer,scene){
  const room = new RoomEnvironment();
  const generator = new T.PMREMGenerator(renderer);
  scene.environment=generator.fromScene(room,.04).texture;
  scene.environmentIntensity=.57;
  generator.dispose();
  room.dispose();
}

const tile=512;
function coating(){
  // A repeatable, metre-scale roughness and scuff mask. The GLBs carry UVs and baked contact shading.
  let seed=6432;
  function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
  const surface=document.createElement("canvas");
  surface.width=surface.height=tile;
  const c=surface.getContext("2d");
  const pixels=c.createImageData(tile,tile);
  for(let i=0;i<pixels.data.length;i+=4){
    const n=165+Math.floor(85*random());
    pixels.data.set([n,n,n,255],i);
  }
  c.putImageData(pixels,0,0);
  for(let i=0;i<4500;i++){
    const x=random()*tile,y=random()*tile;
    c.fillStyle=random()>.35?"#140e07a3":"#ffffffb8";
    c.fillRect(x,y,.5+random()**7*16,.4+random()*1.5);
  }
  for(let i=0;i<36;i++){
    const x=64+random()*(tile-128),y=64+random()*(tile-128);
    const grad=c.createRadialGradient(x,y,0,x,y,12+random()*50);
    grad.addColorStop(0,"#18130a37");grad.addColorStop(1,"#26170900");
    c.fillStyle=grad;
    c.fillRect(x-64,y-64,128,128);
  }
  const tex=new T.CanvasTexture(surface);
  tex.wrapS=tex.wrapT=T.RepeatWrapping;
  tex.anisotropy=4;
  return tex;
}
const texture=coating();
const wear={value:0};
const ink=document.createElement("canvas");
ink.width=384;ink.height=256;
const markings=new T.CanvasTexture(ink);
markings.colorSpace=T.SRGBColorSpace;
function stencil(state){
  const c=ink.getContext("2d");
  c.clearRect(0,0,384,256);
  c.fillStyle=new T.Color(state.secondary).getHSL({}).l>.44?"#152128":"#f4f2dd";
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

export async function loadKit(catalog){
  const loader=new GLTFLoader();
  const models={};
  await Promise.all(catalog.parts.map(async record=>{
    const bytes=assets[record.id];
    const gltf=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
    const body=gltf.scene;
    body.traverse(o=>{
      if(!o.isMesh)return;
      const m=o.material;
      if(!["metal","ice","hot","glass","rubber","black"].includes(m.name)){
        m.bumpMap=texture;
        m.bumpScale=.0013;
        m.roughnessMap=texture;
        m.onBeforeCompile=shader=>{
          shader.uniforms.fieldWear=wear;
          shader.fragmentShader="uniform float fieldWear;\n"+shader.fragmentShader.replace("#include <color_fragment>",`
            #include <color_fragment>
            float mask = texture2D(roughnessMap,vRoughnessMapUv).r;
            float dirt = 1.0 - smoothstep(.24,.91,mask);
            vec3 scuffed = mix(diffuseColor.rgb,vec3(.095,.072,.046),dirt*.76);
            scuffed = mix(scuffed, vec3(.46,.43,.40),1.0-smoothstep(.09,.26,mask));
            diffuseColor.rgb = mix(diffuseColor.rgb,scuffed,fieldWear);
          `);
        };
      }
      if(m.name==="glass"){m.envMapIntensity=1.6;m.roughness=.19}
    });
    if(record.slot==="core"){
      for(const side of [-1,1]){
        const sign=new T.Mesh(new T.PlaneGeometry(.547,.362),
          new T.MeshBasicMaterial({map:markings,transparent:true,depthWrite:false}));
        sign.position.set(-.887,.258,side*(record.id==="kestrel"?.937:.991));
        if(side<0)sign.rotation.y=Math.PI;
        body.add(sign);
      }
    }
    const obj=models[record.id]=new T.Group();
    obj.add(body);
    if(catalog.slots.find(s=>s.id===record.slot).paired){
      const twin=body.clone();
      twin.scale.z=-1;
      obj.add(twin);
    }
  }));
  function finish(state){
    wear.value=state.wear;
    stencil(state);
    for(const record of catalog.parts){
      const primary=state.overrides[record.slot]||state.primary;
      const palette={shell:primary,dark:state.secondary,paint:state.accent};
      // Anvil, Hammer, Vector and Fork use painted metal plates as a second surface.
      if(["anvil","hammer","vector","fork"].includes(record.id))
        palette.trim=new T.Color(primary).lerp(new T.Color(state.secondary),.42);
      models[record.id].children[0].traverse(o=>{
        if(!o.isMesh)return;
        const color=palette[o.material.name];
        if(color)o.material.color.set(color);
      });
    }
  }
  return {models,finish};
}
