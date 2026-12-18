// Use the same high-performance adapter for capture and validation.
export async function launchHangar(chromium){
  const options={channel:process.env.BROWSER_CHANNEL||"msedge",headless:true};
  const gpu=["--enable-gpu","--force_high_performance_gpu"];
  if(process.platform==="win32")gpu.push("--use-angle=d3d11");
  for(const software of [false,true]){
    const browser=await chromium.launch({...options,args:software?
      ["--enable-unsafe-swiftshader","--use-angle=swiftshader"]:gpu});
    const page=await browser.newPage();
    const device=await page.evaluate(()=>{
      const gl=document.createElement("canvas").getContext("webgl2",{powerPreference:"high-performance"});
      if(!gl)return null;
      const ext=gl.getExtension("WEBGL_debug_renderer_info");
      return gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER);
    });
    await page.close();
    if(device){
      console.log("Hangar WebGL2:",device);
      return browser;
    }
    await browser.close();
    if(!software)console.warn("Hardware WebGL2 unavailable, retrying in software.");
  }
  throw Error("No WebGL2 renderer available");
}
