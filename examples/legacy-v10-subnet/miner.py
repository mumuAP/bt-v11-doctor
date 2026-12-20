"""Static migration fixture. Scan this file without importing it."""
import bittensor as bt
from bittensor.utils.weight_utils import process_weights_for_netuid
from bittensor.core.types import ExtrinsicResponse


class Request(bt.Synapse):
    pass


def legacy(parser, address):
    bt.Wallet.add_args(parser)
    config = bt.Config(parser)
    sub = bt.Subtensor(config=config, mock=True)
    bt.logging.info("starting")
    mg = sub.metagraph(netuid=1)
    mg.sync()
    stake = mg.S
    weights = mg.W
    mg.save()
    mg.load()
    balance = sub.get_balance(address)
    sub.get_all_subnets_info()
    return balance, stake, weights


def retired_symbols():
    return (bt.Axon, bt.Dendrite, bt.StreamingSynapse, bt.SubnetsAPI, bt.Tensor,
            bt.AsyncSubtensor, bt.MockSubtensor, bt.Keypair)


def retired_mutations(sub, wallet):
    # References only. This fixture never sends a transaction.
    return sub.add_stake, sub.set_weights
