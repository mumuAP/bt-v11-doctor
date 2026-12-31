// Pyodide 0.27.7 (MPL-2.0). Only fetch static dependencies, before handling input.
const cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
let runtime;
async function setup() {
  importScripts(cdn + "pyodide.js");
  runtime = await loadPyodide({indexURL:cdn});
  const bundle = await (await fetch("./scanner.json")).json();
  runtime.FS.mkdirTree("/home/pyodide/bt_v11_doctor/catalog");
  for (const [name,value] of Object.entries(bundle)) {
    runtime.FS.writeFile("/home/pyodide/bt_v11_doctor/"+name, value);
  }
  runtime.runPython(await (await fetch("./browser_scan.py")).text());
  postMessage({ready:true});
}
setup().catch(()=>postMessage({failed:true}));
onmessage = ({data}) => {
  try {
    runtime.globals.set("input_data", JSON.stringify(data.items));
    const json = runtime.runPython("json.dumps(run(json.loads(input_data)))");
    postMessage({seq:data.seq, report:JSON.parse(json)});
  } catch { postMessage({seq:data.seq, rejected:true}); }
  finally { runtime.globals.delete("input_data"); }
};
