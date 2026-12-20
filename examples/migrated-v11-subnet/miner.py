"""Read-only v11 sample. No wallet or transactions."""
import logging

import bittensor as bt


async def observe(netuid: int):
    async with bt.Subtensor() as client:
        graph = await client.subnets.metagraph(netuid)
        weights = await client.weights.weights(netuid=netuid)
        logging.getLogger(__name__).info("Read subnet %d", netuid)
        return [neuron.total_stake for neuron in graph], weights
