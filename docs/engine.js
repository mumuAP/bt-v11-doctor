"use strict";
let worker, available=false, seq=0, timer, queue;
const mode = $("engine");
function encode(bytes) {
  let text="";
  for(let i=0;i<bytes.length;i+=8192) text+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return btoa(text);
}
function fallback() {
  if(worker) worker.terminate();
  available=false;
  clearTimeout(timer);
  queue=null;
  inspect();
  mode.textContent="Python unavailable · Pattern preview only. Use the CLI for files.";
}
function submit(items, batch=false) {
  const id=++seq;
  queue={items,seq:id,batch};
  if(!available) return;
  mode.textContent="Checking locally with Python…";
  worker.postMessage(queue);
}
function snippet() {
  const data=new TextEncoder().encode(source.value);
  if(data.length>2000000) {mode.textContent="Snippet too large · 2 MB limit"; return;}
  if (source.value===example.join("\n")) {
    const [py,shell]=source.value.split("# Deployment script");
    submit([["subnet.py",encode(new TextEncoder().encode(py))],
      ["deploy.sh",encode(new TextEncoder().encode(shell))]],true);
  } else submit([["subnet.py",encode(data)]]);
}
function changed() {
  ++seq;
  clearTimeout(timer);
  inspect();
  if(available) mode.textContent="Pattern preview while Python checks the snippet...";
  timer=setTimeout(snippet,200);
}
function receive({data}) {
  if(data.failed) return fallback();
  if(data.ready) {
    available=true;
    if(queue && queue.seq===seq) worker.postMessage(queue);
    else snippet();
    return;
  }
  if(data.seq!==seq) return;
  if(data.rejected) {
    mode.textContent="Input rejected · Check ZIP paths, duplicates and limits. Results below are for the editor.";
    inspect();
    return;
  }
  const r=data.report, batch=queue.batch;
  mode.textContent="Python AST · "+r.files+(r.files===1?" file":" files")+" · "+r.issues.length+" incomplete · "+r.suppressed_count+" suppressed";
  $("results").replaceChildren();
  findings=[];
  const lines=new Set();
  for(const f of r.findings) {
    lines.add(f.line);
    card(f.symbol,f.line,f,batch);
  }
  for(const issue of r.issues) $("results").append(el("p",issue.file+" · "+issue.reason));
  if(!r.files) $("results").append(el("p","No supported files found."));
  if(!batch) Array.from($("numbers").children).forEach((node,i)=>node.classList.toggle("hit",lines.has(i+1)));
  finish(r.total,batch);
  if(batch) $("diff").replaceChildren(el("p","For file batches, use the CLI to preview each patch."));
  $("state").textContent=batch?"BATCH / "+r.status:r.status;
}
async function batch(files) {
  clearTimeout(timer);
  const id=++seq;
  if(!available) {mode.textContent="Pattern preview only. Python not ready · Retry when loaded or use the CLI.";return;}
  if(!files.length || files.length>50 || files.reduce((n,f)=>n+f.size,0)>2000000) {
    mode.textContent="Limit exceeded · Up to 50 files and 2 MB total.";return;
  }
  const items=await Promise.all(files.map(async f=>[f.name,encode(new Uint8Array(await f.arrayBuffer()))]));
  if(id===seq) {selectPanel("results");submit(items,true);}
}
$("pick").onchange=e=>batch(Array.from(e.target.files));
const zone=$("drop");
zone.ondragover=e=>e.preventDefault();
zone.ondrop=e=>{e.preventDefault();batch(Array.from(e.dataTransfer.files));};
source.oninput=changed;
for(const key of ["clear","old","good","stage","unsafe"]) $(key).addEventListener("click",changed);
try {
  worker=new Worker("./worker.js");
  worker.onmessage=receive;
  worker.onerror=fallback;
  setTimeout(()=>{if(!available) fallback();},45000);
} catch {fallback();}
