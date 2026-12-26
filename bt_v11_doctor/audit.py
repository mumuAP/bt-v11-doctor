"""Conservative checks for numeric, conjunctive dependency specifications."""
import re
try:
    import tomllib
except ImportError:
    tomllib = None

SPEC = re.compile(r"(==|>=|<=|>|<|~=|\^|~|=)?\s*(\d{1,5}(?:\.\d{1,5}){0,2})(?:\.(\*|x))?", re.I)
INFINITY = (100000, 0, 0)
DELIBERATE = re.compile(r"\b(?:deliberate(?:ly)?|intentional(?:ly)?|legacy)\b", re.I)
README_PIN = re.compile(r"\b(?:pin(?:ned|ning)?|bittensor\s*[<~=]|v10\s+only)\b", re.I)
PYTHON = re.compile(r"""(?:requires-python|python_requires)\s*=\s*["']?([^"';#]+)""")
SDK = re.compile(r"""(?<![\w.-])bittensor(?![\w.-])(?:\[[^\]]+\])?\s*(?:=\s*["']\s*)?\(?\s*([<>=~^0-9][^"';#)\]]{0,100})""", re.I)


def bounds(spec):
    """Half-open interval. Do not attempt PEP 440 prereleases, unions or markers."""
    lo, hi = (0, 0, 0), INFINITY
    for expr in spec.strip().rstrip(",").split(","):
        m = SPEC.fullmatch(expr.strip())
        if not m:
            return None
        op, number, wildcard = m.groups()
        nums = list(map(int, number.split(".")))
        value = tuple((nums + [0, 0])[:3])
        following = value[:2] + (value[2] + 1,)
        if wildcard and op not in ("==", "=", None):
            return None
        if op in ("<", "<="):
            hi = min(hi, value if op == "<" else following)
        elif op in (">", ">="):
            lo = max(lo, value if op == ">=" else following)
        else:
            lo = max(lo, value)
            width = len(nums) if wildcard else 3
            if op in ("~=", "~", "^"):
                width = 1 if op == "^" else max(1, len(nums) - 1)
            end = value[:width-1] + (value[width-1]+1,) + (0,)*(3-width)
            hi = min(hi, end)
    return (lo, hi) if lo < hi else None


def declarations(file, source, rel, emit, constraints, intentional):
    parsed = None
    if file.name == "pyproject.toml" and tomllib:
        try:
            parsed = tomllib.loads(source)
        except ValueError:
            pass
    for i, raw in enumerate(source.splitlines(), 1):
        line, _, note = raw.partition("#")
        py = PYTHON.search(line)
        if py:
            spec = py[1].strip()
            if parsed is not None:
                project = parsed.get("project")
                if not isinstance(project, dict) or project.get("requires-python") != spec:
                    continue
            span = bounds(spec)
            if span and (span[0] < (3, 10, 0) or span[1] > (3, 15, 0)):
                emit(25, "requires-python", i)
        for match in SDK.finditer(line):
            span = bounds(match[1])
            if span:
                constraints.append((rel, i, span))
                if span[1] <= (11, 0, 0):
                    emit(18, "bittensor", i)
            if DELIBERATE.search(note):
                intentional.add((rel, i))


def reconcile(findings, constraints, intentional, readme_pin, advice):
    conflicts = set()
    for path, line, (lo, hi) in constraints:
        if any(other != path and (upper <= lo or lower >= hi)
               for other, _, (lower, upper) in constraints):
            conflicts.add((path, line))
    for f in findings:
        if f["id"] == "BTV11-018" and (readme_pin or (f["file"], f["line"]) in intentional):
            f.update(severity="info", reason="Explicitly documented legacy pin still excludes v11")
    for path, line in sorted(conflicts):
        findings.append(dict(file=path, line=line, **advice(26, "bittensor constraints")))
