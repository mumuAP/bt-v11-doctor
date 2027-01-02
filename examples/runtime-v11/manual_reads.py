"""Hand-migrated read-only sample for comparison with the doctor's rewrite."""
import bittensor as bt


def observe(address, netuid):
    sub = bt.Subtensor()
    mg = sub.subnets.metagraph(netuid)
    return {
        "balance": sub.balances.get(address),
        "block": sub.block,
        "stake": [__bt_neuron.total_stake.amount for __bt_neuron in mg],
        "uids": [__bt_neuron.uid for __bt_neuron in mg],
        "count": mg.num_uids,
        "info": sub.subnets.info(netuid),
        "weights_limit": sub.hyperparameters.min_allowed_weights(netuid=netuid),
    }
