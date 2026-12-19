"""Replay the bilingual task pairs offline and compare planning policies by shopping goal."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from os.path import relpath
from pathlib import Path
from random import Random
from statistics import mean

from backend.embeddings import load_catalog

from .build_queries import CATALOG
from .choice_probe import choice_cases
from .dataset import load_queries
from .eval_agent import Expected, eligible
from .generalization import (
    LANGUAGES,
    POLICIES,
    PROFILE,
    SAVED,
    TASKS,
    WORDING,
    expand,
    sha,
)
from .planner_report import validate_calls


@dataclass
class Episode:
    case: dict
    rows: list[dict]

    @property
    def passed(self):
        return all(row["passed"] for row in self.rows)

    @property
    def setup_ok(self):
        # A rejected setup terminates the session before the last turn.
        return len(self.rows) == len(self.case["turns"]) and all(r["passed"] for r in self.rows[:-1])


def review_range(case):
    """Post-run sensitivity check. The frozen cap request says 68–70 in both languages."""
    if case["task"] != "equal-prices":
        return case
    first, *rest = case["turns"]
    changed = {key: {**first[key], "min_price": 68} for key in ("filters", "protect")}
    return {**case, "turns": [{**first, **changed}, *rest]}


def replay(policy, cases, observations, catalog):
    queue = iter(observations)
    episodes = []
    for case in cases:
        expected = Expected()
        rows = []
        for number, target in enumerate(case["turns"], 1):
            row = next(queue, None)
            if not row or (row["policy"], row["episode"], row["turn"]) != (policy, case["id"], number):
                raise ValueError(f"Missing or unpaired {policy} record for {case['id']} turn {number}")
            if not math.isfinite(row["ms"]) or row["ms"] < 0:
                raise ValueError("Invalid request timing")
            response = row["response"]
            rejected = response is None
            fallback = not rejected and response["agent"]["fallback"] == "planner"
            if (rejected and policy != "model") or (fallback and policy not in {"hybrid", "selective"}):
                raise ValueError("Unexpected planner recovery")
            validate_calls(row["calls"], policy, rejected or fallback)
            checks = (
                {"accepted": False} if rejected else expected.score(target, response, catalog)["checks"]
            )
            values = [catalog[str(p["id"])] for p in response["products"]] if response else []
            # Inspect catalog prices independently of the planner's parsed filter and pending state.
            bounds = target.get("protect")
            rows.append(
                {
                    **row,
                    "checks": checks,
                    "passed": all(checks.values()),
                    "fallback": fallback,
                    "outside": bool(bounds) and any(not eligible(p, bounds) for p in values),
                    "hit": "require" in target and any(eligible(p, target["require"]) for p in values),
                }
            )
            if rejected:
                break
        episodes.append(Episode(case, rows))
    if next(queue, None) is not None:
        raise ValueError(f"Excess {policy} observations")
    return episodes


def read_runs(directory):
    tasks = load_queries(TASKS)
    cases = expand(tasks)
    catalog = {str(p["id"]): p for p in load_catalog()}
    archived = directory.resolve() == SAVED.resolve()
    expected = {"task_sha256": sha(TASKS), "catalog_sha256": sha(CATALOG), "profile": PROFILE}
    keys = ["planner_sha256", "ranker_sha256", "engine", "clip", "runner_sha256", "scorer_sha256"]
    if archived:
        protocol = json.loads((SAVED / "protocol.json").read_text())
        sizes = (len(tasks), len(cases), sum(len(c["turns"]) for c in cases))
        if sizes != (protocol["goals"], protocol["episodes"], protocol["planned_turns"]):
            raise ValueError("Changed generalization suite size")
        if protocol["policies"] != list(POLICIES) or any(protocol[k] != v for k, v in expected.items()):
            raise ValueError("Protocol mismatch")
        expected.update({k: protocol[k] for k in [*keys, "model", "revision"]})
    runs = {}
    names = ("initial", *POLICIES) if archived else POLICIES
    for name in names:
        path = directory / f"{name}.jsonl"
        meta, *rows = load_queries(path)
        initial = name == "initial"
        policy = "local" if initial else name
        if meta["policy"] != policy:
            raise ValueError(f"Wrong policy in {path.name}")
        if archived and datetime.fromisoformat(meta["started"]) < datetime.fromisoformat(
            protocol["tasks_frozen_utc"]
        ):
            raise ValueError("Run predates the frozen tasks")
        fields = ["task_sha256", "catalog_sha256", "profile", *keys]
        if initial:
            # The historic client lacks the later configuration switch for forcing local rules.
            fields.remove("scorer_sha256")
            fields.remove("planner_sha256")
            before = load_queries(SAVED.parent / "decisions" / "initial-validation.jsonl")[0]
            if before["planner_sha256"] != meta["planner_sha256"]:
                raise ValueError("Wrong historical control")
        if policy != "local":
            fields.extend(("model", "revision", "tool_prefix", "torch", "transformers", "threads"))
        for key in fields:
            if expected.setdefault(key, meta[key]) != meta[key]:
                raise ValueError(f"Mismatched {key} in {path.name}")
        runs[name] = replay(policy, cases, rows, catalog)
    return runs


def fraction(group):
    return f"{sum(c.passed for c in group)}/{len(group)}"


def paired(pairs):
    """Keep the four variants of a goal together when resampling signed differences."""
    deltas = defaultdict(list)
    gains = losses = both = neither = 0
    for a, b in pairs:
        if a.case["task"] != b.case["task"]:
            raise ValueError("Different shopping goals in a pair")
        deltas[a.case["task"]].append(int(b.passed) - int(a.passed))
        gains += b.passed and not a.passed
        losses += a.passed and not b.passed
        both += a.passed and b.passed
        neither += not a.passed and not b.passed
    changes = [100 * mean(group) for group in deltas.values()]
    n = len(changes)
    rng = Random(48192)
    sims = sorted(sum(rng.choices(changes, k=n)) / n for _ in range(10_000))
    return [both, gains, losses, neither, f"{mean(changes):+.1f}", f"{sims[249]:+.1f} to {sims[9749]:+.1f}"]


def variants(episodes, dimension):
    labels = WORDING if dimension == "wording" else LANGUAGES
    return zip(*([ep for ep in episodes if ep.case[dimension] == v] for v in labels), strict=True)


def table(header, rows):
    return "\n".join(
        "| " + " | ".join(str(v) for v in row) + " |" for row in [header, ["---"] * len(header), *rows]
    )


def breakdown(episodes):
    by_task = Counter(ep.case["task"] for ep in episodes if ep.passed)
    robust = sum(n == len(WORDING) * len(LANGUAGES) for n in by_task.values())
    by_style = [
        fraction([ep for ep in episodes if ep.case["language"] == lang and ep.case["wording"] == style])
        for lang in LANGUAGES
        for style in WORDING
    ]
    return [fraction(episodes), *by_style, robust]


def model_use(episodes):
    rows = [r for ep in episodes for r in ep.rows]
    return [
        len(rows),
        sum(bool(r["calls"]) for r in rows),
        sum(len(r["calls"]) for r in rows),
        sum(r["fallback"] for r in rows),
        sum(r["response"] is None for r in rows),
        sum(all(r["checks"].get("tool_sequence", False) for r in ep.rows) for ep in episodes),
    ]


def price_summary(episodes):
    observed = [
        row
        for ep in episodes
        for row in ep.rows
        if "protect" in ep.case["turns"][row["turn"] - 1] and row["response"] is not None
    ]
    return [
        len(observed),
        sum(not r["checks"]["protected"] for r in observed),
        sum(bool(r["response"]["products"]) for r in observed),
        sum(r["outside"] for r in observed),
    ]


def decisions(episodes):
    out = []
    for style in WORDING:
        group = [
            ep
            for ep in episodes
            if ep.case["family"] == "decisions"
            and ep.case["wording"] == style
            and "priority" in ep.case["turns"][-1]
        ]
        hits = sum(ep.rows[-1]["checks"].get("decision", False) for ep in group)
        out.append(f"{hits}/{len(group)}")
    implicit = [ep for ep in episodes if ep.case["family"] == "implicit"]
    hits = sum(ep.rows[-1]["hit"] for ep in implicit)
    no_cards = sum(not (ep.rows[-1]["response"] or {}).get("products") for ep in implicit)
    wrong = len(implicit) - hits - no_cards
    return [*out, f"{hits}/{len(implicit)}", fraction(implicit), wrong, no_cards]


def reviewed(name, episodes):
    subset = [ep for ep in episodes if ep.case["task"] == "equal-prices"]
    cases = [review_range(ep.case) for ep in subset]
    observations = [row for ep in subset for row in ep.rows]
    catalog = {str(p["id"]): p for p in load_catalog()}
    rescored = replay("local" if name == "initial" else name, cases, observations, catalog)
    clean = [ep for ep in episodes if ep.case["task"] != "equal-prices"]
    updated = clean + rescored
    by_style = [fraction([ep for ep in updated if ep.case["wording"] == w]) for w in WORDING]
    return [fraction(episodes), fraction(updated), *by_style, fraction(clean)]


def choice_diagnostic(directory, local):
    meta, *rows = load_queries(directory / "choice-probe.jsonl")
    if meta != {"provider": "labelled_priority", "local_sha256": sha(directory / "local.jsonl")}:
        raise ValueError("Choice probe does not match the local control")
    cases = choice_cases([ep.case for ep in local])
    controls = {ep.case["id"]: ep for ep in local}
    catalog = {str(p["id"]): p for p in load_catalog()}
    counts = {style: Counter() for style in WORDING}
    for case, row in zip(cases, rows, strict=True):
        if row["episode"] != case["id"]:
            raise ValueError("Unpaired choice probe")
        reference = controls[case["id"]].rows
        expected = Expected()
        for turn, original in zip(case["turns"][:-1], reference[:-1], strict=True):
            expected.score(turn, original["response"], catalog)
        response = row["response"]
        target = case["turns"][-1]
        if (
            len(reference) == 1
            and response["agent"]["visible_ids"] != reference[0]["response"]["agent"]["visible_ids"]
        ):
            raise ValueError("Candidate slate changed in choice probe")
        success = expected.score(target, response, catalog)["checks"]["decision"]
        prior = reference[-1]["checks"]["decision"]
        offered = (
            len(row["offers"]) == len(target["tools"].split()) and "choose_product" in row["offers"][-1]
        )
        tally = counts[case["wording"]]
        tally["local"] += prior
        tally["probe"] += success
        if not prior:
            if success:
                tally["rescued"] += 1
            elif not offered:
                tally["unavailable"] += 1
            elif response["agent"]["fallback"] == "planner":
                tally["rejected"] += 1
            else:
                tally["wrong"] += 1
    return [
        [style, c["local"], c["probe"], c["rescued"], c["unavailable"], c["rejected"], c["wrong"]]
        for style, c in counts.items()
    ]


def first_failure(ep):
    for row in ep.rows:
        if not row["passed"]:
            failed = ", ".join(k for k, ok in row["checks"].items() if not ok)
            return f"{row['turn']} · {failed}"
    return "pass"


def details(runs, directory):
    rows = []
    for group in zip(*runs.values(), strict=True):
        c = group[0].case
        rows.append([c["id"], c["task"], c["language"], c["wording"], *map(first_failure, group)])
    return (
        "# First failed checks by dialogue\n\n"
        "Cells show the first failed turn and every check it missed under the frozen labels. "
        "Each group of four rows shares a goal. The sensitivity check for g-093 through g-096 is "
        f"in [the scorecard](scores.md#label-audit). See the [task file]({Path(relpath(TASKS, directory)).as_posix()}) "
        "for the text and labels.\n\n" + table(["ID", "Goal", "Language", "Wording", *runs], rows) + "\n"
    )


def render(runs, directory):
    def summary(header, function):
        return table(["Policy", *header], [[name, *function(eps)] for name, eps in runs.items()])

    families = list(dict.fromkeys(e.case["family"] for e in runs["selective"]))
    grouped = []
    for family in families:
        arms = [[e for e in eps if e.case["family"] == family] for eps in runs.values()]
        calls = [
            sum(len(r["calls"]) for ep in runs[p] if ep.case["family"] == family for r in ep.rows)
            for p in ("selective", "hybrid")
        ]
        grouped.append([family, *map(fraction, arms), *calls])

    probes = []
    checks = ("accepted", "tool_sequence", "context", "decision", "reference", "intent", "protected")
    for name, eps in runs.items():
        valid = [ep for ep in eps if ep.setup_ok]
        errors = Counter(k for ep in valid for k, v in ep.rows[-1]["checks"].items() if not v)
        probes.append([name, len(eps) - len(valid), fraction(valid), *(errors[k] for k in checks)])

    comparisons = []
    contrasts = [("local", p) for p in POLICIES if p != "local"]
    if "initial" in runs:
        contrasts.insert(0, ("initial", "local"))
    contrasts.append(("selective", "hybrid"))
    for first, second in contrasts:
        pairs = zip(runs[first], runs[second], strict=True)
        comparisons.append([f"{first} → {second}", *paired(pairs)])
    for name, eps in runs.items():
        comparisons.append([f"{name} direct → conversational", *paired(variants(eps, "wording"))])
    comparisons.append(["selective EN → ZH", *paired(variants(runs["selective"], "language"))])

    return (
        "\n\n".join(
            [
                "# Paired generalization scores",
                (
                    "A pass requires every planned turn to satisfy all applicable checks. "
                    "Each goal appears in English and Chinese with two wordings of the final request. "
                    "All tables use the frozen labels unless marked otherwise. [First failed checks](cases.md)."
                ),
                summary(
                    [
                        "Complete",
                        "EN direct",
                        "EN conversational",
                        "ZH direct",
                        "ZH conversational",
                        "Goals passing 4/4",
                    ],
                    breakdown,
                ),
                "## Goal families",
                table(["Family", *runs, "Selective calls", "Hybrid calls"], grouped),
                "## Model use",
                (
                    "A model turn can include a second call after search. A rejection without recovery ends that dialogue. "
                    "The last column counts dialogues with the expected actions throughout, ignoring all other checks."
                ),
                summary(
                    [
                        "Attempted turns",
                        "Model turns",
                        "Calls",
                        "Local recoveries",
                        "Rejections",
                        "Tools only",
                    ],
                    model_use,
                ),
                "## Paired differences",
                (
                    "Wins and losses are for the second condition. The interval is the central 95% of 10,000 bootstrap "
                    "draws of whole goals with replacement (seed 48192). All variants of a goal move together. "
                    "Differences and intervals are in percentage points. This measures sensitivity to the sampled "
                    "goals, with no estimate of the distribution of live requests."
                ),
                table(
                    ["Comparison", "Both pass", "Wins", "Losses", "Both fail", "Difference", "Interval"],
                    comparisons,
                ),
                "## Final request after successful setup",
                (
                    "One-turn requests have an empty setup. A failed setup is excluded only in this table. "
                    "A rejected final action counts as a failure. A turn can fail several checks. "
                    "For example, incorrect filters can fail both context and price protection."
                ),
                table(
                    [
                        "Policy",
                        "Setup failed",
                        "Complete given setup",
                        "Rejected",
                        "Wrong tools",
                        "State errors",
                        "Choice errors",
                        "Reference errors",
                        "Category errors",
                        "Weaker bounds",
                    ],
                    probes,
                ),
                "## Choices and category retrieval",
                (
                    "Choice checks require the correct product, scope, ordering, criterion and selection on the final "
                    "turn of the seven decision goals with a stated priority. Earlier errors can still fail the full dialogue. "
                    "The eighth decision goal requires clarification. Category Hit@3 needs at least one returned item "
                    "of the requested type. Full success requires every item to match along with the action and state. "
                    "Wrong type counts nonempty pages with zero hits. No cards includes rejections."
                ),
                summary(
                    [
                        "Direct choice",
                        "Conversational choice",
                        "Implicit Hit@3",
                        "Implicit complete",
                        "Implicit wrong type",
                        "Implicit no cards",
                    ],
                    decisions,
                ),
                "## Diagnostic with the labelled priority",
                (
                    "After the main experiment, a test provider attempted the labelled price or rating "
                    "choice on the same local setup. This uses no language model. The server still controls "
                    "the candidate scope and validates every proposal. The last four columns partition the "
                    "failed local choices by what happened under this intervention."
                ),
                table(
                    [
                        "Wording",
                        "Local correct",
                        "Probe correct",
                        "Rescued",
                        "Tool unavailable",
                        "Offered but rejected",
                        "Executed but wrong",
                    ],
                    choice_diagnostic(directory, runs["local"]),
                ),
                "## Price protection",
                (
                    "Count each answered turn with an annotated numeric bound once, including repeated setups. "
                    "Missing or weaker filters can occur even if no cards are returned. A price violation means a "
                    "displayed catalog price was outside the allowed interval, including an excluded endpoint. "
                    "Unreached or rejected turns lack a response and are omitted."
                ),
                summary(
                    [
                        "Bounded responses",
                        "Missing or weaker filter",
                        "Returned cards",
                        "Any price outside",
                    ],
                    price_summary,
                ),
                "## Label audit",
                (
                    "The frozen first turn of `equal-prices` says 68 to 70 in both languages, but its two lower-bound "
                    "labels say 70. The corrected column changes only those lower bounds to 68 during offline scoring. "
                    "The last column removes all four variants. Neither check changes any request or response."
                ),
                table(
                    [
                        "Policy",
                        "Frozen",
                        "Corrected range",
                        "Corrected direct",
                        "Corrected conversational",
                        "Goal excluded",
                    ],
                    [[name, *reviewed(name, eps)] for name, eps in runs.items()],
                ),
                "## Observation files",
                table(
                    ["Run", "SHA-256"],
                    [
                        [f"[{name}]({name}.jsonl)", f"`{sha(directory / f'{name}.jsonl')}`"]
                        for name in (*runs, "choice-probe")
                    ],
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=SAVED)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    runs = read_runs(args.dir)
    for filename, text in (("scores.md", render(runs, args.dir)), ("cases.md", details(runs, args.dir))):
        path = args.dir / filename
        if args.verify:
            if path.read_text(encoding="utf-8") != text:
                raise SystemExit(f"Report does not match observations in {path}")
        else:
            path.write_text(text, encoding="utf-8")
    print(", ".join(f"{name} {fraction(eps)}" for name, eps in runs.items()))


if __name__ == "__main__":
    main()
