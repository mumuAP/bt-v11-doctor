// Optional runtime test. Run with Pyodide 0.27.7 installed under .local/pyweb.
const {loadPyodide}=require("../.local/pyweb/node_modules/pyodide");
const fs=require("node:fs"), assert=require("node:assert/strict");
const os=require("node:os"), path=require("node:path");
const {execFileSync}=require("node:child_process");

async function main(){
 const home=fs.mkdtempSync(path.join(os.tmpdir(),"bt-v11-parity-"));
 try{
  const py=await loadPyodide();
  py.FS.mkdirTree("/home/pyodide/bt_v11_doctor/catalog");
  for(const [name,data] of Object.entries(JSON.parse(fs.readFileSync("docs/scanner.json"))))
    py.FS.writeFile("/home/pyodide/bt_v11_doctor/"+name,data);
  py.runPython(fs.readFileSync("docs/browser_scan.py","utf8"));
  // The CLI remembers catalogs refreshed with --sync-catalog. Compare both
  // scanners on the same catalog without reading or changing the user's cache.
  const env={...process.env,HOME:home,USERPROFILE:home};
  function compare(source,suffix){
   for(const folder of ["legacy-v10-subnet","migrated-v11-subnet"]){
    const dir="examples/"+folder;
    const cli=JSON.parse(execFileSync("python",["-m","bt_v11_doctor","scan",dir,"--format","json"],{env}));
    const files=fs.readdirSync(dir).map(f=>[f,fs.readFileSync(dir+"/"+f).toString("base64")]);
    py.globals.set("data",JSON.stringify(files));
    const web=JSON.parse(py.runPython("json.dumps(run(json.loads(data)))"));
    assert.equal(cli.catalog.source,source);
    assert.deepEqual(web.catalog,cli.catalog);
    assert.deepEqual(web.findings,cli.findings);
    assert.equal(web.status,cli.status);
    console.log(folder+suffix,web.total,"matches CLI");
   }
  }
  compare("bundled","");

  const refreshed=JSON.parse(fs.readFileSync("bt_v11_doctor/catalog/snapshot.json","utf8"));
  refreshed.utc=new Date(Date.parse(refreshed.utc)+1000).toISOString();
  refreshed.chain_errors.ParityTestChainError="";
  const cached=path.join(home,".cache","bt-v11-doctor");
  fs.mkdirSync(cached,{recursive:true});
  fs.writeFileSync(path.join(cached,"snapshot.json"),JSON.stringify(refreshed));
  const webCache=py.runPython("from bt_v11_doctor import catalogs\nstr(catalogs.CACHE)");
  py.FS.mkdirTree(path.posix.dirname(webCache));
  py.FS.writeFile(webCache,JSON.stringify(refreshed));
  compare("cached"," (refreshed catalog)");
 }finally{
  fs.rmSync(home,{recursive:true,force:true});
 }
}
main().catch(e=>{console.error(e.message.slice(-700));process.exitCode=1;});
