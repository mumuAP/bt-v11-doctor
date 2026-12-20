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

function card(key, number) {
  const [id, reason, suggestion, check] = hints[key];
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
  const doc = el("a", id + " ↗");
  doc.href = "https://www.bittensor.com/docs/migration";
  doc.target = "_blank";
  doc.rel = "noopener";
  heading.append(jump, el("strong", key), doc);
  row.append(heading, el("p", reason), el("code", suggestion));
  if (check.status === "review") row.append(el("p", "Check SDK spelling. Catalog lists " + check.catalog + "."));
  $("results").append(row);
}

function inspect() {
  $("numbers").replaceChildren();
  $("results").replaceChildren();
  let count = 0;
  const aliases = new Map([["bt","bt"],["bittensor","bt"],["sub","sub"],["client","sub"],
    ["subtensor","sub"],["mg","mg"],["metagraph","mg"]]);
  const lines = source.value.split("\n");
  lines.forEach((raw, i) => {
    const hits = new Set();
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
    for (const m of line.matchAll(/\bBT_(?:WALLET_NAME|SUBTENSOR_NETWORK)\b/g)) hits.add(m[0]);
    let hit = false;
    for (const key of hits) if (Object.hasOwn(hints,key)) {
      if (count < 150) card(key, i+1);
      count++;
      hit = true;
    }
    $("numbers").append(el("div", i+1, hit ? "hit" : ""));
  });
  $("numbers").scrollTop = source.scrollTop;
  $("count").textContent = count;
  $("state").textContent = count ? "REVIEW" : "PREVIEW";
  $("state").style.color = count ? "#ffbd95" : "#bcf877";
  if (!count) $("results").append(el("div", source.value.trim() ?
    "No patterns matched. Confirm with a local AST scan." : "Paste Python or load an example to begin.", "empty"));
  if (count > 150) $("results").append(el("p", "Showing the first 150 matches."));
}
source.oninput = inspect;
source.onscroll = () => $("numbers").scrollTop = source.scrollTop;
for (const [id,value] of [["old",legacy],["good",modern],["clear",""]]) {
  $(id).onclick = () => {source.value=value; source.scrollTop=0; inspect();};
}
$("old").click();

for (const [label,cmd] of [["Install","python -m pip install -e ."],["Doctor","bt-v11-doctor doctor"],
  ["Scan","bt-v11-doctor scan examples/legacy-v10-subnet --live-rpc"],["MCP","bt-v11-doctor mcp --root ."]]) {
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
