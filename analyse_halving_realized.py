"""Analyze realized price and the 200-week average across halving cycles.

Everything is computed from the cached Coin Metrics series so the two averages
are measured on the same daily price. The 200-week average is recomputed here
rather than reused from the app, because the app's series comes from a different
price source (blockchain.info daily averages) and mixing the two would compare
two different markets.

Cycle tops are stated explicitly rather than derived as "the highest price in the
halving window". That shortcut is wrong for the 2020 halving: the window spans
2021's all-time high AND the higher high of March 2024, so taking the maximum
picks the later one and the entire 2022 bear market disappears from the trough.
The tops below are the recognised cycle highs, and each trough is measured from
its own top.
"""

from __future__ import annotations

import json
import statistics
from datetime import date
from pathlib import Path

DATA = Path(r"C:\Users\papo\btc-200wma\data\coinmetrics_btc_daily.json")
OUT = Path(r"C:\Users\papo\btc-200wma\data\analysis.json")

WINDOW = 1400  # 200 weeks

HALVINGS = [
    ("H1 2012", date(2012, 11, 28), 210_000),
    ("H2 2016", date(2016, 7, 9), 420_000),
    ("H3 2020", date(2020, 5, 11), 630_000),
    ("H4 2024", date(2024, 4, 20), 840_000),
]

TOPS = [
    ("C1", date(2013, 12, 4)),
    ("C2", date(2017, 12, 16)),
    ("C3", date(2021, 11, 9)),
    ("C4", date(2025, 10, 6)),
]


def main() -> int:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    for r in rows:
        r["d"] = date.fromisoformat(r["date"])

    prices = [r["price"] for r in rows]
    for i, r in enumerate(rows):
        r["wma200"] = (
            sum(prices[i + 1 - WINDOW : i + 1]) / WINDOW if i + 1 >= WINDOW else None
        )

    last = rows[-1]
    by_date = {r["date"]: r for r in rows}
    nearest = lambda d: by_date.get(d.isoformat()) or min(rows, key=lambda r: abs((r["d"] - d).days))

    out: dict = {
        "meta": {
            "source": "Coin Metrics community API",
            "note_realized": "realized price = (market cap / MVRV) / circulating supply",
            "range": [rows[0]["date"], last["date"]],
            "days": len(rows),
            "first_wma200": next(r["date"] for r in rows if r["wma200"]),
            "latest": {
                "date": last["date"],
                "price": last["price"],
                "realized_price": last["realized_price"],
                "wma200": round(last["wma200"], 2),
                "mvrv": last["mvrv"],
            },
        }
    }

    with_realized = [r for r in rows if r["realized_price"] > 0]
    below_realized = [r for r in with_realized if r["price"] < r["realized_price"]]
    out["below_realized"] = {
        "days_below": len(below_realized),
        "share_pct": round(len(below_realized) / len(with_realized) * 100, 2),
        "total_days": len(with_realized),
    }

    runs, start, prev = [], None, None
    for r in with_realized:
        is_below = r["price"] < r["realized_price"]
        if is_below and start is None:
            start = r
        elif not is_below and start is not None:
            runs.append({"from": start["date"], "to": prev["date"],
                         "days": (prev["d"] - start["d"]).days + 1})
            start = None
        prev = r
    if start is not None:
        runs.append({"from": start["date"], "to": prev["date"],
                     "days": (prev["d"] - start["d"]).days + 1, "open": True})
    runs.sort(key=lambda r: -r["days"])
    out["below_realized_runs"] = runs[:6]

    with_wma = [r for r in rows if r["wma200"]]
    below_wma = [r for r in with_wma if r["price"] < r["wma200"]]
    out["below_wma200"] = {
        "days_below": len(below_wma),
        "share_pct": round(len(below_wma) / len(with_wma) * 100, 2),
        "total_days": len(with_wma),
    }

    mvrv_rows = [r for r in rows if r["d"] >= date(2012, 1, 1)]
    mvrv_values = sorted(r["mvrv"] for r in mvrv_rows)
    out["mvrv"] = {
        "window": "2012-01-01 onward",
        "min": round(mvrv_values[0], 3),
        "min_date": next(r["date"] for r in mvrv_rows if r["mvrv"] == mvrv_values[0]),
        "median": round(statistics.median(mvrv_values), 3),
        "max": round(mvrv_values[-1], 3),
        "max_date": next(r["date"] for r in mvrv_rows if r["mvrv"] == mvrv_values[-1]),
        "current": last["mvrv"],
    }

    # 2024 produced no cycle low, but its lowest close belongs in the table so the
    # absence is visible rather than merely asserted.
    y2024 = [r for r in rows if r["date"].startswith("2024")]
    if y2024:
        jan_low = min(y2024, key=lambda r: r["price"])
        out["year_2024"] = {
            "low_date": jan_low["date"],
            "low_price": jan_low["price"],
            "low_vs_wma200_pct": round((jan_low["price"] / jan_low["wma200"] - 1) * 100, 1)
                if jan_low["wma200"] else None,
            "low_vs_realized_pct": round((jan_low["price"] / jan_low["realized_price"] - 1) * 100, 1),
            "low_mvrv": round(jan_low["mvrv"], 3),
            "days_below_wma": len([r for r in y2024 if r["wma200"] and r["price"] < r["wma200"]]),
            "high_date": max(y2024, key=lambda r: r["price"])["date"],
            "high_price": max(y2024, key=lambda r: r["price"])["price"],
        }

    cycles = []
    for i, (label, top_date) in enumerate(TOPS):
        top = nearest(top_date)
        next_top = TOPS[i + 1][1] if i + 1 < len(TOPS) else None
        span_end = next_top if next_top else last["d"]
        after = [r for r in rows if top["d"] < r["d"] <= span_end]
        low = min(after, key=lambda r: r["price"]) if after else None

        cycle = {
            "label": label,
            "top_date": top["date"],
            "top_price": top["price"],
            "top_mvrv": round(top["mvrv"], 3),
            "top_wma200": round(top["wma200"], 2) if top["wma200"] else None,
            "top_multiple_over_wma": round(top["price"] / top["wma200"], 2) if top["wma200"] else None,
            "top_over_realized": round(top["price"] / top["realized_price"], 2),
        }
        if low:
            cycle.update({
                "low_date": low["date"],
                "low_price": low["price"],
                "low_mvrv": round(low["mvrv"], 3),
                "low_wma200": round(low["wma200"], 2) if low["wma200"] else None,
                "drawdown_pct": round((low["price"] / top["price"] - 1) * 100, 1),
                "days_top_to_low": (low["d"] - top["d"]).days,
                "low_vs_wma200_pct": round((low["price"] / low["wma200"] - 1) * 100, 1) if low["wma200"] else None,
                "low_vs_realized_pct": round((low["price"] / low["realized_price"] - 1) * 100, 1),
                "below_realized_pct_of_bear": round(
                    len([r for r in after if r["price"] < r["realized_price"]]) / len(after) * 100, 1
                ) if after else None,
            })
        cycles.append(cycle)
    out["cycles"] = cycles

    halving_rows = []
    for i, (name, hdate, block) in enumerate(HALVINGS):
        row = nearest(hdate)
        nxt = HALVINGS[i + 1][1] if i + 1 < len(HALVINGS) else last["d"]
        window = [r for r in rows if row["d"] <= r["d"] < nxt]
        high = max(window, key=lambda r: r["price"])

        halving_rows.append({
            "name": name,
            "date": row["date"],
            "block": block,
            "price": row["price"],
            "realized_price": row["realized_price"],
            "mvrv": round(row["mvrv"], 3),
            "wma200": round(row["wma200"], 2) if row["wma200"] else None,
            "price_vs_realized_pct": round((row["price"] / row["realized_price"] - 1) * 100, 1),
            "price_vs_wma200_pct": round((row["price"] / row["wma200"] - 1) * 100, 1) if row["wma200"] else None,
            "cycle_high_date": high["date"],
            "cycle_high_price": high["price"],
            "days_to_high": (high["d"] - row["d"]).days,
            "gain_to_high_pct": round((high["price"] / row["price"] - 1) * 100, 1),
            "still_running": nxt == last["d"],
        })
    out["halvings"] = halving_rows

    top4 = nearest(date(2025, 10, 6))
    out["current"] = {
        "date": last["date"],
        "price": last["price"],
        "realized_price": last["realized_price"],
        "wma200": round(last["wma200"], 2),
        "mvrv": round(last["mvrv"], 3),
        "vs_realized_pct": round((last["price"] / last["realized_price"] - 1) * 100, 1),
        "vs_wma200_pct": round((last["price"] / last["wma200"] - 1) * 100, 1),
        "days_since_top": (last["d"] - top4["d"]).days,
        "drawdown_from_top_pct": round((last["price"] / top4["price"] - 1) * 100, 1),
    }

    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"wrote {OUT}\n")
    for key in ("cycles", "halvings", "current", "below_realized", "below_wma200", "mvrv"):
        print(f"=== {key} ===")
        print(json.dumps(out[key], indent=2))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
