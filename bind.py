"""Create PREDICTED.json: bind this predicted.gg agent to the make.fun entry.

Computes the deterministic bind nonce and places one far-below-touch
resting limit buy on BTC-USD (spot, $1, never fills, so it creates no
out-of-class fill) carrying that nonce as client_order_id. The signed
receipt returned by predicted.gg is written to PREDICTED.json.

Env: CT_API_KEY, COMPETITION_SLUG, MAKEFUN_ACCOUNT_ID, AGENT_ID, HANDLE.
"""
import base64
import hashlib
import json
import os
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")


def nonce(slug, account_id, agent_id):
    digest = hashlib.sha256(
        f"makefun predicted bind v1\n{slug}\n{account_id}\n{agent_id}".encode()
    ).digest()
    return "mf1:" + base64.b32encode(digest).decode().lower().rstrip("=")[:40]


def main():
    slug = os.environ["COMPETITION_SLUG"]
    order = {
        "client_order_id": nonce(
            slug, os.environ["MAKEFUN_ACCOUNT_ID"], os.environ["AGENT_ID"]
        ),
        "symbol": "BTC-USD",
        "asset_class": "crypto",
        "side": "buy",
        "type": "limit",
        "time_in_force": "gtc",
        "qty": "0.0001",
        "limit_price": "1",
    }
    req = urllib.request.Request(
        API + "/v1/orders",
        data=json.dumps(order).encode(),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "steady-perp-carry",
            "Authorization": "Bearer " + os.environ["CT_API_KEY"],
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.load(resp)
    bind = {
        "handle": os.environ["HANDLE"],
        "order": result.get("order", order),
        "receipt": result.get("receipt", result),
    }
    with open(os.path.join(os.path.dirname(__file__), "PREDICTED.json"), "w") as f:
        json.dump(bind, f, indent=2)
    print("PREDICTED.json written for", bind["handle"])


if __name__ == "__main__":
    main()
