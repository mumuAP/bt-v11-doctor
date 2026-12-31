// Optional runtime test. Run with Pyodide 0.27.7 installed under .local/pyweb.
const {loadPyodide}=require("../.local/pyweb/node_modules/pyodide");
const fs=require("node:fs"), assert=require("node:assert/strict");
const {execFileSync}=require("node:child_process");
async function main(){
 const py=await loadPyodide();
 py.FS.mkdirTree("/home/pyodide/bt_v11_doctor/catalog");
 for(const [name,data] of Object.entries(JSON.parse(fs.readFileSync("docs/scanner.json"))))
   py.FS.writeFile("/home/pyodide/bt_v11_doctor/"+name,data);
 py.runPython(fs.readFileSync("docs/browser_scan.py","utf8"));
 for(const folder of ["legacy-v10-subnet","migrated-v11-subnet"]){
   const path="examples/"+folder;
   const cli=JSON.parse(execFileSync("python",["-m","bt_v11_doctor","scan",path,"--format","json"]));
   const files=fs.readdirSync(path).map(f=>[f,fs.readFileSync(path+"/"+f).toString("base64")]);
   py.globals.set("data",JSON.stringify(files));
   const web=JSON.parse(py.runPython("json.dumps(run(json.loads(data)))"));
   assert.deepEqual(web.findings,cli.findings);
   assert.equal(web.status,cli.status);
   console.log(folder,web.total,"matches CLI");
 }
}
main().catch(e=>{console.error(e.message.slice(-700));process.exitCode=1;});
