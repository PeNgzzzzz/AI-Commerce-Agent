"""Draw coverage and score on the same denominator as the constraint table."""

from statistics import mean
from xml.sax.saxutils import escape

METHODS = {
    "top1": "Independent top 1",
    "greedy": "Greedy",
    "reserve": "Top 3 plus cheapest",
    "dp": "Full additive DP",
    "personal": "DP with preferences",
    "beam": "Beam, width 8",
    "beam_floor": "Beam + budget reserve",
    "joint": "Exact pairwise search",
}


def plot(records):
    initial = [r for r in records if r["feasible"] and r["phase"] == "initial"]
    edits = [r for r in records if r["feasible"] and r["phase"] == "edit"]
    n = len({r["key"] for r in initial})
    before = [r for r in edits if r["policy"] == "joint"]
    after = [r for r in edits if r["policy"] == "stable"]
    ink, slate, green, blue = "#153331", "#506562", "#087868", "#91bcce"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 606" width="1050" height="606" role="img" aria-labelledby="title desc">',
        '<title id="title">Which strategies find a complete set within budget?</title>',
        '<desc id="desc">Each bar shows the number of feasible requests solved. Its darker part reaches the maximum model score. The footer compares two replanning objectives.</desc>',
        '<rect width="1050" height="606" rx="16" fill="#f7faf8"/>',
        '<g font-family="Inter, Segoe UI, Arial, sans-serif" style="font-variant-numeric:tabular-nums">',
    ]

    def text(x, y, label, size=18, color=ink, weight=500, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-weight="{weight}" text-anchor="{align}" font-size="{size}">{escape(str(label))}</text>'
        )

    text(32, 45, "Which strategies find a complete set within budget?", 29, ink, 700)
    text(
        32,
        76,
        f"{n} feasible requests   ·   2–4 products each   ·   simulated budgets, stock and preferences",
        18,
        slate,
    )
    text(32, 121, "Initial recommendation", 18, slate, 650)
    for x, color, label in ((304, green, "Maximum score"), (508, blue, "Other valid set")):
        svg.append(f'<rect x="{x}" y="107" width="15" height="15" rx="3" fill="{color}"/>')
        text(x + 23, 121, label, 17, ink)
    text(890, 121, "Solved", 17, slate, 650, "end")
    text(1016, 121, "At max", 17, green, 650, "end")
    svg.append('<path d="M32 136 H1018" stroke="#c5d5ce"/>')
    for i, (name, label) in enumerate(METHODS.items()):
        y = 165 + i * 39
        rows = [r for r in initial if r["policy"] == name]
        solved = sum(r["success"] for r in rows)
        exact = sum(r["success"] and r["exact"] for r in rows)
        text(32, y, label, 18, ink, 700 if name == "joint" else 500)
        for count, color in ((n, "#e0e9e8"), (solved, blue), (exact, green)):
            svg.append(
                f'<rect x="304" y="{y - 15}" width="{495 * count / n:.2f}" height="17" rx="2" fill="{color}"/>'
            )
        text(890, y, solved, 18, ink, 650, "end")
        text(1016, y, exact, 18, green, 650, "end")
    svg.append('<rect x="20" y="463" width="1010" height="125" rx="9" fill="#e3f2ea"/>')
    text(36, 498, f"After a request changes   ·   {len(after)} feasible edits", 22, ink, 700)
    counts = [sum(r["avoidable"] for r in rows) for rows in (before, after)]
    text(
        36,
        531,
        f"Prioritizing untouched items reduced edits with avoidable replacements from {counts[0]} to {counts[1]}.",
        19,
    )
    text(
        36,
        562,
        f"Mean score cost was {mean(r['regret'] for r in after):.2f} points. Mean preference match fell from {mean(r['matched'] for r in before):.1%} to {mean(r['matched'] for r in after):.1%}.",
        18,
        slate,
    )
    return "\n".join([*svg, "</g>", "</svg>", ""])
