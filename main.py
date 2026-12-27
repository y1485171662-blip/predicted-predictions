#!/usr/bin/env python3
"""predicted-predictions-week-01 entrypoint (Python 3.13 stdlib only).

Dry-run by default: prints the planned orders, sends nothing.
Live requires PREDICTED_LIVE=1, PREDICTED_API_KEY (env only, never
committed) and PREDICTED_COMMIT8 (real submitted commit, not 00000000).
Every order is tagged mf1.<commit8>.<n>. Asset-class purity is a hard
check: any planned order outside the allowed class aborts the run.
Entrypoint contract: copies PREDICTED.json to /output/PREDICTED.json
when present (grader sandbox), falling back to ./output/ locally.
Plan override: PREDICTED_PLAN_JSON = JSON list of order dicts with
symbol/side/qty and optional type/limit_price/time_in_force.
"""
import json, os, shutil, sys, urllib.request

API_BASE = os.environ.get("PREDICTED_API_BASE", "https://api.predicted.gg/v1")
ASSET_CLASS = "prediction"

COMMIT8 = os.environ.get("PREDICTED_COMMIT8", "00000000")[:8]
DEFAULT_PLAN = [
    {"symbol": "CLARITY_ACT_SIGNED_INTO_LAW_IN_2026_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "CUBAN_REGIME_FALLS_IN_2026_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "HOUTHIS_CAPTURE_TAIZ_CITY_BY_DECEMBER_31_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "PUTIN_OUT_BEFORE_2027_346_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "TRUMP_OUT_AS_PRESIDENT_BEFORE_2027_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "US_STRIKE_ON_CUBA_BY_DECEMBER_31_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "WILL_BITCOIN_DIP_TO_35000_BY_DECEMBER_31_E4B4F639_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "WILL_JESUS_CHRIST_RETURN_BEFORE_2027_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "WILL_THE_IRANIAN_REGIME_FALL_BY_THE_END_OF_2026_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "WILL_THE_US_INVADE_IRAN_BEFORE_2027_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"},
    {"symbol": "XI_JINPING_OUT_BEFORE_2027_NO.POLYMARKET", "side": "buy", "qty": "515", "type": "limit", "limit_price": "0.985", "time_in_force": "gtc"}
]


def copy_predicted_json():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
    if not os.path.exists(src):
        print("PREDICTED.json not present yet (agent not bound); skipping copy")
        return False
    for dest_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.copyfile(src, os.path.join(dest_dir, "PREDICTED.json"))
            print(f"copied PREDICTED.json -> {dest_dir}/PREDICTED.json")
            return True
        except OSError as exc:
            print(f"cannot write {dest_dir}: {exc}", file=sys.stderr)
    return False


def validate(order):
    sym = order["symbol"]
    if not sym.endswith(".POLYMARKET") or ("_YES." not in sym and "_NO." not in sym):
        raise ValueError(f"out of class: {sym}")
    if float(order["qty"]) < 5:
        raise ValueError("below min_qty 5")
    if float(order["qty"]) > 10000:
        raise ValueError(f"qty {order['qty']} above max_qty 10000 (fat-finger guard)")
    if order["side"] not in ("buy", "sell"):
        raise ValueError(f"bad side {order['side']}")
    if float(order["qty"]) <= 0:
        raise ValueError(f"bad qty {order['qty']}")
    if order.get("type") == "limit":
        px = float(order["limit_price"])
        if not 0.0 < px < 1.0:
            raise ValueError(f"binary limit_price out of (0,1): {px}")


def build_orders():
    raw = os.environ.get("PREDICTED_PLAN_JSON", "")
    plan = json.loads(raw) if raw else DEFAULT_PLAN
    if not plan:
        raise ValueError("empty plan: refusing to build zero orders")
    orders = []
    for i, p in enumerate(plan):
        o = {"client_order_id": f"mf1.{COMMIT8}.{i + 1}",
             "symbol": p["symbol"], "asset_class": ASSET_CLASS,
             "side": p["side"], "qty": str(p["qty"]),
             "type": p.get("type", "market"),
             "time_in_force": p.get("time_in_force", "gtc")}
        if o["type"] == "limit":
            o["limit_price"] = str(p["limit_price"])
        validate(o)
        orders.append(o)
    return orders


def place_order(order, api_key):
    req = urllib.request.Request(
        f"{API_BASE}/orders", data=json.dumps(order).encode(),
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json",
                 "User-Agent": "xiaoyu-predicted-client/1.0"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def main():
    copy_predicted_json()
    orders = build_orders()
    live = os.environ.get("PREDICTED_LIVE") == "1"
    print(f"orders={len(orders)} live={live} asset_class={ASSET_CLASS}")
    worst = sum(float(o["qty"]) * float(o.get("limit_price", 1)) for o in orders)
    print(f"max_cost_at_limit={worst:.2f} (cap check before live)")
    for o in orders:
        print(" ", json.dumps(o))
    if not live:
        print("dry-run: no orders sent (set PREDICTED_LIVE=1 to trade)")
        return 0
    api_key = os.environ.get("PREDICTED_API_KEY", "")
    if not api_key:
        print("refusing live: PREDICTED_API_KEY not set", file=sys.stderr); return 1
    if COMMIT8 == "00000000":
        print("refusing live: PREDICTED_COMMIT8 is placeholder", file=sys.stderr); return 1
    for o in orders:
        print(place_order(o, api_key))
    return 0


if __name__ == "__main__":
    sys.exit(main())
