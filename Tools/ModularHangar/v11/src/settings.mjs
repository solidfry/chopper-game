// Shared by the viewer and export manifest. The GLB supplies unmodified role defaults.
export const stencils={
  // Keep both inks on the exposed cheek, clear of the sill and hatches.
  nightfreightcab:[-2.805,-.251,.285,.078,.97],
  needlecab:[-1.447,.077,.184,.057,.65],
  gunshipcab:[-3.394,-.043,.225,.071,.355],
  wispwings:[.268,1.316,.148,.069,0],
  needlewings:[.379,1.325,.132,.064,0],
  cleat:[.38,1.425,.181,.089,0],
  halowings:[.769,1.722,.273,.116,0],
  assaultcab:[-3.18,-.072,.175,.064,.835],
  assaultclosed:[-3.18,-.072,.175,.064,.835],
  visor:[-3.265,-.061,.255,.075,.48],
  citadelwings:[.65,1.92,.208,.099,0],
  harrowwings:[.721,1.654,.184,.086,0],
  scoutwings:[.124,1.218,.157,.068,0],
  gunshipwings:[.55,1.58,.165,.086,0],
  assaultwings:[.258,2.05,.224,.125,0],
  cargocab:[-2.178,-.248,.343,.097,.94],
  lifter:[2.17,.100,.334,.102,.85],
  liftercab:[-3.029,.379,.296,.093,.731],
  lifterglass:[-3.029,.379,.296,.093,.731]
};
export const badges={gunshipwings:[.868,-.087,.16,2.355],assaultwings:[.575,.036,.222,2.99]};
export const screenPitch=[.021,.0182];
export const hasScreen=part=>part.brand==="Corvid"&&part.slot==="boost";

export function tune(m,record,catalog,environment){
  const detailed=["cab","core","boost","wings"].includes(record.slot);
  const arcus=detailed&&record.brand==="Arcus";
  const vanta=detailed&&record.brand==="Vanta";
  const industrial=detailed&&record.brand==="Switchyard";
  if(detailed&&["shell","trim","dark","metal","joint"].includes(m.name)){
    const panel=m.name==="shell"||m.name==="dark";
    m.metalness=panel?(arcus?.21:vanta?.48:industrial?.34:.3):m.name==="joint"?.28:.7;
    m.roughness=panel?(arcus?.45:vanta?.51:industrial?.64:.56):m.name==="joint"?.83:.47;
    m.envMap=environment;
    m.envMapIntensity=panel?(arcus?.205:vanta?.37:.32):.47;
  }
  const heavy=catalog.classId==="lifter"&&record.brand!=="Arcus";
  if(heavy && ["shell","trim","dark"].includes(m.name)){
    m.roughness=record.brand==="Vanta"?.47:.61;
    m.metalness=record.brand==="Vanta"?.46:.41;
    m.envMap=environment;
    m.envMapIntensity=record.brand==="Vanta"?.32:.36;
  }
  if((["lifter","scout"].includes(catalog.classId) && ["green","hot","red"].includes(m.name)) ||
     (catalog.classId==="assault" && (record.sourceId??record.id)==="assaultcab" && m.name==="red"))
    m.emissiveIntensity=m.name==="red"?1.4:2.12;
  if(m.name==="glass"){
    // An explicit PMREM lets glass use its own reflection strength.
    m.envMap=environment;
    m.envMapIntensity=record.brand==="Switchyard"?.055:.22;
    if(catalog.classId==="scout"){
      m.envMapIntensity=record.brand==="Arcus"?.124:.093;
      m.roughness=.165;
    }else m.roughness=.26;
    m.metalness=.62;
    if(detailed){
      m.envMapIntensity=catalog.classId==="scout"?(arcus?.142:vanta?.126:.112)
        :arcus?.154:vanta?.185:industrial?.118:.263;
      m.roughness=arcus?.184:vanta?.166:industrial?.188:.159;
      m.metalness=.46;
      if(record.id==="liftercab"||record.id==="lifterglass"){
        m.envMapIntensity=.116;
        m.roughness=.19;
      }
    }
  }
}
