"""Draws the case-study charts as static SVG files in images/charts/.

The figures below are the results from the two Excel workbooks behind the case
studies. Run `python charts/build_charts.py` from the repo root to redraw.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images" / "charts"

# Chart ink and surface
SURFACE = "#ffffff"
TEXT = "#1f2933"
MUTED = "#5b6770"
GRID = "#e7e7e7"
FONT = "'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"

# Categorical slots, used in this fixed order
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"


def svg_open(w, h, title, desc):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d" font-family="{FONT}">',
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
        f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>',
    ]


def text(x, y, s, size=12, fill=TEXT, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def money(v):
    return f"${v:,.0f}"


def hbar(x, y, w, h, fill, round_end):
    """Horizontal bar segment: square at the baseline side, 4px rounded at the data end."""
    if not round_end or w < 8:
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" fill="{fill}"/>'
    r = 4
    return (f'<path d="M{x:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r:.1f} z" fill="{fill}"/>')


# --------------------------------------------------------------------------
# Case study 1: safety stock pooling
# --------------------------------------------------------------------------
HOLD_UNPOOLED = 9504.07     # safety-stock holding, 40 configurations
HOLD_POOLED = 2540.88       # safety-stock holding, 5 colors
PRINTING = 11977.68         # in-house logo printing at $0.55 a unit
ANNUAL_UNITS = 21777.6      # forecast annual demand, all configurations
PRINT_COST = 0.55


def pooling_cost_chart():
    w, h = 720, 210
    left, right, top = 236, 84, 58
    plot_w = w - left - right
    xmax = 16000
    sx = lambda v: left + v / xmax * plot_w
    bar_h, gap = 24, 2
    rows = [
        ("Hold all 40 configurations", [(HOLD_UNPOOLED, BLUE)]),
        ("Hold 5 colors, print logos in-house", [(HOLD_POOLED, BLUE), (PRINTING, ORANGE)]),
    ]
    s = svg_open(w, h, "Annual cost of each inventory option",
                 "Holding all 40 configurations costs $9,504 a year in safety-stock holding. "
                 "Holding 5 colors and printing logos in-house costs $2,541 in holding plus "
                 "$11,978 in printing, $14,519 in total.")
    # legend
    lx = left
    for label, color in [("Safety-stock holding cost", BLUE), ("In-house printing cost", ORANGE)]:
        s.append(f'<rect x="{lx}" y="14" width="10" height="10" rx="2" fill="{color}"/>')
        s.append(text(lx + 16, 23.5, label, 12, MUTED))
        lx += 206
    # grid and axis
    base_y = top + 2 * 52 - 6
    for v in range(0, xmax + 1, 4000):
        x = sx(v)
        s.append(f'<line x1="{x:.1f}" y1="{top - 8}" x2="{x:.1f}" y2="{base_y}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(x, base_y + 18, "$0" if v == 0 else f"${v // 1000}K", 11, MUTED, "middle"))
    s.append(text(left + plot_w / 2, base_y + 40, "Annual cost", 11, MUTED, "middle"))
    # bars
    for i, (label, segs) in enumerate(rows):
        y = top + i * 52
        s.append(text(left - 12, y + bar_h / 2 + 4, label, 12.5, TEXT, "end"))
        x = sx(0)
        total = sum(v for v, _ in segs)
        for j, (v, color) in enumerate(segs):
            last = j == len(segs) - 1
            seg_w = v / xmax * plot_w - (0 if last else gap)
            s.append(hbar(x, y, seg_w, bar_h, color, last))
            if seg_w > 58:      # inside label only where it fits with padding
                s.append(text(x + 9, y + bar_h / 2 + 4, money(v), 11.5, "#ffffff", "start", 600))
            x += seg_w + (0 if last else gap)
        if len(segs) > 1:       # total at the tip of the stacked bar
            s.append(text(x + 8, y + bar_h / 2 + 4, money(total), 12.5, TEXT, "start", 600))
    s.append(f'<line x1="{sx(0):.1f}" y1="{top - 8}" x2="{sx(0):.1f}" y2="{base_y}" stroke="{MUTED}" stroke-width="1"/>')
    s.append("</svg>")
    (OUT / "pooling-annual-cost.svg").write_text("\n".join(s), encoding="utf-8")


def pooling_breakeven_chart():
    w, h = 720, 360
    left, right, top, bottom = 64, 28, 28, 56
    plot_w, plot_h = w - left - right, h - top - bottom
    xmax, ymax = 0.70, 20000
    sx = lambda p: left + p / xmax * plot_w
    sy = lambda v: top + plot_h - v / ymax * plot_h
    pooled = lambda p: HOLD_POOLED + ANNUAL_UNITS * p
    breakeven = (HOLD_UNPOOLED - HOLD_POOLED) / ANNUAL_UNITS
    s = svg_open(w, h, "Pooled-option cost against printing cost per unit",
                 f"Total annual cost of the 5-color option rises with printing cost per unit. "
                 f"It equals the $9,504 cost of holding all 40 configurations at about "
                 f"${breakeven:.2f} a unit. At the quoted $0.55 it is $14,519.")
    for v in range(0, ymax + 1, 5000):
        y = sy(v)
        s.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(left - 10, y + 4, "$0" if v == 0 else f"${v // 1000}K", 11, MUTED, "end"))
    for i in range(0, 8):
        p = i / 10
        s.append(text(sx(p), top + plot_h + 18, f"${p:.2f}", 11, MUTED, "middle"))
    s.append(text(left + plot_w / 2, h - 12, "In-house printing cost per unit", 11, MUTED, "middle"))
    s.append(f'<line x1="{left}" y1="{sy(0):.1f}" x2="{w - right}" y2="{sy(0):.1f}" stroke="{MUTED}" stroke-width="1"/>')
    # reference line: the unpooled option does not depend on printing cost
    yr = sy(HOLD_UNPOOLED)
    s.append(f'<line x1="{left}" y1="{yr:.1f}" x2="{w - right}" y2="{yr:.1f}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    s.append(text(w - right, yr + 17, f"Hold all 40 configurations: {money(HOLD_UNPOOLED)}", 11.5, MUTED, "end"))
    # pooled-option line
    s.append(f'<line x1="{sx(0):.1f}" y1="{sy(pooled(0)):.1f}" x2="{sx(xmax):.1f}" y2="{sy(pooled(xmax)):.1f}" '
             f'stroke="{AQUA}" stroke-width="2" stroke-linecap="round"/>')
    s.append(text(sx(0.645), sy(pooled(0.645)) - 28, "Hold 5 colors,", 11.5, TEXT, "end"))
    s.append(text(sx(0.645), sy(pooled(0.645)) - 13, "print in-house", 11.5, TEXT, "end"))
    # the two points that matter
    for p, label, dx, dy, anchor in [
        (breakeven, f"Break-even: ${breakeven:.2f} a unit", 12, 22, "start"),
        (PRINT_COST, f"Quoted ${PRINT_COST:.2f}: {money(pooled(PRINT_COST))}", 12, 20, "start"),
    ]:
        x, y = sx(p), sy(pooled(p))
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{AQUA}" stroke="{SURFACE}" stroke-width="2"/>')
        s.append(text(x + dx, y + dy, label, 12, TEXT, anchor, 600))
    s.append("</svg>")
    (OUT / "pooling-breakeven.svg").write_text("\n".join(s), encoding="utf-8")


# --------------------------------------------------------------------------
# Case study 2: sourcing under demand uncertainty
# --------------------------------------------------------------------------
RATES = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
PROFIT = {   # expected profit by annual holding rate
    "Supplier A": [40036, 39367, 38702, 38041, 37384, 36731, 36082, 35437, 34796, 34160, 33527],
    "Supplier B": [40740, 40143, 39550, 38958, 38370, 37784, 37201, 36621, 36044, 35469, 34897],
    "Supplier C": [39128, 38672, 38217, 37764, 37312, 36861, 36412, 35964, 35517, 35071, 34627],
    "Supplier D": [36377, 36071, 35766, 35461, 35157, 34853, 34549, 34245, 33942, 33639, 33337],
}
COLORS = {"Supplier A": BLUE, "Supplier B": ORANGE, "Supplier C": AQUA, "Supplier D": YELLOW}


def sourcing_profit_chart():
    w, h = 720, 420
    left, right, top, bottom = 64, 96, 52, 56
    plot_w, plot_h = w - left - right, h - top - bottom
    ymin, ymax = 32000, 42000
    sx = lambda r: left + (r - 10) / 20 * plot_w
    sy = lambda v: top + plot_h - (v - ymin) / (ymax - ymin) * plot_h
    s = svg_open(w, h, "Expected profit by supplier across holding rates",
                 "Expected profit falls for all four suppliers as the annual holding rate rises from "
                 "10% to 30%. Supplier B is highest at every rate. Supplier A is second up to 18% and Supplier C "
                 "is second from 20%. Supplier D is lowest throughout.")
    # legend
    lx = left
    for name, color in COLORS.items():
        s.append(f'<line x1="{lx}" y1="20" x2="{lx + 16}" y2="20" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')
        s.append(f'<circle cx="{lx + 8}" cy="20" r="3.5" fill="{color}"/>')
        s.append(text(lx + 22, 24, name, 12, MUTED))
        lx += 116
    for v in range(ymin, ymax + 1, 2000):
        y = sy(v)
        s.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(left - 10, y + 4, f"${v // 1000}K", 11, MUTED, "end"))
    for r in range(10, 31, 5):
        s.append(text(sx(r), top + plot_h + 18, f"{r}%", 11, MUTED, "middle"))
    s.append(text(left + plot_w / 2, h - 12, "Annual holding rate", 11, MUTED, "middle"))
    s.append(text(left - 48, top - 14, "Expected profit", 11, MUTED, "start"))
    # lines
    for name, vals in PROFIT.items():
        pts = " ".join(f"{sx(r):.1f},{sy(v):.1f}" for r, v in zip(RATES, vals))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS[name]}" stroke-width="2" '
                 f'stroke-linejoin="round" stroke-linecap="round"/>')
    # end markers, with labels spread apart and joined by leader lines where the ends converge
    ends = sorted(((sy(v[-1]), n) for n, v in PROFIT.items()))
    label_y, min_gap = [], 17
    for y, n in ends:
        label_y.append(max(y, label_y[-1] + min_gap) if label_y else y)
    shift = (sum(label_y) - sum(y for y, _ in ends)) / len(ends)
    label_y = [y - shift for y in label_y]
    xe = sx(30)
    for (y, n), ly in zip(ends, label_y):
        s.append(f'<line x1="{xe + 7:.1f}" y1="{y:.1f}" x2="{xe + 20:.1f}" y2="{ly:.1f}" stroke="{MUTED}" stroke-width="1"/>')
        s.append(f'<circle cx="{xe:.1f}" cy="{y:.1f}" r="5" fill="{COLORS[n]}" stroke="{SURFACE}" stroke-width="2"/>')
        s.append(text(xe + 24, ly + 4, n, 12, TEXT, "start", 600))
    s.append("</svg>")
    (OUT / "sourcing-expected-profit.svg").write_text("\n".join(s), encoding="utf-8")


# --------------------------------------------------------------------------
# Case study 3: weekly retail sales projection
# --------------------------------------------------------------------------
SALES = [  # weekly sales in dollars, weeks 26 to 77
    2400, 2000, 1800, 1750, 1700, 2500, 3100, 2400, 2350, 3100, 3150, 2300, 2600,
    2025, 2225, 2200, 1975, 2025, 2025, 2400, 2200, 2600, 1975, 2700, 2800, 3600,
    3200, 3025, 3000, 3400, 3400, 4050, 4500, 3850, 3500, 3475, 4000, 3900, 3250,
    3600, 4500, 3600, 4100, 4300, 4600, 3950, 4300, 4300, 4225, 3975, 4600, 4300,
]
FIRST_WEEK, LAST_WEEK, HORIZON = 26, 77, 83
REMOVED_WEEKS = [32, 35, 36, 48, 51, 58, 64, 66, 70]   # left out of the second fit
GRAY = "#8a949c"
# Trendlines fitted to all 52 weeks, with the coefficients as Excel displays them
MODELS = [
    ("Linear", BLUE, lambda x: 51.163 * x + 495.86),
    ("Exponential", ORANGE, lambda x: 1260.1 * math.exp(0.0168 * x)),
    ("Logarithmic", AQUA, lambda x: 2391.7 * math.log(x) - 6185.8),
]


def retail_trend_chart():
    w, h = 720, 440
    left, right, top, bottom = 58, 152, 64, 52
    plot_w, plot_h = w - left - right, h - top - bottom
    ymin, ymax = 1000, 5500
    sx = lambda wk: left + (wk - FIRST_WEEK) / (HORIZON - FIRST_WEEK) * plot_w
    sy = lambda v: top + plot_h - (v - ymin) / (ymax - ymin) * plot_h
    ends = {name: f(HORIZON) for name, _, f in MODELS}
    s = svg_open(w, h, "Weekly sales with three fitted trends projected to week 83",
                 "Weekly sales rise from about $2,200 to about $4,300 between weeks 26 and 77. "
                 "Three trendlines fitted to those weeks are extended to week 83: exponential reaches "
                 f"{money(ends['Exponential'])}, linear {money(ends['Linear'])} and logarithmic "
                 f"{money(ends['Logarithmic'])}. Nine high and low weeks are marked; they were left out of a second fit.")
    # legend
    lx, ly = left, 22
    s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 16}" y2="{ly}" stroke="{GRAY}" stroke-width="1.5"/>')
    s.append(f'<circle cx="{lx + 8}" cy="{ly}" r="2.5" fill="{GRAY}"/>')
    s.append(text(lx + 22, ly + 4, "Weekly sales", 12, MUTED))
    lx += 112
    s.append(f'<circle cx="{lx + 6}" cy="{ly}" r="5" fill="none" stroke="{TEXT}" stroke-width="1.25"/>')
    s.append(text(lx + 17, ly + 4, "Left out of second fit", 12, MUTED))
    lx += 152
    for name, color, _ in MODELS:
        s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 16}" y2="{ly}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')
        s.append(text(lx + 22, ly + 4, name, 12, MUTED))
        lx += 42 + 6.4 * len(name)
    # grid and axes
    for v in range(ymin, ymax + 1, 1000):
        y = sy(v)
        s.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(left - 10, y + 4, f"${v // 1000}K", 11, MUTED, "end"))
    for wk in range(30, HORIZON + 1, 10):
        s.append(text(sx(wk), top + plot_h + 18, str(wk), 11, MUTED, "middle"))
    s.append(text(left + plot_w / 2, h - 10, "Week", 11, MUTED, "middle"))
    s.append(text(left - 44, top - 14, "Weekly sales", 11, MUTED, "start"))
    # where the data ends and the projection begins
    xr = sx(LAST_WEEK)
    s.append(f'<line x1="{xr:.1f}" y1="{top}" x2="{xr:.1f}" y2="{top + plot_h}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    s.append(text(xr - 8, top + plot_h - 10, "Data ends at week 77", 11.5, MUTED, "end"))
    # actual sales
    pts = [(sx(FIRST_WEEK + i), sy(v)) for i, v in enumerate(SALES)]
    s.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{GRAY}" '
             f'stroke-width="1.5" stroke-linejoin="round"/>')
    for x, y in pts:
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{GRAY}"/>')
    for wk in REMOVED_WEEKS:
        x, y = pts[wk - FIRST_WEEK]
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="{TEXT}" stroke-width="1.25"/>')
    # fitted trends, extended to the horizon
    for name, color, f in MODELS:
        curve = " ".join(f"{sx(FIRST_WEEK + i / 2):.1f},{sy(f(FIRST_WEEK + i / 2)):.1f}"
                         for i in range((HORIZON - FIRST_WEEK) * 2 + 1))
        s.append(f'<polyline points="{curve}" fill="none" stroke="{color}" stroke-width="2" '
                 f'stroke-linejoin="round" stroke-linecap="round"/>')
    xe = sx(HORIZON)
    for name, color, f in MODELS:
        y = sy(f(HORIZON))
        s.append(f'<circle cx="{xe:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="{SURFACE}" stroke-width="2"/>')
        s.append(f'<text x="{xe + 12:.1f}" y="{y + 4:.1f}" font-size="12" fill="{TEXT}">'
                 f'<tspan font-weight="600">{name}</tspan> {money(f(HORIZON))}</text>')
    s.append(text(xe + 12, sy(ends["Exponential"]) - 18, "Week 83 projection", 11, MUTED))
    s.append("</svg>")
    (OUT / "retail-sales-trends.svg").write_text("\n".join(s), encoding="utf-8")


# --------------------------------------------------------------------------
# Case study 4: evaluating nine months of automated market calls
# --------------------------------------------------------------------------
# Share of calls where the stock moved the called way, with 95% intervals from
# resampling whole trading days. First call per ticker, direction and day.
HIT_ALL = [  # (label, n, right %, low, high)
    ("About 1 hour later", 782, 49.1, 45.3, 52.9),
    ("Same day's close", 842, 50.5, 47.0, 54.2),
    ("Next day's close", 841, 51.0, 47.4, 54.8),
]
HIT_CONFIDENCE = [  # at the next day's close
    ("Labelled HIGH", 141, 53.2, 45.3, 61.4),
    ("Labelled MEDIUM", 447, 52.1, 47.2, 57.3),
    ("Labelled LOW", 253, 47.8, 41.8, 54.3),
]


def market_hit_rate_chart():
    w, h = 720, 372
    left, right, top = 172, 150, 44
    plot_w = w - left - right
    xmin, xmax = 35, 65
    sx = lambda v: left + (v - xmin) / (xmax - xmin) * plot_w
    row_h, head_h, gap = 34, 30, 18
    groups = [("All calls, by when they are checked", HIT_ALL),
              ("By the system's own confidence label, at the next day's close", HIT_CONFIDENCE)]
    bottom_y = top + 2 * head_h + 6 * row_h + gap
    s = svg_open(w, h, "Share of calls that were right, against a coin flip",
                 "The share of calls where the stock moved the called way was 49.1% about an hour later, "
                 "50.5% at the same day's close and 51.0% at the next day's close. Every 95% interval "
                 "includes 50%. Calls labelled high, medium and low confidence were right 53.2%, 52.1% "
                 "and 47.8% of the time at the next day's close, with overlapping intervals.")
    for v in range(xmin, xmax + 1, 5):
        x = sx(v)
        s.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom_y}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(x, bottom_y + 18, f"{v}%", 11, MUTED, "middle"))
    s.append(text(left + plot_w / 2, bottom_y + 40, "Share of calls where the stock moved the called way", 11, MUTED, "middle"))
    x50 = sx(50)
    s.append(f'<line x1="{x50:.1f}" y1="{top - 8}" x2="{x50:.1f}" y2="{bottom_y}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    s.append(text(x50, top - 14, "Coin flip: 50%", 11.5, MUTED, "middle"))
    y = top
    for title, rows in groups:
        s.append(f'<rect x="0" y="{y + 4}" width="{left + plot_w}" height="{head_h - 8}" fill="{SURFACE}"/>')
        s.append(text(0, y + head_h - 10, title, 12, TEXT, "start", 600))
        y += head_h
        for label, n, p, lo, hi in rows:
            cy = y + row_h / 2
            s.append(text(left - 14, cy + 4, label, 12, TEXT, "end"))
            s.append(f'<line x1="{sx(lo):.1f}" y1="{cy:.1f}" x2="{sx(hi):.1f}" y2="{cy:.1f}" stroke="{BLUE}" stroke-width="2" stroke-linecap="round"/>')
            for xv in (lo, hi):
                s.append(f'<line x1="{sx(xv):.1f}" y1="{cy - 5:.1f}" x2="{sx(xv):.1f}" y2="{cy + 5:.1f}" stroke="{BLUE}" stroke-width="2" stroke-linecap="round"/>')
            s.append(f'<circle cx="{sx(p):.1f}" cy="{cy:.1f}" r="5.5" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2"/>')
            s.append(f'<text x="{left + plot_w + 14}" y="{cy + 4:.1f}" font-size="12" fill="{TEXT}">'
                     f'<tspan font-weight="600">{p:.1f}%</tspan><tspan fill="{MUTED}">  of {n:,} calls</tspan></text>')
            y += row_h
        y += gap
    s.append("</svg>")
    (OUT / "market-calls-hit-rate.svg").write_text("\n".join(s), encoding="utf-8")


# Median share of a full day's volume already traded at each brief time,
# 37 tickers over 492 trading days, against the share of the session elapsed.
PACE = [("10:30", 15.4, 28.0), ("12:30", 46.2, 55.6), ("15:30", 92.3, 86.8)]


def volume_pace_chart():
    w, h = 720, 330
    left, right, top, bottom = 64, 28, 54, 50
    plot_w, plot_h = w - left - right, h - top - bottom
    sy = lambda v: top + plot_h - v / 100 * plot_h
    s = svg_open(w, h, "Share of the session elapsed against share of the day's volume traded",
                 "At 10:30, 15.4% of the session has passed but the median stock has traded 28.0% of its "
                 "day's volume. At 12:30 the figures are 46.2% and 55.6%. At 15:30 they are 92.3% and 86.8%.")
    lx = left
    for label, color in [("Share of the session elapsed", BLUE), ("Share of the day's volume traded (median)", ORANGE)]:
        s.append(f'<rect x="{lx}" y="14" width="10" height="10" rx="2" fill="{color}"/>')
        s.append(text(lx + 16, 23.5, label, 12, MUTED))
        lx += 222
    for v in range(0, 101, 25):
        y = sy(v)
        s.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(text(left - 10, y + 4, f"{v}%", 11, MUTED, "end"))
    bar_w, pair_gap = 24, 2
    for i, (label, clock, vol) in enumerate(PACE):
        cx = left + plot_w * (i + 0.5) / len(PACE)
        for j, (v, color) in enumerate([(clock, BLUE), (vol, ORANGE)]):
            x = cx - bar_w - pair_gap / 2 + j * (bar_w + pair_gap)
            y = sy(v); bh = sy(0) - y; r = 4
            s.append(f'<path d="M{x:.1f},{sy(0):.1f} v-{bh - r:.1f} a{r},{r} 0 0 1 {r},-{r} h{bar_w - 2 * r} '
                     f'a{r},{r} 0 0 1 {r},{r} v{bh - r:.1f} z" fill="{color}"/>')
            s.append(text(x + bar_w / 2 + (-8 if j == 0 else 8), y - 7, f"{v:.0f}%", 12, TEXT, "middle", 600))
        s.append(text(cx, top + plot_h + 19, label, 12, TEXT, "middle"))
    s.append(f'<line x1="{left}" y1="{sy(0):.1f}" x2="{left + plot_w}" y2="{sy(0):.1f}" stroke="{MUTED}" stroke-width="1"/>')
    s.append(text(left + plot_w / 2, h - 8, "Time of the brief (Eastern)", 11, MUTED, "middle"))
    s.append("</svg>")
    (OUT / "market-volume-pace.svg").write_text("\n".join(s), encoding="utf-8")


PIPELINE = [
    ("1. Inputs", ["Quotes and option chains", "News and macro calendar", "Rolling correlations", "Volume pace"]),
    ("2. Brief", ["Language model writes", "the brief from the inputs", "Four runs each trading day", "Stops on bad inputs"]),
    ("3. Record", ["Brief and its inputs saved", "Each call logged with time,", "price and confidence", "Email and phone alert"]),
    ("4. Evaluation", ["Calls rescored offline", "at fixed horizons", "Compared with a coin flip", "Inputs audited on history"]),
]
NAVY = "#153d63"
WASH = "#f5f7f9"
LINE = "#c9d2db"


def market_pipeline_diagram():
    w, h = 720, 150
    box_w, gap, box_h, top = 159, 28, 118, 16
    s = svg_open(w, h, "How the system runs, from inputs to evaluation",
                 "Four stages: inputs (quotes, option chains, news, correlations, volume pace); the brief, "
                 "written by a language model four times each trading day; the record (saved brief and "
                 "inputs, logged calls, alerts); and offline evaluation of the logged calls.")
    for i, (title, lines) in enumerate(PIPELINE):
        x = i * (box_w + gap)
        s.append(f'<rect x="{x + 0.5}" y="{top + 0.5}" width="{box_w - 1}" height="{box_h}" rx="8" fill="{WASH}" stroke="{LINE}" stroke-width="1"/>')
        s.append(text(x + 14, top + 26, title, 13, NAVY, "start", 600))
        for k, line in enumerate(lines):
            s.append(text(x + 14, top + 48 + k * 16.5, line, 11.5, TEXT))
        if i < len(PIPELINE) - 1:
            ax, ay = x + box_w + 5, top + box_h / 2
            s.append(f'<line x1="{ax}" y1="{ay}" x2="{ax + gap - 12}" y2="{ay}" stroke="{MUTED}" stroke-width="1.5" stroke-linecap="round"/>')
            s.append(f'<path d="M{ax + gap - 16},{ay - 4.5} L{ax + gap - 10},{ay} L{ax + gap - 16},{ay + 4.5}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append("</svg>")
    (OUT / "market-pipeline.svg").write_text("\n".join(s), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pooling_cost_chart()
    pooling_breakeven_chart()
    sourcing_profit_chart()
    retail_trend_chart()
    market_hit_rate_chart()
    volume_pace_chart()
    market_pipeline_diagram()
    print("charts written to", OUT)
