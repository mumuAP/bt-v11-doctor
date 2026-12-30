"""Build a deterministic public declaration index without importing the SDK."""
import ast
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

VERSION = "11.3.18"
SHA = "2773bdddc5658e78e5dfa9da2cad7adea3e23d45415959bbfd775a23d7823716"
WHEEL = f"bittensor-{VERSION}-py3-none-any.whl"
DEST = Path(__file__).resolve().parents[1] / "bt_v11_doctor/catalog/sdk.json"


def signature(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    params = {}
    for i, arg in enumerate(pos):
        if arg.arg not in ("self", "cls"):
            params[arg.arg] = i < len(pos) - len(a.defaults)
    for arg, default in zip(a.kwonlyargs, a.kw_defaults):
        params[arg.arg] = default is None
    for arg in (a.vararg, a.kwarg):
        if arg:
            params[arg.arg] = False
    return params


def extract(blob):
    if hashlib.sha256(blob).hexdigest() != SHA:
        raise ValueError("Unexpected wheel digest")
    api, bindings = {}, {}
    with zipfile.ZipFile(io.BytesIO(blob)) as wheel:
        for filename in sorted(wheel.namelist()):
            p = Path(filename)
            if not filename.startswith("bittensor/") or p.suffix not in (".py", ".pyi"):
                continue
            module = ".".join(p.with_suffix("").parts).removesuffix(".__init__")
            if any(part.startswith("_") for part in module.split(".")):
                continue
            api[module] = None
            tree = ast.parse(wheel.read(filename))
            for n in tree.body:
                if isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
                    name = module + "." + n.name
                    api[name] = None
                    for item in n.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            if item.name == "__init__":
                                api[name] = signature(item)
                            elif not item.name.startswith("_"):
                                api[name + "." + item.name] = signature(item)
                        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                            if not item.target.id.startswith("_"):
                                api[name + "." + item.target.id] = None
                elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
                    api[module + "." + n.name] = signature(n)
                elif module == "bittensor" and isinstance(n, ast.ImportFrom) and n.level == 1:
                    for a in n.names:
                        bindings["bt." + (a.asname or a.name)] = ".".join(
                            filter(None, ("bittensor", n.module, a.name)))
            if module == "bittensor.client":
                for n in ast.walk(tree):
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name):
                        for t in n.targets:
                            if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self":
                                bindings["sub." + t.attr] = "bittensor.namespaces." + n.value.func.id
    for name, dest in bindings.items():
        if dest in api and not name.split(".")[-1].startswith("_"):
            for key in list(api):
                if key == dest or key.startswith(dest + "."):
                    api[name + key[len(dest):]] = api[key]
    return dict(version=VERSION, wheel=WHEEL, sha256=SHA, api=api)


if __name__ == "__main__":
    with urllib.request.urlopen(f"https://pypi.org/pypi/bittensor/{VERSION}/json", timeout=30) as response:
        record = next(f for f in json.load(response)["urls"] if f["filename"] == WHEEL)
    if record["digests"]["sha256"] != SHA:
        raise ValueError("PyPI digest changed")
    with urllib.request.urlopen(record["url"], timeout=45) as response:
        data = extract(response.read())
    DEST.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n",
                    encoding="utf8", newline="\n")
    print(VERSION, len(data["api"]), "indexed paths")
