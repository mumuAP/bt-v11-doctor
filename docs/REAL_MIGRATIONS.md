# Real migrations to SDK 11

Measured 2026-12-31 UTC on Linux. This page checks Migration Doctor against public pull requests in which a project moved its own code from an older bittensor SDK to SDK 11. The ten-repository [benchmark](../BENCHMARK.md) measures pinned v9/v10 code. This page instead compares the code before and after a migration written by the project itself.

No pull request was opened, commented on or modified. Each revision was downloaded read-only at the pull request's base and head commits. No downloaded code was imported or executed.

## Pull requests

| Pull request | State | Base | Head |
| --- | --- | --- | --- |
| [corvxai/almanac #34](https://github.com/corvxai/almanac/pull/34) "Upgrading to Bittensor v11" | merged 2026-07-29 | e3f2619b3ce8 | 9d065c82f2df |
| [thenervelab/thebrain #31](https://github.com/thenervelab/thebrain/pull/31) "migrate vali-weights-submitter to bittensor SDK v11" | merged 2026-07-18 | 4c82869db3c7 | dd8f28749b65 |
| [ippcteam/sn21_monitor #15](https://github.com/ippcteam/sn21_monitor/pull/15) "port all chain access to the bittensor 11 SDK" | merged 2026-07-31 | 96633318d3a3 | a4f422609e39 |
| [taoshidev/vanta-network #987](https://github.com/taoshidev/vanta-network/pull/987) "Bittensor 11 migration + Python upgrade" | open | 00465980367f | 6fe0e9c964e5 |
| [taoshidev/collateral_sdk #20](https://github.com/taoshidev/collateral_sdk/pull/20) "Migrate bittensor 11.0.0" | open | 73c30f067bd4 | 2e4ad3904ea6 |

## What 0.4.0 missed

Comparing the lines each migration changed with the 0.4.0 findings showed legacy spellings that 0.4.0 did not report. Each one was then checked against the installed bittensor 11.3.18 package on Linux:

| Legacy spelling | Result on bittensor 11.3.18 | Reported since 0.5.0 as |
| --- | --- | --- |
| `bt.metagraph(netuid=...)` | `TypeError: 'module' object is not callable` | BTV11-012 |
| `bt.axon(...)`, `bt.dendrite(...)` | `AttributeError`: removed in v11 | BTV11-001, BTV11-002 |
| `neuron.axon_info` | v11 neurons expose `axon` ("ip:port" or None) | BTV11-012 |
| `mg.dividends`, `mg.pool`, `mg.has_hotkey(...)` | not attributes of the v11 metagraph | BTV11-012 |
| `mg.block.item()` | v11 `mg.block` is an int | BTV11-012 |
| `sub.substrate.query(...)` and similar | v11 client has no `substrate` attribute | BTV11-014 |
| `subtensor.commit(...)` | v11 client has no `commit` attribute | BTV11-032 |
| `Subtensor(..., log_verbose=...)` | `TypeError`: unexpected keyword argument | BTV11-010 |
| `bittensor.utils`, `bittensor.extras` imports | `ModuleNotFoundError` | BTV11-034 |

`bt.subtensor(...)` and `bt.wallet(...)` still work on 11.3.18, and `mg.hotkeys` and `mg.neurons` still exist, so those spellings are deliberately not reported.

## Results

Findings are counted in Python files only. "Changed lines flagged" counts distinct Python lines that the pull request removed or rewrote and that carry at least one finding.

| Pull request | Base findings 0.4.0 | Base findings 0.5.0 | Changed lines flagged 0.4.0 | Changed lines flagged 0.5.0 | Head findings 0.4.0 | Head findings 0.5.0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| almanac #34 | 121 | 128 | 117 | 123 | 4 | 4 |
| thebrain #31 | 3 | 15 | 3 | 15 | 0 | 0 |
| sn21_monitor #15 | 27 | 46 | 11 | 26 | 17 | 28 |
| vanta-network #987 | 153 | 194 | 115 | 147 | 20 | 26 |
| collateral_sdk #20 | 8 | 12 | 8 | 12 | 0 | 0 |
| Total | 312 | 395 | 254 | 323 | 41 | 58 |

Across the five pull requests, 0.5.0 reports 83 more findings in the pre-migration code, and 69 more of the lines that the migrations actually changed are flagged (254 to 323).

## Limits

- A changed line is not always a breaking line. Pull requests also reformat code, move code and change unrelated logic, so "changed lines flagged" is a lower bound on recall, not a precision measure. thebrain #31 is small and clean; vanta-network #987 deletes about 5,900 Python lines, many unrelated to the SDK.
- Findings that remain after migration are not all leftovers. sn21_monitor #15 added its own compatibility layer (`chain_compat.py`) that rebuilds the old metagraph arrays such as `mg.dividends` and `mg.pool`, and reads raw storage through a separate substrate connection. vanta-network #987 keeps `axon_info` on its own mock and converted neuron objects. A static scan cannot tell a compatibility shim from unmigrated code, so these findings need a human look.
- Two open pull requests may still change before they merge.
- Static findings do not prove runtime behavior.
