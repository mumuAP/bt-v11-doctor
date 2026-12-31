"use strict";
const $ = id => document.getElementById(id);
const source = $("code");
const legacy = [
  "import bittensor as bt", "",
  "def inspect_subnet(address):",
  "    sub = bt.Subtensor(network=\"finney\")",
  "    balance = sub.get_balance(address)",
  "    mg = sub.metagraph(netuid=1)",
  "    mg.sync()",
  "    stake = mg.S",
  "    bt.logging.info(balance)",
  "    return stake", "",
  "class Ping(bt.Synapse):", "    pass"
].join("\n");
const modern = [
  "import bittensor as bt", "",
  "async def inspect_subnet():",
  "    async with bt.Subtensor() as client:",
  "        mg = await client.subnets.metagraph(1)",
  "        return [n.total_stake for n in mg]"
].join("\n");

function el(tag, text, cls="") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = cls;
  return node;
}

let findings = [];
let selected = "results";
function selectPanel(name) {
  selected = name;
  for (const [id, panel] of [["showFindings","results"],["showDiff","diff"],["showTask","agent"]]) {
    $(id).setAttribute("aria-pressed",String(panel===name));
    $(panel).hidden = panel !== name;
  }
}
$("showFindings").onclick = () => selectPanel("results");
$("showDiff").onclick = () => selectPanel("diff");
$("showTask").onclick = async () => {
  selectPanel("agent");
  const text = $("taskText").textContent;
  try {
    await navigator.clipboard.writeText(text);
    if ($("taskText").textContent === text) $("copyState").textContent = "Copied · Source omitted";
  } catch { $("copyState").textContent = "Clipboard unavailable. Select and copy the task below."; }
};

function card(key, number, hit=null, batch=false) {
  const [id, reason, suggestion, check] = hit ? [hit.id,hit.reason,hit.replacement,hit.check] : hints[key];
  const row = el("article", "");
  const heading = el("header", "");
  const jump = el("button", "L" + number);
  jump.onclick = () => {
    const lines = source.value.split("\n");
    const end = lines.slice(0, number).join("\n").length;
    source.focus();
    source.setSelectionRange(end - lines[number-1].length, end);
    source.scrollTop = Math.max(0, number-4) * parseFloat(getComputedStyle(source).lineHeight);
  };
  if (batch) {jump.disabled=true; jump.textContent=hit.file+" · L"+number;}
  const doc = el("a", id + " ↗");
  doc.href = hit?.docs || hints[key]?.[4] || "https://www.bittensor.com/docs/migration";
  findings.push(hit || {id, line:number, symbol:key, reason, replacement:suggestion, check, docs:doc.href});
  doc.target = "_blank";
  doc.rel = "noopener";
  heading.append(jump, el("strong", key), doc);
  row.append(heading, el("p", reason), el("code", suggestion));
  if (check.status === "review") row.append(el("p", "Review argument names. Catalog lists " + check.catalog + "."));
  $("results").append(row);
}

function inspect() {
  $("numbers").replaceChildren();
  $("results").replaceChildren();
  let count = 0;
  const aliases = new Map([["bt","bt"],["bittensor","bt"],["sub","sub"],["client","sub"],
    ["subtensor","sub"],["mg","mg"],["metagraph","mg"]]);
  const lines = source.value.split("\n");
  findings = [];
  const auth = httpSignals(lines);
  lines.forEach((raw, i) => {
    const hits = auth.get(i) || new Set();
    const line = raw.replace(/#.*$/, "");
    const code = line.replace(/"[^"]*"|'[^']*'/g, " ");
    const alias = code.match(/\bimport\s+bittensor\s+as\s+(\w+)/);
    if (alias) aliases.set(alias[1], "bt");
    const assignment = code.match(/(\w+)\s*=\s*(?:await\s+)?\w+\.(Subtensor|AsyncSubtensor|metagraph)\(/);
    if (assignment) aliases.set(assignment[1], assignment[2]==="metagraph" ? "mg" : "sub");
    const imported = code.match(/from\s+bittensor(?:\.\w+)*\s+import\s+(.+)/);
    if (imported) imported[1].split(",").forEach(s => hits.add("bt."+s.trim().split(/\s/)[0]));
    for (const m of code.matchAll(/\b(\w+)\s*\.\s*(\w+)(?=\s*(\()?)/g)) {
      const ns = aliases.get(m[1]);
      if (ns === "sub" && !m[3]) continue;
      hits.add(ns+"."+m[2]);
    }
    if (/Subtensor\(.*\bmock\s*=\s*True/.test(code)) hits.add("mock=True");
    if (/\.add_args\(/.test(code)) hits.add("bt.add_args");
    if (/bittensor\.utils\.weight_utils/.test(code)) hits.add("bt.weight_utils");
    for (const m of line.matchAll(/\b(?:BT_[A-Za-z0-9_]+|BTCLI_CONFIG_PATH)\b/g)) {
      hits.add(m[0].replace(/^(BT_(?:LOGGING|AXON|PRIORITY)_).+$/, "$1*"));
    }
    for (const chunk of line.split(/[;&|]/)) {
      const match = chunk.match(/(?:^|[^\w.-])btcli(?:\.exe)?\s+(.+)/);
      if (!match) continue;
      const words = match[1].trim().split(/\s+/);
      let command = words.slice(0,2).join(" ");
      if (command==="root show" && words.includes("--hotkey")) command+=" --hotkey";
      hits.add(command);
      for (const arg of words) {
        const flag = arg.split("=")[0];
        if (flag==="--hotkey" && /^(?:stake|root|tx) /.test(command)) continue;
        if (flag.startsWith("--")) hits.add(flag);
      }
    }
    for (const m of code.matchAll(/\b(?:resp|response|result)\.(extrinsic_fee|extrinsic_receipt)\b/g)) hits.add(m[1]);
    if (/\b(?:sub|subtensor|client)\.\w+\(/.test(code)) {
      for (const m of code.matchAll(/\b(raise_error|mev_protection)\s*=/g)) hits.add(m[1]);
    }
    if (/\bBalance\.from_tao\([^)]*(?:netuid\s*=|, *[^ )])/.test(code)) hits.add("Balance.from_tao");
    if (/\b\w*alpha\w*\.tao\b/i.test(code)) hits.add("tao");
    for (const m of code.matchAll(/\b(BalanceUnitMismatchError|BalanceTypeError)\b/g)) {
      if (!hits.has("bt."+m[1])) hits.add(m[1]);
    }
    if (/\b(?:requires-python|python_requires)\s*=\s*["']?(?:>=3\.[0-9]\b|>=3\.1[5-9]\b)/.test(line)) hits.add("requires-python");
    let hit = false;
    for (const key of hits) if (Object.hasOwn(hints,key)) {
      if (count < 150) card(key, i+1);
      count++;
      hit = true;
    }
    $("numbers").append(el("div", i+1, hit ? "hit" : ""));
  });
  $("numbers").scrollTop = source.scrollTop;
  finish(count);
}
function finish(count,batch=false) {
  const isExample = !batch && source.value === unsafeExample;
  $("diff").replaceChildren(el("p",count===0 ? "No patch suggestions." :
    isExample ? "Review only · Supply trusted settings before use." : "Redacted review sketch · Do not apply directly."));
  for (const line of previewDiff(findings,isExample)) {
    $("diff").append(el("div",line,line.startsWith("+")?"add":line.startsWith("-")?"remove":"hunk"));
  }
  $("taskText").textContent = agentTask(findings);
  $("copyState").textContent = "Task updated. Click the task tab to copy.";
  if (count>150) $("copyState").textContent += " First 150 findings only.";
  $("count").textContent = count;
  $("state").textContent = count ? "REVIEW" : "PREVIEW";
  $("state").style.color = count ? "#ffbd95" : "#bcf877";
  if (!count && !batch) $("results").append(el("div", source.value.trim() ?
    "No visible findings. Check the engine and scan coverage above." : "Paste Python or load an example to begin.", "empty"));
  if (count > 150) $("results").append(el("p", "Showing the first 150 matches."));
}
source.oninput = inspect;
source.onscroll = () => $("numbers").scrollTop = source.scrollTop;
for (const [id,value] of [["unsafe",unsafeExample],["old",legacy],["good",modern],["clear",""]]) {
  $(id).onclick = () => {source.value=value; source.scrollTop=0; selectPanel("results"); inspect();};
}
$("old").click();

for (const [label,cmd] of [["Install","python -m pip install -e ."],["Doctor","bt-v11-doctor doctor"],
  ["Scan","bt-v11-doctor scan examples/legacy-v10-subnet --live-rpc"],["Vectors","bt-v11-doctor vectors"],["MCP","bt-v11-doctor mcp --root ."]]) {
  const row = el("div", "", "command");
  const copy = el("button", "Copy");
  copy.onclick = async () => {
    try {await navigator.clipboard.writeText(cmd); copy.textContent = "Copied";}
    catch {copy.textContent = "Select text";}
    setTimeout(() => copy.textContent = "Copy", 2000);
  };
  row.append(el("span",label), el("code",cmd), copy);
  $("commands").append(row);
}

// Decorative contours, independent of telemetry.
for (let n=0; n<16; n++) {
  const path = document.createElementNS("http://www.w3.org/2000/svg","path");
  path.setAttribute("d", "M80 -5 Q160 "+(n*6)+" 200 "+(n*3)+" T325 "+(n*5+20));
  path.setAttribute("stroke","#60864a");
  path.setAttribute("fill","none");
  path.setAttribute("stroke-width",".7");
  $("wave").append(path);
}

async function refresh() {
  const controller = new AbortController();
  const timeout = setTimeout(()=>controller.abort(), 7500);
  async function rpc(method) {
    const res = await fetch("https://entrypoint-finney.opentensor.ai:443", {
      method:"POST",headers:{"Content-Type":"application/json"},credentials:"omit",
      referrerPolicy:"no-referrer",signal:controller.signal,
      body:JSON.stringify({jsonrpc:"2.0",id:1,method,params:[]})
    });
    if (!res.ok) throw Error();
    return (await res.json()).result;
  }
  try {
    const [header,version] = await Promise.all([rpc("chain_getHeader"),rpc("state_getRuntimeVersion")]);
    const block = parseInt(header.number,16);
    if (!Number.isSafeInteger(block) || !Number.isSafeInteger(version.specVersion)) throw Error();
    $("block").textContent = block.toLocaleString("en-US");
    $("spec").textContent = version.specVersion;
    $("net").textContent = "LIVE";
    $("led").className = "online";
  } catch {
    $("net").textContent = "OFFLINE";
    $("block").textContent = $("spec").textContent = "—";
    $("led").className = "";
    $("net").title = "RPC unavailable or blocked by browser CORS policy. Try the CLI.";
  } finally { clearTimeout(timeout); }
}
refresh();
setInterval(refresh,30000);

const example = [
  'import bittensor as bt', 'sub = bt.Subtensor()', 'result = sub.add_stake(raise_error=True)',
  'print(result.extrinsic_fee)', 'amount = bt.Balance.from_tao(1, netuid=3)',
  'print(alpha_balance.tao)', 'file_type = bt.Keyfile', '',
  '# Deployment script', 'BT_LOGGING_DEBUG=1',
  'btcli subnets start --wallet.name demo --json-output'
];
$("stage").onclick = () => {source.value = example.join("\n"); source.scrollTop = 0; inspect();};

const config = {command:"bt-v11-doctor", args:["mcp", "--root", "C:/path/to/your/subnet"]};
const client = JSON.stringify({mcpServers:{"bt-v11-doctor":config}},null,2);
const panels = {
  "GitHub Action / SARIF": "name: Bittensor migration\non: [push, pull_request]\npermissions:\n  contents: read\n  security-events: write\n  actions: read\njobs:\n  scan:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v6\n      - uses: actions/setup-python@v6\n        with:\n          python-version: \"3.12\"\n      - uses: mumuAP/bt-v11-doctor@main\n        with:\n          path: \".\"\n          fail-on: blocker\n          format: sarif\n          sarif-file: migration.sarif\n      - uses: github/codeql-action/upload-sarif@v4\n        if: always() && hashFiles('migration.sarif') != ''\n        with:\n          sarif_file: migration.sarif",
  "Codex": '[mcp_servers.bt_v11_doctor]\ncommand = "bt-v11-doctor"\nargs = ["mcp", "--root", "C:/path/to/your/subnet"]',
  "Cursor":client,
  "Claude Desktop":client
};
for (const [title, snippet] of Object.entries(panels)) {
  const box = el("details","");
  const label = el("summary",title);
  const button = el("button","Copy");
  const pre = el("pre",snippet);
  button.onclick = async event => {
    event.preventDefault();
    try {
      await navigator.clipboard.writeText(snippet);
      button.textContent = "Copied";
    } catch {
      box.open = true;
      button.textContent = "Select text";
    }
    setTimeout(()=>button.textContent="Copy",2000);
  };
  label.append(button);
  box.append(label,pre);
  $("panels").append(box);
}

async function benchmark() {
  try {
    const response = await fetch("./benchmark.json",{credentials:"omit"});
    if (!response.ok) throw Error();
    const {repos,version} = await response.json();
    if (!repos.length) return;
    $("benchMeta").textContent = "v" + version + " / " + repos[0].utc.slice(0,10) +
      " UTC / " + repos.reduce((n,r)=>n+r.files,0) + " files / " +
      repos.reduce((n,r)=>n+r.total,0).toLocaleString("en-US") + " findings";
    const max = Math.max(1,...repos.map(r=>r.total));
    for (const repo of repos) {
      const row = el("article","");
      const anchor = el("a",repo.url.split("/").pop());
      anchor.href = repo.url + "/tree/" + repo.sha;
      const bar = el("div","","barTrack");
      const fill = el("div","");
      fill.style.width = (100*repo.total/max)+"%";
      fill.style.background = "linear-gradient(90deg,#ffb98c "+(100*repo.blockers/Math.max(1,repo.total))+"%,var(--lime) 0)";
      bar.append(fill);
      row.append(anchor,el("strong",repo.total+" findings"),bar,
        el("small",repo.blockers+" blockers · "+repo.warnings+" warnings · "+(repo.edits ? repo.passed_edits+"/"+repo.edits+" edits checked" : "no automatic edits")));
      $("scores").append(row);
    }
    $("bench").hidden = false;
  } catch { $("bench").hidden = true; }
}
benchmark();
