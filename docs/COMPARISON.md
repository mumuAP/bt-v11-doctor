# Which tool for which job

Reviewed 2026-12-30 UTC. Links pin the README revisions examined. These descriptions summarize each project's stated scope. For the original review, we did not run the other tools or compare their accuracy or speed. The btbump section below records one later example run.

| Project and source | When to use it | How it fits a migration |
| --- | --- | --- |
| [simnet](https://github.com/sontrh/simnet/blob/4d7a19d3a58a33fb7bbbe150628b74fedd15cfd7/README.md) | Exercise SDK code against an in-process simulated chain | Test a reviewed migration in simulation before using a live node. |
| [BTAUTH Lab](https://github.com/Goldcrypt01/btauth-lab/blob/51e171c025e6287a451e49633a8173bcbd0d85ca/README.md) | Check signed HTTP behavior against a running local integration | After replacing transport, test the actual service. Our vectors only check fixed fixtures. |
| [Subnet Doctor](https://github.com/buahrasa01-hub/subnet-doctor/blob/b8e20b5a55c0c52d621eacdd12d1e84a23ca54ff/README.md) | Review launch readiness and incentive design signals | Pair launch checks with a review of individual SDK replacements. |
| [Tauway](https://github.com/andiPangeranm142/tauway/blob/7f26304a21c0bcf8bf5656e7d7caff4c012319d2/README.md) | Start a new miner and validator with authentication policy | Compare its starter patterns with the model fields extracted from an existing project. |
| [bt-ready](https://github.com/naomi448/bt-ready/blob/aa5657f724eac1f38df7d631edcef79815892220/README.md) | Get an independent offline SDK readiness assessment | Cross-check high-priority findings and resolve differences against the pinned SDK. |
| [TaoTrace](https://github.com/nguyenhuuthang1206-byte/taotrace/blob/4fe52886f78ecf5adcc76b6eb31fd60f7840b669/README.md) | Investigate chain errors and neuron behavior | Diagnose observed failures after deployment. A source scan cannot attribute events to chain state. |
| [Subnet Launch Readiness Auditor](https://github.com/lotuslilili5-blip/subnet-launch-readiness-auditor-public/tree/39ea922) | Audit launch readiness against the live chain, and move a bittensor 10 subnet to 11 with a compatibility adapter (`migrate apply --adapter`) | Different migration strategy: the adapter keeps bittensor 10 call styles working on SDK 11, while Migration Doctor points each legacy use at the native v11 API for review. Its authors publish chain comparisons and rehearsals of real subnet tests. Reviewed 2026-12-31 UTC. |
| [btbump](https://github.com/kimlonh/btbump/blob/2e3de6cc14e350e00405b4d845901bb92d91fa6d/README.md) | Check which lines a proposed bittensor upgrade breaks or changes, mainly between SDK 11 releases | After migrating with this tool, check later version upgrades. See [the detailed comparison](#migration-doctor-and-btbump). |

Migration Doctor starts with an existing checkout. It can inspect public SDK declarations without importing the SDK, prepare small edits and generate a review scaffold. It cannot prove that a transaction is safe, simulate a chain or certify a production endpoint. Use the applicable integration tests after reviewing the patch.

## Migration Doctor and btbump

btbump was added on 2026-12-31 UTC. Both projects are independent MIT-licensed tools submitted to the same hackathon track ([btbump on HackQuest](https://www.hackquest.io/projects/btbump)). The comparison below is based on the [pinned btbump repository](https://github.com/kimlonh/btbump/tree/2e3de6cc14e350e00405b4d845901bb92d91fa6d) and Migration Doctor 0.4.0.

| Aspect | Bittensor v11 Migration Doctor | btbump |
| --- | --- | --- |
| Main question | What must change to move existing v9/v10 code and btcli scripts to SDK v11, and how can it change? | Which lines break or quietly change behavior between two bittensor releases, mainly within SDK 11? |
| Method | 36 deterministic migration rules, plus checks of proposed replacements against a bundled, SHA-256 pinned index of bittensor 11.3.18. A verified path does not certify arguments or behavior. | Downloads the two wheels from PyPI, checks their SHA-256 and derives differences directly from their source, without a hand-written list of changes. Reports removed names, incompatible arguments, changed defaults and changed chain calls. CLI scans of Migration Doctor are offline by default; btbump needs PyPI for releases it has not cached. |
| After a finding | Suggests replacements, previews and exports tiered edits, offers optional automatic fixes, creates migration tasks and generates a Synapse migration scaffold for review. | Reports the affected lines; \`btbump trace\` finds the release where changes start and the last release without a breaking change it can detect. Its CLI provides reporting commands only: \`check\` and \`trace\`. For v9/v10 migrations, its README recommends the official guide or a migration scanner that explains what to write instead. |
| Integration | CLI, Python API, CI/SARIF, pre-commit, GitHub Action, read-only MCP server and browser playground. | CLI and a GitHub Action for pull requests, including Dependabot and Renovate upgrades, comparing the pins before and after the change. |
| Evidence and limits | Benchmark on ten pinned public subnet repositories measures changes in static findings. After the current opt-in pass, non-logging findings fell from 1,004 to 507. Remaining findings still need manual review. Optional `check-sdk` compares watched replacement declarations between two PyPI releases; it does not execute chain calls or inspect function bodies. | Its authors publish validation against installed SDKs, including 119 of 119 broken calls found with no false alarms in 2,940 generated calls between 11.0.0 and 11.3.18. Those programs call the SDK directly. Its README notes that it misses some changes inside function bodies and on the chain, and that type tracking is limited across modules. |

Both run on Python 3.10 or newer and need no third-party runtime dependencies or installed Bittensor SDK.

### Example from the btbump repository

On 2026-12-31 UTC we ran btbump at the pinned revision on its bundled example, comparing 11.0.2 with 11.3.18. It reported two breaking changes and three behavior changes, including \`BurnedRegister\` sending \`register_limit\` instead of \`burned_register\`. Migration Doctor 0.4.0 reported no findings and \`READY\` for the same example directory. This illustrates the different scope: a clean migration scan does not show that a later upgrade within SDK 11 is safe. We did not rerun btbump's full validation suite or compare the tools' overall accuracy or speed.

### Using both together

1. Use Migration Doctor to find legacy usage, review and apply its edits or scaffold, and rescan after completing manual changes.
2. When choosing or changing the target SDK version, run `bt-v11-doctor check-sdk --target VERSION` for the replacement declarations this tool uses, and run `btbump check` between the versions involved. If the project is coming directly from v9 or v10, follow the official migration guide and Migration Doctor for that move; btbump is made for SDK 11.
3. For later dependency upgrades, keep Migration Doctor in CI to catch reintroduced legacy patterns, and run btbump on dependency pull requests to check differences between the old and new pins.
4. Review both reports and run the project's own tests before deploying. Neither tool proves that a migration or upgrade is safe.
