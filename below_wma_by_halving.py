"""Time spent below the 200-week average, measured inside each halving cycle.

Two questions are worth separating, and conflating them is how this metric
usually goes wrong:

  * Within each four-year halving window, how many days did price close below
    the 200-week average, and what share of that window is that?
  * Of all the time price has EVER spent below the average, how is that time
    distributed across the halving windows?

The first answers "how much of each cycle is spent underwater". The second
answers "when does the cheap period actually fall". They are different numbers.

The average needs 1,400 days of history, so the 2012 halving window has no
average for its first ~1,120 days. Those days are counted as unavailable, not
as "above", which is what a naive comparison would do.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

DATA = Path(r"C:\Users\papo\btc-200wma\data\coinmetrics_btc_daily.json")
OUT = Path(r"C:\Users\papo\btc-200wma\data\halving_below_wma.json")

WINDOW = 1400

# Each halving window ends at the next halving; the last one is open.
HALVINGS = [
    ("H1 2012", date(2012, 11, 28), date(2016, 7, 9)),
    ("H2 2016", date(2016, 7, 9), date(2020, 5, 11)),
    ("H3 2020", date(2020, 5, 11), date(2024, 4, 20)),
    ("H4 2024", date(2024, 4, 20), None),
]


def runs_of(mask: list[bool], dates: list[str]) -> list[dict]:
    """Contiguous True stretches, as date ranges with day counts."""
    out: list[dict] = []
    start = None
    for i, flag in enumerate(mask):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            out.append({
                "from": dates[start],
                "to": dates[i - 1],
                "days": i - start,
            })
            start = None
    if start is not None:
        out.append({"from": dates[start], "to": dates[-1], "days": len(mask) - start, "open": True})
    return out


def main() -> int:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    for r in rows:
        r["d"] = date.fromisoformat(r["date"])

    prices = [r["price"] for r in rows]
    for i, r in enumerate(rows):
        r["wma200"] = sum(prices[i + 1 - WINDOW : i + 1]) / WINDOW if i + 1 >= WINDOW else None

    last_date = rows[-1]["d"]

    out: dict = {"halvings": [], "overall": {}, "all_runs": []}

    # ---- per halving window ------------------------------------------------
    for name, start, end in HALVINGS:
        window = [r for r in rows if r["d"] >= start and (end is None or r["d"] < end)]
        if not window:
            continue

        available = [r for r in window if r["wma200"] is not None]
        below = [r for r in available if r["price"] < r["wma200"]]

        dates = [r["date"] for r in available]
        mask = [r["price"] < r["wma200"] for r in available]
        runs = runs_of(mask, dates)
        runs.sort(key=lambda x: -x["days"])

        entry = {
            "name": name,
            "from": window[0]["date"],
            "to": window[-1]["date"],
            "window_days": len(window),
            "days_with_average": len(available),
            "days_unavailable": len(window) - len(available),
            "days_below": len(below),
            "share_of_window_pct": round(len(below) / len(window) * 100, 2),
            "share_of_available_pct": round(len(below) / len(available) * 100, 2) if available else None,
            "num_runs": len(runs),
            "longest_runs": runs[:3],
            "open": end is None,
        }

        if below:
            entry["lowest_price"] = min(below, key=lambda r: r["price"])["price"]
            entry["lowest_date"] = min(below, key=lambda r: r["price"])["date"]
            entry["deepest_vs_wma_pct"] = round(
                min((r["price"] / r["wma200"] - 1) * 100 for r in available), 2
            )

        out["halvings"].append(entry)

    # ---- overall ------------------------------------------------------------
    available = [r for r in rows if r["wma200"] is not None]
    below = [r for r in available if r["price"] < r["wma200"]]
    out["overall"] = {
        "first_average": available[0]["date"],
        "last": available[-1]["date"],
        "days_with_average": len(available),
        "days_below": len(below),
        "share_pct": round(len(below) / len(available) * 100, 2),
    }

    # ---- every run of consecutive days below, longest first ----------------
    dates = [r["date"] for r in available]
    mask = [r["price"] < r["wma200"] for r in available]
    all_runs = runs_of(mask, dates)
    all_runs.sort(key=lambda x: -x["days"])

    # Attach which halving window each run falls in, by its start date.
    for run in all_runs:
        rd = date.fromisoformat(run["from"])
        for name, hstart, hend in HALVINGS:
            if rd >= hstart and (hend is None or rd < hend):
                run["cycle"] = name
                break
        else:
            run["cycle"] = "pre-2012"

    out["all_runs"] = all_runs[:12]

    # ---- share of below-average time by cycle ------------------------------
    by_cycle: dict[str, int] = {}
    for run in all_runs:
        by_cycle[run["cycle"]] = by_cycle.get(run["cycle"], 0) + run["days"]
    out["below_days_by_cycle"] = by_cycle

    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"wrote {OUT}\n")
    print("=== per halving window ===")
    for h in out["halvings"]:
        avail = h["share_of_available_pct"]
        print(
            f"{h['name']}  {h['from']} to {h['to']}\n"
            f"   window {h['window_days']}d | avg available {h['days_with_average']}d "
            f"({h['days_unavailable']}d unavailable)\n"
            f"   below {h['days_below']}d = {h['share_of_window_pct']}% of window"
            + (f", {avail}% of available" if avail is not None else "")
            + f" | {h['num_runs']} separate stretches"
            + (f" | deepest {h['deepest_vs_wma_pct']}%" if 'deepest_vs_wma_pct' in h else "")
        )
        for r in h["longest_runs"]:
            print(f"      {r['days']:>4}d  {r['from']} -> {r['to']}")
        print()

    print("=== overall ===")
    print(f"  since {out['overall']['first_average']}: "
          f"{out['overall']['days_below']:,} of {out['overall']['days_with_average']:,} days "
          f"= {out['overall']['share_pct']}%")
    print()
    print("=== below-average days attributed to each cycle (from run start) ===")
    for k, v in out["below_days_by_cycle"].items():
        print(f"  {k}: {v:,} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
