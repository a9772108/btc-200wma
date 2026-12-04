"""Fetch realized-price components from Coin Metrics and cache them locally.

Realized price is not published directly on the free tier, but MVRV is, and
MVRV = market cap / realized cap. So realized price follows exactly:

    realized_cap   = CapMrktCurUSD / CapMVRVCur
    realized_price = realized_cap / SplyCur

That is an identity, not an approximation. Everything is cached to disk so the
analysis can be re-run without hammering the API.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

CACHE = Path(r"C:\Users\papo\btc-200wma\data")
OUT = CACHE / "coinmetrics_btc_daily.json"
BASE = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
METRICS = "CapMrktCurUSD,CapMVRVCur,SplyCur,PriceUSD"


def fetch_page(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "btc-200wma-analysis/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode())


def main() -> int:
    CACHE.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    url = (
        f"{BASE}?assets=btc&metrics={METRICS}&frequency=1d"
        f"&page_size=10000&start_time=2010-01-01"
    )
    page = 0

    while url and page < 20:
        page += 1
        try:
            payload = fetch_page(url)
        except urllib.error.HTTPError as exc:
            print(f"page {page} failed {exc.code}: {exc.read().decode(errors='replace')[:300]}", file=sys.stderr)
            return 1

        for item in payload.get("data", []):
            rows.append(item)

        url = payload.get("next_page_url", "")
        print(f"  page {page}: {len(rows)} rows so far", flush=True)

    if not rows:
        print("no data returned", file=sys.stderr)
        return 1

    records = []
    skipped = 0
    for item in rows:
        try:
            mcap = float(item["CapMrktCurUSD"])
            mvrv = float(item["CapMVRVCur"])
            sply = float(item["SplyCur"])
            price = float(item["PriceUSD"])
        except (KeyError, TypeError, ValueError):
            skipped += 1
            continue

        if mvrv <= 0 or sply <= 0:
            skipped += 1
            continue

        realized_cap = mcap / mvrv
        records.append({
            "date": item["time"][:10],
            "price": round(price, 2),
            "market_cap": round(mcap, 2),
            "mvrv": round(mvrv, 6),
            "supply": round(sply, 8),
            "realized_cap": round(realized_cap, 2),
            "realized_price": round(realized_cap / sply, 2),
        })

    records.sort(key=lambda r: r["date"])
    OUT.write_text(json.dumps(records, indent=0), encoding="utf-8")

    print(f"\nwrote {OUT}")
    print(f"  records : {len(records)}")
    print(f"  skipped : {skipped}")
    print(f"  range   : {records[0]['date']} to {records[-1]['date']}")
    print(f"  size    : {OUT.stat().st_size / 1024:.0f} KB")

    latest = records[-1]
    print("\nlatest row:")
    print(f"  {latest['date']}  price={latest['price']:,.0f}  "
          f"realized={latest['realized_price']:,.0f}  mvrv={latest['mvrv']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
