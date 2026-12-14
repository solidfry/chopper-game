import {loadKit} from "./finish.js";

function readBundle(id){
  return new Promise((resolve,reject)=>{
    const script=document.createElement("script");
    script.src=(["scout","lifter"].includes(id)?"":"../v8/")+"kits/"+id+"/hangar.js";
    script.onload=script.onerror=()=>{
      const data=script.payload;
      script.remove();
      if(data?.catalog.classId===id)resolve(data);
      else reject(new Error("Could not open the "+id+" kit."));
    };
    document.body.append(script);
  });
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
