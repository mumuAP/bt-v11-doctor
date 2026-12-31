# Go to market

## Who needs it first

Start with maintainers of existing miner and validator repositories that still carry v10 networking or v9 CLI scripts. Their first decision is which calls to review before changing dependencies. A second group is teams reviewing agent-generated changes. They need a small set of new findings in each pull request.

## First use and distribution

The public playground lets a reviewer inspect a synthetic example before installing anything. The next step is an offline scan of a local checkout. Save the baseline, inspect a redacted diff and gate new errors in CI. A maintainer can add read-only MCP tools after reviewing the project root.

After release, proposed channels are the tagged GitHub project, community developer demos, migration discussions and opt-in maintainer walkthroughs. Share the five-minute exercise, the exact benchmark revisions and a short request for a minimal reproduction of any incorrect advice. No outreach or adoption is claimed here.

## Maintenance and evidence

Keep the standard-library CLI and MCP server free under MIT. Review the fixed-corpus regression weekly. On each SDK update, verify the wheel digest, regenerate declarations, compare changes and test migrations before advancing the pin. Review reported false positives using synthetic fixtures. Publish any behavior changes with baseline refresh instructions.

Evaluate usefulness through voluntary reports of completed migrations, accepted versus rejected edits, unresolved findings by rule and time to first actionable result. These are proposed measures. There is no built-in usage telemetry and no current user-count estimate.
