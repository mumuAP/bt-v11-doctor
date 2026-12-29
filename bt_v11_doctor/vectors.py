"""Closed btauth/1 conformance fixtures. Never use this module to accept traffic.

Public inputs from https://www.bittensor.com/docs/guides/signed-requests
The arithmetic below checks one published Ed25519 vector (RFC 8032 section 5.1.7).
No wallet, key generation, general-purpose verifier or persistent nonce store.
"""
import hashlib
import re

SR = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
ED = "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu"
RECEIVER = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"
NONCE = 1752076800000000000
BODY = b'{"prompt": "hello"}'
TARGET = "/generate?stream=false"
DIGEST = "341c57448e531310fbbe83f44cea2a5e838bd9e8a6b82b269f01d0dbbc23c3cc"
SIGNATURE = ("0x1a6b631988bf1f7ea093ab9d5acf61f05c316d0b0e428b24b487b75a5f6ee0e1"
             "a56a26918fdf871b6cf09437e6588023a4ce423cf622621b2a7feee17612f704")
HEADERS = {"X-Bittensor-Version": "1", "X-Bittensor-Hotkey": ED,
           "X-Bittensor-Receiver": RECEIVER, "X-Bittensor-Nonce": str(NONCE),
           "X-Bittensor-Crypto": "ed25519", "X-Bittensor-Signature": SIGNATURE}


def payload(scheme, sender, nonce, body=BODY, target=TARGET):
    return "\n".join(("btauth/1", scheme, "POST", target, hashlib.sha256(body).hexdigest(),
                      str(nonce), sender, RECEIVER)).encode("utf-8")


def ed_fixture(message, signature):
    """Verify the public Alice signature only. Affine coordinates favor readability."""
    if signature != bytes.fromhex(SIGNATURE[2:]):
        return False
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    address = 0
    for char in ED:
        address = address * 58 + alphabet.index(char)
    raw = address.to_bytes(35, "big")
    if hashlib.blake2b(b"SS58PRE" + raw[:-2]).digest()[:2] != raw[-2:]:
        return False
    public = raw[1:-2]
    p = 2**255 - 19
    d = -121665 * pow(121666, -1, p) % p

    def point(encoded):
        bits = int.from_bytes(encoded, "little")
        y = bits % (1 << 255)
        square = (y*y - 1) * pow(1 + d*y*y, -1, p) % p
        x = pow(square, (p+3)//8, p)
        if x*x % p != square:
            x = x * pow(2, (p-1)//4, p) % p
        if x*x % p != square:
            raise ValueError("Invalid fixture point")
        return (x if x % 2 == bits >> 255 else p-x), y

    def add(left, right):
        x, y = left
        u, v = right
        product = d*x*y*u*v % p
        return ((x*v + u*y) * pow(1+product, -1, p) % p,
                (y*v + x*u) * pow(1-product, -1, p) % p)

    def multiply(base, scalar):
        result = (0, 1)
        while scalar:
            if scalar & 1:
                result = add(result, base)
            base = add(base, base)
            scalar >>= 1
        return result

    base = point(bytes.fromhex("58" + "66"*31))
    challenge = hashlib.sha512(signature[:32] + public + message).digest()
    return multiply(base, int.from_bytes(signature[32:], "little")) == add(
        point(signature[:32]), multiply(point(public), int.from_bytes(challenge, "little")))


def check(headers, *, body=BODY, target=TARGET, now=NONCE):
    """Strict canonical wire format for the bound Ed25519 test case."""
    fields = {key.lower(): value for key, value in headers.items()}
    if len(fields) != len(headers):
        return "shape"
    def get(name):
        return fields.get("x-bittensor-" + name, "")

    if get("version") != "1" or not get("hotkey") or not re.fullmatch("[0-9]{1,20}", get("nonce")):
        return "shape"
    if get("hotkey") != ED or get("crypto") != "ed25519":
        return "scheme"
    if get("receiver") != RECEIVER:
        return "receiver"
    if not re.fullmatch("0x[0-9a-f]{128}", get("signature")):
        return "shape"
    nonce = int(get("nonce"))
    if not -2_000_000_000 <= now - nonce <= 10_000_000_000:
        return "stale"
    message = payload("ed25519", ED, nonce, body, target)
    return "valid" if ed_fixture(message, bytes.fromhex(get("signature")[2:])) else "signature"


def run():
    expected = f"btauth/1\nsr25519\nPOST\n/generate?stream=false\n{DIGEST}\n{NONCE}\n{SR}\n{RECEIVER}"
    results = {"sr25519 canonical payload": payload("sr25519", SR, NONCE) == expected.encode()}
    for label, field, value, reason in [
        ("published Ed25519 signature", "Version", "1", "valid"),
        ("wrong version", "Version", "2", "shape"),
        ("receiver substitution", "Receiver", SR, "receiver"),
        ("tampered nonce", "Nonce", str(NONCE + 1), "signature"),
        ("injected crypto header", "Crypto", "sr25519", "scheme"),
        ("broken hex", "Signature", "0xzz", "shape"),
        ("changed signature", "Signature", SIGNATURE[:-1] + "5", "signature"),
    ]:
        results[label] = check({**HEADERS, "X-Bittensor-" + field: value}) == reason
    for field in HEADERS:
        headers = HEADERS.copy()
        del headers[field]
        results["missing " + field] = check(headers) != "valid"
    results["body mutation"] = check(HEADERS, body=BODY + b" ") == "signature"
    results["changed query"] = check(HEADERS, target="/generate") == "signature"
    results["expired"] = check(HEADERS, now=NONCE + 10_000_000_001) == "stale"
    results["future"] = check(HEADERS, now=NONCE - 2_000_000_001) == "stale"
    return results
