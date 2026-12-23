"""NT-DAT-001: bounded, unauthenticated USD-M market data transport probe."""
import asyncio
import json
import time
from decimal import Decimal
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from websockets.asyncio.client import connect
from websockets.exceptions import InvalidStatus

BASE = "https://fapi.binance.com"
WS = "wss://fstream.binance.com/market/ws/btcusdt@aggTrade"
SYMBOL = "BTCUSDT"
SAMPLES = 5


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive_decimal(value):
    result = Decimal(value)
    require(result.is_finite() and result > 0, "non-positive or non-finite decimal")
    return result


def validate_trade(event):
    require(event["e"] == "aggTrade" and event["s"] == SYMBOL, "wrong stream")
    require(event.get("st", 1) == 1, "not USD-M")
    for key in ("a", "E", "T"):
        require(type(event[key]) is int and event[key] > 0, "invalid " + key)
    positive_decimal(event["p"])
    positive_decimal(event["q"])
    require(type(event["m"]) is bool, "invalid market maker flag")
    return event["a"]


def get(path):
    started = time.monotonic()
    with urlopen(Request(BASE + path, method="GET"), timeout=10) as response:
        payload = json.load(response)
        return payload, {
            "status": response.status,
            "elapsed_ms": round((time.monotonic() - started) * 1000, 3),
            "weight_1m": response.headers.get("X-MBX-USED-WEIGHT-1M"),
        }


async def stream():
    started = time.monotonic()
    ids = set()
    async with asyncio.timeout(25):
        async with connect(WS, open_timeout=10, close_timeout=2, proxy=None) as ws:
            connected_ms = round((time.monotonic() - started) * 1000, 3)
            first_ms = None
            while len(ids) < SAMPLES:
                event = json.loads(await ws.recv())
                trade_id = validate_trade(event)
                if first_ms is None:
                    first_ms = round((time.monotonic() - started) * 1000, 3)
                ids.add(trade_id)
    return {"unique_trades": len(ids), "connect_ms": connected_ms,
            "first_event_ms": first_ms}


def failure(exc):
    status = (exc.code if isinstance(exc, HTTPError)
              else exc.response.status_code if isinstance(exc, InvalidStatus) else None)
    if status == 451:
        kind = "REGION_RESTRICTED"
    elif status in (418, 429):
        kind = "RATE_LIMITED"
    elif status == 403:
        kind = "ACCESS_DENIED"
    else:
        kind = "FAILED"
    return {"status": kind, "http_status": status, "error_type": type(exc).__name__}


def main():
    result = {"task": "NT-DAT-001", "market": "USD-M", "symbol": SYMBOL,
              "credentials": False, "orders": False}
    try:
        payload, timing = get("/fapi/v1/time")
        require(type(payload["serverTime"]) is int and payload["serverTime"] > 0,
                "invalid server timestamp")
        ticker, ticker_timing = get("/fapi/v1/ticker/price?symbol=BTCUSDT")
        require(ticker["symbol"] == SYMBOL, "wrong ticker symbol")
        positive_decimal(ticker["price"])
        result["rest"] = {"status": "PASS", "server_time": timing, "ticker": ticker_timing}
    except Exception as exc:
        result["rest"] = failure(exc)
    # Respect access denial: never try alternate hosts, routes or proxies.
    if result["rest"]["status"] in {"REGION_RESTRICTED", "RATE_LIMITED", "ACCESS_DENIED"}:
        result["websocket"] = {"status": "SKIPPED_ACCESS_RESTRICTION"}
    else:
        try:
            result["websocket"] = {"status": "PASS", **asyncio.run(stream())}
        except Exception as exc:
            result["websocket"] = failure(exc)
    passed = all(result[name]["status"] == "PASS" for name in ("rest", "websocket"))
    result["outcome"] = "PASS" if passed else "NOT_VERIFIED"
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
