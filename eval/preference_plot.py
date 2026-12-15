"""Deterministic SVG generated from the same per-case scores as the table."""

from statistics import mean
from xml.sax.saxutils import escape

LABELS = {
    "off": "Base ranker",
    "legacy": "Legacy bonus",
    "profile": "Preference rules",
    "learned": "Learned history",
    "session": "+ Session feedback",
    "decay": "+ Time decay",
    "negative": "+ Dislikes",
    "visual": "+ CLIP image profile",
    "shuffled": "Swapped histories",
}


def plot(scored):
    rows = [(c, s) for c, s in scored if c.step == 2]
    count = len({c.article for c, s in rows})
    ink = "#153331"
    teal = "#0b7668"
    slate = "#506562"
    warm = "#b3542d"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 605" width="1050" height="605" role="img" aria-labelledby="title detail">',
        '<title id="title">How feedback changes the shortlist</title>',
        '<desc id="detail">Test nDCG at five and the share of unwanted products in the first three results on simulated avoidance cases. Both scales run from zero to one.</desc>',
        '<rect width="1050" height="605" rx="16" fill="#f7faf8"/>',
        '<g font-family="Inter, Segoe UI, Arial, sans-serif" style="font-variant-numeric:tabular-nums">',
    ]

    def text(x, y, label, size=17, color=ink, weight=500, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-weight="{weight}" text-anchor="{align}" font-size="{size}">{escape(label)}</text>'
        )

    text(32, 46, "How feedback changes the shortlist", 29, ink, 700)
    text(
        32,
        76,
        f"Simulated fashion preferences   ·   {len(rows):,} shoppers   ·   {count} held-out article types",
        18,
        slate,
    )
    text(32, 122, "Ranking strategy", 18, slate, 650)
    text(305, 122, "nDCG@5  ↑", 18, teal, 700)
    text(686, 122, "Unwanted items in top 3  ↓", 18, warm, 700)
    svg.append('<path d="M32 138 H1018 M32 490 H1018" stroke="#c5d5ce"/>')
    for i, (p, label) in enumerate(LABELS.items()):
        y = 166 + 43 * i + (14 if i == 8 else 0)
        score = mean(s[p][0] for c, s in rows)
        risk = mean(s[p][3] for c, s in rows if c.scenario == "avoid")
        if i in (6, 7):
            svg.append(f'<rect x="22" y="{y - 26}" width="1006" height="42" rx="6" fill="#e3f2ea"/>')
        text(32, y, chr(65 + i) if i != 8 else "↔", 16, slate, 700)
        text(70, y, label, 18, ink, 600 if i in (6, 7) else 500)
        for start, width, v, color, end, value in [
            (305, 283, score, teal, 662, f"{score:.4f}"),
            (686, 253, risk, warm, 1014, f"{risk:.1%}"),
        ]:
            for length, fill in ((width, "#dce6e2"), (width * v, color)):
                svg.append(
                    f'<rect x="{start}" y="{y - 13}" width="{length:.2f}" height="14" rx="4" fill="{fill}"/>'
                )
            text(end, y, value, 17, color, 650, "end")
    text(
        32,
        566,
        "D–H add features in sequence. Swapped histories use the validation winner and a different shopper.",
        16,
        slate,
    )
    text(
        32,
        588,
        "The right column covers avoidance cases only. Both scales start at zero and end at one.",
        16,
        slate,
    )
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"
