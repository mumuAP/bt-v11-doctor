"""Synthetic read-only application example. Supply an initialized async SDK client."""


async def observe(client, address):
    return await client.balances.get(address)
