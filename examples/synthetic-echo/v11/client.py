import bittensor as bt
import httpx


async def send(route, origin, signer, receiver, payload):
    # Use a trusted HTTPS origin. Rebuild and sign again on every application retry.
    async with httpx.AsyncClient(base_url=origin, follow_redirects=False) as client:
        request = client.build_request("POST", route, json=payload)
        request.headers.update(bt.http_auth.sign(
            signer, method=request.method, body=request.content,
            path=request.url.raw_path.decode("ascii"), receiver_ss58=receiver,
        ))
        response = await client.send(request)
        response.raise_for_status()
        return response.json()


async def forward_0(origin, signer, receiver, model):
    return await send("/forward/0", origin, signer, receiver, model.model_dump(mode="json"))
