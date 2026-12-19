"""Draw completion charts from the same archived sessions as the reports."""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from eval import filter_study, interruption_study
from eval.context_policy_report import runs
from eval.context_protocol import STUDIES, topic_groups
from eval.planning_ablation import examine

COLUMNS = (
    ("All sessions", lambda e: True),
    ("Multi-turn", lambda e: len(e.rows) > 1),
    ("2+ final tools", lambda e: len(e.case["turns"][-1]["tools"].split()) >= 2),
)
INK, SLATE, GREEN, BLUE = "#153331", "#506562", "#087868", "#477992"


def plot_interruptions(directory):
    scores = interruption_study.results(directory, json.loads(interruption_study.PROTOCOL.read_text()))
    short, long = interruption_study.LENGTHS
    arms = interruption_study.ARMS
    if "eleventh-heads" in arms:
        labels = ("Previous service", "Previous heads")
        arms = ("eleventh-context", "eleventh-heads")
    else:
        labels = ("Before topic memory", "Previous model")
    return render(
        (
            COLUMNS[0],
            (f"{short} turns", lambda e: len(e.rows) == short),
            (f"{long} turns", lambda e: len(e.rows) == long),
        ),
        (
            (labels[0], scores[arms[0]], BLUE),
            (labels[1], scores[arms[1]], BLUE),
            ("Full service", scores["context"], GREEN),
            ("No history in Qwen", scores["without-history"], SLATE),
            ("Recent state only", scores["recent-only"], SLATE),
        ),
        "24 unseen category triples   ·   two endings   ·   English and Chinese   ·   two phrasings per language",
        "Full service with less history on the last turn",
        "The long scripts insert three searches and nine follow-ups. Each pair ends with the same request.",
    )


def plot_filters(directory):
    scores = filter_study.results(directory, json.loads(filter_study.PROTOCOL.read_text()))
    columns = (
        COLUMNS[0],
        ("Filter transfers", lambda e: e.case["family"] in {"live", "saved"}),
        ("12+ turns", lambda e: len(e.rows) >= 12),
    )
    rows = (
        ("Before topic memory", scores["sixth-context"], BLUE),
        ("Earlier role model", scores["ninth-context"], BLUE),
        ("Full service", scores["context"], GREEN),
        ("No history in Qwen", scores["without-history"], SLATE),
        ("Recent state only", scores["recent-only"], SLATE),
    )
    return render(
        columns,
        rows,
        "24 shopping histories   ·   four endings   ·   English and Chinese   ·   two phrasings per language",
        "Full service with less history on the last turn",
        "Transfers use selected filters from the current or an earlier search. Groups overlap.",
    )


def plot(directory, study):
    scores = runs(directory, study)
    _, masked = examine(directory, study, verify=True)
    prior = study.arms[1].split("-")[0].title()
    columns = COLUMNS
    history = ("No session history", scores["without-history"], SLATE)
    footer = "The two controls keep the real request and session in the executor. Groups overlap."
    if study.topics:
        columns = (
            COLUMNS[0],
            ("Category change", lambda e: "Category change" in topic_groups(e.case["turns"])),
            ("5+ turns", lambda e: len(e.rows) >= 5),
        )
        history = ("Recent state only", scores["recent-only"], SLATE)
        footer = "Recent state keeps the active filters, latest criterion and current comparison. Groups overlap."
    first = ("Original Qwen policy", scores["previous"], BLUE)
    if study.retention:
        first = ("Sixth context policy", scores["sixth-context"], BLUE)
    rows = (
        first,
        (f"{prior} context policy", scores[study.arms[1]], BLUE),
        ("Eighth context policy" if study.retention else "Current policy", scores["context"], GREEN),
        history,
        ("No message in Qwen", masked, SLATE),
    )
    count = len({e.case["task"] for e in scores["context"]})
    current = "Eighth policy" if study.retention else "Current policy"
    return render(
        columns,
        rows,
        f"{count} simulated shopping goals   ·   English and Chinese   ·   two phrasings per language",
        f"{current} with one input hidden on the last turn",
        footer,
    )


def render(columns, rows, subtitle, controls, footer):
    svg = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 536" width="1050" height="536" '
            'role="img" aria-labelledby="title desc">'
        ),
        '<title id="title">How often did the agent complete every step?</title>',
        (
            '<desc id="desc">The same English and Chinese shopping requests are scored in each row. '
            "Each bar runs from zero to 100 percent. Groups overlap.</desc>"
        ),
        '<rect width="1050" height="536" rx="16" fill="#f7faf8"/>',
        '<g font-family="Inter, Segoe UI, Arial, sans-serif" style="font-variant-numeric:tabular-nums">',
    ]

    def label(x, y, value, size=18, color=INK, weight=500, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{align}">{escape(value)}</text>'
        )

    label(32, 45, "How often did the agent complete every step?", 29, INK, 700)
    label(32, 76, subtitle, 18, SLATE)
    label(32, 121, "Policy", 18, SLATE, 650)
    for col, (title, _) in enumerate(columns):
        label(283 + col * 254, 121, title, 18, SLATE, 650)
    svg.append('<path d="M32 135 H1018 M32 333 H1018" stroke="#c5d5ce"/>')
    # Two comparisons and two ablations, or three comparisons and two ablations.
    ys = (185, 269, 397, 457) if len(rows) == 4 else (165, 225, 285, 397, 457)
    svg.append(f'<rect x="20" y="{ys[-3] - 25}" width="1010" height="62" rx="9" fill="#e3f2ea"/>')
    label(32, 362, controls, 19, INK, 650)
    for (name, episodes, color), y in zip(rows, ys, strict=True):
        label(32, y + 11, name, 19, INK, 700 if color == GREEN else 500)
        for col, (_, keep) in enumerate(columns):
            group = [e for e in episodes if keep(e)]
            passed = sum(e.passed for e in group)
            rate = passed / len(group)
            x = 283 + col * 254
            label(x, y, f"{rate:.1%}", 21, color, 700)
            label(x + 216, y, f"{passed}/{len(group)}", 17, SLATE, 500, "end")
            for width, fill in ((216, "#d9e4e1"), (216 * rate, color)):
                svg.append(
                    f'<rect x="{x}" y="{y + 10}" width="{width:.2f}" height="9" rx="3" fill="{fill}"/>'
                )
    label(
        32,
        512,
        footer,
        17,
        SLATE,
    )
    return "\n".join([*svg, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    samples = {s.name: s for s in STUDIES if s.handoff}
    parser.add_argument(
        "--study", choices=[*samples, "filters", "interruptions", "returns"], default=STUDIES[-1].name
    )
    parser.add_argument("--dir", type=Path)
    args = parser.parse_args()
    if args.study in {"returns", "interruptions"}:
        if args.study != interruption_study.ARCHIVE.name:
            parser.error("Restore the matching service using scripts.replay_filter_release")
        directory = args.dir or interruption_study.ARCHIVE
        chart = plot_interruptions(directory)
    elif args.study == "filters":
        directory = args.dir or filter_study.ARCHIVE
        chart = plot_filters(directory)
    else:
        study = samples[args.study]
        directory = args.dir or study.archive
        chart = plot(directory, study)
    path = directory / "completion.svg"
    if args.verify:
        if path.read_text() != chart:
            raise ValueError("Completion chart changed")
    else:
        path.write_text(chart)


if __name__ == "__main__":
    main()
