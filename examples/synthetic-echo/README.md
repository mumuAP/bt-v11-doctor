# Synthetic echo migration

Run `python scripts/echo_case.py` from the repository root. The script uses disposable copies and never imports either application. It checks a legacy Echo request, replaces logging, opts into a single address read change, then transfers the one remaining Synapse declaration into a new service directory.

The generated model only describes data. The reviewed version validates the request, returns trimmed text and retains the existing trusted sender and allowlist guards. The observer explicitly awaits a balance read. The original handler logic was ported manually. Authentication stays disabled until the operator supplies a trusted receiver, sender registry and allowlist. The example is a synthetic, static migration case. Running either SDK or a network service is outside this check.
