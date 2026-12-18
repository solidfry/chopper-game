import {loadKit} from "./finish.js";

function scriptData(src){
  return new Promise((resolve,reject)=>{
    const script=document.createElement("script");
    script.src=src;
    script.onload=script.onerror=()=>{
      const data=script.payload;
      script.remove();
      if(data)resolve(data);
      else reject(new Error("Could not open "+src));
    };
    document.body.append(script);
  });
}

const refits=new Map();
export async function readBundle(id,name="hangar"){
  if(!refits.has(id))refits.set(id,scriptData("../v11/parts/"+id+".js").catch(e=>{
    refits.delete(id);
    throw e;
  }));
  const [data,delta]=await Promise.all([
    scriptData("../v10.4/kits/"+id+"/"+name+".js"),refits.get(id)
  ]);
  if(name==="wire")return Object.assign(data,delta.wire);
  if(data.catalog.classId!==id||delta.catalog.classId!==id)throw Error("Mismatched kit "+id);
  return {catalog:delta.catalog,assets:Object.assign(data.assets,delta.assets)};
}

export function kitLoader(environment){
  const cache=new Map();
  return id=>{
    if(!cache.has(id)){
      const ready=readBundle(id).then(async ({catalog,assets})=>({
        catalog, thumbs:{}, ...await loadKit(catalog,environment,assets)
      })).catch(error=>{
        cache.delete(id);
        throw error;
      });
      cache.set(id,ready);
    }
    return cache.get(id);
  };
}
