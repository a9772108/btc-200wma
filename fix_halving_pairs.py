"""Pair each halving with the cycle top that followed it.

The naive version takes the highest price inside a halving window, but the 2020
window runs to April 2024 and therefore contains both the November 2021 all-time
high and the March 2024 recovery high. Taking the maximum attributes the wrong
peak to the cycle. Each halving is mapped to its own recognised top instead.
"""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(r"C:\Users\papo\btc-200wma\data\coinmetrics_btc_daily.json")
OUT = Path(r"C:\Users\papo\btc-200wma\data\analysis.json")

PAIRS = [
    ("H1 2012", "2012-11-28", 210_000, "2013-12-04"),
    ("H2 2016", "2016-07-09", 420_000, "2017-12-16"),
    ("H3 2020", "2020-05-11", 630_000, "2021-11-09"),
    ("H4 2024", "2024-04-20", 840_000, "2025-10-06"),
]


def main() -> int:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    by_date = {r["date"]: r for r in rows}
    last = rows[-1]

    prices = [r["price"] for r in rows]
    for i, r in enumerate(rows):
        r["wma200"] = sum(prices[i + 1 - 1400 : i + 1]) / 1400 if i + 1 >= 1400 else None

    table = []
    for name, hdate, block, top_date in PAIRS:
        h = by_date.get(hdate) or min(rows, key=lambda r: abs(r["date"] > hdate))
        t = by_date.get(top_date) or min(rows, key=lambda r: abs(r["date"] > top_date))

        table.append({
            "name": name,
            "halving_date": h["date"],
            "block": block,
            "price": h["price"],
            "realized": h["realized_price"],
            "mvrv": round(h["mvrv"], 3),
            "wma200": round(h["wma200"], 2) if h["wma200"] else None,
            "vs_realized_pct": round((h["price"] / h["realized_price"] - 1) * 100, 1),
            "vs_wma200_pct": round((h["price"] / h["wma200"] - 1) * 100, 1) if h["wma200"] else None,
            "top_date": t["date"],
            "top_price": t["price"],
            "days_to_top": (__import__("datetime").date.fromisoformat(t["date"])
                            - __import__("datetime").date.fromisoformat(h["date"])).days,
            "gain_pct": round((t["price"] / h["price"] - 1) * 100, 1),
            "top_mvrv": round(t["mvrv"], 3),
            "top_over_wma": round(t["price"] / t["wma200"], 2) if t["wma200"] else None,
        })

    analysis = json.loads(OUT.read_text(encoding="utf-8"))
    analysis["halvings"] = table
    OUT.write_text(json.dumps(analysis, indent=2), encoding="utf-8")

    print(json.dumps(table, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
