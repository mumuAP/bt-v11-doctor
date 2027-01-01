"""Evidence-backed rules shared by the CLI and MCP."""
DOC = "https://www.bittensor.com/docs/migration"
from . import sdk
from .legacy import ADVICE, ENV, REASONS, env_key
PACKAGES = ("bittensor-cli", "bittensor-wallet")
ORDER = ("Uninstall bittensor-cli and bittensor-wallet BEFORE installing bittensor>=11. "
         "Removing the CLI afterwards deletes btcli. Repair with pip install "
         "--force-reinstall --no-deps 'bittensor>=11'.")
NETWORK = ["Axon", "Dendrite", "Synapse", "StreamingSynapse", "SubnetsAPI", "Tensor"]
SYMBOLS = {**{name: i for i, name in enumerate(NETWORK, 1)},
           "AsyncSubtensor": 7, "get_async_subtensor": 7, "MockSubtensor": 8,
           "weight_utils": 9, "Config": 10, "config": 10, "add_args": 10,
           "logging": 11, "Metagraph": 12, "AxonInfo": 12, "TerminalInfo": 3, "ExtrinsicResponse": 13, "Keypair": 15, "Keyfile": 15, "BalanceUnitMismatchError": 23, "BalanceTypeError": 23}
MG = {"S": "[n.total_stake.amount for n in mg]", "I": "[n.incentive for n in mg]",
      "D": "[n.dividends for n in mg]", "C": "[n.consensus for n in mg]",
      "axons": "[n.axon for n in mg]", "W": "sub.weights.weights(netuid=...)",
      "B": "sub.weights.bonds(netuid=...)", "sync": "sub.subnets.metagraph(netuid, block=...)",
      "save": "Persist mg.raw explicitly.", "load": "Read your own persisted mg.raw snapshot.",
      "Metagraph": "sub.subnets.metagraph(netuid)",
      # Legacy spellings seen in public subnet migrations to SDK 11 (added in 0.5.0).
      "bt.metagraph": "sub.subnets.metagraph(netuid=...)",
      "axon_info": "n.axon (an 'ip:port' string or None); n.hotkey holds the hotkey",
      "dividends": "[n.dividends for n in mg]",
      "pool": "mg.price and mg.moving_price (tau per alpha)",
      "has_hotkey": "mg.by_hotkey(hotkey_ss58) is not None",
      "block.item": "int(mg.block)",
      # Legacy metagraph arrays and names seen in further public SDK 11 migrations (added in 0.6.0).
      "n": "mg.num_uids (or len(mg))",
      "incentive": "[n.incentive for n in mg]",
      "consensus": "[n.consensus for n in mg]",
      "emission": "[n.emission.amount for n in mg]",
      "total_stake": "[n.total_stake.amount for n in mg]",
      "stake": "[n.total_stake.amount for n in mg]",
      "alpha_stake": "[n.alpha_stake.amount for n in mg]",
      "tao_stake": "[n.tao_stake.amount for n in mg]",
      "validator_trust": "[n.trust for n in mg] (check the field you need)",
      "trust": "[n.trust for n in mg]",
      "ranks": "[n.rank for n in mg]",
      "active": "[n.active for n in mg]",
      "block_at_registration": "[n.block_at_registration for n in mg]",
      "identities": "[n.identity for n in mg]",
      "hparams": "mg.raw or the sub.subnets hyperparameter reads",
      "AxonInfo": "Use neuron.axon ('ip:port' or None) or keep your own endpoint record."}

# Catalog read name, spelling in the migration guide.
READS = {
    "get_balance": ("balance", "balances.get"), "get_balances": ("balances", "balances.get_many"),
    "get_stake": ("stake", "staking.get"), "get_stake_for_coldkey": ("stake_for_coldkey", "staking.stake_for_coldkey"),
    "all_subnets": ("subnets", "subnets.all"), "get_subnets": ("subnets", "subnets.all"),
    "get_all_subnets_info": ("subnets", "subnets.all"), "get_all_subnets_netuid": ("subnets", "subnets.all"),
    "get_total_subnets": ("subnets", "subnets.all"), "subnet": ("subnet", "subnets.info"),
    "get_subnet_info": ("subnet", "subnets.info"), "metagraph": ("metagraph", "subnets.metagraph"),
    "get_metagraph": ("metagraph", "subnets.metagraph"), "neurons": ("neurons", "neurons.all"),
    "neurons_lite": ("neurons", "neurons.all"), "get_uid_for_hotkey_on_subnet": ("uid", "neurons.uid"),
    "is_hotkey_registered": ("uid", "neurons.uid"), "get_subnet_price": ("alpha_price", "prices.alpha_price"),
    "get_subnet_prices": ("alpha_prices", "prices.alpha_prices"),
    "get_block_hash": ("block_info", "block_info"), "get_block_info": ("block_info", "block_info"),
    "get_timestamp": ("timestamp", "timestamp"), "get_current_block": ("", "block"),
}
for namespace, names in {
    "subnets": "subnet_hyperparameters subnet_registration_cost mechanism_count mechanism_emission_split commit_reveal_enabled",
    "neurons": "netuids_for_hotkey hotkey_owner owned_hotkeys",
    "delegation": "delegates delegated delegate_take children parents",
    "identity": "commitment", "weights": "weights bonds timelocked_weight_commits",
    "hyperparameters": "difficulty immunity_period min_allowed_weights max_weight_limit weights_rate_limit",
    "epochs": "blocks_since_last_step blocks_until_next_epoch next_epoch_start_block",
}.items():
    for name in names.split():
        for prefix in ("", "get_"):
            READS[prefix + name] = (name, namespace + "." + name)

WRITES = {name: "".join(p.title() for p in name.split("_")) for name in (
    "add_stake remove_stake set_weights transfer serve_axon register_subnet root_register "
    "burned_register swap_stake move_stake transfer_stake set_auto_stake unstake_all "
    "commit_weights reveal_weights set_identity set_subnet_identity set_children "
    "start_call lock_stake move_lock set_take add_proxy remove_proxy").split()}
WRITES.update(unstake="RemoveStake", register="BurnedRegister",
              add_stake_multiple="Batch", unstake_multiple="Batch")

GUIDANCE = {
    7: ("Separate async client removed", "async with bt.Subtensor() as client: ..."),
    8: ("Mock backend removed", "Use a Docker localnet or simnet for integration tests."),
    9: ("Legacy weight preprocessing removed", "Pass float weights directly to bt.SetWeights."),
    10: ("SDK argument parsing removed", "Own argparse in the application and pass explicit constructor arguments."),
    11: ("SDK logger removed", "Import logging and use logging.getLogger(__name__). Review custom levels and handlers."),
    12: ("Metagraph is a snapshot", "sub.subnets.metagraph(netuid)"),
    13: ("Transaction result changed", "Use ExtrinsicResult and inspect result.error.code and result.error.remediation on failure."),
    14: ("Flat client API removed", "Use typed reads or plan an intent."),
    15: ("No top-level Keypair export", "Obtain the appropriate keypair from bittensor.wallet.Wallet."),
    16: ("Environment variable renamed", "Use the v11 variable."),
    17: ("CLI and wallet are bundled", ORDER),
    18: ("Dependency excludes v11", "Review constraints, use bittensor>=11 and regenerate the lockfile."),
}
for i, (name, action) in enumerate(zip(NETWORK, (
        "Host an HTTP service.", "Use an HTTP client.", "Define request and response schemas.",
        "Stream via SSE or WebSockets.", "Own the HTTP endpoints.", "Use framework serialization.")), 1):
    GUIDANCE[i] = (name + " removed", action + " For HTTP use bt.http_auth.sign and "
                   "bt.http_auth.verify. Advertise the service with bt.ServeAxon.")


READS.update({
    old: (path.split(".")[-1], path) for old, path in {
        "get_existential_deposit": "balances.existential_deposit",
        "get_stake_info_for_coldkey": "staking.stake_for_coldkey",
        "get_stake_info_for_coldkeys": "staking.stake_for_coldkeys",
        "get_staking_hotkeys": "staking.staking_hotkeys", "get_auto_stakes": "staking.auto_stake_all",
        "get_subnet_burn_cost": "subnets.subnet_registration_cost", "recycle": "subnets.burn",
        "get_subnet_reveal_period_epochs": "hyperparameters.reveal_period",
        "blocks_since_last_update": "epochs.blocks_since_last_update",
        "get_delegate_by_hotkey": "delegation.delegate", "is_hotkey_delegate": "delegation.is_delegate",
        "get_children_pending": "delegation.pending_children", "query_identity": "identity.identity",
        "get_all_commitments": "subnets.commitments", "get_commitment_metadata": "identity.commitment",
        "get_revealed_commitment": "identity.revealed_commitment",
        "get_mev_shield_next_key": "chain.mev_shield_next_key", "tx_rate_limit": "chain.tx_rate_limit",
    }.items()
})
WRITES.update(set_delegate_take="SetTake", set_perpetual_lock="SetPerpetualLock",
              remove_proxies="RemoveProxies", create_pure_proxy="CreatePureProxy", kill_pure_proxy="KillPureProxy")
GRAPH_FIELDS = {"uids": "uid", "R": "rank", "T": "trust", "E": "emission",
                "active": "active", "validator_permit": "validator_permit", "last_update": "last_update"}
REMOVED = {"set_commitment": 32, "compose_call": 33, "sign_and_send_extrinsic": 33,
           **dict.fromkeys(("add_liquidity", "remove_liquidity", "modify_liquidity",
                            "get_root_claim_type", "set_root_claim_type"), 36)}
ADVICE.update({
    32: {"set_commitment": "Review bt.calls.Commitments.set_commitment and client.submit_call manually.",
        "commit": "Review the v11 commitment intent and client.plan/execute manually."},
    33: dict.fromkeys(("compose_call", "sign_and_send_extrinsic"),
                      "Review the typed pallet call and signer policy before using client.submit_call."),
    34: {"bittensor.core": "Import public v11 SDK types directly. Review retired extrinsics manually.",
        "bittensor.utils": "bittensor.utils was removed. Import public v11 SDK types directly and review helpers manually.",
        "bittensor.extras": "bittensor.extras was removed. Import public v11 SDK types directly and review helpers manually."},
    35: {k: f"[n.{v} for n in mg]" for k, v in GRAPH_FIELDS.items()},
    36: {k: "Remove this legacy operation and review current runtime semantics." for k,v in REMOVED.items() if v == 36},
})
REASONS.update({32: "Commitment write moved", 33: "Legacy call pipeline removed",
                34: "Legacy internal import", 35: "Snapshot exposes per-neuron fields",
                36: "Operation retired on chain"})

AUTH_DOC = "https://www.bittensor.com/docs/guides/signed-requests"
AUTH = {
    27: ("X-Bittensor-Crypto", "Request controls the trusted scheme",
         "Remove the header-derived expected_crypto_type. Pin the sender scheme in server-owned configuration."),
    28: ("expected_crypto_type", "No trusted verifier configuration found",
         "Set expected_crypto_type from trusted configuration or call bt.http_auth.configure_verifier for this receiver in each worker."),
    29: ("miner route", "No local verifier found on a possible miner route",
         "Verify raw body bytes and the encoded request target via bt.http_auth.verify before parsing. Check external dependencies manually."),
    30: ("caller.hotkey_ss58", "No caller authorization decision found",
         "Check the verified caller.hotkey_ss58 against an allowlist or a trusted stake policy before doing work."),
    31: ("credential literal", "Possible embedded credential",
         "Remove the literal, rotate any exposed credential and use a secret manager."),
}
for number, (symbol, reason, replacement) in AUTH.items():
    ADVICE[number] = {symbol: replacement}
    REASONS[number] = reason


def advice(number, symbol, index):
    if number in ADVICE:
        reason, replacement = REASONS[number], ADVICE[number][symbol]
    else:
        reason, replacement = GUIDANCE[number]
    if symbol == "Keyfile":
        reason = "No top-level Keyfile export"
        replacement = "Use bittensor.keyfiles.Keyfile. Keypairs come from the wallet."
    check = {"status": "guide-only"}
    target = ""
    if number <= 6 or number == 9:
        target = "ServeAxon" if number <= 6 else "SetWeights"
    if number == 12:
        replacement = MG[symbol]
    if number == 13:
        check = {"status": "reference", "error_codes": len(index["codes"]),
                 "chain_errors": len(index["chain_errors"])}
    if number == 14 and symbol in WRITES:
        target = WRITES[symbol]
        replacement = (f"intent = bt.{target}(...). Inspect client.plan(intent, wallet) "
                       "and review units and limits before client.execute(intent, wallet).")
        if symbol in ("add_stake", "unstake", "transfer"):
            replacement += " Preserve limit or transfer-all semantics with the corresponding variant."
    if target:
        check = {"expected": "bt." + target,
                 "status": "verified" if "bt." + target in index["intents"].values() else "missing"}
    read = READS.get(symbol) if number == 14 else None
    if number == 12 and symbol in ("W", "B", "sync", "Metagraph"):
        read = READS[{"W": "weights", "B": "bonds"}.get(symbol, "metagraph")]
    if read:
        name, path = read
        expected = "sub." + path
        if number == 14:
            replacement = expected + ("(...)" if name else "")
        if name:
            actual = index["reads"].get(name)
            state = ("missing" if actual is None else "name-only" if not actual else
                     "verified" if actual == expected else "review")
            check = {"status": state, "read": name, "expected": expected, "catalog": actual}
    if number == 16:
        reason = "Legacy environment variable"
        replacement = ENV[env_key(symbol)]
    if number == 14 and symbol == "chain_endpoint":
        replacement = "sub.endpoint (v11 Subtensor has no chain_endpoint)"
    if number == 12 and symbol == "AxonInfo":
        reason = "AxonInfo removed"
        replacement = "Use neuron.axon ('ip:port' or None) or keep your own endpoint record."
    if number == 3 and symbol == "TerminalInfo":
        reason = "TerminalInfo removed with Synapse"
        replacement = "Define your own request metadata in the HTTP schema."
    if number == 14 and symbol == "substrate":
        replacement = "sub.query(bt.storage.Pallet.Item, [params]) or the matching typed read"
    if number == 14 and symbol == "get_total_subnets":
        replacement = "len(sub.subnets.all())"
    if number == 14 and symbol == "get_all_subnets_netuid":
        replacement = "[item.netuid for item in sub.subnets.all()]"
    if number == 14 and symbol in ("neurons", "neurons_lite"):
        replacement = f"sub.neurons.all(netuid, lite={symbol == 'neurons_lite'})"
    path = check.get("expected", "")
    if read and "." not in read[1]:
        path = "bt.Client." + read[1]
    if not path:
        path = {7: "bt.Subtensor", 13: "bittensor.result.ExtrinsicResult",
                15: "bittensor.keyfiles.Keyfile" if symbol == "Keyfile" else "bittensor.wallet.Wallet",
                27: "bt.http_auth.verify", 28: "bt.http_auth.configure_verifier",
                29: "bt.http_auth.verify", 30: "bt.http_auth.verify"}.get(number, "")
        if number == 12 and replacement.startswith("[n."):
            path = "bittensor.metagraph.MetagraphNeuron." + replacement.split()[0][3:]
        if number == 22 and symbol == "extrinsic_fee":
            path = "bittensor.result.ExtrinsicResult.fee"
    if number == 35:
        path = "bittensor.metagraph.MetagraphNeuron." + GRAPH_FIELDS[symbol]
    if number in (32, 33):
        path = "bt.Client.submit_call"
    if number == 22:
        path = {"extrinsic_receipt": "bt.ExtrinsicResult.events",
                "raise_error": "bt.ExtrinsicResult.raise_for_failure",
                "mev_protection": "bt.Client.execute"}.get(symbol, path)
    if number == 23:
        path = {"Balance.from_tao": "bt.Balance.from_alpha",
                "BalanceUnitMismatchError": "bt.UnitMismatchError"}.get(symbol, path)
    if number == 24:
        path = "bt.Balance.amount"
    sdk.annotate(check, path)
    return dict(id=f"BTV11-{number:03}", severity="warning" if number in (11, 16, 19, 20, 24, 25, 29, 30) else "error",
                symbol=symbol, reason=reason, replacement=replacement, docs=("https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html"
                if number == 31 else AUTH_DOC if number in AUTH else DOC), check=check)


def lookup(query, index):
    raw = query.strip().removeprefix("btcli ").split("(")[0].split("=")[0]
    if raw in ("bt.http_auth.verify", "bittensor.http_auth.verify", "configure_verifier"):
        return advice(28, AUTH[28][0], index)
    if env_key(raw):
        return advice(16, env_key(raw), index)
    for number, mapping in ADVICE.items():
        for candidate in (raw, raw.removeprefix("bt."), raw.split(".")[-1]):
            if candidate in mapping:
                return advice(number, candidate, index)
    key = query.strip().split("(")[0].split(".")[-1].replace("_wallet", "-wallet")
    for table, number in ((SYMBOLS, None), (MG, 12), (READS, 14), (WRITES, 14),
                          (ENV, 16), (PACKAGES, 17), (["bittensor"], 18), (["mock=True"], 8)):
        if key in table:
            return advice(number or SYMBOLS[key], key, index)
    for name in ("codes", "chain_errors"):
        if key in index[name]:
            return {"error": key, "catalog": name, "docs": "https://www.bittensor.com/docs/errors"}
    return {"status": "unknown", "docs": DOC}
