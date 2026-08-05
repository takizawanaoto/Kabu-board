"""Yahoo Finance's unofficial chart endpoint as a Japanese-stock data source.

There is no official free API for finance.yahoo.co.jp, so this talks to the
same undocumented v8 chart endpoint that libraries like yfinance use. It can
change or start requiring auth without notice - callers must treat failures
as routine, not exceptional.
"""

import requests
from concurrent.futures import ThreadPoolExecutor

HOSTS = [
    "https://query1.finance.yahoo.com",
    "https://query2.finance.yahoo.com",
]
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
}
TIMEOUT = 8
QUOTE_PATH = "/v7/finance/quote"

_session = requests.Session()
_session.headers.update(HEADERS)

RANGE_MAP = {
    "1d": ("1d", "5m"),
    "1w": ("5d", "15m"),
    "1m": ("3mo", "1d"),
}


class YahooError(Exception):
    pass


def _fetch_chart_raw(symbol, range_, interval):
    last_err = None
    for host in HOSTS:
        url = f"{host}/v8/finance/chart/{symbol}"
        params = {"range": range_, "interval": interval, "includePrePost": "false"}
        try:
            resp = _session.get(url, params=params, timeout=TIMEOUT)
            resp.raise_for_status()
            payload = resp.json()
            result = payload.get("chart", {}).get("result")
            if not result:
                err = payload.get("chart", {}).get("error")
                raise YahooError(str(err) if err else "empty result")
            return result[0]
        except Exception as exc:  # noqa: BLE001 - any failure just tries next host
            last_err = exc
            continue
    raise YahooError(str(last_err))


def _clean(values):
    return [v for v in (values or []) if v is not None]


def _build_snapshot(symbol):
    chart = _fetch_chart_raw(symbol, "1d", "5m")
    if chart is None:
        raise YahooError("chart data missing for %s" % symbol)

    meta = chart.get("meta", {})
    quote = chart.get("indicators", {}).get("quote", [{}])[0]
    closes = _clean(quote.get("close"))

    current = meta.get("regularMarketPrice")
    if current is None and closes:
        current = closes[-1]

    day_open = meta.get("regularMarketOpen")
    if day_open is None:
        day_open = meta.get("previousClose") or current

    day_high = meta.get("regularMarketDayHigh")
    if day_high is None and closes:
        day_high = max(closes)

    day_low = meta.get("regularMarketDayLow")
    if day_low is None and closes:
        day_low = min(closes)

    volume = meta.get("regularMarketVolume")
    if volume is None:
        volume = 0

    return {
        "current": current,
        "open": day_open,
        "high": day_high,
        "low": day_low,
        "volume": volume,
        "updatedAt": meta.get("regularMarketTime"),
        "series": closes,
    }


def get_series(symbol, range_key):
    """Returns a line series (1d/1w) or daily OHLC bars (1m/'日足')."""
    range_, interval = RANGE_MAP[range_key]
    result = _fetch_chart_raw(symbol, range_, interval)
    quote = result["indicators"]["quote"][0]
    closes = quote.get("close") or []

    if range_key == "1m":
        opens = quote.get("open") or []
        highs = quote.get("high") or []
        lows = quote.get("low") or []
        bars = []
        for o, h, l, c in zip(opens, highs, lows, closes):
            if None in (o, h, l, c):
                continue
            bars.append({"open": o, "high": h, "low": l, "close": c})
        return {"type": "bars", "data": bars}

    return {"type": "line", "data": _clean(closes)}


def get_snapshot(symbol):
    return {"ok": True, **_build_snapshot(symbol)}


def get_snapshots(symbols):
    out = {}
    if not symbols:
        return out

    with ThreadPoolExecutor(max_workers=min(8, len(symbols))) as pool:
        futures = {pool.submit(_build_snapshot, sym): sym for sym in symbols}
        for fut, sym in futures.items():
            try:
                out[sym] = {"ok": True, **fut.result()}
            except Exception as exc:  # noqa: BLE001
                out[sym] = {"ok": False, "error": str(exc)}
    return out
