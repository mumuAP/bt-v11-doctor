# Changelog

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
