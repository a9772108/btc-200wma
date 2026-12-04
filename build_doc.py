"""Build the 200-week chart playbook as a .docx that Google Docs imports natively.

Every figure comes from the project's own stored history (blockchain.info daily
averages, 2010-08-18 to 2026-12-03) via the same MovingAverage / CyclePeaks
classes the chart uses, so the document cannot disagree with the page.
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

INK = RGBColor(0x11, 0x13, 0x18)
MUTED = RGBColor(0x6B, 0x72, 0x80)
ORANGE = RGBColor(0xB4, 0x53, 0x09)

doc = Document()

# Page + base styles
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


def para(text, *, bold=False, italic=False, color=None, size=None, space_after=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    if size is not None:
        run.font.size = Pt(size)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def bullet(text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def numbered(text, bold_lead=None):
    p = doc.add_paragraph(style="List Number")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def callout(title, body, accent=ORANGE):
    """A single-cell shaded table: renders as a callout box in Docs too."""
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
    hdr = t.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(9.5)
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(text))
            r.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    return t


# --------------------------------------------------------------------- title
title = doc.add_heading("Reading the 200-Week Chart", level=0)
for run in title.runs:
    run.font.color.rgb = INK

sub = doc.add_paragraph()
sr = sub.add_run(
    "An accumulation and distribution framework, built from your own price history"
)
sr.font.size = Pt(12)
sr.font.color.rgb = MUTED
sr.italic = True

meta = doc.add_paragraph()
mr = meta.add_run("Data through 3 December 2026  ·  5,952 daily closes  ·  2010-08-18 to 2026-12-03")
mr.font.size = Pt(9)
mr.font.color.rgb = MUTED

doc.add_paragraph()

# ------------------------------------------------------------------- caveat
callout(
    "Read this first",
    "This document describes what your chart measures and what has happened after "
    "similar readings in the past. It does not predict the future, and it is not "
    "financial advice. Bitcoin has fallen more than 80% three times in this data "
    "set. Any position size you take should be one you can hold through another "
    "drawdown of that size without being forced to sell.",
)

doc.add_paragraph()

# ---------------------------------------------------------------------- 1
h("1.  What the chart actually measures", 1)

para(
    "Every line on the page is a slow description of where price sits relative to its "
    "own long-run trend. None of them are signals in the sense of \"buy now\" or "
    "\"sell now\". They tell you which regime you are in, and how unusual the current "
    "reading is. That is all — but it is more than most people have."
)

table(
    ["Line on the chart", "What it is", "What it answers"],
    [
        ["200-week average", "Mean of the last 200 weekly closes (1,400 days)", "What is the long-run cost basis of the market?"],
        ["Price vs average", "Current price ÷ that average", "How far from trend is price, in percent?"],
        ["Shaded band", "The area where price closed below the average", "How long has the market been cheap?"],
        ["50 / 200 DMA", "50-day and 200-day means, with crosses marked", "Is the medium-term trend up or down?"],
        ["Pi Cycle", "111-day MA vs 2× the 350-day MA", "A topping indicator only — it says nothing about bottoms."],
        ["Cycle tops", "Detected local peaks, annotated with their multiple of the average", "Where did previous cycles end, and how expensive were they?"],
    ],
    widths=[1.5, 2.6, 2.6],
)

doc.add_paragraph()

callout(
    "The single most important limitation",
    "These are lagging averages. By construction they cannot identify a bottom or a "
    "top at the time it happens. The 200-week average turns after price turns, always. "
    "Anything you build on top of it is a discipline tool, not a timing tool.",
    accent=MUTED,
)

# ---------------------------------------------------------------------- 2
h("2.  Where you are right now", 1)

para("Readings on 3 December 2026, from the same data the chart draws:")

table(
    ["Measure", "Value", "Reading"],
    [
        ["Price", "$58,889", "Latest stored close"],
        ["200-week average", "$68,219", "Still rising — it has not turned down"],
        ["Price vs average", "0.863  (−13.7%)", "Below trend"],
        ["Percentile of all readings", "3rd", "Cheaper than 97% of days since June 2014"],
        ["Current run below average", "19 days (from 15 Nov)", "Young"],
        ["50-day / 200-day MA", "$71,908 / $71,306", "Price below both"],
        ["Last cross", "Death cross, 9 Sep 2026", "Medium-term trend down"],
        ["Pi Cycle gap", "−48.7% (fast below slow)", "Nowhere near a top signal"],
        ["Drawdown from all-time high", "−52.8% from $124,777 (7 Oct 2025)", "14 months into the decline"],
    ],
    widths=[2.0, 2.3, 2.4],
)

doc.add_paragraph()

para(
    "The percentile is the number worth sitting with. In 4,561 days where the average "
    "has existed, price has closed this far below it or further on only about 3% of "
    "days. That makes this an unusual reading — but unusual is not the same as "
    "finished, and the next section shows why."
)

# ---------------------------------------------------------------------- 3
h("3.  The accumulation side: what buying below the average has meant", 1)

para(
    "Every major low since mid-2014 — which is where the average first exists — has "
    "occurred at or below the 200-week average. That is the observation behind most of "
    "the \"buy the 200-week\" folklore, and your data does support it — with a large "
    "caveat about depth."
)

table(
    ["Episode", "Low date", "Low price", "vs average", "Days below"],
    [
        ["2015 bear", "15 Jan 2015", "$172", "−10.8%", "2"],
        ["2015 chop", "25 Aug 2015", "$211", "−8.8%", "6"],
        ["COVID crash", "13 Mar 2020", "$4,830", "−12.5%", "2"],
        ["2022 first leg", "19 Jun 2022", "$18,978", "−15.1%", "34"],
        ["2022 low", "22 Nov 2022", "$15,760", "−34.6%", "211"],
        ["2026 — now", "21 Nov 2026", "$58,787", "−13.6%", "19 (open)"],
    ],
    widths=[1.4, 1.35, 1.1, 1.1, 1.2],
)

doc.add_paragraph()

para(
    "Today's −13.7% is deeper than the 2015 and 2020 lows and shallower than both "
    "2022 lows. The 2022 low reached −34.6% — nearly three times the current discount. "
    "That is the honest risk in this picture: price can fall a great deal further while "
    "remaining entirely \"normal\" by this chart's own history.",
    bold=False,
)

callout(
    "What this means in practice",
    "Being below the average is a zone, not a point. The chart tells you that you are in "
    "the accumulation zone. It does not tell you how deep into it price will go, or how "
    "long it will stay. Sizing decisions have to assume the −34.6% case is possible.",
)

# ---------------------------------------------------------------------- 4
h("4.  The 2026 lesson: a reclaim is not a bottom", 1)

para(
    "This is the most useful thing in your own data, and it cuts against the "
    "straightforward reading of the previous section."
)

para(
    "Price closed back above the 200-week average several times in 2026 — in June, "
    "July and August. Measured 90 days later, those reclaims returned +26%, +32% and "
    "+34%. If you had bought each reclaim mechanically, you would have looked right "
    "for a while."
)

para(
    "Then it all came back. Price reached $84,503 on 3 October 2026 and fell to "
    "$58,889 by 3 December — below where those reclaims started, and below the average "
    "again. A mechanical \"buy the reclaim\" rule is currently underwater."
)

table(
    ["2026 reclaim", "Entry", "90 days later", "Where that entry stands now"],
    [
        ["8 Jun 2026", "$63,275", "+26.2% ($79,833)", "−6.9%"],
        ["5 Jul 2026", "$63,086", "+33.9% ($84,503)", "−6.7%"],
        ["5 Aug 2026", "$64,054", "+19.7% ($76,701)", "−8.1%"],
    ],
    widths=[1.3, 1.2, 1.9, 2.0],
)

doc.add_paragraph()

para(
    "The lesson is not that the reclaim signal is worthless. It is that a single "
    "mechanical rule on a lagging average gives you a good entry only when the cycle "
    "cooperates, and there is no way to know in advance whether it will. What follows "
    "is a framework that assumes you cannot know."
)

# ---------------------------------------------------------------------- 5
h("5.  The distribution side: what cycle tops have looked like", 1)

para(
    "The sell side of the chart is built from the cycle-top table. Three peaks in this "
    "data set are old enough to have a 200-week average on the day they printed, and "
    "the pattern across them is the most striking thing in the whole data set."
)

table(
    ["Cycle top", "Price", "200-week avg", "Multiple", "Days above the average", "Cycle length"],
    [
        ["17 Dec 2017", "$19,280", "$1,242", "15.52×", "808", "1,473 days"],
        ["9 Nov 2021", "$67,562", "$17,369", "3.89×", "600", "1,423 days"],
        ["7 Oct 2025", "$124,777", "$53,730", "2.32×", "722", "1,428 days"],
    ],
    widths=[1.3, 1.0, 1.2, 0.9, 1.5, 1.2],
)

doc.add_paragraph()

para(
    "Two things stand out. First, the multiple at which each cycle topped has fallen "
    "hard — 15.5×, then 3.9×, then 2.3×. Each top has been less extreme relative to "
    "trend than the last. Second, the cycle length has been remarkably stable: 1,473, "
    "1,423 and 1,428 days, or just under four years each time."
)

para(
    "The last top was 422 days ago (13.9 months). If the length pattern held exactly, "
    "the next one would fall in late 2029. That is an observation about three data "
    "points, not a schedule — but it is the only timing information this chart contains."
)

para("Arithmetically, applying the historical multiples to today's average of $68,219 gives:")

table(
    ["Multiple of the average", "Implied price at today's average"],
    [
        ["1.0×", "$68,219"],
        ["1.5×", "$102,329"],
        ["2.0×", "$136,438"],
        ["2.32× (the 2025 multiple)", "$158,268"],
        ["3.89× (the 2021 multiple)", "$265,372"],
    ],
    widths=[2.6, 2.6],
)

doc.add_paragraph()

callout(
    "These are not targets",
    "The average rises over time, so these numbers move with it — and the multiple itself "
    "has fallen every cycle, which is the opposite of a guarantee that it will stop "
    "falling. They are useful only as a way of asking \"if a top happened here, roughly "
    "where would it be\" rather than \"where will the top be\".",
    accent=MUTED,
)

# ---------------------------------------------------------------------- 6
h("6.  A framework you can pre-commit to", 1)

para(
    "The chart's real value is not that it tells you what to do. It is that it lets you "
    "decide what you will do while you are calm, and then check your position against "
    "that decision while you are not."
)

h("On the accumulation side", 2)

numbered(
    " Define your zones by price-vs-average ratio, not by price in dollars. Ratios "
    "survive the average rising; dollar levels do not.",
    bold_lead="Zones, not levels.",
)
numbered(
    " Split your buying into tranches tied to those zones — for example 30% when price "
    "first closes below the average, 30% at −15%, 40% at −25%. Deeper discounts get "
    "more capital, because that is where the historical lows have been.",
    bold_lead="Stage entries.",
)
numbered(
    " Decide in advance that −35% is possible and that no single tranche is large "
    "enough to hurt. The 2022 low is in your own data; it is not hypothetical.",
    bold_lead="Assume the −34.6% case.",
)
numbered(
    " A reclaim of the average is confirmation the regime may have changed, not the "
    "entry itself — 2026 is the reason for this rule.",
    bold_lead="Treat a reclaim as information, not a signal.",
)

h("On the distribution side", 2)

numbered(
    " Scale out as price extends above the average, in multiples rather than dollars. "
    "Historical tops have been at 2.3×, 3.9× and 15.5×.",
    bold_lead="Sell into strength, in tranches.",
)
numbered(
    " The peak multiple has fallen each cycle. If that continues, a 2.0–2.5× print may "
    "be closer to the end of a cycle than it was in 2017 — which argues for selling "
    "more, earlier, not for holding for a repeat of 15×.",
    bold_lead="Assume a lower ceiling.",
)
numbered(
    " The Pi Cycle and the 50/200 cross are confirmation, not warning. Both are late. "
    "Use them to validate a decision you already made, not to make it.",
    bold_lead="Use the topping indicators as confirmations.",
)

h("What invalidates the framework", 2)

para(
    "None of these rules protect you if the asset itself stops behaving like it has. "
    "The 200-week average has held as support for twelve years; that is a small number "
    "of cycles and a regime that could end. If Bitcoin stops making higher cycle highs, "
    "this entire framework is describing the past and not the future — and no "
    "configuration of these indicators will tell you that in advance."
)

# ---------------------------------------------------------------------- 7
h("7.  What the chart cannot do", 1)

bullet(
    "It is a lagging average. It has never called a bottom or a top at the time.",
    bold_lead="Time anything. ",
)
bullet(
    "The 2022 low was −34.6% below it. Being \"below the average\" is a wide zone.",
    bold_lead="Define a floor. ",
)
bullet(
    "The 26 historical reclaims in this data cluster into roughly three bear markets "
    "— 2015, 2020 and 2022–23. That is a sample of three, not twenty-six. Any "
    "\"win rate\" computed across them is flattered by clustering and by the fact that "
    "this asset spent most of the period in a bull trend.",
    bold_lead="Offer a reliable win rate. ",
)
bullet(
    "Every peak multiple has been lower than the last. Extrapolating any of them "
    "forward assumes the pattern holds.",
    bold_lead="Adjust for regime change. ",
)
bullet(
    "Prices here are daily averages from blockchain.info, not exchange closes, and "
    "the source can lag spot by a day or two.",
    bold_lead="Give you exchange-accurate prices. ",
)

# ---------------------------------------------------------------------- 8
h("8.  Keeping the chart trustworthy", 1)

para(
    "A framework built on stale data is worse than no framework, because it looks "
    "authoritative while being wrong. The page shows the latest stored day in the "
    "footer — check it before you act on anything here."
)

bullet(
    "The daily import runs as a Windows scheduled task. If it fails silently, the "
    "chart keeps showing old data with no warning.",
    bold_lead="Know the freshness date. ",
)
bullet(
    "The average needs 1,400 days of history before it exists at all, which is why "
    "the line starts in mid-2014.",
    bold_lead="Remember the warm-up. ",
)
bullet(
    "Run the importer by hand if the footer date is more than two days old: "
    "php bin/import.php",
    bold_lead="Refresh manually when in doubt. ",
)

# ---------------------------------------------------------------------- 9
h("9.  Summary", 1)

para(
    "You are in a rare reading: 3rd percentile of twelve years, 13.7% below the "
    "200-week average, fourteen months into a 52.8% drawdown, with every "
    "medium-term indicator negative and the topping indicators nowhere near a signal. "
    "Historically, readings in this zone have been followed by strong twelve-month "
    "returns — but in 2026 a reclaim of this same average gained 34% and then gave all "
    "of it back."
)

para(
    "The chart's honest contribution is that it tells you where you are and how "
    "unusual it is. It does not tell you when the turn comes, and it will never tell "
    "you that in advance. Use it to size positions and to pre-commit to a plan; do not "
    "use it to time an entry."
)

doc.add_paragraph()

foot = doc.add_paragraph()
fr = foot.add_run(
    "Generated from the btc-200wma price database on 3 December 2026. All figures "
    "computed with the same MovingAverage, CyclePeaks and PeakJourney classes the "
    "chart uses. Source: blockchain.info daily market price."
)
fr.font.size = Pt(8.5)
fr.font.color.rgb = MUTED

out = r"C:\Users\papo\btc-200wma\Bitcoin-200-Week-Chart-Playbook.docx"
doc.save(out)
print("saved:", out)
