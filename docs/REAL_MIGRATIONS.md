# Real migrations to SDK 11

Updated 2027-01-01 UTC for 0.6.0: six more public pull requests and the effect of `fix` are covered in [the 0.6.0 section](#version-060-six-more-pull-requests-and-fix-coverage). The 0.5.0 measurements below are unchanged.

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

## Version 0.6.0: six more pull requests and fix coverage

Measured 2027-01-01 UTC on Linux, with the same method as above. Six further public pull requests that move a project to SDK 11 were downloaded read-only at their base and head commits. No pull request was opened, commented on or modified, and no downloaded code was imported or executed.

| Pull request | State | Base | Head |
| --- | --- | --- | --- |
| [Aurelius-Protocol/Aurelius-Protocol #25](https://github.com/Aurelius-Protocol/Aurelius-Protocol/pull/25) "feat!: bittensor 11 port" | merged 2026-07-17 | eddbfff99b63 | e338e66fcea8 |
| [bittensor-church/sentinel-sdk #9](https://github.com/bittensor-church/sentinel-sdk/pull/9) "Feat/update bittensor sdk to v11" | merged 2026-09-07 | 10f146dc8708 | 166cfe78e297 |
| [bittensor-church/sentinel-tower #81](https://github.com/bittensor-church/sentinel-tower/pull/81) "Feat/update bittensor sdk to v11" | merged 2026-09-16 | 9a8b95ecf37e | 53070a78a7b1 |
| [bittensor-church/turbobt #32](https://github.com/bittensor-church/turbobt/pull/32) "Replace bittensor_wallet with bittensor-sdk v11" | merged 2026-09-18 | 3d5a4dfb63ff | 6f186056f71d |
| [Datura-ai/lium #347](https://github.com/Datura-ai/lium/pull/347) "lium fund: works with bittensor 11" | merged 2026-10-14 | a069b1c51ce8 | d38baa99409b |
| [synthdataco/synth-subnet #357](https://github.com/synthdataco/synth-subnet/pull/357) "Migrate to bittensor 11.3.0, keeping the bittensor 10 axon/dendrite wire protocol" | open | acc857941b97 | b283001822c3 |

### What 0.5.0 missed

| Legacy spelling | Result on bittensor 11.3.18 | Reported since 0.6.0 as |
| --- | --- | --- |
| `mg.n` | not a field of the v11 metagraph; v11 has `num_uids` | BTV11-012 |
| `mg.incentive`, `mg.consensus`, `mg.emission`, `mg.total_stake`, `mg.stake`, `mg.alpha_stake`, `mg.tao_stake`, `mg.validator_trust` | v10 arrays; v11 keeps these values on each neuron | BTV11-012 |
| `mg.identities`, `mg.hparams` | not fields of the v11 metagraph | BTV11-012 |
| `bt.AxonInfo` | `ImportError`: not exported by bittensor 11 | BTV11-012 |
| `bt.TerminalInfo` | `ImportError`: removed with Synapse | BTV11-003 |
| `sub.chain_endpoint` | `AttributeError`; v11 instances expose `endpoint` | BTV11-014 |

These names are only reported on receivers that look like a metagraph (`mg`, `mg0`, `metagraph`, `self.metagraph`, `*_metagraph`). `config.subtensor.chain_endpoint` is a configuration value and is not reported. `trust`, `ranks`, `active` and `block_at_registration` are also in the new list, but none of the eleven pull requests used them on a changed line.

### Results

| Pull request | Base findings 0.5.0 | Base findings 0.6.0 | Changed lines flagged 0.5.0 | Changed lines flagged 0.6.0 | Head findings 0.5.0 | Head findings 0.6.0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| almanac #34 | 128 | 128 | 123 | 123 | 4 | 4 |
| thebrain #31 | 15 | 15 | 15 | 15 | 0 | 0 |
| sn21_monitor #15 | 46 | 51 | 26 | 26 | 28 | 33 |
| vanta-network #987 | 194 | 201 | 147 | 153 | 26 | 27 |
| collateral_sdk #20 | 12 | 12 | 12 | 12 | 0 | 0 |
| Aurelius #25 | 29 | 37 | 18 | 25 | 14 | 14 |
| sentinel-sdk #9 | 47 | 65 | 41 | 55 | 3 | 3 |
| sentinel-tower #81 | 4 | 4 | 4 | 4 | 0 | 0 |
| turbobt #32 | 42 | 42 | 42 | 42 | 2 | 2 |
| lium #347 | 55 | 55 | 7 | 7 | 54 | 54 |
| synth-subnet #357 | 297 | 319 | 258 | 268 | 44 | 50 |
| Total (11) | 869 | 929 | 693 | 730 | 175 | 187 |

All finding counts are findings in Python files. Across eleven pull requests, 0.6.0 flags 730 of the lines the migrations changed, up from 693 with 0.5.0.

New findings that remain after migration are mostly compatibility layers that keep v10 attribute names on purpose: sn21_monitor's `chain_compat` adapter and synth-subnet's own `synth/base/metagraph.py`, which says it exposes "the attributes and dtypes of bittensor 10's lite metagraph". Two findings in vanta-network's test `test_metagraph_updater.py` set `total_stake` on a mock metagraph.

### Fix coverage on the pre-migration code

`fix --apply` (default) and then `fix --apply --unsafe` were run on copies of each base revision. Counts are findings in Python files.

| Pass | 0.5.0 | 0.6.0 |
| --- | ---: | ---: |
| Before any edit | 869 | 929 |
| After default edits | 798 | 858 |
| After default + opt-in edits | 656 | 642 |
| Non-logging findings before | 534 | 594 |
| Non-logging findings after opt-in edits | 504 | 499 |

0.6.0 removes 95 non-logging findings with the opt-in pass, compared with 30 for 0.5.0 on the same revisions. The new opt-in edits are:

- `bt.logging.success(...)` becomes `logging.info(...)`, and `bt.logging.trace(...)` becomes `logging.debug(...)`.
- `bt.logging.info(message, prefix)` becomes `logging.info("%s - %s", prefix, message)`, the order synth-subnet #357 used.
- Calls that continue on later lines are rewritten like single-line calls. The default pass does this too, unless the file also uses a logging feature that needs review.
- `from bittensor import Keypair`, `from bittensor_wallet import Keypair` and `from bittensor_wallet import Keypair, Wallet` become `from bittensor.sp_core import Keypair` (plus `from bittensor.wallet import Wallet`). Aliased imports are left alone.
- `log_verbose=...` is removed from `Subtensor(...)` calls.
- `sub.get_current_block()` becomes `sub.block`, and `mg.block.item()` becomes `mg.block`.
- `mg.uids.tolist()` and the other array `.tolist()` calls become a list comprehension over the neurons. Emission and stake values become `neuron.emission.amount` and `neuron.total_stake.amount`, because v11 stores them as `Balance` objects and `float()`, `int()` and `sum()` reject a `Balance`. The existing `mg.S` rewrite now uses `.amount` for the same reason.
- `mg.n` becomes `mg.num_uids`.

All of these are review edits. `.amount` is the number in the balance's own currency, which matches the float arrays v10 built from these values, but code that relied on `Balance` methods or on tensor operations still needs a manual check.

## Unreleased checkout: wider opt-in edits

Measured 2027-01-02 UTC on Linux, with the same eleven base revisions. No pull request was opened, commented on or modified, and no downloaded code was imported or executed. Counts are findings in Python files.

| Pass | 0.6.0 release | Current checkout |
| --- | ---: | ---: |
| Before any edit | 929 | 929 |
| After default edits | 858 | 858 |
| After default + opt-in edits | 642 | 548 |
| Non-logging findings before | 594 | 594 |
| Non-logging findings after opt-in edits | 499 | 429 |

The current checkout removes 165 non-logging findings with the opt-in pass, compared with 95 for the 0.6.0 release. The extra removals come from unambiguous metagraph arrays and subscripts, additional read-only client calls, and checked btcli flags. Config / `add_args`, fund-moving calls, `is_hotkey_registered`, `mg.sync()`, `bt.metagraph(...)` and `mg.axons[uid].is_serving` stay manual.

| Pull request | Non-logging before | After opt-in edits |
| --- | ---: | ---: |
| almanac #34 | 44 | 31 |
| thebrain #31 | 15 | 14 |
| sn21_monitor #15 | 51 | 20 |
| vanta-network #987 | 156 | 109 |
| collateral_sdk #20 | 12 | 11 |
| Aurelius #25 | 37 | 24 |
| sentinel-sdk #9 | 65 | 52 |
| sentinel-tower #81 | 4 | 1 |
| turbobt #32 | 42 | 42 |
| lium #347 | 55 | 53 |
| synth-subnet #357 | 113 | 72 |
| Total (11) | 594 | 429 |
