# Bittensor v11 Migration Doctor

**Find v10 code that will break on v11, check the proposed replacements, and give your coding agent a reviewable worklist.**

[Watch the demo](https://mumuap.github.io/bt-v11-doctor/demo-v4.mp4) · [Real subnet benchmark](BENCHMARK.md) · [GitHub Action usage](#ci-and-code-scanning) · [Action definition](action.yml)

[Try the browser demo](https://mumuap.github.io/bt-v11-doctor/) · [Official migration guide](https://www.bittensor.com/docs/migration) · [MIT license](LICENSE)

Independent prototype for the **2026 Bittensor Global Hackathon · Track 2 — Developer Tools & Infrastructure**.

A subnet maintainer can change a version pin in seconds. The harder part is finding every place the old SDK shaped the program. A v10 validator might read `mg.S`, rely on the SDK to parse arguments and call `sub.set_weights` directly. An AI assistant trained on older examples can reintroduce all three in a single patch.

Migration Doctor checks those assumptions before anyone runs the project. Its CLI and read-only MCP server use the **Python 3.10+ standard library**. Native Windows works for both. The v11 SDK itself targets Python 3.10–3.14 and requires WSL on Windows. No wallet, Docker daemon or SDK installation is needed for the checks.

## Version 0.6.0

[Five-minute review](OUTSIDE_TESTER_GUIDE.md) · [Coverage and synthetic labels](docs/COVERAGE.md) · [Team and agent API](docs/API.md) · [Changelog](CHANGELOG.md) · [Go to market](docs/GO_TO_MARKET.md) · [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md)

Version 0.6.0 adds more legacy metagraph and subtensor spellings found in public subnet migrations to SDK 11, and extends the opt-in `fix --unsafe` edits beyond logging: `Keypair` imports, `mg.n`, `mg.block.item()`, `sub.get_current_block()`, array `.tolist()` calls, `log_verbose` and multiline or two-argument logging calls. It checks eleven public migration pull requests and documents the result in [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md). Version 0.5.0 added the spellings found in the first five of those pull requests. The current unreleased checkout keeps version 0.6.0 and adds wider opt-in rewrites, `verify-runtime` and `check-sdk`. The public site is built from main and includes the browser scanner with the Pyodide worker and file picker. The linked demo-v4.mp4 shows the 0.6.0 release; the earlier demo.mp4, demo-v2.mp4 and demo-v3.mp4 are kept in docs/.

### Installation and CLI

Install the v0.6.0 release with Python 3.10 or newer.

```sh
python -m pip install https://github.com/mumuAP/bt-v11-doctor/releases/download/v0.6.0/bt_v11_doctor-0.6.0-py3-none-any.whl
```

Or install straight from the release tag: `python -m pip install git+https://github.com/mumuAP/bt-v11-doctor.git@v0.6.0`. With [uv](https://docs.astral.sh/uv/) you can run it without installing: `uvx --from git+https://github.com/mumuAP/bt-v11-doctor@v0.6.0 bt-v11-doctor scan .` (checked with uv 0.13.8 on Linux). The package is not on PyPI. To work from a checkout of main:

```sh
git clone https://github.com/mumuAP/bt-v11-doctor.git
cd bt-v11-doctor
python -m pip install -e .
python demo.py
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
| scan PATH | --format text/json/html/sarif/github/markdown, --baseline OLD.json, --changed-since REF, --plugins, --output FILE, --sync-catalog, --live-rpc, --fail-on never/blocker/warning |
| fix PATH | --dry-run (default) or --apply, --select RULES, --unsafe, --diff-out FILE |
| tasks PATH | --out DIR |
| mcp | --root DIR |
| scaffold PATH | --out NEW_DIRECTORY |
| explain RULE | Look up a rule |
| init-agent | Print an AGENTS.md snippet |
| vectors | Offline btauth/1 checks |
| check-sdk | --target VERSION, optional --baseline VERSION, --json |
| verify-runtime | Needs an installed bittensor 11 SDK; imports migrated samples |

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
- uses: mumuAP/bt-v11-doctor@v0.6.0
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
    rev: v0.6.0  # Replace with a reviewed commit for reproducibility.
    hooks:
      - id: bt-v11-doctor
```

### Real subnet benchmark

The current checkout still reports version 0.6.0. On the same ten MIT repositories it found 3,494 issues in 922 files. Applying the default edits left 2,856. The additional opt-in pass left 1,062. Zero files were reported incomplete. These are static findings including examples, tests and documentation. Of the 2,432 findings removed across both passes, 1,935 are SDK logging findings. Non-logging findings fell from 1,004 to 507 (0.6.0 release: 1,004 to 913). The remaining findings still need manual review. On the pre-migration code of eleven public SDK 11 migration pull requests, the opt-in pass removes 165 non-logging findings, compared with 95 for the 0.6.0 release (see [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md)).

| Category | Initial | After safe | After safe + unsafe |
| --- | ---: | ---: | ---: |
| SDK logging | 2490 | 1854 | 555 |
| Other | 1004 | 1002 | 507 |
| Total | 3494 | 2856 | 1062 |

The v0.3.0 scan of the same pins found 3,283 issues and left 2,648 after its default pass. Expanded detection changes the denominator. Use the before and after columns within each run to measure the effect of edits.

See [all repository timings, rule counts and methods](BENCHMARK.md). Run `python scripts/regress_subnets.py --archive` to compare the pinned repositories.

### Signed HTTP requests

Run `bt-v11-doctor vectors` offline. It checks the [official signed-request fixtures](https://www.bittensor.com/docs/guides/signed-requests) against a fixed clock, including an Ed25519 signature and the canonical sr25519 payload. The randomized sr25519 signature is outside this fixture check. Use the SDK for live verification.

When retiring Axon or Dendrite, inspect the FastAPI and httpx templates in `fix --dry-run` and `tasks`. They sign the final request bytes, preserve the encoded target and separate authentication from caller authorization. Supply a trusted receiver, sender schemes and permission policy in each worker. Missing verifier configuration can reject valid requests. A client-provided crypto header cannot establish trust. Authentication edits always require review. FastAPI, httpx and Bittensor belong to the example application only.

For a browser preview from this checkout, follow the [five-minute guide](OUTSIDE_TESTER_GUIDE.md). The unsafe preset includes a complete illustrative diff. Custom input produces a masked review diff. Copying the MCP task exports structured guidance without sending source to an agent.

## Track 2 judging criteria

How the project maps to the official [Track 2 criteria](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon):

| Criterion | Weight | Where to check |
| --- | ---: | --- |
| Problem relevance and significance | 10% | Moving v9/v10 subnet code to SDK 11 is a current ecosystem task. [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md) uses eleven public migration pull requests as evidence. |
| Practical utility and impact | 25% | Finds legacy usage, previews tiered edits, writes migration tasks and a scaffold. On eleven real migrations, the scanner still flags 730 of the lines those migrations changed, and the opt-in edits now remove 165 non-logging findings in their pre-migration code, up from 95 in the 0.6.0 release. |
| Technical execution and reliability | 25% | 226 unit tests, CI on Linux and Windows, rollback on write failure, read-only MCP tools, pinned SDK 11.3.18 index, optional `verify-runtime` against an installed v11 SDK, and optional `check-sdk` declaration comparison. |
| Originality and differentiation | 10% | Migration to the native v11 API with reviewable edits, rather than a compatibility shim. [Comparison with related tools](docs/COMPARISON.md), including btbump and the Subnet Launch Readiness Auditor. |
| Developer experience and ease of adoption | 15% | pip from the release wheel, `uvx` from the release tag, browser playground, five-minute review guide, GitHub Action and pre-commit hook. |
| Interoperability and extensibility | 15% | SARIF and GitHub annotations, Python API, plugin hook, 8 read-only MCP tools, stable JSON fields. |

## Which tool for which job

Start here for source-level SDK evidence, reviewable patches and migration tasks. For a second preflight consider bt-ready or Subnet Doctor. Tauway helps start a new service, BTAUTH Lab exercises HTTP implementations, simnet tests chain interactions in simulation and TaoTrace investigates observed failures. btbump checks later upgrades between bittensor releases, mainly within SDK 11. See [the dated comparison and pinned sources](docs/COMPARISON.md), including [how to use Migration Doctor and btbump together](docs/COMPARISON.md#migration-doctor-and-btbump).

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

Doctor prints separate lines such as `CODE: READY` and `ENV: MISSING_SDK`. JSON contains a full static `code` report and independent `environment` diagnostics. The retained top-level `status` follows code readiness. A missing CLI or a Windows WSL recommendation affects environment guidance only.

`doctor` checks the current interpreter, platform, WSL, distribution metadata, btcli availability, dependency constraints and renamed variable names. It never runs btcli. From PowerShell, check `wsl --status` and `wsl -l -v`. Use a Linux virtual environment inside a version 2 distribution for the SDK. Repeat the doctor check there.

The [upgrade sequence](https://www.bittensor.com/docs/migration) matters. Remove the legacy CLI and wallet distributions before installing the unified package. Uninstalling the old CLI afterwards can remove the new btcli executable. Doctor reports the repair command and leaves the environment untouched.

## Architecture

```mermaid
flowchart LR
  A[Python files] --> B[AST and alias analysis]
  C[Manifests and scripts] --> D[Text checks]
  B --> E[36 migration rules]
  D --> E
  F[Official catalogs] -->|optional refresh| G[Local index]
  G --> E
  M[Pinned wheel declarations] --> E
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
| 032 | set_commitment | Review the raw commitment call |
| 033 | compose_call and sign_and_send_extrinsic | Review the typed call and signer policy |
| 034 | Legacy core imports | Use public SDK exports |
| 035 | uids and other graph arrays | Read fields on each neuron |
| 036 | Retired operations | Check current chain semantics |

Rules 011 and 016 are warnings. Other original rules are errors except explicitly documented legacy pins (018, info). A nearby inline comment or a README line explicitly referring to a legacy or intentional pin can downgrade 018. Rule 015 covers top-level Keyfile and Keypair. Rule 016 includes removed logging, axon and priority families and old CLI config settings. A catalog cannot verify command flags, environment behavior or Python version constraints. These use guide-only evidence.

**BLOCKED** flags incompatible packages, constraints, header-derived schemes, possible embedded credentials, empty scans or incomplete coverage. **NEEDS-MIGRATION** means other findings remain. **READY** means no covered patterns matched. By default completed scans return exit code 0 for all three states. Use JSON `status` in CI. Invalid arguments or output failures return 2.

### Verify suggestions before editing

The bundled [snapshot](bt_v11_doctor/catalog/snapshot.json) retains identifiers and available Python paths from the official [reads](https://www.bittensor.com/catalog/reads.json), [intents](https://www.bittensor.com/catalog/intents.json) and [errors](https://www.bittensor.com/catalog/errors.json) catalogs. Its UTC retrieval time travels with each scan. `--sync-catalog` validates all three before replacing the local index in `~/.cache/bt-v11-doctor/`. A failed refresh preserves the last usable snapshot. Later CLI scans keep using that cached index when it is at least as new as the bundled snapshot. The browser playground uses the bundled snapshot, so catalog counts and evidence can differ between the two. Each scan reports its catalog source and retrieval time.

Each recommendation has `check.sdk` evidence from [the pinned SDK wheel](https://pypi.org/project/bittensor/11.3.18/). Rebuild it with `python scripts/extract_sdk_api.py`. The script verifies SHA-256 and parses Python and stub declarations without importing the SDK. Parameter maps mark required names as true. Both `sub.balances.get(address)` and `sub.balances.balance(coldkey_ss58)` exist. The guide and catalog name different methods, so the catalog flag stays review. The SDK flag independently records the declared path. Dynamic intent exports, non-SDK advice and unresolved declarations can be unknown. A verified path does not certify arguments or semantics.

| Evidence | Interpretation |
| --- | --- |
| verified | The primary path is declared and the catalog matches. Argument types and behavior still need tests. |
| review / missing | A different spelling or no matching entry was found. |
| unknown | No static declaration for this target. Check catalog_status separately. |
| name-only | The named read exists without an indexed Python path. |
| reference / guide-only | Error taxonomy counts or guidance outside the machine catalog's scope. |

CLI scans default to offline. `--live-rpc` reads the latest header and runtime version from [Finney](https://entrypoint-finney.opentensor.ai:443) with bounded requests. These are independent observations. Runtime metadata provides context and cannot certify SDK compatibility. Timeouts or malformed responses produce an offline result. The browser attempts these same public reads every 30 seconds. Pasted code stays in the tab.

## Safe edits and agent handoff

Start with the redacted preview. Default edits cover direct wallet and network environment renames, isolated split requirements and simple logging calls. A custom level or ambiguous binding can prevent a logging rewrite. With **--unsafe**, the tool can migrate standard calls in mixed logging files, unambiguous metagraph fields and subscripts, selected read-only client calls, checked btcli flags, direct Wallet imports and extrinsic_fee. Config and `add_args` findings get an argparse draft in the preview; they are not rewritten. `--name`, `--hotkey`, `--chain` and `--proxy` stay manual. Fund-moving calls stay manual. Review types, units and behavior before applying.

```sh
bt-v11-doctor fix ./subnet --dry-run
bt-v11-doctor fix ./subnet --unsafe --select BTV11-012,BTV11-014 --diff-out review.diff
git -C ./subnet apply --check --unidiff-zero ../review.diff
bt-v11-doctor scaffold ./subnet --out ./new-service
```

Only `--apply` edits input files. Planned writes check for concurrent edits and roll back previously written files on failure. Keep a clean branch. A crash or concurrent change can prevent recovery. Exported zero-context patches contain real changed lines, unlike the console preview. Keep them private. Export skips environment files and suspected secrets. Review before applying with `git apply --unidiff-zero`. Authentication and chain writes remain manual.

The scaffold creates Pydantic models, FastAPI handlers and an httpx client in a new directory. Supply trusted configuration, validate field types and implement business logic. Try `python scripts/echo_case.py` for the [synthetic migration](examples/synthetic-echo).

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
| check_snippet | source | Offline Python findings |
| preview_fix | optional path | Redacted dry run |
| explain_rule | rule | Rule and known symbols |
| migration_plan | optional path | Prioritized tasks without writes |

Reports include filenames and matched public identifiers. Keep private project reports local. The tool does not print environment values or source snippets, execute target code, sign transactions or send repository content to a remote service.

## Current status and known limitations

- Run `python -m unittest discover`, `python scripts/smoke.py` and `node scripts/test_preview.cjs`. The [team guide](docs/API.md) explains suppression, stable fingerprints, baseline filtering and trusted plugins.
- The browser loads [Pyodide 0.27.7](https://github.com/pyodide/pyodide/tree/0.27.7) (MPL-2.0) from jsDelivr inside a worker. Uploaded content stays local. A blocked download leaves pattern preview only. Limit batches to 50 files and 2 MB. The UI displays up to 150 findings. ZIP compression must be stored or deflated. Use public examples.
- Run `python export_web.py` to refresh hints and the scanner bundle. For a local parity check use `npm install --prefix .local/pyweb --ignore-scripts pyodide@0.27.7` followed by `node scripts/test_web_ast.cjs`. Node and the web runtime are optional test tools. The parity check runs the CLI with a temporary home directory, first comparing the bundled snapshot and then comparing the same refreshed catalog on both sides.
- Aliasing, shadowed names, indirect policies and dynamic calls can defeat static checks. Suppression and changed-file scans intentionally omit evidence.
- `verify-runtime` was run on this checkout with bittensor 11.3.18 installed. It imported three rewritten read-only samples, checked replacement call parameters on `balances.get`, `subnets.metagraph`, `subnets.info` and the `min_allowed_weights` registry read, and compared the rewritten observe() sample with a hand-migrated copy. It did not read Finney, sign, deploy or run a subnet end to end.
- `check-sdk --target VERSION` downloads the named PyPI wheel, checks its SHA-256 and compares watched replacement declarations with the bundled 11.3.18 index. On 2027-01-02, 11.3.18 was still the latest release. Comparing 11.3.18 with 11.3.17 found no watched declaration change. Comparing 11.3.18 with 11.0.0 found 11 signature changes and a `BurnedRegister` wrap change from `burned_register` to `register_limit`. The check does not execute chain calls.
- The Python core has no runtime dependencies. FastAPI, Pydantic, httpx and the SDK appear in application examples only. Install and test them separately in your own environment before use.

## License

[MIT](LICENSE). The public API names and catalog facts are sourced from the Bittensor documentation linked above. This project is independent of the Bittensor maintainers.
