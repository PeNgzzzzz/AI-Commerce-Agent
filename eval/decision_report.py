"""Rebuild the paired planner comparison entirely from recorded public observations."""

import argparse
from pathlib import Path

from . import planner_paraphrases, price_limits
from .planner_report import SUITES, completed, ratio, render, replay

RESULTS = Path(__file__).with_name("results") / "decisions"


def read_runs(directory: Path):
    """Reject a mixture of model versions, retrieval stacks, fixtures or partial suites."""
    runs = {}
    fingerprints = {}
    for phase, suites in (("initial", SUITES), ("frozen", ("validation",)), ("current", SUITES)):
        for suite in suites:
            path = directory / f"{phase}-{suite}.jsonl"
            meta, cases, policies, rows = replay(path)
            if meta.get("suite") != suite or meta["limit"] is not None or meta["profile"] != "ltr-guarded":
                raise ValueError(f"Wrong suite or retrieval profile in {path.name}")
            baseline_only = phase == "initial" and suite == "validation"
            provider = "local" if baseline_only else "qwen"
            if meta["provider"] != provider or ("selective" in policies) != (phase != "initial"):
                raise ValueError(f"Wrong policy set in {path.name}")
            if suite == "validation" and bool(meta.get("reviewed")) != (phase == "current"):
                raise ValueError(f"Wrong validation stage in {path.name}")
            identity = {"clip", "engine", "ranker_sha256"}
            if provider == "qwen":
                identity.update({"model", "revision", "tool_prefix", "threads", "torch", "transformers"})
            for key in identity | {"planner_sha256"}:
                group = phase if key == "planner_sha256" else key
                if fingerprints.setdefault(group, meta[key]) != meta[key]:
                    raise ValueError(f"Mismatched {key} in {path.name}")
            runs[phase, suite] = (
                path,
                len(cases),
                {p: [r for r in rows if r["policy"] == p] for p in policies},
            )
    return runs, fingerprints


def extra_checks(directory, fingerprints):
    """Pair the budget grid and category probes with the same retrieval artifacts."""
    lines = [
        "## Budget ceilings",
        "",
        (
            "Each run exercises 20 English and Chinese phrasings at $70, $74 and $80. These prices cover an empty "
            "result, two exact matches at the ceiling and a full page. The last column counts requests with at "
            "least one item above the cap."
        ),
        "",
        "| Responses | Passed | Reversed | Missing | Over budget |",
        "|---|---:|---:|---:|---:|",
    ]
    for phase in ("initial", "current"):
        path = directory / f"{phase}-prices.jsonl"
        meta, rows = price_limits.replay(path)
        if (
            meta["profile"] != "ltr-guarded"
            or meta["ranker_sha256"] != fingerprints["ranker_sha256"]
            or meta["planner_sha256"] != fingerprints[phase]
        ):
            raise ValueError(f"Price check version mismatch in {path.name}")
        cells = [f"[{phase}]({path.name})"] + [
            ratio(sum(r[k] for r in rows), len(rows))
            for k in ("pass", "reversed", "missing", "over_budget")
        ]
        lines.append("| " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Category interpretation",
        "",
        (
            "All 24 indirect descriptions in the existing [search benchmark](../../benchmark.jsonl) are included. "
            "These are separate from the multi-turn scripts. The first selective run prompted the candidate check. "
            "A full relevant page needs three distinct relevant IDs."
        ),
        "",
        "| Policy | Hit@3 | Full relevant page | Model calls |",
        "|---|---:|---:|---:|",
    ]
    local = None
    failures = []
    for phase, title in (
        ("before-check", "Selective before candidate check"),
        ("current", "Current selective"),
    ):
        path = directory / f"{phase}-paraphrases.jsonl"
        meta, rows = planner_paraphrases.replay(path)
        if any(meta[k] != fingerprints[k] for k in ("ranker_sha256", "model", "revision")):
            raise ValueError(f"Retrieval or model mismatch in {path.name}")
        if phase == "current" and meta["planner_sha256"] != fingerprints["current"]:
            raise ValueError(f"Planner mismatch in {path.name}")
        baseline = [r["local"] for r in rows]
        if local is not None and baseline != local:
            raise ValueError("The local rankings in the paraphrase comparisons differ")
        policies = [("selective", title)]
        if local is None:
            local = baseline
            policies.insert(0, ("local", "Local"))
        for policy, label in policies:
            scores = [ratio(sum(r[policy][k] for r in rows), len(rows)) for k in ("hit", "three")]
            calls = sum(r[policy]["calls"] for r in rows)
            lines.append(f"| [{label}]({path.name}) | {scores[0]} | {scores[1]} | {calls} |")
        missed = [
            r["id"].removesuffix(".paraphrase").replace("_", " ") for r in rows if not r["selective"]["hit"]
        ]
        if missed:
            failures.append(f"- {title} missed {', '.join(missed)}.")
    return lines + ["", *failures]


def comparison(runs, checks):
    def results(phase, policy):
        groups = [runs[phase, suite] for suite in SUITES]
        if not all(policy in arms for _, _, arms in groups):
            return "—"
        return ratio(sum(completed(arms[policy]) for _, _, arms in groups), sum(n for _, n, _ in groups))

    lines = [
        "# Shopping decisions across planner versions",
        "",
        (
            "Each score links to the report and recorded tool names. A dialogue passes only when "
            "every turn passes. The initial runs use the original planner at `248a7b3`. The 20 validation "
            "dialogues were written after the first revision was frozen. Their first results are preserved "
            "separately. All current runs are regression measurements."
        ),
        "",
        "| Dialogue set | Initial local | Initial hybrid | Current local | Model without recovery | Current hybrid | Selective |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    def score(phase, suite, policy):
        path, n, arms = runs[phase, suite]
        if policy not in arms:
            return "—"
        return f"[{completed(arms[policy])}/{n}]({path.stem}.md)"

    for suite in SUITES:
        baseline = [score("initial", suite, policy) for policy in ("local", "hybrid")]
        current = [score("current", suite, policy) for policy in ("local", "model", "hybrid", "selective")]
        lines.append(f"| {suite} | " + " | ".join(baseline + current) + " |")
    totals = [results("initial", p) for p in ("local", "hybrid")]
    totals += [results("current", p) for p in ("local", "model", "hybrid", "selective")]
    lines.append("| **All dialogues** | " + " | ".join(totals) + " |")
    lines += [
        "",
        (
            f"On the first validation run, local completed {score('frozen', 'validation', 'local')} "
            f"and selective completed {score('frozen', 'validation', 'selective')}. "
            "The original code was measured only in local mode on this set. Its hybrid total is omitted."
        ),
        "",
        "## Model use on the current code",
        "",
        "| Dialogue set | User turns | Hybrid calls | Hybrid recoveries | Selective calls | Selective recoveries | Selective gains / losses vs local |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    calls = {"hybrid": 0, "selective": 0}
    turns = 0
    gains = []
    for suite in SUITES:
        _, _, arms = runs["current", suite]
        differences = {
            p: {row["episode"] for row in arms[p] if not row["pass"]} for p in ("local", "selective")
        }
        added = differences["local"] - differences["selective"]
        lost = differences["selective"] - differences["local"]
        gains.extend(sorted(added))
        turns += len(arms["local"])
        cells = [suite, str(len(arms["local"]))]
        for policy in calls:
            rows = arms[policy]
            routed = sum(bool(r["calls"]) for r in rows)
            count = sum(len(r["calls"]) for r in rows)
            calls[policy] += count
            cells += [str(count), ratio(sum(r["fallback"] for r in rows), routed)]
        lines.append("| " + " | ".join(cells) + f" | +{len(added)} / −{len(lost)} |")
    lines += [
        "",
        f"Across {turns} turns, hybrid made {calls['hybrid']} calls and selective made {calls['selective']}.",
    ]
    if gains:
        lines.append(
            "Selective resolved these additional dialogues over local planning — " + ", ".join(gains) + "."
        )
    lines += [
        "",
        (
            "Recoveries use model-routed turns as the denominator. Calls include post-search proposals. "
            "Gains and losses compare the same dialogue IDs. A skipped call earns no proposal credit. "
            "Timings include local computation on a shared machine. Use call counts to compare routing."
        ),
        "",
        *checks,
        "",
        (
            "The scenarios use simulated prices, stock and ratings. They measure scripted behavior on this catalog. "
            "See the [method and limitations](../../../docs/planner-evaluation.md)."
        ),
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    runs, fingerprints = read_runs(args.dir)
    reports = {path.with_suffix(".md"): render(path) for path, _, _ in runs.values()}
    reports[args.dir / "README.md"] = comparison(runs, extra_checks(args.dir, fingerprints))
    for path, content in reports.items():
        if args.verify:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Planner report differs from recorded observations in {path}")
        else:
            path.write_text(content, encoding="utf-8")
    print(reports[args.dir / "README.md"])


if __name__ == "__main__":
    main()
