"""Guide-only mappings and line-aware command matching."""
import re

ENV = {
    "BT_SUBTENSOR_NETWORK": "BT_NETWORK", "BT_WALLET_NAME": "BT_WALLET",
    "BT_SUBTENSOR_CHAIN_ENDPOINT": "Pass a ws:// URL as the network. BT_CHAIN_ENDPOINT overrides local.",
    "BTCLI_CONFIG_PATH": "BTCLI_CONFIG (move ~/.bittensor/config.yml to the new ~/.bittensor/btcli.json format)",
    "BT_NO_PARSE_CLI_ARGS": "Removed. The SDK never parses CLI arguments.",
    "BT_LOGGING_*": "Removed. Use standard logging.",
    "BT_AXON_*": "Removed. No equivalent.", "BT_PRIORITY_*": "Removed. No equivalent.",
    "BT_MEV_PROTECTION": "Removed. No equivalent.",
}
PREFIXES = tuple(k[:-1] for k in ENV if k.endswith("*"))
VARIABLE = re.compile(r"\b(?:BT_[A-Za-z0-9_]+|BTCLI_CONFIG_PATH)\b")


def env_key(name):
    if name in ENV:
        return name
    return next((p + "*" for p in PREFIXES if name.startswith(p) and name != p), None)


FLAGS = {old: target for names, target in [
    ("--wallet.name --wallet-name --name", "--wallet / -w"),
    ("--wallet.hotkey --hotkey", "--wallet-hotkey / -H"),
    ("--wallet.path", "--wallet-path"),
    ("--subtensor.network --chain --subtensor.chain_endpoint", "--network / -n (name or ws:// URL)"),
    ("--no-prompt", "--yes / -y"), ("--json-output --json-out", "--json"),
    ("--mev-protection", "--mev-shield"), ("--no-mev-protection", "--no-mev-shield"),
    ("--proxy", "--proxy-for NAME")
] for old in names.split()}
COMMANDS = {
    "config add-proxy": "proxy book add", "config proxies": "proxy book list",
    "config remove-proxy": "proxy book remove", "stake set-claim": "root claim",
    "stake process-claim": "tx claim-root-with-hotkey --hotkey ...",
    "root subscribe": "stake add --netuid 0 --hotkey X --amount N",
    "root show": "root list --mine", "root show --hotkey": "root list X",
}
for verb in "start check-start set-identity get-identity set-symbol mechanisms".split():
    COMMANDS["subnets " + verb] = "sudo " + verb
for verb in "create contribute withdraw finalize refund dissolve".split():
    COMMANDS["crowd " + verb] = "tx " + verb + "-crowdloan"
REMOVED = {group + " " + verb for group, verbs in {
    "view": "dashboard", "liquidity": "add list modify remove",
    "deriv": "quote positions market open topup close", "sudo": "senate proposals senate-vote",
    "wallet": "announce-coldkey-swap",
}.items() for verb in verbs.split()}
COMMANDS = {k: "btcli " + v for k, v in COMMANDS.items()}
COMMANDS["crowd update"] = "Review the crowdloan update intents under btcli tx. Check the field to update."
RESULT = {"extrinsic_fee": "Use ExtrinsicResult.fee.",
          "extrinsic_receipt": "Use .block_hash, .extrinsic_id, .events or .explorer_url.",
          "raise_error": "For raise_error=True call result.raise_for_failure() instead.",
          "mev_protection": "Use mev_shield on execute."}
BALANCE = {"BalanceUnitMismatchError": "Use bt.UnitMismatchError.",
           "BalanceTypeError": "Use TypeError.",
           "Balance.from_tao": "Use Balance.from_tao(amount) for TAO or Balance.from_alpha(amount, netuid=...) for alpha."}
ADVICE = {19: FLAGS, 20: COMMANDS, 21: dict.fromkeys(REMOVED, "Removed. No equivalent."),
          22: RESULT, 23: BALANCE, 24: {"tao": "If this is alpha, .tao raises. Use .amount for native units."},
          25: {"requires-python": "Review Python support. The v11 SDK supports 3.10 through 3.14."},
          26: {"bittensor constraints": "Reconcile incompatible bittensor requirements before upgrading."}}
REASONS = {19: "Legacy btcli flag", 20: "Changed btcli command", 21: "Removed btcli command",
           22: "Transaction result or option changed", 23: "Balance API changed",
           24: "Review possible alpha balance", 25: "Python constraint outside SDK support",
           26: "Conflicting bittensor constraints across files"}


def command_hits(source, emit):
    """Track shell, PowerShell and cmd continuations without evaluating their arguments."""
    parts = []
    for line_no, raw in enumerate(source.splitlines() + [""], 1):
        line = raw.split("#", 1)[0].rstrip()
        continued = line.endswith(("\\", "^")) or (line.endswith(chr(96)) and line.count(chr(96)) % 2 == 1)
        parts.append((line_no, line[:-1] if continued else line))
        if continued:
            continue
        text = "\n".join(value for _, value in parts)
        first = parts[0][0]
        parts.clear()
        for segment in re.finditer(r"[^;&|]+", text):
            cmd = re.search(r"(?<![\w.-])btcli(?:\.exe)?\s+", segment[0])
            if not cmd:
                continue
            body = segment[0][cmd.end():]
            offset = segment.start() + cmd.start()
            start = first + text.count("\n", 0, offset)
            tokens = body.split()
            key = " ".join(tokens[:2]).strip(chr(96) + "\"'")
            if key == "root show" and "--hotkey" in tokens:
                key += " --hotkey"
            if key in COMMANDS or key in REMOVED:
                emit(21 if key in REMOVED else 20, key, start)
            for m in re.finditer(r"(?<!\S)--[\w.-]+", body):
                flag = m[0]
                if flag == "--hotkey" and key.startswith(("root ", "stake ", "tx ")):
                    continue  # Transaction arguments can still select a destination hotkey.
                if flag in FLAGS:
                    emit(19, flag, first + text.count("\n", 0, segment.start() + cmd.end() + m.start()))
