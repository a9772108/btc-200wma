"""Realized price trajectory: peak, current, and distance from historical lows."""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(r"C:\Users\papo\btc-200wma\data\coinmetrics_btc_daily.json")


def main() -> int:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    rows = [r for r in rows if r["realized_price"] > 0]
    last = rows[-1]

    peak = max(rows, key=lambda r: r["realized_price"])
    print(f"realized price peak : {peak['date']}  ${peak['realized_price']:,.0f}")
    print(f"realized price now  : {last['date']}  ${last['realized_price']:,.0f}")
    print(f"  drawdown from peak: {(last['realized_price'] / peak['realized_price'] - 1) * 100:.1f}%")
    print()

    # What price would be needed to reach historical MVRV lows?
    lows = [("C1 2015", 0.564), ("C2 2018", 0.690), ("C3 2022", 0.754)]
    print("price required to match each historical MVRV low:")
    for label, mvrv in lows:
        target = last["realized_price"] * mvrv
        print(f"  {label}  MVRV {mvrv:.3f}  ->  ${target:,.0f}  ({(target / last['price'] - 1) * 100:+.1f}% from today)")
    print()

    # Same for multiples of the 200-week average, historically.
    print(f"current MVRV        : {last['mvrv']:.3f}")
    print(f"current price       : ${last['price']:,.0f}")
    print()

    # Realized price slope over the last 90 / 365 days
    for days in (30, 90, 365):
        prior = rows[-1 - days] if len(rows) > days else None
        if prior:
            change = (last["realized_price"] / prior["realized_price"] - 1) * 100
            print(f"realized price change over {days:3d}d: {change:+.2f}%")

    print()
    # Ratio of price to realized price through the current drawdown
    print("current cycle: price / realized")
    for d in ("2025-10-06", "2026-01-15", "2026-07-15", "2026-12-03"):
        row = next((r for r in rows if r["date"] == d), None)
        if row:
            print(f"  {d}  price ${row['price']:>10,.0f}  realized ${row['realized_price']:>10,.0f}"
                  f"  ratio {row['price'] / row['realized_price']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
