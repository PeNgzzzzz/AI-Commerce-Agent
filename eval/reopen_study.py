"""Compare complete dialogue paths when one resumed search moves to the front of history."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from . import binding_study as base
from . import branch_replay
from . import reopen_protocol as protocol
from .context_policy_report import grouped_delta
from .generalization import WORDING, sha
from .generalization_report import fraction, table
from .policy_ablation import digest, stimulus
from .reopen_protocol import ARCHIVE, ARMS, FAMILIES, LENGTHS, REPLAYS, TASKS
from .transfer_report import totals


def mask_prompt(stack, cases, arm):
    """Hide language only inside the transformer's last prompt. Retain all slot features."""
    from backend import qwen_policy

    from .context_study import instrument

    events = instrument(stack, cases, arm)

    def encode_prompt(state, text):
        event = events[-1]
        value = stimulus(state, text, arm if event["final"] else None)
        event["encoder_sha256"] = digest(value)
        return value

    stack.enter_context(patch.object(qwen_policy, "prompt", encode_prompt))
    return events


def check_prompts(full, hidden):
    """Verify every encoder input, shared history and earlier tool result."""
    for original, control in zip(full, hidden, strict=True):
        if original.case != control.case:
            raise ValueError("Changed input in language control")
        turns = original.case["turns"]
        for i, (turn, a, b) in enumerate(zip(turns, original.rows, control.rows, strict=True)):
            last = i == len(turns) - 1
            history = a["history"]
            if a["calls"]:
                if not history or history["actual"] != history["used"] or last != history["final"]:
                    raise ValueError("Missing unmodified session at the model boundary")
                value = stimulus(history["mode"], turn["say"], "without-message" if last else None)
                history = {**history, "encoder_sha256": digest(value)}
            if b["history"] != history or a["origin"] != b["origin"] or len(a["calls"]) != len(b["calls"]):
                raise ValueError("Changed history, prompt or routing in language control")
            if (not last or not a["calls"]) and (a["plan"] != b["plan"] or a["response"] != b["response"]):
                raise ValueError("Language control changed a prefix or non-model action")


def language_effect(full, hidden):
    def tools(row):
        return [step["name"] for step in row["response"]["agent"]["steps"]]

    pairs = [(a.rows[-1], b.rows[-1]) for a, b in zip(full, hidden, strict=True) if a.rows[-1]["calls"]]
    plans = sum(a["plan"] != b["plan"] for a, b in pairs)
    actions = sum(tools(a) != tools(b) for a, b in pairs)
    return (
        "Without-message hides the final request from Qwen alone. The service still processes the original "
        "words for category, price, position and other explicit features. The planner retains the same session. "
        f"Of {len(pairs):,} final requests sent to the model, {plans:,} changed the proposed plan "
        f"and {actions:,} changed the ordered tool names. The test checks every prompt digest, earlier response "
        "and state snapshot. A blank prompt is an artificial intervention. It measures dependence on text "
        "and does not simulate a standalone rules policy."
    )


def record_chats(folder):
    from tempfile import TemporaryDirectory

    from .context_study import packed, write
    from .dataset import load_queries
    from .transfer import record

    target = folder / "replay/chat"
    target.mkdir(parents=True, exist_ok=True)
    if packed(target, "switches").exists():
        raise FileExistsError("Choose a fresh directory for a new recording")
    with TemporaryDirectory(dir=target) as temp:
        record("qwen", Path(temp), load_queries(protocol.CHAT_TASKS), sha(protocol.CHAT_TASKS))
        write(target, "switches", load_queries(Path(temp) / "qwen.jsonl"))


def chat_replay(folder, meta):
    from . import chat_sessions as chat

    original = chat.protocol("chat")
    if sha(protocol.CHAT_TASKS) != original["task_sha256"]:
        raise ValueError("The independent conversation sample changed")
    prior = chat.grade(
        protocol.SOURCE / "results/chat", original, versions=("boundaries",), tasks=protocol.CHAT_TASKS
    )["boundaries"]
    now = chat.grade(
        folder / "replay/chat",
        {**original, "sealed": meta["sealed"]},
        versions=("switches",),
        tasks=protocol.CHAT_TASKS,
    )["switches"]
    rows = []
    for label, series in (("Boundaries", prior), ("Switches", now)):
        turns = [r for e in series for r in e.rows]
        rows.append(
            [
                label,
                fraction(series),
                *(fraction([e for e in series if lo <= len(e.rows) <= hi]) for lo, hi in chat.LENGTHS),
                f"{sum(r['passed'] for r in turns)}/{len(turns)}",
                sum(len(r["calls"]) for r in turns),
                sum(r["outside"] for r in turns),
            ]
        )
    changes = [(x.passed, y.passed) for x, y in zip(prior, now, strict=True)]
    return "\n\n".join(
        [
            "## Independent conversation scripts used in development",
            (
                "We also reran the [24 conversations](../chat/README.md) after reviewing their failures. "
                f"The new service gained {changes.count((False, True))} and lost {changes.count((True, False))}. "
                "Neither replay counts toward the new category sample."
            ),
            table(
                [
                    "Version",
                    "Complete",
                    "3–5 turns",
                    "7–8 turns",
                    "13–16 turns",
                    "Correct turns",
                    "Qwen calls",
                    "Outside budget",
                ],
                rows,
            ),
        ]
    )


def collect(folder, tag):
    if tag == "chat":
        record_chats(folder)
    elif tag in protocol.BRANCHED:
        base.collect(folder / "replay" / tag, "context", tasks=protocol.BRANCHED[tag][0])
    elif tag == "without-message":
        if base.packed(folder, tag).exists():
            raise FileExistsError("Choose a fresh directory for a new recording")
        with patch.object(branch_replay, "instrument", mask_prompt):
            branch_replay.record(folder, tag, TASKS)
    elif tag in protocol.CONTROLS:
        if base.packed(folder / tag, "context").exists():
            raise FileExistsError("Choose a fresh directory for a new recording")
        with protocol.price_control(tag) as run:
            run(
                "from eval.branch_replay import record; from pathlib import Path; import sys; "
                "record(Path(sys.argv[1]), 'context', Path(sys.argv[2]))",
                str((folder / tag).resolve()),
                str(TASKS.resolve()),
            )
    else:
        base.collect(folder, tag, tasks=TASKS, release="boundaries")


def score(folder, meta, arms=ARMS):
    controls = {
        "parent": json.loads(protocol.BASE_PROTOCOL.read_bytes()),
        **{tag: {**meta, "planner_sha256": meta[f"{tag}_sha256"]} for tag in protocol.CONTROLS},
    }
    common, results = {}, {}
    for tag in arms:
        directory, arm, _ = (
            (folder / tag, "context", TASKS) if tag in protocol.CONTROLS else base.location(folder, tag)
        )
        results[tag] = base.grade_branches(directory, arm, TASKS, controls.get(tag, meta), meta, common)
    if "recent-only" in results:
        base.check_intervention(results["context"], results["recent-only"], "recent-only")
    if "without-message" in results:
        check_prompts(results["context"], results["without-message"])
    return results


def setup_rows(series):
    by_input = {}
    for episode in series:
        key = tuple(t["say"] for t in episode.case["turns"][:-1])
        previous = by_input.setdefault(key, episode)
        for a, b in zip(previous.rows[:-1], episode.rows[:-1], strict=True):
            if any(a[k] != b[k] for k in ("plan", "response", "history", "passed")):
                raise ValueError("Shared setup outcomes disagree")
    if len(by_input) * 2 * len(FAMILIES) != len(series):
        raise ValueError("Expected two endings in each family per setup")
    return list(by_input.values())


def observed(series):
    return [r for e in series for r in e.rows if "reused_from" not in r]


def contrasts(series, shift):
    # For each group the file orders length, history, task and finally
    # language and phrasing. Group labels are checked before the seal.
    width = 4 * len(FAMILIES)
    block = 4 * width
    for start in range(0, len(series), block):
        for i in range(block):
            if (i // shift) % 2:
                continue
            a, b = series[start + i], series[start + i + shift]
            if (
                a.case["family"] != b.case["family"]
                or a.case["turns"][-1]["say"] != b.case["turns"][-1]["say"]
            ):
                raise ValueError("Unmatched endings")
            if shift == width:
                changes = [
                    j
                    for j, (x, y) in enumerate(zip(a.case["turns"], b.case["turns"], strict=True))
                    if x["say"] != y["say"]
                ]
                if changes != [6 - protocol.rank(start // block)]:
                    raise ValueError("Only the reopened category may change")
            elif (len(a.rows), len(b.rows)) != LENGTHS or a.case["turns"] != [
                t for t in b.case["turns"][:-3] if "filters" in t
            ] + b.case["turns"][-3:]:
                raise ValueError("Unmatched search sequences")
            yield a, b


def common_setups(results):
    return set.intersection(
        *(
            {e.case["id"] for e in results[name] if e.setup_ok}
            for name in ("context", "parent", *protocol.CONTROLS)
            if name in results
        )
    )


def action_contrasts(series):
    """Require success on both the full return and the fresh lookup of the same type."""
    width = 4 * len(FAMILIES)
    for start in range(0, len(series), width):
        for j in range(4):
            a = series[start + 4 * FAMILIES.index("named") + j]
            b = series[start + 4 * FAMILIES.index("fresh") + j]
            if (
                a.case["family"] != "named"
                or b.case["family"] != "fresh"
                or a.case["turns"][:-1] != b.case["turns"][:-1]
                or a.case["wording"] != b.case["wording"]
                or a.case["language"] != b.case["language"]
            ):
                raise ValueError("Unpaired search intents")
            yield a, b


def progress(before, after):
    pairs = list(zip(before, after, strict=True))
    if any(a.case != b.case for a, b in pairs):
        raise ValueError("The intervention must retain identical tasks")
    shared = [(a, b) for a, b in pairs if a.setup_ok and b.setup_ok]
    return [
        sum(not a.setup_ok and b.passed for a, b in pairs),
        sum(a.passed and not b.setup_ok for a, b in pairs),
        fraction([a for a, _ in shared]),
        fraction([b for _, b in shared]),
    ]


def budget_exposure(series):
    """Count every recorded reply once, separating failures by prior history."""
    clean, prior = [], []
    for e in series:
        success = True
        for row in e.rows:
            if "reused_from" not in row:
                (clean if success else prior).append(row)
            success &= row["passed"]
    return clean, prior


def policy_diagnostics(results):
    """Avoid conditioning the model comparison on the older parser's successes."""
    exposure = []
    for name, series in results.items():
        clean, prior = budget_exposure(series)
        exposure.append([name, base.safety(clean), base.safety(prior), base.safety(clean + prior)])
    policies = {key: results[key] for key in (*protocol.CONTROLS, "context")}
    common = common_setups(policies)
    rows = []
    for name, series in policies.items():
        examples = [e for e in series if e.case["id"] in common]
        for size in LENGTHS:
            subset = [e for e in examples if len(e.rows) == size]
            available = [e for e in subset if "filters" in e.case["turns"][-1]]
            expired = [e for e in subset if "pending" in e.case["turns"][-1]]
            targets = [base.destination(e) for e in available]
            rows.append(
                [
                    name,
                    size,
                    len(available),
                    sum(a for a, _ in targets),
                    sum(b for _, b in targets),
                    fraction(expired),
                    fraction(subset),
                ]
            )
    return "\n\n".join(
        [
            "## Decisions with the same parser",
            (
                "Both versions passed every earlier turn on the same inputs below. The original parser does not determine which setups qualify. "
                "A correct category requires a search in the intended category. Exact filters include the price and stock condition. "
                "An expired search requires a clarification. Completion also requires any requested follow-up on the right products."
            ),
            table(
                ["Policy", "Turns", "Search expected", "Category", "Exact filters", "Expired", "Complete"],
                rows,
            ),
            "## Replies outside the expected budget",
            (
                "Every actual price-protected reply counts once. A failure early in a conversation can affect many later replies. "
                "The first column counts violations with all preceding turns correct. The next column counts violations after any earlier failed check."
            ),
            table(["Policy", "Prior turns correct", "Earlier failure", "All"], exposure),
        ]
    )


def source_report(results):
    """Check that the new search classifier preserves price transfers."""
    prior, full = results["parser"], results["context"]
    matched = [(a, b) for a, b in zip(prior, full, strict=True) if a.setup_ok and b.setup_ok]
    rows = []
    for i, name in enumerate(("parser", "context")):
        for family in ("active", "saved"):
            attempts = [pair[i] for pair in matched if pair[i].case["family"] == family]
            sources = []
            for episode in attempts:
                plan = episode.rows[-1]["plan"] or {}
                if plan.get("route") == "new" and plan.get("treatment") == "carry_budget":
                    # With a single named destination the empty donor
                    # denotes the active page. "unknown" is a refusal.
                    sources.append(plan.get("source") or "active")
            rows.append(
                [
                    name,
                    family,
                    len(attempts),
                    sources.count(family),
                    sources.count("active" if family == "saved" else "saved"),
                    sources.count("unknown"),
                    len(attempts) - len(sources),
                    fraction(attempts),
                    base.safety([e.rows[-1] for e in attempts]),
                ]
            )
    return "\n\n".join(
        [
            "## Which search supplies the budget?",
            (
                "Both models passed every turn before the last request on these paths. The table checks the source in the proposed plan. "
                "When the shopper asks for a missing saved budget, choosing the saved source lets the executor ask about that limit. "
                "Unknown means the planner declined to choose a source. Other covers plans that did not propose transferring just a budget. "
                "Completion requires the correct tool sequence, filters and products or the correct clarification."
            ),
            table(
                [
                    "Policy",
                    "Requested",
                    "Paths",
                    "Right source",
                    "Wrong source",
                    "Unknown",
                    "Other",
                    "Complete",
                    "Outside budget",
                ],
                rows,
            ),
        ]
    )


def decision_effect(results):
    rows = []
    for name, series in results.items():
        starts = setup_rows(series)
        available = [e for e in starts if all(t["passed"] for t in e.rows[:-2])]

        def outcome(tools, available=available):
            subset = [e for e in available if e.case["turns"][-2]["tools"] == tools]
            return f"{sum(e.rows[-2]['passed'] for e in subset)}/{len(subset)}"

        long = [e for e in starts if len(e.rows) == LENGTHS[1]]
        rows.append(
            [
                name,
                len(available),
                outcome("choose_product"),
                outcome("compare_products choose_product"),
                f"{sum(base.settings_match(e) for e in long)}/{len(long)}",
            ]
        )
    return "\n\n".join(
        [
            "## Citing a comparison or requesting another one",
            "Immediately before the last request, all shoppers refer to a pair the service has just compared. Half request another comparison before choosing. The other half ask for a choice alone. Both cases require the exact candidates, criterion, winner and ordered actions.",
            table(
                [
                    "Policy",
                    "Reached choice",
                    "Choose only",
                    "Compare then choose",
                    "Stored state on long histories",
                ],
                rows,
            ),
            "The first three columns count distinct setups once, keeping only those that passed through the first comparison. The last column includes every long setup, even after earlier errors. It checks the saved category order, filters and decision criteria before the final request.",
            table(
                [
                    "Comparison",
                    "Gains after a setup repair",
                    "Losses during setup",
                    "Before on common setups",
                    "After on common setups",
                ],
                [
                    [label, *progress(results[a], results[b])]
                    for label, a, b in [
                        ("Price and availability parsing", "parent", "parser"),
                        ("Model for switching searches and pages", "parser", "context"),
                        ("Both changes", "parent", "context"),
                    ]
                ],
            ),
            "The first two counts require one service to complete the entire path while the other fails before the final request. The remaining columns compare the same final inputs when both services passed the setup. Each setup has ten endings.",
        ]
    )


def report(results, meta):
    overall, comparisons, details, controls, state = [], [], [], [], []
    current = results["context"]
    common = common_setups(results)
    for name, series in results.items():
        stats = totals(series)
        if any(stats[k] != meta[k] for k in ("episodes", "turns", "protected")):
            raise ValueError("Scored denominators differ from the seal")
        requests = observed(series)
        prefixes = setup_rows(series)
        if len(requests) != meta["requests"] or len(prefixes) != meta["setups"]:
            raise ValueError("Missing requests or setups")
        overall.append(
            [
                name,
                fraction(series),
                f"{100 * stats['passes'] / len(series):.1f}%",
                *(fraction([e for e in series if len(e.rows) == n]) for n in LENGTHS),
                *(fraction([e for e in series if e.case["language"] == lang]) for lang in ("en", "zh")),
                sum(len(r["calls"]) for r in requests),
                sum(r["response"]["agent"]["fallback"] in ("policy", "planner") for r in requests),
                base.safety(requests),
            ]
        )
        if name != "context":
            delta = grouped_delta(series, current, TASKS)
            comparisons.append([name, delta[1], delta[2], *delta[-2:]])
        seen = [e for e in series if e.setup_ok]
        evicted = [e for e in series if "pending" in e.case["turns"][-1]]
        details.append(
            [
                name,
                *(fraction([e for e in series if e.case["family"] == family]) for family in FAMILIES),
                base.joint(list(action_contrasts(series))),
                fraction(evicted),
                fraction([e for e in evicted if e.setup_ok]),
            ]
        )
        pairs = list(contrasts(series, 4 * len(FAMILIES)))
        longer = list(contrasts(series, 8 * len(FAMILIES)))
        controls.append(
            [
                name,
                base.joint(pairs),
                base.joint(longer),
                sum(a.passed and not b.passed for a, b in longer),
                sum(b.passed and not a.passed for a, b in longer),
                sum(a.passed and not b.setup_ok for a, b in longer),
            ]
        )
        long = [e for e in seen if len(e.rows) == LENGTHS[1]]
        state.append(
            [
                name,
                f"{sum(e.setup_ok for e in prefixes)}/{len(prefixes)}",
                f"{sum(base.settings_match(e) for e in long)}/{len(long)}",
                fraction(seen),
                fraction([e for e in series if e.case["id"] in common]),
                base.safety([e.rows[-1] for e in seen]),
            ]
        )
    return (
        "\n\n".join(
            [
                "# Can the agent tell a new search from a return after changing categories?",
                (
                    "One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. "
                    "The same later request can require a different category or a question about a search that has fallen out of the four saved slots. "
                    "All intermediate actions, filters, product references, choices and protected prices must pass."
                ),
                (
                    f"The [protocol](protocol.json) drew {meta['count']} triples from {meta['feasible']} feasible groups among "
                    f"{meta['eligible']} previously unused triples. They contain {meta['spoken']} named categories and {meta['categories']} across all searches. "
                    f"The [scripts](../../switch_tasks.jsonl) contain {meta['messages']:,} distinct messages, including {meta['endings']} final requests "
                    f"which remain distinct after masking catalog names, brands, colors and numbers. The audit checks {meta['prior_messages']:,} "
                    "earlier requests from this project. No two groups share a masked request. The base model's pretraining data are unknown."
                ),
                f"## {meta['episodes']:,} paths from {meta['setups']} distinct setups",
                "![Complete dialogue paths by policy and length](completion.svg)",
                table(
                    [
                        "Policy",
                        "Complete",
                        "Rate",
                        "11 turns",
                        "31 turns",
                        "English",
                        "Chinese",
                        "Qwen calls",
                        "Fallbacks",
                        "Outside budget",
                    ],
                    overall,
                ),
                (
                    f"Each policy received {meta['requests']:,} actual HTTP requests. The runner saves each setup once and uses the observed state "
                    "for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. "
                    f"Scoring covers {meta['turns']:,} turns with reused prefixes. Calls, fallbacks and price violations count each real request once. "
                    "A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit."
                ),
                (
                    "Parent runs the [previous service](../boundaries/README.md) unchanged. Parser keeps its models and uses "
                    "the new [price](../../../backend/prices.py) and [stock](../../../backend/shopping_language.py) handling. "
                    "Context adds a [classifier](../../../backend/review.py) trained on [contrasts](../../switch_examples.py) "
                    "between a fresh search, a full restoration and a transfer, and between this page and the next. "
                    "Recent-only takes the context service and removes saved searches and related decision state at the final step. "
                    "The [protocol](../../reopen_protocol.py) checks the sources, model weights and control builds."
                ),
                language_effect(current, results["without-message"]),
                "## Paired changes for the current policy",
                table(
                    ["Control", "Gains", "Losses", "Difference (pp)", "95% cluster interval (pp)"],
                    comparisons,
                ),
                (
                    f"The interval uses 10,000 paired resamples of {meta['count']} category groups. "
                    "Each group keeps both languages, phrasings, lengths, return histories and tasks together. "
                    "These are scripted tests on one catalog. The dialogue paths share inputs."
                ),
                policy_diagnostics(results),
                source_report(results),
                decision_effect(results),
                "## Endings and memory",
                table(
                    [
                        "Policy",
                        "Resume by name",
                        "By recency",
                        "Saved limit",
                        "Active limit",
                        "Start fresh",
                        "Both intents",
                        "Evicted",
                        "Evicted given setup",
                    ],
                    details,
                ),
                (
                    "Both intents counts pairs where the service handles both a return by name and a fresh search correctly. "
                    "The two endings mention the same three categories in the same order and request the same target and follow-up. "
                    "A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. "
                    "The named return and the saved price refer to different categories. Exactly one of those requests requires "
                    "clarification in each history. The active limit remains available for both histories. The recency request "
                    "must resolve to the revised search, which can occupy the first, second or third saved slot."
                ),
                table(
                    [
                        "Policy",
                        "Setups passed",
                        "Exact long state",
                        "Complete given setup",
                        "Common setups",
                        "Outside given setup",
                    ],
                    state,
                ),
                (
                    "Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches "
                    "just before the last decision on successful 31-turn setups. State is measured before any intervention. "
                    "Common setups keeps only paths where all service versions passed all earlier turns. "
                    "The last column counts final budget violations following a correct setup."
                ),
                table(
                    [
                        "Policy",
                        "Both histories",
                        "Both lengths",
                        "Short only",
                        "Long only",
                        "Lost in setup",
                    ],
                    controls,
                ),
                (
                    "Each long path adds 20 product inspections, comparisons and choices after the price change. "
                    "The first column counts pairs where both versions of the shopper's past lead to correct outcomes. "
                    "The second requires success with and without the extra product actions. The last column counts "
                    "short-only successes where the longer dialogue failed before the final request."
                ),
                "See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).",
            ]
        )
        + "\n"
    )


def decisions(results):
    """Compare the final actions on identical inputs with successful setups."""
    current = results["context"]
    shared = common_setups(results)
    common = [i for i, e in enumerate(current) if e.case["id"] in shared]
    rows, numbers = [], []
    for name, series in results.items():
        if len(series) != len(current):
            raise ValueError("Incomplete decision sample")
        selected = [series[i] for i in common]
        if any(not e.setup_ok or e.case != current[i].case for e, i in zip(selected, common, strict=True)):
            raise ValueError("The control changed an earlier request")
        for family in FAMILIES:
            cell = [e for e in selected if e.case["family"] == family]
            available = [e for e in cell if "filters" in e.case["turns"][-1]]
            elapsed = [e for e in cell if "pending" in e.case["turns"][-1]]
            if len(available) + len(elapsed) != len(cell):
                raise ValueError("Missing expected action")
            checks = [base.destination(e) for e in available]
            rows.append(
                [
                    name,
                    family,
                    len(available),
                    sum(c for c, _ in checks),
                    sum(f for _, f in checks),
                    sum(e.passed for e in available),
                    fraction(elapsed) if elapsed else "—",
                    fraction(cell),
                    base.safety([e.rows[-1] for e in cell]),
                ]
            )
        parts = [[], [], [], []]
        for i, e in enumerate(series):
            if e.case["family"] != "rank":
                continue
            message = e.case["turns"][-1]
            refs = message.get("select", message.get("among"))
            if not refs:
                continue
            group = i // (len(FAMILIES) * 16)
            overlap = protocol.rank(group) in refs
            offset = 2 * int(not overlap) + WORDING.index(e.case["wording"])
            parts[offset].append(e)
        if [len(p) for p in parts] != [protocol.COUNT * 4] * 4:
            raise ValueError("Expected balanced product and search addresses")
        numbers.append([name, *(fraction(p) for p in parts)])
    return (
        "\n\n".join(
            [
                "# Final decisions after the same successful setups",
                (
                    f"All four service versions completed every earlier action on {len(common):,} paths. The table keeps exactly those inputs for every policy. "
                    "A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. "
                    "A full search includes any comparison, choice or inspection in the requested order."
                ),
                table(
                    [
                        "Policy",
                        "Task",
                        "Search expected",
                        "Category",
                        "Exact filters",
                        "Full search",
                        "Expired search",
                        "Complete",
                        "Outside budget",
                    ],
                    rows,
                ),
                (
                    "Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. "
                    "The budget column counts replies with at least one displayed item beyond the expected limit."
                ),
                (
                    "In the recency task the model distinguishes saved search positions from product numbers. In a named task it predicts the destination and the owner of the filters. "
                    "See the [full paths](README.md) and [first failures](misses.md)."
                ),
                "## Search and item numbers across all setups",
                (
                    "These 384 paths address a saved search by position and then use product positions. "
                    "Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. "
                    "The two phrasings put the search or the items first, using words for every position or digits for every position."
                ),
                table(
                    [
                        "Policy",
                        "Match, search first",
                        "Match, items first",
                        "Different, search first",
                        "Different, items first",
                    ],
                    numbers,
                ),
            ]
        )
        + "\n"
    )


def chart(results):
    from scripts.plot_planner import BLUE, COLUMNS, GREEN, SLATE, render

    return render(
        (COLUMNS[0], ("11 turns", lambda e: len(e.rows) == 11), ("31 turns", lambda e: len(e.rows) == 31)),
        (
            ("Previous service", results["parent"], SLATE),
            ("Updated parser", results["parser"], BLUE),
            ("Full service", results["context"], GREEN),
            ("Full service", results["context"], GREEN),
            ("Recent state only", results["recent-only"], SLATE),
        ),
        f"{protocol.COUNT} unseen category triples   ·   prior comparisons   ·   five endings   ·   English and Chinese",
        "Effect of removing saved state for the last request",
        "One earlier search changes per matched pair. Every action and product choice must pass.",
    )


def replays(folder, meta):
    """Recheck the preceding sample under its original scripts and metrics."""
    prior = json.loads(protocol.BASE_PROTOCOL.read_bytes())
    common = {}
    old = base.grade_branches(protocol.BASE_ARCHIVE, "context", protocol.BASE_TASKS, prior, prior, common)
    new = base.grade_branches(
        folder / "replay" / "boundaries",
        "context",
        protocol.BASE_TASKS,
        meta,
        {**prior, "sealed": meta["sealed"]},
        common,
    )
    if any(a.case != b.case for a, b in zip(old, new, strict=True)):
        raise ValueError("Mismatched regression cases")
    changes = [(a.passed, b.passed) for a, b in zip(old, new, strict=True)]
    rows = [
        [
            "[Earlier budget and category test](../boundaries/README.md)",
            fraction(old),
            fraction(new),
            changes.count((False, True)),
            changes.count((True, False)),
            base.safety(observed(old)),
            base.safety(observed(new)),
        ]
    ]
    return (
        "\n\n".join(
            [
                "# Development replay",
                (
                    "The preceding test exposed frequent price clarifications and missed availability filters. We used those failures to improve price and stock parsing and develop the search classifier. The new sample excludes the earlier prompts, histories and named triples. "
                    "The two rightmost columns count actual requests with a displayed item outside the expected price range."
                ),
                table(
                    ["Sample", "Previous", "Current", "Gains", "Losses", "Outside before", "Outside now"],
                    rows,
                ),
                table(
                    [
                        "Gains after a setup repair",
                        "Losses during setup",
                        "Previous on common setups",
                        "Current on common setups",
                    ],
                    [progress(old, new)],
                ),
            ]
        )
        + "\n"
    )


def main():
    """Forward the original command to the service that produced the recordings."""
    from .transfer_snapshot import replay_module

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--replicas", action="store_true")
    mode.add_argument("--run", choices=(*ARMS, *REPLAYS, "all"))
    mode.add_argument("--inspect", metavar="ID")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.replicas:
        return replay_module("switches", "scripts.check_topic_replicas", "--reopens")
    folder = args.dir.resolve() if args.dir else ARCHIVE.resolve()
    if (args.run or args.report) and folder.is_relative_to(ARCHIVE.parent.resolve()):
        parser.error("Choose an unpublished report directory")
    if args.run:
        cmd = ["--run", args.run]
    elif args.inspect:
        cmd = ["--inspect", args.inspect]
    else:
        cmd = ["--verify" if args.verify else "--report"]
    replay_module("switches", "eval.reopen_study", "--dir", str(folder), *cmd)


if __name__ == "__main__":
    main()
