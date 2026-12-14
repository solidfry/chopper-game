import {loadKit} from "./finish.js";

export function readBundle(id,name="hangar"){
  return new Promise((resolve,reject)=>{
    const script=document.createElement("script");
    script.src="kits/"+id+"/"+name+".js";
    script.onload=script.onerror=()=>{
      const data=script.payload;
      script.remove();
      if(name==="wire" ? data : data?.catalog.classId===id)resolve(data);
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
