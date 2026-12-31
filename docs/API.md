# Python and agent interface (v0.4)

```python
from bt_v11_doctor import scan_path, scan_source

report = scan_source("sub.get_balance(address)", filename="example.py")
assert report["findings"][0]["id"] == "BTV11-014"
report = scan_path("examples/migrated-v11-subnet")
```

Both functions return the same dictionary as offline CLI JSON. Paths are local, snippet filenames must be a single component and project code is never imported. Stable keys include status, files, findings, issues, counts and suppressed. SDK evidence in each check includes a declaration path and a parameter map where true means required. The CLI and MCP share the same rules.

MCP offers doctor_env, scan_repo, lookup_v11_replacement and chain_runtime_status plus check_snippet (source), preview_fix (path), explain_rule (rule) and migration_plan (path). All are read-only. Only chain_runtime_status performs an external read. Use `bt-v11-doctor explain BTV11-032` or `bt-v11-doctor init-agent` to print guidance. Review the latter before adding it to AGENTS.md.

## Trusted extensions

Install the [example](../examples/plugin) with `python -m pip install ./examples/plugin` in a disposable environment. Use `bt-v11-doctor scan examples --plugins`. The entry point group is `bt_v11_doctor.rules`. Choose an uppercase rule name like TEAM-001. A callable receives a relative file name and decoded text and yields positive line numbers. The host emits a generic warning to keep source out of reports. Only enable audited code. A plugin runs with your privileges and can read sensitive files. Neither repository configuration nor MCP enables plugins.

## Team policy

Place `.bt-v11-doctor.json` in the scan root. Example:

```json
{"exclude":["generated/*"],"select":[],"ignore":["BTV11-024"]}
```

An empty selection means all rules. Use `# noqa: BTV11-011` on a matching line. Suppression counts appear in JSON. Review policy from untrusted branches before enforcing CI. `scan . --baseline old.json --fail-on blocker` consumes previous findings by file, rule and symbol, including multiplicity. Moving an issue within a file retains its identity. One removed occurrence can mask another newly added identical occurrence. `--changed-since HEAD` scans Git changes including untracked eligible files. Empty scans still fail closed under strict gates. Use `--format github` for workflow annotations or `--format markdown` for a job summary.


## Optional pytest helper

Use the assertion in any test runner. The package does not import pytest.

```python
from bt_v11_doctor.testing import assert_migration_ready

def test_migration():
    assert_migration_ready("examples/migrated-v11-subnet")
```
