"""Evaluate new conversations that alternate between card actions and category changes."""

import argparse
import os
import shutil
import subprocess
import sys
from collections import Counter
from contextlib import contextmanager
from functools import cache
from itertools import combinations, groupby
from pathlib import Path

from backend.embeddings import load_catalog
from backend.review import CHECKPOINT
from eval import chat_sessions as chat
from eval.dataset import load_queries
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.planner_benchmark import planner_digest
from eval.transfer_snapshot import replay_module, snapshot
from scripts.inspect_navigation import changes, counts

PREVIOUS = chat.TASKS.with_name("journey_tasks.jsonl")
RENEWALS = PREVIOUS.with_name("renewal_tasks.jsonl")
REFERENCES = PREVIOUS.with_name("reference_tasks.jsonl")
EARLIER = (
    chat.TASKS.with_name("chat_tasks.jsonl"),
    chat.DETOURS,
    chat.TASKS,
    PREVIOUS,
    RENEWALS,
    REFERENCES,
)
TASKS = PREVIOUS.with_name("itinerary_tasks.jsonl")
ARCHIVE = chat.ARCHIVE.parent / "itineraries"
BASELINES = ("continuity", "journeys", "renewals", "references")
PARSERS = (
    "backend/shopping_language.py",
    "backend/prices.py",
    "backend/constraints.py",
    "backend/dialogue.py",
    "backend/plan_execution.py",
)
DECODER = (*PARSERS, "backend/context_policy.py", "backend/review.py")
CONTROLS = {"literals": PARSERS, "no-direction": DECODER}
UPDATES = (*CONTROLS, "itineraries")
VERSIONS = (*BASELINES, *UPDATES)


@contextmanager
def service(name):
    with snapshot("references" if name in CONTROLS else name) as root:
        for path in CONTROLS.get(name, ()):
            shutil.copyfile(TASKS.parents[1] / path, root / path)
        if name == "no-direction":
            # Remove only the classifier for the roles of two named categories.
            import numpy as np

            path = root / "backend/data/review_policy.npz"
            if path.is_symlink() or path.samefile(CHECKPOINT):
                raise ValueError("Expected an isolated checkpoint copy")
            with np.load(CHECKPOINT, allow_pickle=False) as checkpoint:
                np.savez(
                    path, **{k: checkpoint[k] for k in checkpoint.files if not k.startswith("direction")}
                )
        yield root


def control_version(name, *, provider=service):
    with provider(name) as root:
        return subprocess.check_output(
            [sys.executable, "-c", "from eval.transfer import planner_digest; print(planner_digest())"],
            text=True,
            cwd=root,
            env=dict(os.environ, PYTHONPATH=".", USE_MOCK_OPENAI="true", PYTHONDONTWRITEBYTECODE="1"),
        ).strip()


def training_inputs(previous):
    """Only the program classifier is fitted for this experiment."""
    import numpy as np

    from eval.request_examples import dataset
    from eval.train_binding import fingerprint

    path = ARCHIVE.parent / "references/versions/review_policy.npz"
    if sha(path) != previous["review_sha256"]:
        raise ValueError("Changes to archived weights")
    _, labels = dataset()
    with np.load(path, allow_pickle=False) as old, np.load(CHECKPOINT, allow_pickle=False) as new:
        added_keys = {k.replace("direction.", "request.") for k in old.files if k.startswith("direction.")}
        added_keys.update(("requests", "request_sha256"))
        if set(old.files) | added_keys != set(new.files) or any(
            not np.array_equal(old[k], new[k]) for k in old.files
        ):
            raise ValueError("Changes outside the request classifier")
        if len(labels) != new["requests"] or fingerprint(labels) != new["request_sha256"].item():
            raise ValueError("Unexpected training inputs for the request classifier")
        return {"inputs": len(labels), "sha256": fingerprint(labels)}


def signature():
    previous = chat.protocol("references")
    code = {p: sha(TASKS.parents[1] / p) for p in previous["code_sha256"]}
    changed = {p for p in code if code[p] != previous["code_sha256"][p]}
    if changed != set(DECODER):
        raise ValueError(f"Unexpected service changes {changed}")
    sources = (
        "journeys.py",
        "chat_sessions.py",
        "context_policy_report.py",
        "comparison_audit.py",
        "eval_agent.py",
        "transfer_report.py",
        "transfer.py",
        "transfer_snapshot.py",
        "followup_contrasts.py",
        "reference_contrasts.py",
        "direction_examples.py",
        "switch_examples.py",
        "train_review.py",
        "results/references/protocol.json",
        "results/references/versions/references.patch",
        "results/references/versions/review_policy.npz",
        "results/references/versions/scripts.patch",
        "request_examples.py",
        "intent_examples.py",
        "retention_examples.py",
        "policy_examples.py",
        "results/renewals/protocol.json",
        "results/renewals/versions/renewals.patch",
        "results/renewals/versions/review_policy.npz",
        "results/renewals/versions/scripts.patch",
        "results/journeys/protocol.json",
        "results/journeys/versions/journeys.patch",
        "results/journeys/versions/review_policy.npz",
        "results/navigation/protocol.json",
        "results/navigation/versions/navigation.patch",
        "results/continuity/protocol.json",
        "../scripts/inspect_navigation.py",
        "../scripts/check_journey_decisions.py",
        "../scripts/audit_renewal_memory.py",
        "../scripts/plot_renewals.py",
        "../tests/test_journeys.py",
        "../tests/test_renewals.py",
        "../tests/test_references.py",
        "../tests/test_itineraries.py",
        "../tests/test_switches.py",
    )
    return {
        "versions": {
            **{key: previous["versions"][key] for key in BASELINES},
            **{key: control_version(key) for key in CONTROLS},
            "itineraries": planner_digest(),
        },
        "memory_turn_limit": 1,
        "review_sha256": sha(CHECKPOINT),
        "request_training": training_inputs(previous),
        "code_sha256": code,
        "measurements": {p: sha(TASKS.parent / p) for p in sources},
        "earlier_sessions": {p.name: sha(p) for p in EARLIER},
        "lengths": [list(pair) for pair in chat.LENGTHS],
        "languages": chat.LANGUAGES,
    }


def category_path(turns):
    """Repeated edits to one category do not create a new itinerary."""
    searches = (
        tuple(sorted(t["filters"]["subcategories"]))
        for t in turns
        if t.get("filters", {}).get("subcategories")
    )
    return tuple(key for key, _ in groupby(searches))


def check_paths(cases, earlier):
    seen = {category_path(c["turns"]) for c in earlier}
    for case in cases:
        path = category_path(case["turns"])
        if path in seen:
            raise ValueError(f"Repeated category sequence in {case['id']}")
        seen.add(path)


def time_away(turns):
    """Number of intervening requests since the last visit to the intended category."""
    last, current = {}, None
    for i, turn in enumerate(turns):
        if "filters" in turn:
            (name,) = turn["filters"]["subcategories"]
            if name != current and name in last:
                yield i, i - last[name] - 1
            current = name
        if current:
            # Choosing, comparing or turning a page is still a visit.
            last[current] = i


def gaps(run):
    """Group by the requested itinerary, keeping any mistakes in the history."""
    for episode in run:
        for i, distance in time_away(episode.case["turns"]):
            yield distance, episode.rows[i], all(r["passed"] for r in episode.rows[:i])


def gap_table(runs):
    rows = []
    for name, episodes in runs.items():
        observations = list(gaps(episodes))
        if len(observations) != sum(
            "Return" in labels for e in episodes for _, labels in changes(e.case["turns"])
        ):
            raise ValueError("Missing category return in distance check")
        for lo, hi, label in ((1, 4, "1–4"), (5, 9, "5–9"), (10, None, "10+")):
            sample = [(row, clean) for d, row, clean in observations if lo <= d and (hi is None or d <= hi)]
            rows.append(
                [
                    name,
                    label,
                    len(sample),
                    sum(row["passed"] for row, _ in sample),
                    sum(clean for _, clean in sample),
                    sum(clean and row["passed"] for row, clean in sample),
                ]
            )
    return table(
        ["Service", "Turns away", "Returns", "Correct", "Correct history", "Correct history and return"],
        rows,
    )


ORDERS = ("Target first", "Source first")


def named_transfers(turns):
    """Validate the human labels against the intended history, independent of the planner."""
    from backend.dialogue import TOPIC_LIMIT

    recent = {}
    active = None
    for i, turn in enumerate(turns):
        fields = turn.get("filters")
        if "budget_from" in turn or "target_first" in turn:
            source = turn.get("budget_from")
            if not fields or type(turn.get("target_first")) is not bool or source not in recent:
                raise ValueError(f"Missing direction or unavailable budget source at turn {i + 1}")
            (target,) = fields["subcategories"]
            if target in (source, active) or turn["tools"].split()[0] != "search_products":
                raise ValueError(f"Expected a switch to a different category at turn {i + 1}")
            borrowed = {k: recent[source][k] for k in ("max_price", "max_inclusive")}
            if fields != {"subcategories": [target], **borrowed}:
                raise ValueError(f"Expected only the source price constraint at turn {i + 1}")
            if target in recent and all(recent[target].get(k) == v for k, v in borrowed.items()):
                raise ValueError(f"Budget transfer indistinguishable from recall at turn {i + 1}")
            yield i, ORDERS[0 if turn["target_first"] else 1]
        if fields:
            (active,) = fields["subcategories"]
            recent.pop(active, None)
            recent[active] = fields
            if len(recent) > TOPIC_LIMIT + 1:
                del recent[next(iter(recent))]


@cache
def training_categories():
    """Catalog nouns sampled by the direction, transition and new request classifiers."""
    from eval.intent_examples import articles

    return frozenset(name for name, _, _ in articles())


def novel_names(turn):
    (target,) = turn["filters"]["subcategories"]
    return len({target, turn["budget_from"]} - training_categories())


def check_category_split(cases):
    groups = Counter()
    for case in cases:
        turns = case["turns"]
        groups.update(novel_names(turns[i]) for i, _ in named_transfers(turns))
    if groups[0] or min(groups[1], groups[2]) < 8:
        raise ValueError(
            "Use at least eight transfers each with one and two names outside the training set"
        )
    return {"sampled_categories": sorted(training_categories()), "one": groups[1], "both": groups[2]}


def check_pairs(cases, earlier, products):
    """New labels must avoid earlier two-name messages even in reverse order."""
    from backend.constraints import CatalogVocabulary
    from backend.context_policy import named_spans

    vocabulary = CatalogVocabulary(products)
    prior = set()
    for case in earlier:
        for turn in case["turns"]:
            mentions = {name for _, _, name in named_spans(turn["say"], vocabulary)}
            prior.update(frozenset(pair) for pair in combinations(mentions, 2))
            # Include known labels even for aliases missed by the catalog.
            if "budget_from" in turn:
                (target,) = turn["filters"]["subcategories"]
                prior.add(frozenset((turn["budget_from"], target)))
    seen = set()
    for case in cases:
        for i, _ in named_transfers(case["turns"]):
            turn = case["turns"][i]
            (target,) = turn["filters"]["subcategories"]
            pair = frozenset((turn["budget_from"], target))
            if pair in seen or pair in prior:
                raise ValueError(f"Repeated transfer pair in {case['id']} at turn {i + 1}")
            seen.add(pair)
    return {"earlier": len(prior), "new": len(seen)}


def transfer_table(runs, *, split=False):
    rows = []
    for name, episodes in runs.items():
        groups = {order: Counter() for order in (("One", "Both") if split else ORDERS)}
        for episode in episodes:
            turns = episode.case["turns"]
            for i, order in named_transfers(turns):
                row = episode.rows[i]
                agent = row["response"]["agent"]
                first = agent["steps"][0] if agent["steps"] else {}
                expected = turns[i]["filters"]
                found = (
                    first.get("name") == "search_products"
                    and first.get("status") == "ok"
                    and agent["filters"].get("subcategories") == expected["subcategories"]
                )
                if split:
                    order = {1: "One", 2: "Both"}[novel_names(turns[i])]
                groups[order].update(
                    requests=1,
                    category=int(found),
                    filters=int(found and agent["filters"] == expected),
                    passed=int(row["passed"]),
                )
        for order, c in groups.items():
            rows.append([name, order, c["requests"], c["category"], c["filters"], c["passed"]])
    return table(
        [
            "Service",
            "Names outside training list" if split else "Mention order",
            "Requests",
            "Category",
            "Exact filters",
            "Correct turns",
        ],
        rows,
    )


def design(tasks=TASKS, *, prior=EARLIER, extra=()):
    if sha(REFERENCES) != chat.protocol("references")["task_sha256"]:
        raise ValueError("The preceding conversations have changed")
    cases, products = load_queries(tasks), load_catalog()
    chat.validate(cases, products)
    earlier = [case for path in prior for case in load_queries(path)]
    check_paths(cases, earlier)
    orders = Counter(order for c in cases for _, order in named_transfers(c["turns"]))
    if any(orders[key] < 8 for key in ORDERS):
        raise ValueError("Include at least eight named budget transfers in each mention order")
    for lo, hi in chat.LENGTHS:
        group = [c for c in cases if lo <= len(c["turns"]) <= hi]
        if sum(any("Changed filters" in labels for _, labels in changes(c["turns"])) for c in group) < 8:
            raise ValueError("Require a return with changed filters in at least half of each length group")
    for case in cases:
        turns = case["turns"]
        if len(turns) >= chat.LENGTHS[-1][0] and not any(i >= 20 and d >= 10 for i, d in time_away(turns)):
            raise ValueError(f"Need a late return after 10 or more intervening turns in {case['id']}")
    return {
        "task_sha256": sha(tasks),
        "episodes": len(cases),
        "turns": sum(len(c["turns"]) for c in cases),
        "prior_messages": chat.novelty(cases, products, extra=extra),
        "prior_sessions": len(earlier),
        "named_transfers": dict(orders),
        "transfer_pairs": check_pairs(cases, earlier, products),
        "transfer_split": check_category_split(cases),
        "categories": len({name for c in cases for group in category_path(c["turns"]) for name in group}),
    }


def summary(name, run):
    rows = [row for e in run for row in e.rows]
    return [
        name,
        fraction(run),
        *(fraction([e for e in run if a <= len(e.rows) <= b]) for a, b in chat.LENGTHS),
        f"{sum(r['passed'] for r in rows)}/{len(rows)}",
        sum(len(r["calls"]) for r in rows),
        sum(r["response"]["agent"]["fallback"] in ("policy", "planner") for r in rows),
        sum(r["outside"] for r in rows),
    ]


def first_miss(episode):
    for row in episode.rows:
        if not row["passed"]:
            checks = [k for k, ok in row["checks"].items() if not ok]
            if row["outside"]:
                checks.append("price")
            return f"{row['turn']} · {', '.join(checks)}"
    return "Pass"


def development(folder, versions):
    """Keep the preceding independent sample separate from the fresh scripts."""
    info = chat.protocol("references")
    before = chat.grade(ARCHIVE.parent / "references", info, versions=("references",), tasks=REFERENCES)
    after = chat.grade(
        folder, {**info, "versions": versions, "memory_turn_limit": 1}, versions=UPDATES, tasks=REFERENCES
    )
    return {**before, **after}


def operations(runs):
    """Use requested tools to assign groups, independent of each service's actual calls."""
    rows = []
    for key, episodes in runs.items():
        groups = {
            "Page only": [],
            "Page with action": [],
            "Compare and choose": [],
            "All compound requests": [],
            "Expired search": [],
        }
        for episode in episodes:
            for turn, row in zip(episode.case["turns"], episode.rows, strict=True):
                tools = turn["tools"].split()
                if len(tools) > 1:
                    groups["All compound requests"].append(row)
                if tools[0] == "show_more":
                    groups["Page only" if len(tools) == 1 else "Page with action"].append(row)
                if "compare_products" in tools and "choose_product" in tools:
                    groups["Compare and choose"].append(row)
                if tools == ["ask_clarification"]:
                    groups["Expired search"].append(row)
        rows.append(
            [
                key,
                *(
                    f"{sum(x['passed'] for x in group)}/{len(group)}" if group else "—"
                    for group in groups.values()
                ),
            ]
        )
    return table(["Service", *groups], rows)


def matched_returns(before, after):
    """Compare the first divergence as well as returns where the services still agree."""
    rows = {
        name: Counter() for name in ("Return", "Changed filters", "Return on turn 21+", "10+ turns away")
    }
    for old, new in zip(before, after, strict=True):
        if old.case != new.case or len(old.rows) != len(new.rows):
            raise ValueError("Mismatched histories")
        labels = dict(changes(old.case["turns"]))
        for i, distance in time_away(old.case["turns"]):
            if distance >= 10:
                labels[i] += ("10+ turns away",)
        for i, (a, b) in enumerate(zip(old.rows, new.rows, strict=True)):
            for name in labels.get(i, ()):
                if name in rows:
                    rows[name].update(
                        total=1,
                        before=int(a["passed"]),
                        after=int(b["passed"]),
                        gained=int(b["passed"] and not a["passed"]),
                        lost=int(a["passed"] and not b["passed"]),
                    )
            if (
                not a["passed"]
                or not b["passed"]
                or a["response"] != b["response"]
                or a["plan"] != b["plan"]
            ):
                break
    return rows


def report(meta, runs, replay):
    current = runs["itineraries"]
    changes = []
    for name in VERSIONS[:-1]:
        pairs = list(zip(runs[name], current, strict=True))
        changes.append(
            [
                name,
                sum(b.passed and not a.passed for a, b in pairs),
                sum(a.passed and not b.passed for a, b in pairs),
                sum(a.passed and b.passed for a, b in pairs),
                sum(not a.passed and not b.passed for a, b in pairs),
            ]
        )
    rows = [
        [group, version, c["total"], c["category"], c["filters"], c["passed"]]
        for (group, version), c in counts(runs).items()
    ]
    first = [
        [e.case["id"], e.case["language"], len(e.rows), *(first_miss(run[i]) for run in runs.values())]
        for i, e in enumerate(current)
    ]
    lines = [
        "# Revisiting categories and choosing from a page of products",
        (
            f"Each [new conversation](../../itinerary_tasks.jsonl) switches category and later returns. "
            "In each length group, at least half of the scripts require a return with different filters. "
            f"We fixed the [models and scoring](protocol.json) before drafting these {meta['episodes']} scripts "
            f"and sealed all {meta['turns']} requests before inference. We checked for exact and masked duplicates "
            f"within the sample and against {meta['prior_messages']:,} earlier inputs. The mask removes product "
            f"types, colors, brands and numbers. The scripts cover {meta['categories']} catalog categories. "
            f"No sequence of categories repeats within this sample or across the {meta['prior_sessions']} "
            "previous scripts in the [six earlier samples](../../journeys.py). Edits and page changes within "
            "one category count as a single visit. This check covers project inputs. Similar meanings and overlap "
            "with pretraining remain possible."
        ),
        (
            "Each length group has six English, six Chinese and four bilingual conversations. Each one starts "
            "with an empty session. All seven services keep just the preceding exchange as raw text. "
            "The planner receives the message and structured state. After a mistake the next request uses "
            "the actual state left by that service. A script passes only when "
            "every turn passes. We check tool order, product IDs, filters, references, choices and the requested "
            "price range. In a comparison followed by a choice, the comparison must use the correct pair and "
            "the choice must select the winner computed from the catalog. [Scoring](../../context_policy_report.py)"
        ),
        "## Complete conversations",
        table(
            [
                "Service",
                "Complete",
                *(f"{a}–{b} turns" for a, b in chat.LENGTHS),
                "Correct turns",
                "Qwen calls",
                "Fallbacks",
                "Over budget",
            ],
            [summary(name, run) for name, run in runs.items()],
        ),
        (
            "The [continuity service](../continuity/README.md) predates category memory. "
            "The [journeys version](../journeys/README.md) stores four inactive searches. The "
            "[renewals version](../renewals/README.md) refines saved searches. "
            "The [references version](../references/README.md) is the previous service. The literals "
            "control uses its planner with the new handling of stock, prices, catalog terms and relative "
            "positions. The itineraries version adds a classifier that jointly scores the requested "
            f"location and sequence of operations, trained on {meta['request_training']['inputs']:,} distinct "
            "[inputs](../../request_examples.py). The no-direction control removes only the classifier "
            "for the roles of two named categories from the full update. "
            "All seven use the same base Qwen "
            "weights, catalog and ranker. The last column counts replies showing any product outside the requested budget."
        ),
        table(["New service compared with", "Gained", "Lost", "Both passed", "Both failed"], changes),
        table(
            ["Service", "English", "Chinese", "Bilingual"],
            [
                [
                    name,
                    *(fraction([e for e in run if e.case["language"] == lang]) for lang in chat.LANGUAGES),
                ]
                for name, run in runs.items()
            ],
        ),
        "## When does a page change include another operation?",
        (
            "The script determines each group before the service sees the request. Page only means "
            "the shopper wants another set of products. A subsequent action on that page puts the request "
            "in the next column. A compound request requires two or more tools in a specific order. "
            "A request for an expired search should prompt clarification. Counts include earlier errors "
            "in the session and the groups overlap."
        ),
        operations(runs),
        "## What happens at each change of category?",
        (
            "Here the unit is one request. The category count requires a successful search in the requested "
            "category. Exact filters also require all other fields, including price and availability. "
            "The last column adds the remaining turn checks, including any follow-up actions. Returns are "
            "split by whether the shopper asks for the same filters or different ones. Late returns and "
            "returns with successful histories are overlapping subsets. A request that should trigger a "
            "question about an expired search contributes to session scores and stays out of search counts."
        ),
        table(["Change", "Service", "Requests", "Category", "Exact filters", "Correct turns"], rows),
        "## Which category gets the other category's budget?",
        (
            "These requests mention both categories and borrow only the upper price limit, preserving "
            "whether the limit itself is allowed. The target is the item to find. The source is the "
            "category that supplied the price. The script marks their order before inference, independently "
            "of the planner's ability to identify either name. Only the shopper's message goes to the service. "
            "The two groups contain different requests and include earlier errors. "
            f"Each of the {meta['transfer_pairs']['new']} pairs is distinct even in reverse order. "
            f"We excluded all {meta['transfer_pairs']['earlier']} pairs identifiable by catalog names "
            "or transfer labels in individual messages from the six previous conversation sets. "
            "Implicit mentions and pairs seen in training can still occur."
        ),
        transfer_table(runs),
        (
            "The [direction](../../direction_examples.py), [search transition](../../switch_examples.py) and "
            "[request](../../request_examples.py) training generators sample product names from "
            f"[one list](../../intent_examples.py) of {len(meta['transfer_split']['sampled_categories'])} types. "
            "Each pair in this test includes at least one type outside that list. The table regroups the "
            "same requests by whether one or both names fall outside it. The catalog, other classifiers and "
            "Qwen pretraining may already contain those names."
        ),
        transfer_table(runs, split=True),
        "## How long was the shopper away?",
        (
            "A return on turn 21 can refer to a search used as recently as turn 19. Here we count only "
            "intervening requests between visits to the same category. A comparison or a page change is "
            "still part of the visit. Every long script includes a return on turn 21 or later after at "
            "least ten intervening requests. We use the requested history to assign the groups, even if "
            "the service made a mistake. Correct history requires every earlier turn to have passed for "
            "that service."
        ),
        gap_table(runs),
        "## Returns after the same successful history",
        (
            "Each comparison stops after the first error or difference in the recorded plan, tool observations "
            "or product results. That turn still counts when it is a return. This separates immediate mistakes "
            "from errors that could have propagated from earlier decisions. These subsets depend on the pair "
            "of services and can overlap. Hidden state is not compared here."
        ),
        table(
            ["Baseline", "Change", "Requests", "Baseline correct", "Itineraries correct", "Gained", "Lost"],
            [
                [name, kind, c["total"], c["before"], c["after"], c["gained"], c["lost"]]
                for name in VERSIONS[1:-1]
                for kind, c in matched_returns(runs[name], current).items()
            ],
        ),
        "## First failures",
        table(["Session", "Language", "Turns", *VERSIONS], first),
        (
            "These are authored simulations on one catalog. Individual turns in a session are related. "
            "Use `make verify-itineraries` to regrade all archived responses, `make eval-itineraries` to run the "
            "seven services in sequence or `make check-itinerary-replicas` to replay the current service across "
            "two processes sharing Redis. Run `python -m eval.journeys --itineraries --inspect ID` to trace a conversation."
        ),
    ]
    lines.extend(
        [
            "## Development replay",
            (
                "The preceding [48 scripts](../../reference_tasks.jsonl) helped identify errors when binding "
                "card positions, prices and references to previous searches. This replay is separate from the new conversations above."
            ),
            table(
                [
                    "Service",
                    "Complete",
                    *(f"{a}–{b} turns" for a, b in chat.LENGTHS),
                    "Correct turns",
                    "Qwen calls",
                    "Fallbacks",
                    "Over budget",
                ],
                [summary(name, run) for name, run in replay.items()],
            ),
        ]
    )
    return "\n\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    studies = parser.add_mutually_exclusive_group()
    studies.add_argument("--renewals", action="store_true", help="Changes to saved filters")
    studies.add_argument(
        "--itineraries", action="store_true", help="Operations on a page after revisiting a category"
    )
    studies.add_argument("--references", action="store_true", help="References to pages and searches")
    mode = parser.add_mutually_exclusive_group(required=True)
    for action in ("freeze", "seal", "verify", "replicas"):
        mode.add_argument("--" + action, action="store_true")
    mode.add_argument("--run", type=Path)
    mode.add_argument("--inspect", metavar="ID")
    mode.add_argument("--decisions", action="store_true", help="Check decisions on the previous sample")
    mode.add_argument("--memory", type=Path, help="Record saved filters on the previous sample")
    parser.add_argument("--version", choices=(*VERSIONS, "navigation", "decoder"))
    args = parser.parse_args()
    if args.run and args.run.resolve().is_relative_to(ARCHIVE.parent.resolve()):
        parser.error("Choose a fresh directory outside eval/results")
    if not args.itineraries:
        if args.freeze or args.seal:
            parser.error("The earlier study is already sealed")
        # Restore the study's service, measurement code and diagnostics.
        # Resolve caller paths before switching to the archived import root.
        flags = ["--references"] if args.references else ["--renewals"] if args.renewals else []
        if args.references and args.decisions:
            return replay_module("references", "scripts.check_journey_decisions")
        if args.references and args.memory:
            return replay_module(
                "references",
                "scripts.audit_renewal_memory",
                "--references",
                "--record",
                args.memory.resolve(),
            )
        if args.run:
            cmd = ["--run", args.run.resolve()]
        elif args.inspect:
            cmd = ["--inspect", args.inspect]
            if args.version:
                cmd.extend(["--version", args.version])
        elif args.decisions:
            cmd = ["--decisions"]
        elif args.memory:
            cmd = ["--memory", args.memory.resolve()]
        else:
            cmd = ["--verify" if args.verify else "--replicas"]
        replay_module("references", "eval.journeys", *flags, *cmd)
        if args.references and args.verify:
            for script in ("check_journey_decisions", "audit_renewal_memory", "plot_renewals"):
                extra = ["--references"] if script == "audit_renewal_memory" else []
                replay_module("references", "scripts." + script, *extra, "--verify")
        if args.references and args.run:
            replay_module("references", "scripts.plot_renewals", "--dir", args.run.resolve())
        return
    if args.freeze or args.seal:
        parser.error("The earlier study is already sealed")
    if args.decisions:
        return replay_module("itineraries", "scripts.check_journey_decisions")
    if args.memory:
        return replay_module(
            "itineraries",
            "scripts.record_itinerary_memory",
            "--record",
            args.memory.resolve(),
        )
    if args.run:
        cmd = ["--run", args.run.resolve()]
    elif args.inspect:
        cmd = ["--inspect", args.inspect]
        if args.version:
            cmd.extend(["--version", args.version])
    else:
        cmd = ["--verify" if args.verify else "--replicas"]
    replay_module("itineraries", "eval.journeys", "--itineraries", *cmd)
    if args.verify:
        replay_module("itineraries", "scripts.check_journey_decisions", "--verify")


if __name__ == "__main__":
    main()
