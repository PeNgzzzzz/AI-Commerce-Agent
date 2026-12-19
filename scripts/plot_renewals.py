"""Render conversation completion from the sealed category-return recordings."""

import argparse
import json
from pathlib import Path

from eval.journeys import ARCHIVE, TASKS, VERSIONS, chat
from scripts.inspect_navigation import changes
from scripts.plot_planner import BLUE, GREEN, SLATE, render


def plot(directory):
    meta = json.loads((ARCHIVE / "protocol.json").read_bytes())
    runs = chat.grade(directory, meta, versions=VERSIONS, tasks=TASKS)
    low, high = chat.LENGTHS[-1]
    return render(
        (
            ("All conversations", lambda e: True),
            (
                "Edited on return",
                lambda e: any("Changed filters" in g for _, g in changes(e.case["turns"])),
            ),
            (f"{low}–{high} turns", lambda e: low <= len(e.rows) <= high),
        ),
        (
            ("Previous policy", runs["references"], BLUE),
            ("Parser update only", runs["literals"], BLUE),
            ("Full update", runs["itineraries"], GREEN),
            ("Without direction model", runs["no-direction"], SLATE),
            ("Before saved searches", runs["continuity"], SLATE),
        ),
        f"{meta['episodes']} conversations   ·   {meta['turns']} requests   ·   English, Chinese and bilingual scripts",
        "Controls on the same scripts",
        "Edited on return includes any conversation where the shopper changes a saved search. Groups overlap.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    chart = plot(args.dir)
    path = args.dir / "completion.svg"
    if args.verify:
        if path.read_text() != chart:
            raise ValueError("Category return chart differs from the archived runs")
    else:
        path.write_text(chart)


if __name__ == "__main__":
    main()
