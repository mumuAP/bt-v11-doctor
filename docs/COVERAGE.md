# Guide coverage

Review of the [official migration guide](https://www.bittensor.com/docs/migration) on 2026-12-30 UTC. A rule number identifies a static signal. Each row also lists gaps to check manually. Behavior and network state cannot be established from a source file.

| Guide section | Automated coverage | Manual checks and gaps |
| --- | --- | --- |
| Installation and upgrade | doctor, 017–018, 025–026 | Custom packaging and transitive dependencies |
| Model change and connecting | 007–010, 014 | Context lifetime, sync vs async and reconnects |
| Environment and configuration | 010–011, 016 | Application-specific argument parsing and dynamic lookup |
| Balances and stake | 014, 023–024 | Quotes, multiple coldkeys, historical fees and alpha valuation |
| Subnets and hyperparameters | 012, 014 | Derived values, tempo, schedules and emission semantics |
| Neurons and registration | 014 | Certificates, complex delegation queries and membership tests |
| Blocks and chain reads | 014, 036 | Generic storage, drand, crowdloan queries and basket operations |
| Metagraph | 012, 035, including `bt.metagraph(...)`, `axon_info`, `mg.dividends`, `mg.pool`, `mg.has_hotkey` and `mg.block.item()` since 0.5.0; `mg.n`, the v10 per-neuron arrays (`incentive`, `consensus`, `emission`, `stake`, `total_stake` and others), `identities` and `hparams` since 0.6.0 | Storage format, array consumers and optional graphs. The SDK declares per-neuron uid and preserves hotkeys and validators. |
| Transactions | 014, 032–034, 036 | Batches, signing policy, proxy context, collateral and arbitrary runtime calls |
| Weights, children and take | 009, 014 | Normalization, commit policy, limits and unit conversions |
| Money and wallets | 015, 017, 023–024 | Precision, key custody and address checks |
| Removed networking | 001–006, 027–031, scaffold | External middleware, replay policy and business logic |
| Results and errors | 013, 022–023 | Exception flow and pallet-specific error semantics |
| Runtime changes | 036, optional read-only telemetry | Ownership, emissions, proxies, staking economics, registration, metadata, dissolution and indexer behavior |
| Global flags and command mapping | 019–021 | Shell expansion, dynamic aliases, output consumers and rare subcommands |
| Final checklist | doctor, scan, vectors, review diffs | Real service integration, signing and deployment are left to maintainers |

## Self-authored synthetic evaluation

Run `python -c "from tests.test_coverage import score; print(score())"`.
The 32 labeled snippets in [the test set](../tests/test_coverage.py) score unique (snippet, rule) pairs. There are 16 positive and 16 confusing negative cases. TP 16, FP 0, FN 0 give precision 100% and recall 100% on this deliberately small regression set. It is neither independent validation nor an estimate of ecosystem accuracy. Aliasing across modules, shadowing, dynamically generated calls and arbitrary control flow remain limitations.
