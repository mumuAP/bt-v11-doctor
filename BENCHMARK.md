# Real subnet benchmark

Migration Doctor 0.2.0 checked 360 files at four fixed revisions on 2026-12-26 UTC. The 1,589 findings include 262 errors and 1,327 warnings. None of the four scans was incomplete. The test measures static migration signals, including tests and tutorials. Each repository still contained legacy references at its selected revision.

| Repository | Files | Findings | Error | Warning | Scan ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Subnet template](https://github.com/RaoFoundation/bittensor-subnet-template/tree/539b77c30d60dea236ab1c48a3bde7f495caf516) | 50 | 320 | 64 | 256 | 393.96 |
| [Data Universe](https://github.com/macrocosm-os/data-universe/tree/45adf5a142a19194b30f438f26bb050812911a3e) | 165 | 802 | 102 | 700 | 2102.11 |
| [Zeus](https://github.com/Orpheus-AI/Zeus/tree/f4d7826a6bab0d714ed2f91a9f4c686284ec3266) | 63 | 389 | 62 | 327 | 625.29 |
| [Taohash](https://github.com/latent-to/taohash/tree/1d75f40250102337dc0651a5e762698dbcbd75e4) | 82 | 78 | 34 | 44 | 704.44 |

## Reproduce the measurement

Use Python 3.12 on Windows to reproduce the original environment. Run `python scripts/run_benchmark.py --review` from a clean checkout with Git and Internet access. The script makes shallow, detached checkouts under the system temporary directory and removes each after scanning. It never installs the target dependencies. The optional review output shows filtered syntax from the first Python occurrence per rule and project. Elapsed times use a monotonic clock around the library scan, excluding checkout and review, with four concurrent workers. OS caching, disk speed and interpreter version affect timing.

[Scanner revision 9aeb220b279c5f34b5d9d08f515f543df199e0b0](https://github.com/mumuAP/bt-v11-doctor/commit/9aeb220b279c5f34b5d9d08f515f543df199e0b0) · [Pinned targets](benchmarks/targets.json) · [Results with locations](benchmarks/results.json)

All four were verified as public MIT repositories on the main branch. The template was archived. The selection favors legacy projects, so it cannot estimate prevalence across Bittensor.

| Project | Revision | Scan UTC | Status | Top rules (suffix × hits) |
| --- | --- | --- | --- | --- |
| Template | 539b77c30d60dea236ab1c48a3bde7f495caf516 | 03:02:57 | NEEDS-MIGRATION | 011 × 156, 019 × 99, 012 × 19, 014 × 18, 010 × 13 |
| Data Universe | 45adf5a142a19194b30f438f26bb050812911a3e | 03:02:59 | BLOCKED | 011 × 699, 012 × 33, 014 × 21, 010 × 20, 003 × 11 |
| Zeus | f4d7826a6bab0d714ed2f91a9f4c686284ec3266 | 03:02:59 | BLOCKED | 011 × 314, 012 × 14, 014 × 13, 019 × 12, 003 × 12 |
| Taohash | 1d75f40250102337dc0651a5e762698dbcbd75e4 | 03:02:57 | BLOCKED | 011 × 32, 010 × 20, 017 × 8, 019 × 6, 016 × 5 |

## Manual spot check

Five Python findings per project, chosen across distinct rules from the filtered line reviews. A true positive means the indicated legacy reference occurs on the line and matches the [migration guide](https://www.bittensor.com/docs/migration). This does not establish reachability. The sample deliberately emphasizes identifiable SDK constructs and excludes non-Python files.

| Project | File and line | Rule | Label | Reason |
| --- | --- | --- | --- | --- |
| Template | docs/stream_tutorial/config.py:8 | 011 | True positive | Old SDK logger configuration |
| Template | docs/stream_tutorial/config.py:88 | 010 | True positive | Client registers SDK arguments |
| Template | docs/stream_tutorial/miner.py:46 | 014 | True positive | Flat client metagraph read |
| Template | docs/stream_tutorial/protocol.py:9 | 004 | True positive | Retired streaming base class |
| Template | template/mock.py:65 | 003 | True positive | Legacy request model construction |
| Data Universe | common/metagraph_syncer.py:37 | 011 | True positive | SDK logging call |
| Data Universe | common/old_protocol.py:25 | 003 | True positive | Old request superclass, even if retained for compatibility |
| Data Universe | dynamic_desirability/desirability_retrieval.py:316 | 010 | True positive | Wallet receives a config object |
| Data Universe | neurons/config.py:257 | 001 | True positive | Argument registration on retired server class |
| Data Universe | tests/integration/test_protocol.py:135 | 002 | True positive | Legacy client construction in integration test |
| Zeus | neurons/miner.py:54 | 011 | True positive | SDK logger invoked directly |
| Zeus | neurons/validator.py:90 | 010 | True positive | Config keyword in wallet constructor |
| Zeus | zeus/protocol.py:30 | 003 | True positive | Request type inherits the retired model |
| Zeus | zeus/base/dendrite.py:23 | 002 | True positive | Removed networking superclass |
| Zeus | zeus/base/miner.py:284 | 012 | True positive | In-place metagraph refresh |
| Taohash | taohash/core/chain_data/pool_info.py:6 | 011 | True positive | Imports the old logger from the SDK |
| Taohash | taohash/core/chain_data/pool_info.py:8 | 017 | True positive | Wallet imported from the separate distribution |
| Taohash | taohash/core/storage/base_storage.py:34 | 010 | True positive | Calls the legacy SDK config factory |
| Taohash | taohash/miner/__init__.py:95 | 012 | True positive | Legacy metagraph endpoint collection |
| Taohash | taohash/miner/__init__.py:119 | 014 | True positive | Flat subnet lookup on the client |

Observed sample precision = 20 / (20 + 0) = 100%. There were zero unclear cases in this selected set. No recall measurement or population-wide precision estimate is implied.

## Error analysis

The Stage 1 shell regression attributed dotted btcli options to SDK argument parsing. Stage 2 gives those flags their own CLI rule, confines generic options to btcli invocations, and exempts the supported Keyfile namespace. Regression cases also exclude unrelated receipt objects, unrelated self calls and valid environment keys. These corrections were tested separately from the sample.

Remaining possible false positives include old instructions quoted in documentation, short variable names reused by other libraries, compatibility branches, and constraints that are mutually exclusive under environment markers. The static AST pass cannot reliably resolve dynamic imports, shadowing or wrappers. No subnet, wallet, transaction or SDK was executed.
