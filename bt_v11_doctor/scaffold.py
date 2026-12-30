"""Generate inert review code from public declarations, never defaults or bodies."""
import ast
import re
import tempfile
from pathlib import Path
from . import edits
from .scan import dotted, files, linked, scan

SAFE = {"str", "bytes", "bool", "int", "float", "list", "dict", "Any", "Optional", "tuple", "Union"}


def annotation(node):
    if isinstance(node, ast.Name) and node.id in SAFE:
        return node.id
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id in SAFE:
        return node.value.id + "[" + annotation(node.slice) + "]"
    if isinstance(node, ast.Tuple):
        return ", ".join(map(annotation, node.elts))
    return "Any"


def extract(root):
    models, hooks, errors = {}, [], []
    for path in files(root, errors):
        if path.suffix != ".py":
            continue
        if path.stat().st_size > 4_000_000:
            raise ValueError()
        tree = ast.parse(path.read_bytes().decode("utf-8-sig"))
        bases = {"bt.Synapse", "bittensor.Synapse", "Synapse"}
        for n in tree.body:
            if isinstance(n, ast.Import):
                bases.update(a.asname+".Synapse" for a in n.names if a.name == "bittensor" and a.asname)
            if isinstance(n, ast.ImportFrom) and n.module == "bittensor":
                bases.update(a.asname or a.name for a in n.names if a.name == "Synapse")
            if isinstance(n, ast.ClassDef) and any(dotted(b) in bases for b in n.bases):
                name = n.name + "Model"
                if name in models:
                    raise ValueError("Duplicate model")
                models[name] = [f"    {a.target.id}: {annotation(a.annotation)}" for a in n.body
                                if isinstance(a, ast.AnnAssign) and isinstance(a.target, ast.Name)
                                and not a.target.id.startswith("_")]
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in ("forward", "blacklist"):
                args = n.args
                params = [a.arg + (": " + ast.unparse(a.annotation) if isinstance(a.annotation, ast.Name) else "")
                          for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]]
                hooks.append("# TODO port " + n.name + "(" + ", ".join(params) + ")")
    if errors or not models:
        raise ValueError("Incomplete input or no models")
    return models, hooks


def scaffold(path, out):
    out = Path(out).absolute()
    if out.exists() or out.is_symlink() or any(linked(p) for p in out.parents if p.exists()):
        raise FileExistsError()
    models, hooks = extract(Path(path))
    schema = ["from typing import Any, Optional, Union", "from pydantic import BaseModel",
              "# Synthetic scaffold. Review types, defaults and validation before use."]
    server = [edits.SERVER.split('@app.post')[0], "import models", *hooks]
    client = [edits.CLIENT.replace("send(origin,", "send(route, origin,").replace('"/generate"', "route")]
    for i, (name, fields) in enumerate(models.items()):
        schema.extend(["", f"class {name}(BaseModel):", *(fields or ["    pass"])])
        route = f"/forward/{i}"
        server.extend(["", f'@app.post("{route}")',
                       f"async def forward_{i}(request: Request, caller=Depends(require_caller)):",
                       f"    payload = models.{name}.model_validate_json(await request.body())",
                       "    # TODO port blacklist and forward logic. Deny requests until reviewed.",
                       '    raise HTTPException(501, "Business logic missing")'])
        client.extend(["", f"async def forward_{i}(origin, signer, receiver, model):",
                       f'    return await send("{route}", origin, signer, receiver, model.model_dump(mode="json"))'])
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "service"
        stage.mkdir()
        for name, lines in (("models", schema), ("server", server), ("client", client)):
            code = "\n".join(lines) + "\n"
            ast.parse(code)
            (stage / (name + ".py")).write_bytes(code.encode())
        result = scan(stage)
        if result["status"] != "READY" or out.exists():
            raise ValueError("Scaffold review failed")
        stage.rename(out)
    return len(models)
