# Real subnet benchmark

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

Each link opens the exact revision. Full SHAs, licenses and archival flags are in [targets](benchmarks/targets.json). The [raw data](benchmarks/results.json) and [browser copy](docs/benchmark.json) include per-repository UTC times, the top five rule counts and every file, line and rule ID. The `blockers` field counts error severity. Readiness labels follow separate rules.

## What was measured

The Windows run used the local 0.3.0 candidate on base `667b884c71c5944aa5defa64c00dca4e86c4a915`. The working tree contained scanner changes. The SHA-256 of the scanner modules with normalized line endings was `7d43c478d1c25f90a88d7f81b6f6801e5f89ba3bff8aa0631df6ff1e56315e39`.

The runner fetches each pinned commit into a new temporary Git directory and checks its detached HEAD. It times one offline scan with a monotonic clock, excluding fetch, checkout, edit checks and cleanup. Up to four checkouts run concurrently. Scheduling, machine load and file caches affect these single observations. Timing is descriptive and is excluded from regression gates. No subnet packages were installed or run.

## What 635/635 means

The static pass rate was **100% of proposed edits**. Each repository receives credit for its proposed replacements only if the dry-run count equals the applied count, issue count does not rise, and no file/rule/symbol combination increases in multiplicity. When edits occur, findings must decrease. A second dry-run must propose zero edits. A dash means no eligible changes. These checks cannot establish functional equivalence, working network authentication or a successful runtime migration.

## Manual review and limitations

Review of an earlier pass identified 37 route alerts in validator services (Data Universe and Omega Labs) and five dictionary help strings in BitMind. Tightening the route and literal checks removed those 42 alerts. Two possible literal credentials in Taohash test code remain unconfirmed. No credential values were collected in the report.

A targeted syntax review checked selected line references against the public API names. The examples below use paths relative to the pinned trees. They include tutorials and historical code.

| Repository | Reference | Observed pattern |
| --- | --- | --- |
| bittensor-subnet-template | `docs/stream_tutorial/config.py:8` | SDK logging |
| data-universe | `common/old_protocol.py:25` | Synapse |
| Zeus | `zeus/protocol.py:30` | Synapse |
| taohash | `taohash/core/chain_data/pool_info.py:6` | SDK logging import |
| omegalabs-bittensor-subnet | `docs/stream_tutorial/config.py:86` | SDK argument setup |
| subnet-2 | No Python finding sampled | Unassessed |
| time-series-prediction-subnet | `neurons/miner.py:371` | Metagraph read |
| apex | `src/validator/src/validator/validator.py:313` | Weight submission |
| pretraining | `neurons/miner.py:243` | Metagraph read |
| bitmind-subnet | `gas/config.py:19` | SDK config |

This convenience sample includes archived repositories and related template code. A finding can describe a historical usage, a test fixture, an external middleware dependency or documentation. The counts measure review workload. They cannot estimate ecosystem prevalence, detection precision, recall or confirmed vulnerabilities.

## Reproduce

Run from the checkout with Python 3.10+, Git, a temporary directory outside this repository and network access to public GitHub.

```sh
python scripts/regress_subnets.py
```

If Git transport is unavailable, run `python scripts/regress_subnets.py --archive`. This uses GitHub's HTTPS ZIP service and checks the recorded commit ID in the ZIP comment and root directory. It skips symbolic links. An archive with export exclusions can differ from a Git checkout, so both modes compare against the same baseline and report differences. A second run via this mode matched all ten checkouts.

The [workflow](.github/workflows/real-subnets.yml) runs weekly and on demand. The script compares pinned identities, coverage, severity counts, status, finding locations including duplicates, edit checks and remaining findings. A failed checkout fails the run. Inspect any differences before accepting a new baseline.

To replace the two JSON reports intentionally, run `python scripts/run_benchmark.py --review`. This prints selected public syntax for human review. Recheck the sample and update the manual review notes and Markdown tables for the new run. The script never pushes or publishes results.
