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


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pooling_cost_chart()
    pooling_breakeven_chart()
    sourcing_profit_chart()
    retail_trend_chart()
    print("charts written to", OUT)
