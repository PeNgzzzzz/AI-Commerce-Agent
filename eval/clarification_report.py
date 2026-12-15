"""Verify clarification decisions and publish paired recovery and question-cost comparisons."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from backend.clarification import parameters, risk

from .clarification_metrics import calibration, load_trials, outcomes, paired_ci
from .clarification_model import BUDGET, COST, SCORES, refit
from .clarification_replay import POLICIES

LABEL = {
    "off": "Direct",
    "confidence": "Low confidence",
    "margin": "Small margin",
    "entropy": "High entropy",
    "calibrated": "Logistic · confidence only",
    "visual": "Logistic · visual scores",
    "no_neighbors": "Add feasible share and list mix",
    "learned": "Predict first-card error",
    "gain": "Predict recoverable error",
    "always": "Ask when eligible",
}


def order(trials, key, params):
    # Stable fixture order breaks ties. No ground truth participates in this ranking.
    eligible = [i for i, t in enumerate(trials) if t.evidence.eligible]
    return sorted(eligible, key=lambda i: -risk(trials[i].evidence, key, params))


def curve(trials, key, params):
    first = sum(t.direct.first for t in trials)
    gains = [
        (trials[i].answer.first and trials[i].answer.kept) - trials[i].direct.first
        for i in order(trials, key, params)
    ]
    return first + np.cumsum([0, *gains])


def interval(trials, values):
    low, high = paired_ci(trials, values)
    return f"{values.mean() * 100:+.2f} [{low * 100:+.2f}, {high * 100:+.2f}]"


def acceptance_table(trials, masks, data):
    n = sum(t.evidence.eligible for t in trials)
    base = data["off"][:, -1].mean()
    lines = [
        "## What if shoppers skip useful questions?",
        "",
        (
            f"Skipping restored the original cards, order, photo state and filters on {n}/{n} eligible photos. "
            "Suppose the shopper chooses the intended type with probability p when it is offered. "
            "Otherwise they skip. Every question costs a full extra turn. These are expected utilities "
            f"under the stated assumptions. Direct retrieval scores {base:.4f}. "
            "Break-even is the acceptance probability that matches direct retrieval."
        ),
        "",
        "| Policy | p = 0 | p = 0.5 | p = 0.75 | p = 1 | Break-even |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key in POLICIES[1:]:
        values = [outcomes(trials, masks[key], acceptance=p)[:, -1].mean() for p in (0, 0.5, 0.75, 1)]
        low, high = values[0], values[-1]
        if not any(masks[key]):
            threshold = "Equal"
        elif high < base or high <= low:
            threshold = "Unreachable"
        else:
            threshold = f"{(base - low) / (high - low):.1%}"
        cells = " | ".join(f"{val:.4f}" for val in values)
        lines.append(f"| {LABEL[key]} | {cells} | {threshold} |")
    return lines


def report(suites, params, cv):
    trials = suites["audit"]
    n = len(trials)
    groups = len({t.article for t in trials})
    selected = params["selected"]
    masks = {key: [key in t.asked for t in trials] for key in POLICIES}
    data = {key: outcomes(trials, mask) for key, mask in masks.items()}
    base = data["off"]
    lines = [
        "# When should the shopping agent ask a question?",
        "",
        (
            f"All seven policies ran through FastAPI on the same {n} additional photos across {groups} held-out "
            "article types, using local CLIP, guarded LambdaMART and adaptive category retrieval. "
            "The simulated shopper selects the intended type by position when offered, otherwise skips. "
            "The agent sees only the image and the request before deciding. A skip must return the original cards in order."
        ),
        "",
        "## Proactive questions on new photos",
        "",
        (
            f"`{selected}` was selected on development data. Thresholds target at most {BUDGET:.0%} questions "
            "on development photos. Actual rates can change on a different type distribution. "
            "Here shoppers answer questions but do not volunteer corrections."
        ),
        "",
        "| Policy | Asked | Already correct / asked | First in one turn | First by turn 2 | Hit@3 | Entire list correct | Mean turns | Utility |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, values in data.items():
        first, hit, strict, extra, _, u = values.mean(axis=0)
        count = sum(masks[key])
        wasted = sum(t.direct.first and ask for t, ask in zip(trials, masks[key], strict=True))
        once = int(base[:, 0].sum()) - wasted
        lines.append(
            f"| {LABEL[key]} | {count} ({extra:.1%}) | {f'{wasted}/{count}' if count else '—'} | {once} "
            f"| {first * n:.0f} ({first:.1%}) | {hit * n:.0f} | {strict * n:.0f} | {1 + extra:.3f} | {u:.4f} |"
        )
    lines += [
        "",
        (
            f"Each metric counts a query once. A hit requires the photo type and requested color or price. "
            "First means the first card matches. Entire list requires a nonempty result and no incorrect cards. "
            "The reference and explicit filter must also survive. "
            f"Utility = first by turn 2 − {COST} × extra turns − 1 × lost context. Costs are assumptions."
        ),
        "",
        "## Paired differences vs direct, in percentage points",
        "",
        (
            f"95% intervals resample all {groups} article types as clusters with replacement, 5,000 draws, seed 2026. "
            "Intervals are exploratory. The same shopper choices and photo rows stay paired."
        ),
        "",
        "| Policy | First by turn 2 | Utility × 100 | Confirmed | Skipped | Lost context |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key in POLICIES[1:]:
        delta = data[key] - base
        count = sum(masks[key])
        confirmed = sum(
            k and t.article in t.evidence.options for t, k in zip(trials, masks[key], strict=True)
        )
        lines.append(
            f"| {LABEL[key]} | {interval(trials, delta[:, 0])} | {interval(trials, delta[:, -1])} "
            f"| {confirmed} | {count - confirmed} | {data[key][:, 4].sum():.0f} |"
        )
    lines += [
        "",
        "### Does predicting a recoverable error help?",
        "",
        (
            "These descriptive contrasts use the frozen thresholds. The last two logistic models differ "
            "only in the training target. Wins and losses refer to first-card success by turn two. "
            "Intervals have no adjustment for multiple comparisons."
        ),
        "",
        "| Recoverable-error model vs | Wins | Losses | First by turn 2 | Utility × 100 |",
        "|---|---:|---:|---:|---:|",
    ]
    for key in ("confidence", "margin", "entropy", "learned"):
        delta = data["gain"] - data[key]
        wins = (delta[:, 0] > 0).sum()
        losses = (delta[:, 0] < 0).sum()
        lines.append(
            f"| {LABEL[key]} | {wins} | {losses} | {interval(trials, delta[:, 0])} "
            f"| {interval(trials, delta[:, -1])} |"
        )
    lines += [
        "",
        *acceptance_table(trials, masks, data),
        "",
        "## Explicit recovery",
        "",
        (
            "Both agents receive the same correction naming the intended type and rejecting the first card's type. "
            "The control disables only feedback routing. Recovery requires retaining the image, the original constraint, "
            "the newly confirmed type and a nonempty, entirely relevant list. This measures instruction following, "
            "conditional on the shopper supplying the answer."
        ),
        "",
        "| Photos | N | Top 3 missed | Control recovered | Feedback recovered | First wrong | Control recovered | Feedback recovered |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for split, title in (("dev", "Development"), ("test", "Earlier regression"), ("audit", "New audit")):
        rows = suites[split]
        counts = []
        for field in ("hit", "first"):
            misses = [t for t in rows if not getattr(t.direct, field)]
            counts.append(len(misses))
            for key in ("legacy", "recovery"):
                counts.append(sum(getattr(t, key).kept and getattr(t, key).strict for t in misses))
        lines.append(f"| {title} | {len(rows)} | " + " | ".join(map(str, counts)) + " |")
    mistakes = [t for t in trials if not t.direct.first]
    missed = [t for t in trials if not t.direct.hit]

    def repaired(subset):
        return sum(t.negative.kept and t.negative.strict for t in subset)

    lines += [
        "",
        "### Feedback without naming a type",
        "",
        (
            "In a separate three-turn replay on the new photos the shopper says only “Wrong category” "
            "or “品类不对”, then selects an offered answer or skips. "
            f"The agent recovered **{repaired(missed)}/{len(missed)}** top-three misses and "
            f"**{repaired(mistakes)}/{len(mistakes)}** wrong first cards. "
            "These cases overlap the explicit correction experiment and never enter the two-turn metrics."
        ),
        "",
        "## Questions and voluntary corrections",
        "",
        (
            "A non-questioned shopper who sees a wrong first item supplies an explicit correction with probability r. "
            "The table averages measured branches analytically. Each cell gives first-card success by turn two / "
            "mean user turns. The propensities are hypothetical. All offered correct answers are accepted here."
        ),
        "",
        "| Routing | Feedback | r = 0 | r = 0.25 | r = 0.5 | r = 1 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for key in dict.fromkeys(("off", selected, "gain")):
        for corrected in (False, True):
            cells = []
            for r in (0, 0.25, 0.5, 1):
                values = outcomes(trials, masks[key], feedback=r, corrected=corrected).mean(axis=0)
                cells.append(f"{values[0]:.1%} / {1 + values[3]:.3f}")
            lines.append(
                f"| {LABEL[key]} | {'Enabled' if corrected else 'Control'} | " + " | ".join(cells) + " |"
            )
    limits = [round(n * x) for x in (0.05, 0.1, 0.15, 0.20, 0.30, 0.50)]
    limits = sorted(set(limits + [sum(masks[selected])]))
    lines += [
        "",
        "## Equal question budgets",
        "",
        (
            "Offline replay ranks eligible requests by each score and asks the first K. Ties keep fixture order. "
            "The table shows **additional first-card successes** vs direct. This comparison uses the full batch to "
            "enforce equal budgets. The running app uses the thresholds above."
        ),
        "",
        "| Risk ranking | " + " | ".join(f"K = {k}" for k in limits) + " |",
        "|---|" + "---:|" * len(limits),
    ]
    for key in SCORES:
        path = curve(trials, key, params)
        lines.append(
            f"| {LABEL[key]} | "
            + " | ".join(str(path[min(i, len(path) - 1)] - path[0]) for i in limits)
            + " |"
        )
    lines += [
        "",
        "![Question budgets and first-card success](clarification-frontier.svg)",
        "",
        "## Development selection and calibration",
        "",
        (
            "Five folds hold out whole article types. Each training fold sets its own threshold. A potential gain means "
            "the direct first card was wrong and the target was offered. Only confidence, margin, entropy and the two "
            "full logistic policies compete for deployment. The other rows isolate feature contributions."
        ),
        "",
        "| Score | Development asks | Potential gains | Net after cost | Audit Brier | Audit ECE |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key in SCORES:
        asks = sum(v[2] for v in cv[key])
        gains = sum(v[3] for v in cv[key])
        scores = [risk(t.evidence, key, params) for t in trials]
        target = [not t.direct.first and (key != "gain" or t.article in t.evidence.options) for t in trials]
        cols = (
            "— | —"
            if key in {"margin", "entropy"}
            else " | ".join(f"{v:.4f}" for v in calibration(scores, target))
        )
        lines.append(f"| {LABEL[key]} | {asks} | {gains} | {gains - COST * asks:.2f} | {cols} |")
    lines += [
        "",
        (
            "Brier and 10-bin ECE measure first-card error, except the gain model which predicts the narrower "
            "recoverable error event and must be interpreted separately. Margin and entropy are ranking scores. "
            "Visual scores are confidence, margin and entropy. The last two full models also use feasible support, "
            "mixed output types and image-neighbor agreement."
        ),
        "",
        (
            "Recorded observations for [development](clarification-dev.jsonl), [regression](clarification-test.jsonl) "
            "and [new audit](clarification-audit.jsonl)."
        ),
    ]
    return "\n".join(lines) + "\n"


def frontier(trials, params):
    """Draw a static, dependency-free chart of the equal-budget replays."""
    n = len(trials)
    limit = round(n / 2)
    colors = {
        "confidence": "#9d6f28",
        "margin": "#b94c73",
        "entropy": "#7151b0",
        "learned": "#2264b4",
        "gain": "#00816a",
    }
    paths = {key: curve(trials, key, params) for key in colors}
    low = np.floor(100 * paths["gain"][0] / n / 2) * 2
    high = min(100, np.ceil(max(100 * max(path[: limit + 1]) / n for path in paths.values()) / 2) * 2 + 2)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="940" height="490" viewBox="0 0 940 490" role="img">',
        "<title>First-card accuracy by question budget</title>",
        "<desc>Offline replay of at most one category question. Only the first half of the budget range is shown.</desc>",
        '<rect width="940" height="490" fill="#fff" rx="12"/>',
        '<g font-family="Arial, sans-serif" fill="#172e38" font-size="14">',
        '<text x="32" y="40" font-size="24" font-weight="700">How often should the agent ask?</text>',
        f'<text x="32" y="69" font-size="16">First card correct within two turns · paired replay on {n} new photos</text>',
    ]

    def x(percent):
        return 78 + percent * 11.5

    def y(percent):
        return 420 - (percent - low) * 310 / (high - low)

    for v in range(int(low), int(high) + 1, 2):
        parts += [
            f'<line x1="78" y1="{y(v):.1f}" x2="653" y2="{y(v):.1f}" stroke="#dce3e7"/>',
            f'<text x="63" y="{y(v) + 5:.1f}" text-anchor="end">{v}%</text>',
        ]
    for v in range(0, 51, 10):
        parts.append(f'<text x="{x(v)}" y="445" text-anchor="middle">{v}%</text>')
    parts.append(
        '<text x="366" y="475" text-anchor="middle" font-size="16">Requests receiving a question</text>'
    )
    for i, (key, color) in enumerate(colors.items()):
        path = paths[key]
        # Plot every 2.5% plus both endpoints.
        points = []
        for j in sorted({round(v * limit / 20) for v in range(21)}):
            points.append(f"{x(100 * j / n):.1f},{y(100 * path[min(j, len(path) - 1)] / n):.1f}")
        dash = ' stroke-dasharray="6 4"' if i < 3 else ""
        level = 148 + 40 * i
        parts += [
            f'<polyline points="{" ".join(points)}" stroke="{color}" stroke-width="2.8"{dash} fill="none"/>',
            f'<path d="M680 {level}h27" stroke="{color}" stroke-width="3"{dash}/>',
            f'<text x="716" y="{level + 5}">{LABEL[key]}</text>',
        ]
    parts += [
        '<text x="680" y="373" font-weight="700">Direct retrieval</text>',
        f'<text x="680" y="398">{paths["gain"][0] / n:.1%} without questions</text>',
        "</g></svg>",
    ]
    return "\n".join(parts) + "\n"


def render(folder):
    params, cv = refit(folder)
    if params != parameters():
        raise ValueError("Shipped policy no longer matches training folds, features or thresholds")
    suites = {}
    setup = []
    for split in ("dev", "test", "audit"):
        header, suites[split] = load_trials(folder, split, params)
        setup.append(tuple(header[k] for k in ("ranker_sha256", "source", "clip", "engine")))
    if any(entry != setup[0] for entry in setup[1:]):
        raise ValueError("All splits require the same ranker, serving code, CLIP and vector engine")
    return {
        "clarification.md": report(suites, params, cv),
        "clarification-frontier.svg": frontier(suites["audit"], params),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for name, contents in render(args.dir).items():
        path = args.dir / name
        if args.verify:
            if path.read_text(encoding="utf-8") != contents:
                parser.error(f"Saved report does not match measured sessions: {path}")
            print("Verified", path)
        else:
            path.write_text(contents, encoding="utf-8")
            print("Wrote", path)


if __name__ == "__main__":
    main()
