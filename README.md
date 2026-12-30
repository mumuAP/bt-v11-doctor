# Bittensor v11 Migration Doctor

**Find v10 code that will break on v11, check the proposed replacements, and give your coding agent a reviewable worklist.**

[Watch the final demo](https://mumuap.github.io/bt-v11-doctor/demo-v2.mp4) · [Real subnet benchmark](BENCHMARK.md) · [GitHub Action usage](#ci-and-code-scanning) · [Action definition](action.yml)

[Try the browser demo](https://mumuap.github.io/bt-v11-doctor/) · [Official migration guide](https://www.bittensor.com/docs/migration) · [MIT license](LICENSE)

Independent prototype for the **2026 Bittensor Global Hackathon · Track 2 — Developer Tools & Infrastructure**.

A subnet maintainer can change a version pin in seconds. The harder part is finding every place the old SDK shaped the program. A v10 validator might read `mg.S`, rely on the SDK to parse arguments and call `sub.set_weights` directly. An AI assistant trained on older examples can reintroduce all three in a single patch.

Migration Doctor checks those assumptions before anyone runs the project. Its CLI and read-only MCP server use the **Python 3.10+ standard library**. Native Windows works for both. The v11 SDK itself targets Python 3.10–3.14 and requires WSL on Windows. No wallet, Docker daemon or SDK installation is needed for the checks.

## Version 0.3.0 · [Release notes](https://github.com/mumuAP/bt-v11-doctor/releases/tag/v0.3.0)

[Real subnet benchmark](BENCHMARK.md) · [Agent migration walkthrough](docs/AGENT_WORKFLOW.md) · [Outside tester guide](OUTSIDE_TESTER_GUIDE.md) · [Changelog](CHANGELOG.md)

### Installation and CLI

Use `python -m pip install -e .` from a v0.3.0 checkout or choose one of these commands to install the tagged release. These commands do not depend on a PyPI release of Migration Doctor.

```sh
python -m pip install git+https://github.com/mumuAP/bt-v11-doctor.git@v0.3.0
pipx install git+https://github.com/mumuAP/bt-v11-doctor.git@v0.3.0
uvx --from git+https://github.com/mumuAP/bt-v11-doctor.git@v0.3.0 bt-v11-doctor scan .
```

From a checkout on native Windows PowerShell, use the Python launcher.

```powershell
py -m bt_v11_doctor doctor examples/migrated-v11-subnet
py -m bt_v11_doctor scan examples/legacy-v10-subnet --format sarif -o migration.sarif
py -m unittest discover -v
```

| Command | Options |
| --- | --- |
| doctor [path] | --json |
| scan PATH | --format text/json/html/sarif, --output FILE, --sync-catalog, --live-rpc, --fail-on never/blocker/warning |
| fix PATH | --dry-run (default) or --apply |
| tasks PATH | --out DIR |
| mcp | --root DIR |
| vectors | Offline btauth/1 checks |

### CI and code scanning

`scan --fail-on never` preserves the default exit code 0 after a completed scan. Both stricter gates fail closed on an empty scan or an incomplete scan. Invocation and output errors return 2.

| Gate | Clean | Info only | Warnings only | Any error | Empty or incomplete |
| --- | ---: | ---: | ---: | ---: | ---: |
| never | 0 | 0 | 0 | 0 | 0 |
| blocker | 0 | 0 | 0 | 1 | 1 |
| warning | 0 | 1 | 1 | 1 | 1 |

An error can fail CI even if the readiness label is NEEDS-MIGRATION. SARIF 2.1.0 maps error, warning and info to error, warning and note. Incomplete scans include tool notifications.

Use [the composite action](action.yml) after checkout and setup-python. The [full workflow example](docs/sarif-workflow.yml) uploads SARIF even when findings fail the gate. Enable code scanning and grant `security-events: write` to upload. Fork PRs may have read-only permissions. Pin the action to a reviewed commit for production.

```yaml
- uses: mumuAP/bt-v11-doctor@v0.3.0
  with:
    path: .
    fail-on: blocker
    format: sarif
    sarif-file: migration.sarif
```

For local pre-commit runs, add this repository entry to your hook configuration. The hook checks the whole tree, including documentation.

```yaml
repos:
  - repo: https://github.com/mumuAP/bt-v11-doctor
    rev: v0.3.0  # Replace with a reviewed commit for reproducibility.
    hooks:
      - id: bt-v11-doctor
```

### Real subnet benchmark

On 2026-12-28 UTC, the 0.3.0 candidate scanned **922 files** across ten pinned MIT repositories. It reported **3,283 findings** (486 errors and 2,797 warnings) with zero incomplete scans. All 635 proposed edits passed repository-level static checks in six temporary checkouts. Four had no eligible edits. After applying those edits, 2,648 findings remained.

| Pinned repository | Files | Findings | Errors | Warnings | Scan ms | Checked / proposed edits | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [bittensor-subnet-template](https://github.com/RaoFoundation/bittensor-subnet-template/tree/539b77c30d60dea236ab1c48a3bde7f495caf516) | 50 | 320 | 64 | 256 | 575.61 | 16/16 | 304 |
| [data-universe](https://github.com/macrocosm-os/data-universe/tree/45adf5a142a19194b30f438f26bb050812911a3e) | 165 | 802 | 102 | 700 | 1884.72 | 123/123 | 679 |
| [Zeus](https://github.com/Orpheus-AI/Zeus/tree/f4d7826a6bab0d714ed2f91a9f4c686284ec3266) | 63 | 389 | 62 | 327 | 613.05 | 58/58 | 331 |
| [taohash](https://github.com/latent-to/taohash/tree/1d75f40250102337dc0651a5e762698dbcbd75e4) | 82 | 80 | 36 | 44 | 1535.85 | 2/2 | 78 |
| [omegalabs-bittensor-subnet](https://github.com/omegalabsinc/omegalabs-bittensor-subnet/tree/b944654004fecf8a281ffef44027175d29d12847) | 105 | 410 | 71 | 339 | 447.39 | 86/86 | 324 |
| [subnet-2](https://github.com/inference-labs-inc/subnet-2/tree/5019f7be77793c3593ccb78cb1d3510ee117a94a) | 29 | 28 | 0 | 28 | 107.68 | - | 28 |
| [time-series-prediction-subnet](https://github.com/taoshidev/time-series-prediction-subnet/tree/5660ff464526daaf2fe2d63e6d0a5ad1416071f5) | 110 | 165 | 29 | 136 | 562.20 | - | 165 |
| [apex](https://github.com/macrocosm-os/apex/tree/1ca51f65e3de62c060d47185c465f3e76d9503c6) | 131 | 31 | 18 | 13 | 585.80 | - | 31 |
| [pretraining](https://github.com/macrocosm-os/pretraining/tree/2def63f8c860cd51b74398f4101bede799b0010d) | 47 | 40 | 34 | 6 | 155.59 | - | 40 |
| [bitmind-subnet](https://github.com/BitMind-AI/bitmind-subnet/tree/5fd96727b8f41d8376348f6dd8a11cd5069bce45) | 140 | 1018 | 70 | 948 | 1234.53 | 350/350 | 668 |

[Methods, revisions and manual review](BENCHMARK.md) cover the limits of these measurements. Run `python scripts/regress_subnets.py` to compare fresh checkouts against the baseline without overwriting it. Add `--archive` to use GitHub ZIP archives when Git fetch is unavailable. The [weekly and manual workflow](.github/workflows/real-subnets.yml) uses Git by default. The [agent walkthrough](docs/AGENT_WORKFLOW.md) shows a separate fixture migration.

### Signed HTTP requests

Run `bt-v11-doctor vectors` offline. It checks the [official signed-request fixtures](https://www.bittensor.com/docs/guides/signed-requests) against a fixed clock, including an Ed25519 signature and the canonical sr25519 payload. The randomized sr25519 signature is outside this fixture check. Use the SDK for live verification.

When retiring Axon or Dendrite, inspect the FastAPI and httpx templates in `fix --dry-run` and `tasks`. They sign the final request bytes, preserve the encoded target and separate authentication from caller authorization. Supply a trusted receiver, sender schemes and permission policy in each worker. Missing verifier configuration can reject valid requests. A client-provided crypto header cannot establish trust. Authentication edits always require review. FastAPI, httpx and Bittensor belong to the example application only.

For a browser preview from this checkout, follow the [five-minute guide](OUTSIDE_TESTER_GUIDE.md). The unsafe preset includes a complete illustrative diff. Custom input produces a masked review diff. Copying the MCP task exports structured guidance without sending source to an agent.

## Which tool for which job

Start here for source-level SDK evidence, reviewable patches and migration tasks. For a second preflight consider bt-ready or Subnet Doctor. Tauway helps start a new service, BTAUTH Lab exercises HTTP implementations, simnet tests chain interactions in simulation and TaoTrace investigates observed failures. See [the dated comparison and pinned sources](docs/COMPARISON.md).

## Quick start

Run these commands in the same environment you want to inspect.

```sh
git clone --branch v0.3.0 --depth 1 https://github.com/mumuAP/bt-v11-doctor.git
cd bt-v11-doctor
python demo.py
```

| Fixture | Files | Findings | Result |
| --- | ---: | ---: | --- |
| [Legacy v10](examples/legacy-v10-subnet) | 3 | 31 across 18 rules | BLOCKED |
| [Migrated v11](examples/migrated-v11-subnet) | 3 | 0 | READY |

The fixtures illustrate API patterns. The v11 example is a read-only observer. It omits the retired network layer and transaction paths. Scan the fixtures without executing or installing them.

```sh
python -m bt_v11_doctor doctor .
python -m bt_v11_doctor scan examples/legacy-v10-subnet
```

For a shorter command, install the entry point in a virtual environment. Editable installation uses setuptools at build time.

```sh
python -m pip install -e .
bt-v11-doctor doctor examples/legacy-v10-subnet --json
bt-v11-doctor scan examples/legacy-v10-subnet --sync-catalog --live-rpc
bt-v11-doctor scan examples/legacy-v10-subnet --format json
bt-v11-doctor scan examples/legacy-v10-subnet --format html -o report.html
bt-v11-doctor fix examples/legacy-v10-subnet --dry-run
bt-v11-doctor tasks examples/legacy-v10-subnet --out worklist
```

Open `report.html` locally. Give Codex or Cursor `worklist/MIGRATION_TASKS.md` or `worklist/MIGRATION_TASKS.json`. Existing outputs are protected. Choose another destination when repeating the export.

### Start with the environment

Doctor prints separate lines such as `CODE: READY` and `ENV: MISSING_SDK`. JSON contains a full static `code` report and independent `environment` diagnostics. The retained top-level `status` follows code readiness. A missing CLI or a Windows WSL recommendation affects environment guidance only.

`doctor` checks the current interpreter, platform, WSL, distribution metadata, btcli availability, dependency constraints and renamed variable names. It never runs btcli. From PowerShell, check `wsl --status` and `wsl -l -v`. Use a Linux virtual environment inside a version 2 distribution for the SDK. Repeat the doctor check there.

The [upgrade sequence](https://www.bittensor.com/docs/migration) matters. Remove the legacy CLI and wallet distributions before installing the unified package. Uninstalling the old CLI afterwards can remove the new btcli executable. Doctor reports the repair command and leaves the environment untouched.

## Architecture

```mermaid
flowchart LR
  A[Python files] --> B[AST and alias analysis]
  C[Manifests and scripts] --> D[Text checks]
  B --> E[31 migration rules]
  D --> E
  F[Official catalogs] -->|optional refresh| G[Local index]
  G --> E
  E --> H[Findings with evidence]
  I[Read-only Finney RPC] -->|optional context| H
  H --> J[Terminal / JSON / HTML]
  H --> K[Agent tasks / stdio MCP]
  C --> L[Conservative edit preview]
```

The Python scanner parses source without importing it. Text checks cover requirements*.txt, pyproject.toml, Dockerfiles, .env variants, shell scripts, PowerShell, Markdown, Makefiles, setup.py, setup.cfg, batch scripts and YAML. Directory scans skip common build and virtual environment directories and links. Invalid Python, inaccessible files and files over 4 MB produce incomplete-scan issues.

### What a finding means

Every finding carries a relative path, a one-based line number, severity, rule ID, migration reason, suggested replacement, documentation link and catalog evidence. The [rule definitions](bt_v11_doctor/rules.py) follow the [official v9/v10 migration guide](https://www.bittensor.com/docs/migration).

| BTV11 suffix | Old surface | Migration direction |
| --- | --- | --- |
| 001–006 | Axon, Dendrite, Synapse, StreamingSynapse, SubnetsAPI, Tensor | Own HTTP, schemas and serialization. Use http_auth for identity and ServeAxon for endpoint publication. |
| 007–009 | AsyncSubtensor, mock backends, weight_utils | Async Subtensor, a test chain, SetWeights |
| 010–011 | Config, SDK argparse hooks, bt.logging | Application-owned parsing and standard logging |
| 012–013 | Metagraph arrays and persistence, ExtrinsicResponse | Per-neuron fields, typed reads, snapshots and ExtrinsicResult |
| 014 | Flat Subtensor reads and writes | Namespaced reads and a reviewed plan before execution |
| 015–016 | Top-level Keypair and old environment names | Wallet access and renamed variables |
| 017–018 | Split packages and v10 constraints | Unified SDK and compatible pins |
| 019 | Legacy btcli options | Warning. Use wallet, network, output and proxy flags from the CLI guide |
| 020 | Changed btcli commands | Warning. Move to the indicated command group |
| 021 | Removed btcli commands | Error. No equivalent |
| 022 | Fee, receipt and transaction options | Error. Review result fields, failure handling and shielding |
| 023 | Balance constructors and exceptions | Error. Preserve units and update exception handling |
| 024 | Possible alpha .tao access | Warning. Review native units |
| 025 | Python constraints allowing unsupported versions | Warning. Review the supported interpreter range |
| 026 | Disjoint SDK ranges across files | Error. Reconcile both declarations |
| 027 | Header controls expected_crypto_type | Error. Pin the sender scheme from trusted data |
| 028 | Missing verifier configuration | Error. Configure each receiver or pass a trusted type |
| 029 | Possible miner handler without verification | Warning. Review the route and its dependencies |
| 030 | No visible caller policy after verification | Warning. Check the authenticated hotkey or stake |
| 031 | Possible embedded credential | Error. Remove the literal and rotate exposed credentials |

Rules 011 and 016 are warnings. Other original rules are errors except explicitly documented legacy pins (018, info). A nearby inline comment or a README line explicitly referring to a legacy or intentional pin can downgrade 018. Rule 015 covers top-level Keyfile and Keypair. Rule 016 includes removed logging, axon and priority families and old CLI config settings. A catalog cannot verify command flags, environment behavior or Python version constraints. These use guide-only evidence.

**BLOCKED** flags incompatible packages, constraints, header-derived schemes, possible embedded credentials, empty scans or incomplete coverage. **NEEDS-MIGRATION** means other findings remain. **READY** means no covered patterns matched. By default completed scans return exit code 0 for all three states. Use JSON `status` in CI. Invalid arguments or output failures return 2.

### Verify suggestions before editing

The bundled [snapshot](bt_v11_doctor/catalog/snapshot.json) retains identifiers and available Python paths from the official [reads](https://www.bittensor.com/catalog/reads.json), [intents](https://www.bittensor.com/catalog/intents.json) and [errors](https://www.bittensor.com/catalog/errors.json) catalogs. Its UTC retrieval time travels with each scan. `--sync-catalog` validates all three before replacing the local index in `~/.cache/bt-v11-doctor/`. A failed refresh preserves the last usable snapshot.

For instance, the guide maps `sub.get_balance` to `sub.balances.get`. The bundled catalog associates the read named `balance` with `sub.balances.balance`. Doctor exposes both and marks the recommendation **review**. Confirm the spelling for your installed SDK before editing.

| Evidence | Interpretation |
| --- | --- |
| verified | The indexed Python read path or intent class matches. Argument types and behavior still need tests. |
| review / missing | A different spelling or no matching entry was found. |
| name-only | The named read exists without an indexed Python path. |
| reference / guide-only | Error taxonomy counts or guidance outside the machine catalog's scope. |

CLI scans default to offline. `--live-rpc` reads the latest header and runtime version from [Finney](https://entrypoint-finney.opentensor.ai:443) with bounded requests. These are independent observations. Runtime metadata provides context and cannot certify SDK compatibility. Timeouts or malformed responses produce an offline result. The browser attempts these same public reads every 30 seconds. Pasted code stays in the tab.

## Safe edits and agent handoff

`fix` defaults to a redacted unified diff. It suppresses context and values, so the preview is for review only. `--apply` explicitly enables writes. Eligible edits are the two direct .env wallet/network renames, a standalone unpinned split distribution in an unconstrained requirements file and simple one-argument SDK logging calls with a clear module binding. The latter insert a standard logging import if needed and reparse the edited file. Logging output still depends on configured handlers. The summary counts replaced identifiers, remaining findings and masked payloads (`redacted_secrets`, including ordinary values). Ambiguous bindings, custom levels, removed variables, commands, conflicts and API rewrites require manual review. Files are replaced individually, with no project-wide rollback. Work on a clean branch and inspect changes before merging.

Tasks group dependency blockers first, API migrations second and warnings last. A useful agent instruction is “Read the worklist. Confirm each replacement against the installed SDK. Propose one patch at a time, preserve units and limits, then test and re-scan. Never sign or submit transactions.”

### Connect Codex via MCP

After installation, merge [the Codex template](examples/mcp-config/codex.toml) into your Codex configuration. Replace the root with the absolute path of the subnet. If the host cannot see your virtual environment, use the absolute path to its bt-v11-doctor executable.

```toml
[mcp_servers.bt_v11_doctor]
command = "bt-v11-doctor"
args = ["mcp", "--root", "C:/path/to/your/subnet"]
```

[Cursor](examples/mcp-config/cursor.json) and [Claude Desktop](examples/mcp-config/claude-desktop.json) templates use the same executable. The server exchanges newline-delimited JSON-RPC on stdio. It resolves paths beneath the selected root, which defaults to the working directory.

| Tool | Input | Result |
| --- | --- | --- |
| doctor_env | optional path | Local environment and dependency checks |
| scan_repo | optional path | Offline findings and catalog checks |
| lookup_v11_replacement | symbol, e.g. `sub.set_weights` | Guidance or error-name lookup |
| chain_runtime_status | none | Public Finney runtime or offline state |

Reports include filenames and matched public identifiers. Keep private project reports local. The tool does not print environment values or source snippets, execute target code, sign transactions or send repository content to a remote service.

## Checkpoint #2 Prototype Status

- Implemented CLI, packaged catalog, read-only MCP, two contrasting fixtures and a [zero-build playground](https://mumuap.github.io/bt-v11-doctor/).
- Run `python -m unittest discover -v` for the offline suite. It covers all 31 rules, process-level CLI and MCP exchanges, failure handling and redaction.
- Static analysis uses common receiver names and lightweight alias tracking. Dynamic imports, shadowing, indirect wrappers and complex dependency syntax can produce misses or false positives. The browser uses a smaller pattern matcher. Use the CLI for project-wide results.
- Live integration with a running v11 subnet, transaction simulation and end-to-end SDK validation remain outside this checkpoint.

Run `node scripts/test_preview.cjs` for the optional browser detector, diff and task checks. Node is only a test tool.

To update browser hints after a rule or bundled snapshot change, run `python export_web.py` and review `docs/rules.js`. GitHub Pages serves `main/docs` directly.

## License

[MIT](LICENSE). The public API names and catalog facts are sourced from the Bittensor documentation linked above. This project is independent of the Bittensor maintainers.
