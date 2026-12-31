# Measured migration results

Windows, 2026-12-31 UTC. [Pinned revisions](benchmarks/targets.json) / [Full per-repository data](benchmarks/results.json) / [Archived v0.3.0 baseline](benchmarks/results-v0.3.0.json)

Version 0.4.0 found 3,357 issues in 922 files across ten MIT repositories. Applying the default edits left 2,719. The additional opt-in pass left 1,534. Zero files were reported incomplete. These are static findings including examples, tests and documentation.

| Category | Initial | After safe | After safe + unsafe |
| --- | ---: | ---: | ---: |
| SDK logging | 2490 | 1854 | 706 |
| Other | 867 | 865 | 828 |
| Total | 3357 | 2719 | 1534 |

The v0.3.0 scan of the same pins found 3,283 issues and left 2,648 after its default pass. Expanded detection changes the denominator. Use the before and after columns within each run to measure the effect of edits.

## Repository detail

| Pinned repository | Files | Errors | Warnings | Initial | Safe remaining | Opt-in remaining | Scan ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [bittensor-subnet-template](https://github.com/RaoFoundation/bittensor-subnet-template/tree/539b77c30d60dea236ab1c48a3bde7f495caf516) | 50 | 75 | 256 | 331 | 315 | 226 | 465.94 |
| [data-universe](https://github.com/macrocosm-os/data-universe/tree/45adf5a142a19194b30f438f26bb050812911a3e) | 165 | 110 | 700 | 810 | 684 | 310 | 4061.01 |
| [Zeus](https://github.com/Orpheus-AI/Zeus/tree/f4d7826a6bab0d714ed2f91a9f4c686284ec3266) | 63 | 73 | 327 | 400 | 342 | 123 | 1323.73 |
| [taohash](https://github.com/latent-to/taohash/tree/1d75f40250102337dc0651a5e762698dbcbd75e4) | 82 | 42 | 44 | 86 | 84 | 71 | 477.23 |
| [omegalabs-bittensor-subnet](https://github.com/omegalabsinc/omegalabs-bittensor-subnet/tree/b944654004fecf8a281ffef44027175d29d12847) | 105 | 85 | 339 | 424 | 338 | 249 | 2211.83 |
| [subnet-2](https://github.com/inference-labs-inc/subnet-2/tree/5019f7be77793c3593ccb78cb1d3510ee117a94a) | 29 | 0 | 28 | 28 | 28 | 28 | 730.86 |
| [time-series-prediction-subnet](https://github.com/taoshidev/time-series-prediction-subnet/tree/5660ff464526daaf2fe2d63e6d0a5ad1416071f5) | 110 | 33 | 136 | 169 | 169 | 166 | 2724.29 |
| [apex](https://github.com/macrocosm-os/apex/tree/1ca51f65e3de62c060d47185c465f3e76d9503c6) | 131 | 21 | 13 | 34 | 34 | 32 | 2750.31 |
| [pretraining](https://github.com/macrocosm-os/pretraining/tree/2def63f8c860cd51b74398f4101bede799b0010d) | 47 | 35 | 6 | 41 | 41 | 38 | 440.11 |
| [bitmind-subnet](https://github.com/BitMind-AI/bitmind-subnet/tree/5fd96727b8f41d8376348f6dd8a11cd5069bce45) | 140 | 86 | 948 | 1034 | 684 | 291 | 1872.48 |

## Findings by rule

| Rule | Initial | After safe | After safe + unsafe |
| --- | ---: | ---: | ---: |
| BTV11-001 | 14 | 14 | 14 |
| BTV11-002 | 6 | 6 | 6 |
| BTV11-003 | 36 | 36 | 36 |
| BTV11-004 | 11 | 11 | 11 |
| BTV11-005 | 1 | 1 | 1 |
| BTV11-006 | 2 | 2 | 2 |
| BTV11-007 | 2 | 2 | 2 |
| BTV11-008 | 2 | 2 | 2 |
| BTV11-009 | 5 | 5 | 5 |
| BTV11-010 | 134 | 134 | 134 |
| BTV11-011 | 2490 | 1854 | 706 |
| BTV11-012 | 114 | 114 | 111 |
| BTV11-013 | 0 | 0 | 0 |
| BTV11-014 | 116 | 116 | 91 |
| BTV11-015 | 7 | 7 | 7 |
| BTV11-016 | 28 | 26 | 26 |
| BTV11-017 | 34 | 34 | 32 |
| BTV11-018 | 9 | 9 | 9 |
| BTV11-019 | 264 | 264 | 264 |
| BTV11-020 | 0 | 0 | 0 |
| BTV11-021 | 0 | 0 | 0 |
| BTV11-022 | 0 | 0 | 0 |
| BTV11-023 | 0 | 0 | 0 |
| BTV11-024 | 2 | 2 | 2 |
| BTV11-025 | 13 | 13 | 13 |
| BTV11-026 | 0 | 0 | 0 |
| BTV11-027 | 0 | 0 | 0 |
| BTV11-028 | 0 | 0 | 0 |
| BTV11-029 | 0 | 0 | 0 |
| BTV11-030 | 0 | 0 | 0 |
| BTV11-031 | 2 | 2 | 2 |
| BTV11-032 | 4 | 4 | 4 |
| BTV11-033 | 3 | 3 | 3 |
| BTV11-034 | 7 | 7 | 7 |
| BTV11-035 | 51 | 51 | 44 |
| BTV11-036 | 0 | 0 | 0 |

## Reproduction and limits

The scanner at `931f9a1922f1515fbde55df46e8037843b180dbc` processed temporary copies of GitHub archives checked against the fixed commit IDs. No subnet code ran. Each elapsed time covers the initial scan only, with up to four concurrent jobs. Scheduling, machine load and cache state affect these single observations.

The default pass applied 638 edits. The opt-in pass applied 1189 additional edits. A replacement can clear multiple findings. Both passes compared preview and applied counts, checked that no file/rule/symbol multiplicity or issue count increased and required a second preview with zero proposed edits. All ten checkouts passed these checks. Static checks cannot establish functional equivalence. The opt-in changes require human review of argument conventions, types and array consumers.

An initial run revealed two cases where changing the Wallet import exposed a previously missed add_args call. A regression test now covers that pattern. Validator middleware, test fixtures and aliases remain sources of possible false positives. The [synthetic accuracy set](docs/COVERAGE.md) is separate from this corpus.

Run `python scripts/regress_subnets.py --archive` to compare fresh SHA-checked ZIPs without updating the baseline. Omit the flag to fetch with Git. Run `python scripts/run_benchmark.py --archive` only when replacing both reports intentionally. Keep the archived 0.3.0 JSON unchanged.
