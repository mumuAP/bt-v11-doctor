# From a v10 fixture to a clean scan

This reproducible exercise gives a coding agent a bounded goal. Retain the read-only subnet observer, move logging to Python and retire the demonstration's network and mutation references. Review a real application's service requirements separately. The fixture intentionally contains no usable wallet.

Run from a fresh checkout in PowerShell. The temporary directory keeps the fixtures unchanged and generated task files outside the scan root.

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $work | Out-Null
$repo = Join-Path $work "subnet"
Copy-Item -Recurse -LiteralPath examples/legacy-v10-subnet -Destination $repo
py -m bt_v11_doctor scan $repo
py -m bt_v11_doctor tasks $repo --out $work
py -m bt_v11_doctor fix $repo --dry-run
py -m bt_v11_doctor fix $repo --apply
py -m bt_v11_doctor scan $repo
```

| Step | Status | Error | Warning | Findings |
| --- | --- | ---: | ---: | ---: |
| Initial scan | BLOCKED | 28 | 3 | 31 |
| Mechanical pass | BLOCKED | 28 | 0 | 28 |
| Reviewed fixture migration | READY | 0 | 0 | 0 |

The agent receives MIGRATION_TASKS.md and MIGRATION_TASKS.json. The diff masks two environment values and one logging payload. The apply pass renames two keys and replaces one simple SDK log call, inserting the standard import once.

## Review the remaining tasks

1. Remove split-package dependencies and use the v11 range in the reviewed requirements file. Do not change the host environment.
2. Replace mock and config plumbing with an async Subtensor context. Fetch the metagraph through the subnet namespace, read stake per neuron and request weights through the weights namespace.
3. Remove the obsolete protocol, unused imports and transaction placeholders. A production service would need a separate HTTP and signing design. No transaction is part of this exercise.
4. Compare the two reviewed files below before copying them into the disposable worktree. Retain the migrated environment file.

```powershell
Copy-Item -LiteralPath examples/migrated-v11-subnet/miner.py -Destination $repo
Copy-Item -LiteralPath examples/migrated-v11-subnet/requirements.txt -Destination $repo
py -m bt_v11_doctor scan $repo --fail-on blocker
py -m unittest tests.test_stage2.StageTwo.test_agent -v
```

The test repeats the sequence in an isolated directory. READY establishes a clean static scan within the selected scope. It does not prove behavioral equivalence or runtime connectivity.
