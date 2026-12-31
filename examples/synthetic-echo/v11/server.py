import bittensor as bt
from fastapi import Depends, FastAPI, HTTPException, Request

# Replace with trusted server configuration in each worker before accepting traffic.
RECEIVER = None
TRUSTED_SCHEMES = {}
ALLOWED_HOTKEYS = set()
app = FastAPI()


@app.on_event("startup")
def startup():
    if not RECEIVER or not TRUSTED_SCHEMES:
        raise RuntimeError("Configure the receiver and trusted sender registry")
    bt.http_auth.configure_verifier(RECEIVER, trusted_sender_schemes=TRUSTED_SCHEMES)


async def require_caller(request: Request):
    raw = await request.body()
    target = request.scope["raw_path"]
    query = request.scope["query_string"]
    if query:
        target += b"?" + query
    try:
        caller = bt.http_auth.verify(
            request.headers, raw, method=request.method,
            path=target.decode("ascii"), self_hotkey_ss58=RECEIVER,
        )
    except bt.http_auth.AuthError:
        raise HTTPException(401, "Invalid signed request") from None
    if caller.hotkey_ss58 not in ALLOWED_HOTKEYS:
        raise HTTPException(403, "Not authorized")
    return caller



import models

@app.post("/forward/0")
async def forward_0(request: Request, caller=Depends(require_caller)):
    payload = models.EchoModel.model_validate_json(await request.body())
    return {"text": payload.text.strip()}
