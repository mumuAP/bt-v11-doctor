"""Legacy read-only sample. Do not submit transactions."""
import bittensor as bt


def observe(address, netuid):
    sub = bt.Subtensor()
    mg = sub.metagraph(netuid)
    return {
        "balance": sub.get_balance(address),
        "block": sub.get_current_block(),
        "stake": mg.S,
        "uids": mg.uids.tolist(),
        "count": mg.n,
        "info": sub.get_subnet_info(netuid),
        "weights_limit": sub.min_allowed_weights(netuid=netuid),
    }
