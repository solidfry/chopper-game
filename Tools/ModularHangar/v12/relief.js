import * as T from "three";
import {registerRelief} from "../v11/src/materialworks.js";
import styles from "./surfaces.json";
import plates from "./plates.json";
import urls from "./tiles.json";

import {project} from "./project.mjs";
import body from "./joined/harrow.glb";
import nose from "./joined/harrowcab.glb";
import bodyWire from "./joined/wire/harrow.bin";
import noseWire from "./joined/wire/harrowcab.bin";

const cache=new Map();
import {glaze,cabin} from "./glass.js";
registerRelief({
  glaze,cabin,
  coat(record,role){
    if(["core","cab","wings","boost","tail"].includes(record.slot))
      return styles[record.brand]?.coats?.[role];
  },
  joined:{harrow:{mesh:body,wire:bodyWire},harrowcab:{mesh:nose,wire:noseWire}},
  async load(assets,texture){
    const keys=Object.keys(styles).filter(k=>!styles[k].origin||assets[k]);
    await Promise.all(keys.map(k=>{
      if(!cache.has(k))cache.set(k,texture(urls[k],false,true).then(map=>{
        if(k!=="wearNormal")map.channel=1;
        if(styles[k].origin)map.wrapS=map.wrapT=T.ClampToEdgeWrapping;
        return map;
      }));
      return cache.get(k);
    }));
    return Object.fromEntries(await Promise.all(keys.map(async k=>[k,await cache.get(k)])));
  },
  bind(o,record,mount,maps){
    const m=o.material;
    const spec=plates[record.id]?.[m.name];
    if(!spec)return;
    for(let parent=o.parent;parent;parent=parent.parent)if(parent.userData.trimChoice)return;
    const [key,strength,faces,bits]=spec,style=styles[key];
    o.geometry=project(o.geometry,mount,style,faces,bits);
    m.normalMap=maps[key];
    m.normalScale.setScalar(strength);
    // Signed height is independent of the tangent normal. Keep pressed
    // seams dark in clean paint and reveal fastener edges as wear rises.
    return {key,strength,mask:`pressMask(texture2D(normalMap,vNormalMapUv).a)*${strength.toFixed(4)}`,
      polish:style.polish,weather:style.weather,highlight:style.origin ? .35 : 1,chip:style.chip};
  }
});
