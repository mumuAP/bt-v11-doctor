"""Synthetic v10 pattern fixture for static analysis only."""
import bittensor as bt


class Echo(bt.Synapse):
    text: str


def blacklist(caller, allowed):
    return caller not in allowed


def forward(request: Echo):
    bt.logging.info("handling echo")
    return request.text.strip()


def observe(sub, address):
    return sub.get_balance(address)
