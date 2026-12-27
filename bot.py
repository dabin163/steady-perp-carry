"""Steady Perp Carry: low-gross trend-filtered long basket of crypto perps.

Scoring is annualized MPPM(gamma=10) over daily splits, which punishes
variance steeply and only pays above cash. So gross exposure stays near
20% of equity, concentrated in BTC/ETH, each leg scaled by a 20-day
trend filter (full weight above the 20-day mean, half below it, using
CoinGecko daily closes). Run once a day; it rebalances any leg that has
drifted more than 0.2% of equity from target. Every race order is tagged
mf1.<commit8>.<n> with a counter persisted outside the repository.

Env: CT_API_KEY, RACE_COMMIT8, STATE_FILE (counter path).
"""
import json
import os
import time
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
# symbol -> (coingecko id, target fraction of equity at full trend weight)
LEGS = {
    "BTC-PERP.HYPERLIQUID": ("bitcoin", 0.12),
    "ETH-PERP.HYPERLIQUID": ("ethereum", 0.06),
    "SOL-PERP.HYPERLIQUID": ("solana", 0.03),
    "HYPE-PERP.HYPERLIQUID": ("hyperliquid", 0.015),
    "XRP-PERP.HYPERLIQUID": ("ripple", 0.01),
    "NEAR-PERP.HYPERLIQUID": ("near", 0.01),
    "ZEC-PERP.HYPERLIQUID": ("zcash", 0.01),
}
DRIFT = 0.002  # rebalance when a leg is >0.2% of equity from target


def call(method, path, body=None):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + os.environ["CT_API_KEY"],
        },
        method=method,
    )
    # A POST retry is safe: client_order_id is the idempotency key and
    # the counter is persisted before the order is sent.
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def trend_weight(coin_id):
    """1.0 when price is above its 20-day mean, else 0.5 (0.75 on error)."""
    try:
        url = (
            f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
            "?vs_currency=usd&days=30&interval=daily"
        )
        with urllib.request.urlopen(url, timeout=20) as resp:
            prices = [p[1] for p in json.load(resp)["prices"]]
        mean20 = sum(prices[-20:]) / 20
        return 1.0 if prices[-1] >= mean20 else 0.5
    except Exception as exc:  # keep trading at reduced size without the feed
        print(f"trend feed failed for {coin_id}: {exc}")
        return 0.75


def next_counter():
    path = os.environ.get("STATE_FILE", os.path.expanduser("~/.steady-perp-state.json"))
    state = {"n": 0}
    if os.path.exists(path):
        with open(path) as f:
            state = json.load(f)
    state["n"] += 1
    with open(path, "w") as f:
        json.dump(state, f)
    return state["n"]


def main():
    commit8 = os.environ["RACE_COMMIT8"]
    equity = float(call("GET", "/v1/account")["equity"])
    positions = {
        p["symbol"]: float(p.get("market_value") or p.get("cost_basis") or 0)
        for p in call("GET", "/v1/positions")["items"]
    }
    print(f"equity {equity:.2f}")
    for symbol, (coin_id, target_frac) in LEGS.items():
        target = equity * target_frac * trend_weight(coin_id)
        current = positions.get(symbol, 0.0)
        delta = target - current
        print(f"{symbol}: current {current:.2f} target {target:.2f}")
        if abs(delta) < DRIFT * equity:
            continue
        order = {
            "client_order_id": f"mf1.{commit8}.{next_counter()}",
            "symbol": symbol,
            "asset_class": "crypto",
            "side": "buy" if delta > 0 else "sell",
            "type": "market",
            "time_in_force": "day",
            "notional": f"{abs(delta):.2f}",
        }
        result = call("POST", "/v1/orders", order)
        print("  ->", result["order"]["status"], result["order"].get("filled_qty"))


if __name__ == "__main__":
    main()
