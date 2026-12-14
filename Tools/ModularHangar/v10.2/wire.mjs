// Same feature-edge rules as WireframeMesh.Build. Weld across material
// primitives in part-local coordinates, then offset along the face bisector.
import {Vector3} from "three";
import {mkdirSync,readFileSync,writeFileSync} from "node:fs";
import {build} from "esbuild";
import assert from "node:assert/strict";

export const settings={creaseDegrees:35,linePush:.01,weldMetres:.0001};
export function featureLines(streams,{creaseDegrees,linePush,weldMetres}=settings){
  const unique=new Map(),vertices=[],edges=new Map();
  const weld=v=>{
    const key=v.toArray().map(x=>Math.round(x/weldMetres)).join(",");
    if(!unique.has(key)){
      unique.set(key,vertices.length);
      vertices.push(v);
    }
    return unique.get(key);
  };
  function add(a,b,n){
    const k=a<b?a+":"+b:b+":"+a;
    const e=edges.get(k);
    if(!e)edges.set(k,{a,b,first:n,count:1});
    else if(++e.count===2)e.second=n;
  }
  for(const {positions,indices} of streams){
    const corners=[];
    for(let i=0;i<positions.length;i+=3)corners.push(weld(new Vector3().fromArray(positions,i)));
    for(let i=0;i<indices.length;i+=3){
      const a=corners[indices[i]],b=corners[indices[i+1]],c=corners[indices[i+2]];
      if(a===b||b===c||a===c)continue;
      const n=new Vector3().subVectors(vertices[b],vertices[a])
        .cross(new Vector3().subVectors(vertices[c],vertices[a])).normalize();
      add(a,b,n);add(b,c,n);add(c,a,n);
    }
  }
  const limit=Math.cos(creaseDegrees*Math.PI/180),out=[];
  for(const {a,b,first,second,count} of edges.values()){
    if(count===2&&first.dot(second)>=limit)continue;
    const shift=first.clone();
    if(count===2)shift.add(second).normalize();
    shift.multiplyScalar(linePush);
    for(const i of [a,b]){
      const v=vertices[i];
      out.push(v.x+shift.x,v.y+shift.y,v.z+shift.z);
    }
  }
  return new Float32Array(out);
}

function readGeometry(bytes){
  const size=bytes.readUInt32LE(12);
  const doc=JSON.parse(bytes.subarray(20,20+size).toString());
  const read=(index,Type,arity)=>{
    const a=doc.accessors[index],v=doc.bufferViews[a.bufferView];
    assert(!v.byteStride && a.componentType===(arity===3?5126:5125));
    return new Type(bytes.buffer,bytes.byteOffset+28+size+(v.byteOffset||0)+(a.byteOffset||0),a.count*arity);
  };
  return doc.meshes[0].primitives.map(p=>({
    positions:read(p.attributes.POSITION,Float32Array,3),indices:read(p.indices,Uint32Array,1)
  }));
}

export async function bake(kit,records){
  const directory=kit+"/wire";
  mkdirSync(directory,{recursive:true});
  const files={},imports=[],entries=[];
  for(const [i,r] of records.entries()){
    const array=featureLines(readGeometry(readFileSync(kit+"/"+r.asset)));
    assert(array.length>0&&array.length%6===0&&array.every(Number.isFinite),r.id);
    const file=r.id+".bin";
    writeFileSync(directory+"/"+file,array);
    files[r.id]={file,segments:array.length/6,slot:r.slot,host:r.host};
    imports.push('import w'+i+' from "./'+file+'";');
    entries.push(JSON.stringify(r.id)+':w'+i);
  }
  const meta={settings,format:"Float32LE pairs of XYZ, part-local glTF metres",files};
  writeFileSync(directory+"/index.json",JSON.stringify(meta,null,2));
  await build({stdin:{contents:imports.join("\n")+"\ndocument.currentScript.payload={"+entries.join(",")+"};",
    resolveDir:directory},bundle:true,minify:true,loader:{".bin":"binary"},outfile:kit+"/wire.js"});
  console.log(kit,records.length,"wireframes",Object.values(files).reduce((a,v)=>a+v.segments,0),"segments");
}

