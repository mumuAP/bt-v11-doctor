# Review Migration Doctor in five minutes

Use a local **v0.4.0 branch checkout** with Python 3.10+ and an activated virtual environment. The public playground follows main. Serve the checkout locally to review this version. No wallet, SDK, node or test funds are required.

The video demo-v2.mp4 predates v0.4.0. Use the branch checkout to test the changes below.

## Minute 1 • Install and compare

From the repository root run

```sh
python -m pip install -e .
bt-v11-doctor --version
python demo.py
```

Expect 0.4.0 and a change from BLOCKED (31 findings) to READY (0). If the entry point is outside PATH, replace `bt-v11-doctor` with `python -m bt_v11_doctor`.

## Minute 2 • Inspect a proposed migration

```sh
bt-v11-doctor scan examples/legacy-v10-subnet
bt-v11-doctor fix examples/legacy-v10-subnet --dry-run
bt-v11-doctor tasks examples/legacy-v10-subnet --out worklist
```

Run `python scripts/echo_case.py` to replay the synthetic scan, both edit tiers, scaffold and manual changes. Expect 3, 2, 1, 0 and 0 findings. This is a static check.

Follow a rule ID to the exact line. Check the masked diff, then open `worklist/MIGRATION_TASKS.md` for the FastAPI and httpx examples. Use a fresh output folder for repeat runs. Authentication changes always need human review.

## Minute 3 • Try the browser

```sh
python -m http.server 8764 --bind 127.0.0.1 --directory docs
```

Open [the local playground](http://127.0.0.1:8764/). Choose **Unsafe bt.http_auth verification**. Look for the request-controlled scheme (027), unchecked caller (030) and unverified route (029). Select **Suggested Patch (Unified Diff)** and compare the red and green lines. Select **Copy MCP Agent Task** and inspect the JSON. The task contains rule metadata and line numbers. Pasted code stays in the tab. Use only public samples and keep credentials out of the editor.

Wait for Python AST. Drop a public Python file or ZIP onto the file picker. Check the file count and issue status. The worker limits input to 50 files and 2 MB. If Pyodide cannot load, the editor keeps a smaller pattern preview. Load v11 to clear the findings. An offline Finney indicator is fine. Stop the local server with Ctrl+C.

## Minute 4 • Verify the protocol fixtures

```sh
bt-v11-doctor vectors
```

Expect 18/18. The local checks cover the official Ed25519 signature, the sr25519 signing payload and negative cases such as tampering, missing fields, stale timestamps and a mismatched scheme. For real requests use the [SDK verifier](https://www.bittensor.com/docs/guides/signed-requests).

## Minute 5 • Connect an agent or CI job

Merge the [Codex template](examples/mcp-config/codex.toml) into your MCP settings. Point `command` at the installed executable and `--root` at the absolute path to this checkout. Reload your host and ask it to run `scan_repo` on `examples/legacy-v10-subnet`, then `lookup_v11_replacement` for `X-Bittensor-Crypto`. Expect a trusted server configuration recommendation. This read-only server cannot apply the task. Try check_snippet, preview_fix, explain_rule and migration_plan as described in [the API guide](docs/API.md).

For CI, place the v0.4.0 branch checkout in the runner workspace under `tools/doctor` and your project under `subnet`. After checkout and setup-python use this local [composite Action](action.yml) step.

```yaml
- uses: ./tools/doctor
  with:
    path: subnet
    format: sarif
    sarif-file: migration.sarif
    fail-on: blocker
```

The gate fails on errors or incomplete coverage. For a published revision, see the [remote Action instructions](README.md#ci-and-code-scanning). For feedback, include the version, OS, rule ID, expected behavior and a minimal synthetic reproduction. Omit private paths, source, credentials and environment values.
