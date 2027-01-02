# Changelog

## [0.7.0] — 2027-01-02

### Added

- Opt-in `fix --unsafe` rewrites for unambiguous metagraph arrays and subscripts, `mg.n.item()`, `mg.has_hotkey(...)`, additional read-only client calls, `chain_endpoint`, and btcli flags checked one by one against bittensor 11.3.18. `--name`, `--hotkey`, `--chain`, `--proxy` and fund-moving calls stay manual. Remaining `Config` / `add_args` findings get an argparse draft in the preview.
- `check-sdk --target VERSION` downloads a PyPI wheel, checks SHA-256 and reports whether watched v11 replacement declarations still exist or changed signature. `BurnedRegister` wraps are compared separately.
- `verify-runtime` imports rewritten samples when bittensor 11 is installed and checks replacement call parameters.

### Fixed

- Optional browser parity check no longer depends on the user's cached catalog. It compares identical catalogs on both sides and also checks a refreshed catalog.
- An opt-in logging rewrite that overlapped another rewrite on the same line no longer skips the whole file.

### Changed

- Ten-repository benchmark rerun: 3,494 findings, 2,856 after default edits, 1,062 after the opt-in pass. Non-logging findings fell from 1,004 to 507.
- On the eleven public migration pull requests, the opt-in pass removes 165 non-logging findings, compared with 95 for the 0.6.0 release.

## [0.6.0] — 2027-01-01

### Added

- Legacy spellings found in six more public subnet pull requests that move to SDK 11, confirmed against bittensor 11.3.18: `mg.n`, the v10 per-neuron metagraph arrays (`incentive`, `consensus`, `emission`, `stake`, `total_stake`, `alpha_stake`, `tao_stake`, `validator_trust` and others), `mg.identities`, `mg.hparams`, `bt.AxonInfo`, `bt.TerminalInfo` and `sub.chain_endpoint`. They reuse existing rule IDs, so there are still 36 rules. Metagraph names are only reported on receivers that look like a metagraph.
- [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md) now covers eleven pull requests and measures how many findings `fix` removes from their pre-migration code.
- Seven regression tests for the new spellings and edits.

### Changed

- Opt-in `fix --unsafe` edits beyond logging: `Keypair` imports move to `bittensor.sp_core`, `mg.n` becomes `mg.num_uids`, `mg.block.item()` becomes `mg.block`, `sub.get_current_block()` becomes `sub.block`, array `.tolist()` calls become list comprehensions over the neurons (emission and stake values use `Balance.amount`, and so does the existing `mg.S` rewrite, so `float()` keeps working), `log_verbose` is removed from `Subtensor(...)`, and `bt.logging.success`, `bt.logging.trace` and two-argument logging calls are rewritten. Single-argument logging calls that continue on later lines are rewritten by the default pass too.
- On the pre-migration code of the eleven pull requests, the opt-in pass removes 95 non-logging findings, compared with 30 for 0.5.0. Changed lines flagged rise from 693 to 730.
- Ten-repository benchmark rerun: 3,494 findings, 2,856 after default edits, 1,504 after the opt-in pass (0.5.0: 3,422, 2,784, 1,599).

## [0.5.0] — 2026-12-31

### Added

- Legacy spellings found in five public subnet migration pull requests to SDK 11 and confirmed against bittensor 11.3.18: `bt.metagraph(...)`, lowercase `bt.axon` and `bt.dendrite`, `neuron.axon_info`, `mg.dividends`, `mg.pool`, `mg.has_hotkey`, `mg.block.item()`, `sub.substrate`, `subtensor.commit`, the `log_verbose` constructor argument and `bittensor.utils` / `bittensor.extras` imports. They reuse existing rule IDs, so there are still 36 rules.
- [Real migrations to SDK 11](docs/REAL_MIGRATIONS.md) with before and after results for those pull requests.
- `uvx` usage from the release tag, and a Track 2 judging criteria table in the README.
- Four regression tests for the new spellings and for v11 spellings that must stay quiet.

### Changed

- Ten-repository benchmark rerun: 3,422 findings, 2,784 after default edits, 1,599 after the opt-in pass (0.4.0: 3,357, 2,719, 1,534).
- The comparison now includes the Subnet Launch Readiness Auditor and its compatibility-adapter approach.

## [0.4.0] — 2026-12-31

### Added

- SHA-256 pinned static API index for Bittensor 11.3.18, declaration evidence and five additional rules (032-036).
- Explicit opt-in migration edits, rule selection, rollback on write failure, private zero-context patches and a Synapse scaffold.
- Repository policy, inline suppression counts, baseline and changed-file checks, SARIF fingerprints, GitHub annotations and Markdown summaries.
- Public Python API, optional pytest assertion, trusted entry points, four new read-only MCP tools, explain and init-agent.
- Pyodide 0.27.7 worker with file and ZIP limits, a synthetic echo case, a 32-snippet synthetic evaluation and two-tier measurements for ten pinned subnets.

### Changed

- Legacy SDK checks now follow additional receivers and distinguish catalog evidence from static declarations. Preserve the 0.3.0 benchmark for comparison.
- Update the reviewer guide, complementary tool comparison and go-to-market plan. The public video predates this version.

## [0.3.0] — 2026-12-29

### Added

- Python AST checks BTV11-027 through BTV11-031 for scheme trust, missing verifier configuration, route verification, caller authorization and credential literals.
- Offline btauth/1 vectors, a FastAPI and httpx migration pair for review, and signed-request references in task lists and reports.
- Playground authentication preset, redacted unified diff preview and structured MCP task export.
- Expanded pinned subnet measurements, a regression command with Git and GitHub archive modes, scheduled workflow and five-minute outside tester guide.

### Changed

- Point reviewers to the final demo video. Keep runtime dependencies empty and MCP tools read-only.

## [0.2.0] — 2026-12-26

- Expanded migration coverage to 26 rules including btcli commands, balance and result changes, version constraints and environment variables.
- Separated environment and source readiness. Added guarded logging edits, SARIF, exit gates, GitHub Action, pre-commit hook and cross-platform CI.
- Published four pinned repository scans, an agent walkthrough and playground integration snippets.
