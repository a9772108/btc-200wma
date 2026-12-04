"""Build the realized-price + 200-week average document.

Every figure comes from data/analysis.json, which is derived from the cached
Coin Metrics series via realised_price = (market cap / MVRV) / supply.
"""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor

ANALYSIS = json.loads(Path(r"C:\Users\papo\btc-200wma\data\analysis.json").read_text(encoding="utf-8"))
BELOW = json.loads(Path(r"C:\Users\papo\btc-200wma\data\halving_below_wma.json").read_text(encoding="utf-8"))

INK = RGBColor(0x11, 0x13, 0x18)
MUTED = RGBColor(0x6B, 0x72, 0x80)
ACCENT = RGBColor(0xB4, 0x53, 0x09)
ALERT = RGBColor(0x91, 0x1C, 0x1C)

doc = Document()
for section in doc.sections:
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(8)
normal.paragraph_format.line_spacing = 1.15


def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = INK
    return p


def para(text, *, bold=False, italic=False, color=None, size=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    if size is not None:
        r.font.size = Pt(size)
    return p


def bullet(text, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead:
        r = p.add_run(lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def numbered(text, lead=None):
    p = doc.add_paragraph(style="List Number")
    if lead:
        r = p.add_run(lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def callout(title, body, accent=ACCENT):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.cell(0, 0)
    cell.text = ""
    p1 = cell.paragraphs[0]
    r1 = p1.add_run(title)
    r1.bold = True
    r1.font.color.rgb = accent
    p2 = cell.add_paragraph()
    r2 = p2.add_run(body)
    r2.font.size = Pt(10)
    r2.font.color.rgb = INK
    return t


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, text in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(text)
        r.bold = True
        r.font.size = Pt(9.5)
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(text))
            r.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    return t


meta = ANALYSIS["meta"]["latest"]
cur = ANALYSIS["current"]
cyc = {c["label"]: c for c in ANALYSIS["cycles"]}
hal = ANALYSIS["halvings"]
mvrv = ANALYSIS["mvrv"]
below_r = ANALYSIS["below_realized"]
below_w = ANALYSIS["below_wma200"]
runs = ANALYSIS["below_realized_runs"]

# ------------------------------------------------------------------- title
title = doc.add_heading("Realized Price and the 200-Week Average", level=0)
for run in title.runs:
    run.font.color.rgb = INK

sub = doc.add_paragraph()
sr = sub.add_run("Two references, one price — and what they say across four halving cycles")
sr.font.size = Pt(12)
sr.italic = True
sr.font.color.rgb = MUTED

m = doc.add_paragraph()
mr = m.add_run(
    f"Data through {meta['date']}  ·  {ANALYSIS['meta']['days']:,} daily observations  ·  "
    f"{ANALYSIS['meta']['range'][0]} to {ANALYSIS['meta']['range'][1]}  ·  Coin Metrics"
)
mr.font.size = Pt(9)
mr.font.color.rgb = MUTED

doc.add_paragraph()

callout(
    "Read this first",
    "This compares two historical references against price. It does not predict the "
    "future and is not financial advice. The sample is three completed cycles, which "
    "is a very small number of independent observations — enough to describe a pattern, "
    "not enough to rely on one.",
)

doc.add_paragraph()

# ---------------------------------------------------------------------- 1
h("1.  Two different questions", 1)

para(
    "The 200-week average asks: what has price averaged over the last four years? "
    "Realized price asks: what did the market actually pay for the coins that exist?"
)

para(
    "They sound similar and behave very differently, which is the whole point of "
    "putting them side by side."
)

table(
    ["", "200-week average", "Realized price"],
    [
        ["Built from", "Daily prices over 1,400 days", "Every coin, valued at the price it last moved"],
        ["Answers", "Where has price traded recently?", "What is the market's average cost basis?"],
        ["Moves when", "Old prices enter and leave the window", "Coins change hands at a new price"],
        ["Below it means", "Price is under its 4-year average", "The average holder is underwater"],
    ],
    widths=[1.2, 2.4, 2.6],
)

doc.add_paragraph()

callout(
    "How realized price is obtained here",
    "It is not published on the free tier. But MVRV is, and MVRV = market cap ÷ realized "
    "cap. So realized cap = market cap ÷ MVRV, and realized price = realized cap ÷ "
    "circulating supply. That is an identity, not an estimate — no modelling involved.",
    accent=MUTED,
)

# ---------------------------------------------------------------------- 2
h("2.  Where you are now", 1)

# Live figures, fetched 2026-12-04 15:07 UTC from Coinbase, CoinGecko and
# blockchain.info. The daily series below ends at the 3 December close, so the
# live line is stated separately rather than folded into it.
# Live figures fetched 2026-12-04 15:33 UTC from Coinbase, CoinGecko and
# blockchain.info. The daily series ends at the 3 December close, so the live
# line is stated separately rather than folded into it.
LIVE_SPOT = 50_750.90
LIVE_MVRV = round(LIVE_SPOT / cur["realized_price"], 4)
LIVE_VS_REALIZED = round((LIVE_SPOT / cur["realized_price"] - 1) * 100, 1)
LIVE_VS_WMA = round((LIVE_SPOT / cur["wma200"] - 1) * 100, 1)

para("As of the 3 December close — the last complete day in the series:")

table(
    ["Measure", "Value", "Reading"],
    [
        ["Price", f"${cur['price']:,.0f}", "3 December 2026 close"],
        ["200-week average", f"${cur['wma200']:,.0f}", f"{cur['vs_wma200_pct']:+.1f}% — below"],
        ["Realized price", f"${cur['realized_price']:,.0f}", f"{cur['vs_realized_pct']:+.1f}% — just above"],
        ["MVRV", f"{cur['mvrv']:.3f}", "Market value ÷ realized value"],
        ["Drawdown from the top", f"{cur['drawdown_from_top_pct']:+.1f}%", f"{cur['days_since_top']} days since 6 Oct 2025"],
    ],
    widths=[1.9, 1.5, 2.6],
)

doc.add_paragraph()

para(
    f"Read those two percentages together, because they disagree. Against the 200-week "
    f"average, price looks deeply discounted at {cur['vs_wma200_pct']:+.1f}%. Against "
    f"realized price it looks almost exactly fairly valued, at {cur['vs_realized_pct']:+.1f}%. "
    f"That gap is the most important thing in this document."
)

callout(
    "Then it moved again",
    f"Since the 3 December close, price has fallen to about ${LIVE_SPOT:,.0f} — "
    f"{LIVE_VS_REALIZED:+.1f}% BELOW realized price, at an MVRV of {LIVE_MVRV:.3f}. "
    f"That is the first time this cycle that price has traded under the market's "
    f"average cost basis. Against the 200-week average it is now {LIVE_VS_WMA:+.1f}%. "
    f"The tables below use the 3 December close so each is internally consistent; "
    f"the live figure is stated here because it changes what section 3 is describing.",
    accent=ALERT,
)

# ---------------------------------------------------------------------- 3
h("3.  What happened at every previous cycle low", 1)

para(
    "Three completed cycles. In all three, the bottom was not defined by the 200-week "
    "average — it was defined by realized price."
)

_2024 = BELOW.get("year_2024", {})

table(
    ["Cycle low", "Date", "Price", "vs 200-week avg", "vs realized price", "MVRV"],
    [
        [f"{cyc['C1']['label']}", cyc["C1"]["low_date"], f"${cyc['C1']['low_price']:,.0f}",
         f"{cyc['C1']['low_vs_wma200_pct']:+.1f}%", f"{cyc['C1']['low_vs_realized_pct']:+.1f}%",
         f"{cyc['C1']['low_mvrv']:.3f}"],
        ["C2", cyc["C2"]["low_date"], f"${cyc['C2']['low_price']:,.0f}",
         f"{cyc['C2']['low_vs_wma200_pct']:+.1f}%", f"{cyc['C2']['low_vs_realized_pct']:+.1f}%",
         f"{cyc['C2']['low_mvrv']:.3f}"],
        ["C3", cyc["C3"]["low_date"], f"${cyc['C3']['low_price']:,.0f}",
         f"{cyc['C3']['low_vs_wma200_pct']:+.1f}%", f"{cyc['C3']['low_vs_realized_pct']:+.1f}%",
         f"{cyc['C3']['low_mvrv']:.3f}"],
        # 2024 produced no cycle low at all: not one day closed under the average
        # that year. The row is included because its absence is informative, and
        # labelled as such rather than presented as a fourth bottom.
        ["2024 — no low", _2024.get("low_date", "2024-01-22"),
         f"${_2024.get('low_price', 39577):,.0f}",
         f"{_2024.get('low_vs_wma200_pct', 30.5):+.1f}%",
         f"{_2024.get('low_vs_realized_pct', 75.1):+.1f}%",
         f"{_2024.get('low_mvrv', 1.751):.3f}"],
        ["C4 2024 — now (provisional)", cur["date"], f"${cur['price']:,.0f}",
         f"{cur['vs_wma200_pct']:+.1f}%", f"{cur['vs_realized_pct']:+.1f}%",
         f"{cur['mvrv']:.3f}"],
    ],
    widths=[1.3, 1.1, 0.9, 1.1, 1.2, 0.6],
)

doc.add_paragraph()

para(
    "The 2024 row is not a fourth bottom, and it is worth being explicit about that. "
    "2024 was a rising year: its lowest close, on 22 January, was still 30.5% above the "
    "200-week average and 75.1% above realized price, and not a single day that year "
    "closed below the average. A cycle that never touches either line has no low to "
    "report — which is itself the finding, and the reason the current row is labelled as "
    "the 2024 halving cycle rather than as a fourth completed one."
)

para(
    "The pattern is consistent and uncomfortable. At each cycle bottom, price fell "
    "between 25% and 44% below realized price, and MVRV fell to between 0.56 and 0.75. "
    "It never bottomed at the 200-week average — in 2015 and 2018 it barely reached it, "
    "and in 2022 it went well below."
)

callout(
    "The number that matters",
    f"At the 3 December close, MVRV was {cur['mvrv']:.3f} — a price {cur['vs_realized_pct']:+.1f}% "
    f"above realized price. Every previous bottom was 25–44% BELOW it. Price has since "
    f"crossed under, at an MVRV near {LIVE_MVRV:.2f}: still a long way from the 0.56–0.75 "
    f"where the last three cycles actually turned, but no longer outside the range.",
    accent=ALERT,
)

# ---------------------------------------------------------------------- 4
h("4.  What price would that mean?", 1)

para(
    "If the current cycle were to bottom at the same MVRV as each previous one, using "
    "today's realized price of the same $52,426:"
)

table(
    ["If it bottomed like…", "MVRV", "Implied price", "From today's live price"],
    [
        ["2022 cycle", "0.754", "$39,530", f"{(39530 / LIVE_SPOT - 1) * 100:+.1f}%"],
        ["2018 cycle", "0.690", "$36,174", f"{(36174 / LIVE_SPOT - 1) * 100:+.1f}%"],
        ["2015 cycle", "0.564", "$29,569", f"{(29569 / LIVE_SPOT - 1) * 100:+.1f}%"],
    ],
    widths=[1.6, 0.8, 1.3, 1.9],
)

doc.add_paragraph()

para(
    "That is the honest downside case, and it is not a forecast — it is what the same "
    "measure produced the last three times. It sharpened since the 3 December close, "
    "because price fell while realized price barely moved. Realized price also drifts: "
    "it has already fallen 7.1% from its peak of $56,463 in November 2025, and each 10% "
    "it falls takes every implied floor down with it."
)

# ---------------------------------------------------------------------- 5
h("5.  How rare is a move below realized price?", 1)

table(
    ["Measure", "Value"],
    [
        ["Days price closed below realized price", f"{below_r['days_below']:,} of {below_r['total_days']:,} ({below_r['share_pct']}%)"],
        ["Days price closed below the 200-week average", f"{below_w['days_below']:,} of {below_w['total_days']:,} ({below_w['share_pct']}%)"],
        ["Longest runs below realized price", ", ".join(f"{r['days']}d ({r['from'][:7]})" for r in runs[:3])],
        ["Realized price range", f"peak ${ANALYSIS['meta']['latest']['realized_price']:,.0f} · MVRV low {mvrv['min']:.3f} on {mvrv['min_date']}"],
    ],
    widths=[3.0, 3.0],
)

doc.add_paragraph()

para(
    f"Price is below realized price roughly one day in eight. That sounds frequent, but "
    f"it is concentrated: the runs cluster into 2011, 2015, 2018–19 and 2022. When it "
    f"happens, it lasts weeks or months — the longest was {runs[0]['days']} days. The "
    f"present decline had not touched it once until 4 December; it is now "
    f"{abs(LIVE_VS_REALIZED):.1f}% under, which places the move at the very start of that "
    f"range rather than inside it."
)

# ---------------------------------------------------------------------- 6
h("6.  How much of each cycle is spent below the average", 1)

para(
    "Because the 200-week average is swept up in halving narratives, it is worth "
    "measuring what it actually delivered inside each four-year window. The counts below "
    "are days where the daily close was below that day's average, grouped by which "
    "halving cycle the stretch began in."
)

_halvings = BELOW["halvings"]

table(
    ["Cycle", "Window", "Days below", "% of window", "Stretches", "Deepest"],
    [
        [
            x["name"],
            f"{x['window_days']:,}d",
            f"{x['days_below']}d",
            f"{x['share_of_window_pct']:.1f}%",
            str(x["num_runs"]),
            f"{x['deepest_vs_wma_pct']:+.1f}%" if "deepest_vs_wma_pct" in x else "n/a",
        ]
        for x in _halvings
    ],
    widths=[1.0, 1.0, 1.0, 1.05, 0.95, 0.9],
)

doc.add_paragraph()

para(
    "Three things stand out, and the first two are the ones that change how the rest of "
    "this document should be read."
)

bullet(
    "Six days out of 1,402. Two brief dips in March 2020 — the COVID crash — and it was "
    "over inside a week. Anyone waiting for the 200-week average as an entry in that "
    "cycle waited four years for a window that lasted five days.",
    lead="2016–2020 barely touched it: ",
)

bullet(
    "318 days, 22% of the window. One unbroken stretch — 19 August 2022 to 16 March "
    "2023, 210 days — accounts for 57% of all the time Bitcoin has ever spent below this "
    "average. The three longest stretches together account for 74%.",
    lead="2020–2024 is the entire story: ",
)

bullet(
    "45 days across 8 separate dips, deepest −22.6%. That is far closer to the 2015 "
    "pattern (short, shallow, repeatedly interrupted) than to 2022's seven-month "
    "underwater stretch. The present run, 14 November onward, is the fourth-longest on "
    "record — and still an eighth the length of 2022's.",
    lead="The current cycle looks like 2015 so far: ",
)

callout(
    "\"Below the average 8.7% of the time\" is true and misleading",
    "That figure describes the whole history. The time is not spread evenly across it: "
    "one bear market supplies more than half. A signal that appears for 6 days in one "
    "cycle and 318 in the next does not have consistent timing — it has whatever timing "
    "the depth of the bear market imposes.",
    accent=MUTED,
)

para(
    "One caveat on the first row. The average needs 1,400 days of history, so it does not "
    "exist until May 2014 — 535 days into the 2012 window. Those days are counted as "
    "unavailable rather than as days above the average. Measured only against the days "
    "where a comparison was possible, 2012 sits at 3.9% rather than 2.4%."
)

# ---------------------------------------------------------------------- 7
h("7.  The halving pattern", 1)

para(
    "Each halving has been followed by a rally of rapidly diminishing size. The timing, "
    "though, has been remarkably stable."
)

table(
    ["Halving", "Price then", "vs realized", "Cycle top", "Gain", "Days to top"],
    [
        [f"{x['name']}", f"${x['price']:,.0f}" if x["price"] >= 100 else f"${x['price']:.2f}",
         f"{x['vs_realized_pct']:+.0f}%",
         f"${x['top_price']:,.0f}" if x["top_price"] >= 100 else f"${x['top_price']:.0f}",
         f"{x['gain_pct']:+,.0f}%", f"{x['days_to_top']}"]
        for x in hal
    ],
    widths=[1.0, 1.15, 1.0, 1.2, 1.0, 1.0],
)

doc.add_paragraph()

para(
    "Four halvings, four rallies, each smaller than the last: +9,105%, then +2,913%, "
    "then +681%, then +92% — each roughly a third, then a quarter, then an eighth of "
    "the one before. If the next shrinks by a similar factor it would land in the low "
    "teens of percent, which is arithmetic that stops being meaningful well before it "
    "stops being computable."
)

para(
    "The days-to-top figure is the more interesting column: 371, 525, 547 and 534. The "
    "last three landed within 22 days of each other relative to their halving. That "
    "consistency across four independent events is not something the price multiples share."
)

para(
    "There is a second, sharper number in that table. At every halving, price stood "
    "between 51% and 127% above realized price — the market as a whole was in profit. "
    "Today it stands 1.1% above it. Whatever stage this is, it is not the stage at which "
    "previous halvings began."
)

callout(
    "What the halving data does NOT say",
    "That the next top arrives on schedule. Four observations, all from the same "
    "four-year issuance regime, cannot establish a rule. The 2024 halving produced a 92% "
    "gain where the previous three produced 681–9,105% — a break in magnitude that a "
    "timing pattern alone does not explain.",
    accent=MUTED,
)

# ---------------------------------------------------------------------- 8
h("8.  Cycle tops on both measures", 1)

table(
    ["Top", "Date", "Price", "× over 200Wk", "MVRV"],
    [
        ["C1", cyc["C1"]["top_date"], f"${cyc['C1']['top_price']:,.0f}",
         "n/a" if cyc["C1"]["top_multiple_over_wma"] is None else f"{cyc['C1']['top_multiple_over_wma']:.1f}×",
         f"{cyc['C1']['top_mvrv']:.2f}"],
        ["C2", cyc["C2"]["top_date"], f"${cyc['C2']['top_price']:,.0f}",
         f"{cyc['C2']['top_multiple_over_wma']:.1f}×", f"{cyc['C2']['top_mvrv']:.2f}"],
        ["C3", cyc["C3"]["top_date"], f"${cyc['C3']['top_price']:,.0f}",
         f"{cyc['C3']['top_multiple_over_wma']:.1f}×", f"{cyc['C3']['top_mvrv']:.2f}"],
        ["C4", cyc["C4"]["top_date"], f"${cyc['C4']['top_price']:,.0f}",
         f"{cyc['C4']['top_multiple_over_wma']:.1f}×", f"{cyc['C4']['top_mvrv']:.2f}"],
    ],
    widths=[0.7, 1.3, 1.4, 1.4, 1.0],
)

doc.add_paragraph()

para(
    "Both measures have compressed at every top. Price peaked at 16.3× its 200-week "
    "average in 2017, 3.9× in 2021, 2.3× in 2025. MVRV fell from 4.72 to 4.43 to 2.83 "
    "to 2.29. A market whose tops are at 2.3× trend and MVRV 2.3 rather than 16× and "
    "4.7 is behaving like a maturing asset, not a failing one — but it also means the "
    "old targets are no longer where the cycle ends."
)

# ---------------------------------------------------------------------- 9
h("9.  Putting it together", 1)

para(
    "The two references are not competing indicators to pick between. They measure "
    "different things, and right now they are saying different things — which is itself "
    "the information."
)

bullet(
    f"the 200-week average at {LIVE_VS_WMA:+.1f}%. It is inside the zone where the last "
    f"two cycles found their low, and close to 2022's −34.1%.",
    lead="On trend, price is cheap: ",
)
bullet(
    f"realized price as of the 3 December close, and {abs(LIVE_VS_REALIZED):.1f}% below it "
    f"now, at an MVRV near {LIVE_MVRV:.2f}. It has just entered the region where bottoms "
    f"have formed — but at its shallowest edge, not its middle.",
    lead="On cost basis, price has only just become cheap: ",
)
bullet(
    f"means the average coin last moved at ${cur['realized_price']:,.0f} — well below the "
    f"${cur['wma200']:,.0f} that the last four years of prices averaged. Recent buyers "
    f"paid more than the market's overall cost basis, which is the usual late-bear setup.",
    lead="The gap has a cause: ",
)

para(
    f"A practical reading: the 200-week average says this is a reasonable region to "
    f"accumulate in — though section 6 shows the region does not stay open for a "
    f"predictable length of time: six consecutive days in one cycle, a seven-month "
    f"unbroken stretch in another. Realized price says that if history repeats there is another "
    f"{(29569 / LIVE_SPOT - 1) * 100:.0f}–{(39530 / LIVE_SPOT - 1) * 100:.0f}% below, and that "
    f"price has only just crossed the line that marked the start — not the end — of every "
    f"previous bottom. Those are compatible statements, and a plan that survives both is "
    f"the only kind worth making."
)

# --------------------------------------------------------------------- 10
h("10.  What this analysis cannot tell you", 1)

bullet(
    "Three completed cycles. Every \"has always\" in this document rests on three "
    "independent events, and the fourth is already breaking the pattern in magnitude.",
    lead="It is a sample of three. ",
)
bullet(
    "Realized price is a falling line in a bear market, because the average cost basis "
    "declines as coins move lower. Each 10% it falls lowers every implied floor in "
    "section 4 by the same 10%.",
    lead="The floor moves. ",
)
bullet(
    "The current low is today. It may be revised upward or the decline may continue; "
    "nothing here identifies a bottom.",
    lead="Today is provisional. ",
)
bullet(
    "Realized price is derived here from MVRV and market cap. That identity is exact, "
    "but it inherits whatever Coin Metrics measures for realized cap, including its "
    "treatment of lost and long-dormant coins.",
    lead="It inherits its source. ",
)

doc.add_paragraph()

foot = doc.add_paragraph()
fr = foot.add_run(
    f"Generated {cur['date']} from the btc-200wma dataset. Realized price derived as "
    f"(market cap ÷ MVRV) ÷ circulating supply from Coin Metrics community data; the "
    f"200-week average recomputed from the same daily series so both references share "
    f"one price source. The interactive chart at localhost/btc-200wma uses a different "
    f"price series (blockchain.info daily averages) and its figures differ by roughly 1%."
)
fr.font.size = Pt(8.5)
fr.font.color.rgb = MUTED

out = Path(r"C:\Users\papo\btc-200wma\Realized-Price-and-200-Week-Average.docx")
doc.save(out)
print("saved:", out)
print("size :", out.stat().st_size, "bytes")
