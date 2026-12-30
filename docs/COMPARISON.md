# Which tool for which job

Reviewed 2026-12-30 UTC. Links pin the README revisions examined. These descriptions summarize each project's stated scope. We did not run the other tools or compare their accuracy or speed.

| Project and source | When to use it | How it fits a migration |
| --- | --- | --- |
| [simnet](https://github.com/sontrh/simnet/blob/4d7a19d3a58a33fb7bbbe150628b74fedd15cfd7/README.md) | Exercise SDK code against an in-process simulated chain | Test a reviewed migration in simulation before using a live node. |
| [BTAUTH Lab](https://github.com/Goldcrypt01/btauth-lab/blob/51e171c025e6287a451e49633a8173bcbd0d85ca/README.md) | Check signed HTTP behavior against a running local integration | After replacing transport, test the actual service. Our vectors only check fixed fixtures. |
| [Subnet Doctor](https://github.com/buahrasa01-hub/subnet-doctor/blob/b8e20b5a55c0c52d621eacdd12d1e84a23ca54ff/README.md) | Review launch readiness and incentive design signals | Pair launch checks with a review of individual SDK replacements. |
| [Tauway](https://github.com/andiPangeranm142/tauway/blob/7f26304a21c0bcf8bf5656e7d7caff4c012319d2/README.md) | Start a new miner and validator with authentication policy | Compare its starter patterns with the model fields extracted from an existing project. |
| [bt-ready](https://github.com/naomi448/bt-ready/blob/aa5657f724eac1f38df7d631edcef79815892220/README.md) | Get an independent offline SDK readiness assessment | Cross-check high-priority findings and resolve differences against the pinned SDK. |
| [TaoTrace](https://github.com/nguyenhuuthang1206-byte/taotrace/blob/4fe52886f78ecf5adcc76b6eb31fd60f7840b669/README.md) | Investigate chain errors and neuron behavior | Diagnose observed failures after deployment. A source scan cannot attribute events to chain state. |

Migration Doctor starts with an existing checkout. It can inspect public SDK declarations without importing the SDK, prepare small edits and generate a review scaffold. It cannot prove that a transaction is safe, simulate a chain or certify a production endpoint. Use the applicable integration tests after reviewing the patch.
