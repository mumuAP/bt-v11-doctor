# Bittensor v11 Migration Doctor

**Find v10 code that will break on v11, check the proposed replacements, and give your coding agent a reviewable worklist.**

[Try the browser demo](https://mumuap.github.io/bt-v11-doctor/) · [Official migration guide](https://www.bittensor.com/docs/migration) · [MIT license](LICENSE)

Independent prototype for the **2026 Bittensor Global Hackathon · Track 2 — Developer Tools & Infrastructure**.

A subnet maintainer can change a version pin in seconds. The harder part is finding every place the old SDK shaped the program. A v10 validator might read `mg.S`, rely on the SDK to parse arguments and call `sub.set_weights` directly. An AI assistant trained on older examples can reintroduce all three in a single patch.

Migration Doctor checks those assumptions before anyone runs the project. Its CLI and read-only MCP server use the **Python 3.10+ standard library**. Native Windows works for both. The v11 SDK itself targets Python 3.10–3.14 and requires WSL on Windows. No wallet, Docker daemon or SDK installation is needed for the checks.

## Quick start

Run these commands in the same environment you want to inspect.

```sh
git clone https://github.com/mumuAP/bt-v11-doctor.git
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

`doctor` checks the current interpreter, platform, WSL, distribution metadata, btcli availability, dependency constraints and renamed variable names. It never runs btcli. From PowerShell, check `wsl --status` and `wsl -l -v`. Use a Linux virtual environment inside a version 2 distribution for the SDK. Repeat the doctor check there.

The [upgrade sequence](https://www.bittensor.com/docs/migration) matters. Remove the legacy CLI and wallet distributions before installing the unified package. Uninstalling the old CLI afterwards can remove the new btcli executable. Doctor reports the repair command and leaves the environment untouched.

## Architecture

```mermaid
flowchart LR
  A[Python files] --> B[AST and alias analysis]
  C[Manifests and scripts] --> D[Text checks]
  B --> E[18 migration rules]
  D --> E
  F[Official catalogs] -->|optional refresh| G[Local index]
  G --> E
  E --> H[Findings with evidence]
  I[Read-only Finney RPC] -->|optional context| H
  H --> J[Terminal / JSON / HTML]
  H --> K[Agent tasks / stdio MCP]
  C --> L[Conservative edit preview]
```

The Python scanner parses source without importing it. Text checks cover requirements*.txt, pyproject.toml, Dockerfiles, .env variants, shell scripts, PowerShell and README.md. Directory scans skip common build and virtual environment directories and links. Invalid Python, inaccessible files and files over 4 MB produce incomplete-scan issues.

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

**BLOCKED** flags incompatible packages, constraints, empty scans or incomplete coverage. **NEEDS-MIGRATION** means other findings remain. **READY** means no covered patterns matched. Completed scans return exit code 0 for all three states. Use JSON `status` in CI. Invalid arguments or output failures return 2.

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

`fix` defaults to a redacted unified diff. It suppresses context and values, so the preview is for review only. `--apply` explicitly enables writes. Only unambiguous .env keys and a standalone unpinned old distribution in an otherwise unconstrained requirements file qualify. Collisions, complex constraints, Python logging changes and API rewrites require manual review. Work on a clean branch and inspect changes before merging.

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
- Run `python -m unittest discover -v` for the offline suite. It covers all 18 rules, process-level CLI and MCP exchanges, failure handling and redaction.
- Static analysis uses common receiver names and lightweight alias tracking. Dynamic imports, shadowing, indirect wrappers and complex dependency syntax can produce misses or false positives. The browser uses a smaller pattern matcher. Use the CLI for project-wide results.
- Live integration with a running v11 subnet, transaction simulation and end-to-end SDK validation remain outside this checkpoint.

To update browser hints after a rule or bundled snapshot change, run `python export_web.py` and review `docs/rules.js`. GitHub Pages serves `main/docs` directly.

## License

[MIT](LICENSE). The public API names and catalog facts are sourced from the Bittensor documentation linked above. This project is independent of the Bittensor maintainers.
