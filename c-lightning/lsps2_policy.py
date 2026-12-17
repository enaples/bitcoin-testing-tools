#!/usr/bin/env -S uv run --quiet --script
# /// script
# # coincurve (via pyln-proto) has no wheels past CPython 3.14
# requires-python = ">=3.10,<3.15"
# dependencies = ["pyln-client"]
# ///

import math
from datetime import datetime, timedelta, timezone
from pyln.client import Plugin

plugin = Plugin()

# Tunable policy parameters (in sats)
MIN_CHANNEL_SATS = 20_000          # Must be >= CLN's min-capacity-sat
COMMIT_FEE_BUFFER_SATS = 10_000    # Headroom for commitment tx, anchors, and HTLC fees
EXTRA_INBOUND_SATS = 0             # Optional extra inbound liquidity left for the client
DEFAULT_VAR_CAPACITY_SATS = 100_000  # Fallback if payment_size_msat is omitted (no-MPP mode)
MAX_CHANNEL_SATS = 1_000_000       # Hard cap per JIT channel

# States that do not count as an existing active/pending channel
CLOSED_OR_CLOSING_STATES = {
    "CHANNELD_SHUTTING_DOWN",
    "CLOSINGD_SIGEXCHANGE",
    "CLOSINGD_COMPLETE",
    "AWAITING_UNILATERAL",
    "FUNDING_SPEND_SEEN",
    "ONCHAIN",
    "CLOSED",
}


def parse_msat(value) -> int:
    if isinstance(value, int):
        return value
    s = str(value).strip()
    if s.endswith("msat"):
        s = s[:-4]
    return int(s)


def calc_opening_fee_msat(payment_msat: int, params: dict) -> int:
    min_fee = parse_msat(params["min_fee_msat"])
    proportional = int(params["proportional"])
    prop_fee = (payment_msat * proportional + 999_999) // 1_000_000
    return max(min_fee, prop_fee)


def extract_peer_id(request, kwargs: dict) -> str | None:
    """Finds the requesting peer's node ID from kwargs or raw JSON-RPC params."""
    sources = [kwargs]
    if isinstance(request.params, dict):
        sources.append(request.params)

    for src in sources:
        for key in ("peer_id", "client_id", "node_id", "init_peer_id", "id"):
            val = src.get(key)
            if isinstance(val, str) and val:
                return val
    return None


@plugin.method("lsps2-policy-getpolicy")
def lsps2_policy_getpolicy(request, token=None, **kwargs):
    """Returns an opening fee menu priced to cover on-chain costs."""
    now = datetime.now(timezone.utc)
    valid_until = (
        (now + timedelta(hours=1))
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )

    return {
        "policy_opening_fee_params_menu": [
            {
                "min_fee_msat": "2500000",
                "proportional": 10000,
                "valid_until": valid_until,
                "min_lifetime": 2016,
                "max_client_to_self_delay": 2016,
                "min_payment_size_msat": "50000000",
                "max_payment_size_msat": "100000000",
            },
        ]
    }


@plugin.method("lsps2-policy-buy")
def lsps2_policy_buy(request, opening_fee_params, payment_size_msat=None, **kwargs):
    """Rejects peers with an existing channel; otherwise computes JIT capacity.

    The pinned cln-lsps-service sends only opening_fee_params and
    payment_size_msat, so the existing-channel check runs only if a future
    service version also sends the peer id.
    """
    peer_id = extract_peer_id(request, kwargs)
    if not peer_id:
        plugin.log(
            "lsps2-policy-buy: no peer id from lsps-plugin, skipping existing-channel check",
            level="debug",
        )
    else:
        existing_channels = [
            ch
            for ch in plugin.rpc.listpeerchannels(id=peer_id).get("channels", [])
            if ch.get("state") not in CLOSED_OR_CLOSING_STATES
        ]
        if existing_channels:
            raise ValueError(f"peer {peer_id} already has an active or pending channel")

    if payment_size_msat is None:
        capacity_sats = DEFAULT_VAR_CAPACITY_SATS
    else:
        payment_msat = parse_msat(payment_size_msat)
        fee_msat = calc_opening_fee_msat(payment_msat, opening_fee_params)
        if fee_msat >= payment_msat:
            raise ValueError("opening fee exceeds payment_size_msat")

        forwarded_sats = math.ceil((payment_msat - fee_msat) / 1000)
        needed_sats = math.ceil((forwarded_sats + COMMIT_FEE_BUFFER_SATS) / 0.99)
        capacity_sats = max(MIN_CHANNEL_SATS, needed_sats + EXTRA_INBOUND_SATS)

    if capacity_sats > MAX_CHANNEL_SATS:
        raise ValueError(f"requested capacity {capacity_sats} sats exceeds policy max")

    funds = plugin.rpc.listfunds()
    confirmed_sats = sum(
        parse_msat(o["amount_msat"]) // 1000
        for o in funds.get("outputs", [])
        if o.get("status") == "confirmed" and not o.get("reserved", False)
    )
    if confirmed_sats < capacity_sats + 5_000:
        raise ValueError("insufficient confirmed on-chain funds for JIT channel")

    return {"channel_capacity_msat": str(capacity_sats * 1000)}


plugin.run()