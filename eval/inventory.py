"""Check stock conditions, budget transfers and page references on new shopping sessions."""

import argparse
import ast
import json
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

from backend.embeddings import load_catalog
from backend.review import CHECKPOINT
from eval import (
    card_examples,
    condition_probe,
    conditions,
    discourse,
    evidence,
    history_pairs,
    implicit_returns,
    inventory_examples,
    journeys,
    pointers,
    purpose_probe,
)
from eval import chat_sessions as chat
from eval.dataset import load_queries
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.planner_benchmark import planner_digest
from eval.pointers import mistakes, paired, switches, verify_original
from scripts.inspect_navigation import inspect

TASKS = evidence.TASKS.with_name("inventory_tasks.jsonl")
MATCHED = TASKS.with_name("inventory_pairs.jsonl")
ARCHIVE = evidence.ARCHIVE.with_name("inventory")
LATEST = ARCHIVE.name
PREVIOUS = evidence.LATEST
CONTROL = "old-weights"
TERMS = "terms-only"
UPDATES = (CONTROL, LATEST)
CONTROLS = (PREVIOUS, CONTROL, TERMS, LATEST)
BASELINES = ("clauses", PREVIOUS)
DESCRIPTION_CONTROLS = CONTROLS
VERSIONS = ("rules", *BASELINES, CONTROL, TERMS, LATEST)
PRIOR = (*evidence.PRIOR, evidence.TASKS, evidence.MATCHED)
PRIOR_PROBES = (*evidence.PRIOR_PROBES, *(p for k, p in evidence.PROBES.items() if k != "matched"))
PROBES = {
    "matched": MATCHED,
    "purpose": TASKS.with_name("inventory_uses.jsonl"),
    "context": TASKS.with_name("inventory_context.jsonl"),
    "stay": TASKS.with_name("inventory_stay.jsonl"),
    "priced": TASKS.with_name("inventory_priced.jsonl"),
    "source": TASKS.with_name("inventory_source.jsonl"),
}
CHANGES = (
    "backend/card_scope.py",
    "backend/context_policy.py",
    "backend/evidence.py",
    "backend/memory.py",
    "backend/stock_intent.py",
    "backend/grounding.py",
    "backend/plan_execution.py",
    "backend/planning.py",
    "backend/qwen_policy.py",
    "backend/policy.py",
    "backend/prices.py",
    "backend/shopping_language.py",
    "eval/planner_benchmark.py",
)
canonical = partial(
    pointers.service,
    latest=LATEST,
    previous=PREVIOUS,
    control=CONTROL,
    changes=CHANGES,
)


@contextmanager
def service(version):
    """Isolate the two new predictions on identical serving code."""
    if version != TERMS:
        with canonical(version) as root:
            yield root
        return
    import numpy as np

    with canonical(CONTROL) as root:
        path = root / "backend/data/review_policy.npz"
        if (
            path.is_symlink()
            or path.samefile(CHECKPOINT)
            or path.samefile(evidence.ARCHIVE / "versions/review_policy.npz")
        ):
            raise ValueError("Expected a private checkpoint")
        with np.load(CHECKPOINT, allow_pickle=False) as full:
            if "displays" not in full or "permissions" not in full:
                raise ValueError("Missing new readouts")
            np.savez_compressed(
                path,
                **{
                    k: full[k]
                    for k in full.files
                    if not k.startswith("display.") and k not in {"displays", "display_sha256"}
                },
            )
        yield root


def training_inputs(previous):
    """Verify the new supervision and require identical parent readouts."""
    import numpy as np

    from eval.train_binding import fingerprint

    path = evidence.ARCHIVE / "versions/review_policy.npz"
    if sha(path) != previous["review_sha256"]:
        raise ValueError("Changes to archived weights")
    _, labels = inventory_examples.dataset()
    _, products = card_examples.dataset()
    with np.load(path, allow_pickle=False) as old, np.load(CHECKPOINT, allow_pickle=False) as new:
        added = {
            k.replace("clause.", prefix)
            for k in old.files
            if k.startswith("clause.")
            for prefix in ("permission.", "display.")
        }
        added.update(("permissions", "permission_sha256", "displays", "display_sha256"))
        if set(old.files) | added != set(new.files) or any(
            not np.array_equal(old[k], new[k]) for k in old.files
        ):
            raise ValueError("Unexpected changes to existing models")
        data = {"previous_arrays": len(old.files), "new_arrays": len(added)}
        for key, value in (
            ("permissions", len(labels)),
            ("permission_sha256", fingerprint(labels)),
            ("displays", len(products)),
            ("display_sha256", fingerprint(products)),
        ):
            if new[key].item() != value:
                raise ValueError("Changed inventory or page supervision")
            data[key] = value
        return data


def signature():
    previous = chat.protocol(PREVIOUS)
    code = {p: sha(TASKS.parents[1] / p) for p in (*previous["code_sha256"], *CHANGES)}
    if {p for p, v in code.items() if previous["code_sha256"].get(p) != v} != set(CHANGES):
        raise ValueError("Serving changes do not match the control")
    files = (
        *previous["measurements"],
        "inventory.py",
        "inventory_examples.py",
        "card_examples.py",
        "results/evidence/protocol.json",
        "results/evidence/versions/evidence.patch",
        "results/evidence/versions/scripts.patch",
        "results/evidence/versions/review_policy.npz",
        "../tests/test_inventory.py",
        "../tests/test_inventory_eval.py",
        "../scripts/check_inventory_decisions.py",
    )
    return {
        "versions": {
            "rules": planner_digest(),
            **{k: previous["versions"][k] for k in BASELINES},
            CONTROL: journeys.control_version(CONTROL, provider=service),
            TERMS: journeys.control_version(TERMS, provider=service),
            LATEST: planner_digest(),
        },
        "code_sha256": code,
        "review_sha256": sha(CHECKPOINT),
        "training": training_inputs(previous),
        "measurements": {p: sha(TASKS.parent / p) for p in files},
        "earlier_sessions": {p.name: sha(p) for p in (*PRIOR, *PRIOR_PROBES)},
        "memory_turn_limit": 1,
        "languages": chat.LANGUAGES,
        "lengths": [list(p) for p in chat.LENGTHS],
    }


def additional_prompts():
    yield from evidence.additional_prompts()
    for path in (evidence.TASKS, *evidence.PROBES.values()):
        for c in load_queries(path):
            yield from (t["say"] for t in c["turns"])
    # Enumerate the very batches that are fed to the trainer. New
    # supervision must participate in decontamination automatically.
    for module in (inventory_examples, card_examples):
        batches, _labels = module.dataset()
        for _, batch in batches:
            yield from (row.message for row, _ in batch)
    for filename in ("test_inventory.py", "test_inventory_eval.py"):
        tree = ast.parse((TASKS.parents[1] / "tests" / filename).read_text())
        yield from (
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 8
        )


def design():
    prior = chat.protocol(PREVIOUS)
    if sha(evidence.TASKS) != prior["task_sha256"] or any(
        sha(path) != prior[key]["task_sha256"] for key, path in evidence.PROBES.items()
    ):
        raise ValueError("Changed development inputs")
    extra = set(additional_prompts())
    data = journeys.design(TASKS, prior=PRIOR, extra=extra)
    data["matched"] = history_pairs.design(TASKS, PRIOR, extra, tasks=MATCHED)
    discourse.check_effects(load_queries(MATCHED), load_catalog())
    sources = (*PRIOR, *PRIOR_PROBES, TASKS, MATCHED)
    uses = PROBES["purpose"]
    data["purpose"] = purpose_probe.design(sources, extra, tasks=uses)
    data["context"] = implicit_returns.design(tasks=PROBES["context"], uses=uses)
    data["priced"] = implicit_returns.priced_design(tasks=PROBES["priced"], uses=uses)
    data["stay"] = implicit_returns.stay_design(
        (*sources, uses, PROBES["context"], PROBES["priced"]), extra, tasks=PROBES["stay"]
    )
    data["source"] = condition_probe.design(
        (*sources, uses, PROBES["context"], PROBES["priced"], PROBES["stay"]), extra, tasks=PROBES["source"]
    )
    return data


def release(action):
    path = ARCHIVE / "protocol.json"
    if action.freeze:
        if path.exists() or any(p.exists() for p in (TASKS, *PROBES.values())):
            raise FileExistsError("Freeze before drafting any new test cases")
        data = signature()
        for version in (PREVIOUS, LATEST):
            verify_original(version, data["versions"][version])
        data["frozen"] = datetime.now(UTC).isoformat()
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        with path.open("x") as f:
            json.dump(data, f, indent=2)
        print(data["versions"], data["frozen"])
        return
    data = json.loads(path.read_bytes())
    if any(data.get(k) != v for k, v in signature().items()):
        raise ValueError("Changed service, measurement code or supervision")
    if action.seal:
        if "sealed" in data or any(ARCHIVE.rglob("*.gz")):
            raise FileExistsError("Already recorded or sealed")
        data.update(design(), sealed=datetime.now(UTC).isoformat())
        path.write_text(json.dumps(data, indent=2) + "\n")
        print(data["turns"], data["prior_messages"], data["sealed"])
        return
    if (
        not (
            datetime.fromisoformat(chat.protocol(PREVIOUS)["sealed"])
            < datetime.fromisoformat(data["frozen"])
            < datetime.fromisoformat(data["sealed"])
        )
        or sha(TASKS) != data["task_sha256"]
        or any(sha(path) != data[k]["task_sha256"] for k, path in PROBES.items())
    ):
        raise ValueError("Invalid evaluation seal")
    if action.verify:
        if any(data[k] != v for k, v in design().items()):
            raise ValueError("Inconsistent labels or exclusion set")
        for version in (PREVIOUS, LATEST):
            verify_original(version, data["versions"][version])
    return data


def model_effects(main, **samples):
    def passes(run):
        return sum(r["passed"] for e in run for r in e.rows)

    rows = []
    for label, runs in (("Main", main), *samples.items()):
        for component, before, after in (
            ("Service changes", PREVIOUS, CONTROL),
            ("Price and stock model", CONTROL, TERMS),
            ("Page model", TERMS, LATEST),
        ):
            old, new = runs[before], runs[after]
            rows.append(
                [
                    label,
                    component,
                    *conditions.first_change(old, new),
                    passes(new) - passes(old),
                    sum(e.passed for e in new) - sum(e.passed for e in old),
                ]
            )
    return "\n\n".join(
        (
            "## Which predictions changed decisions?",
            (
                "The first comparison holds the previous checkpoint fixed while changing how the service parses requests and validates proposals. "
                "The second adds predictions for the budget owner, price operator and inventory. The third adds page and card predictions. Both keep the service and earlier weights fixed. "
                "For each script we counted only the first change in the recorded plan or reply. Earlier recorded plans and replies must match exactly. "
                "A tie means both passed or both failed at that first change. The two net columns include all later effects as each service follows its own history."
            ),
            table(
                [
                    "Sample",
                    "Change",
                    "Scripts changed",
                    "First gain",
                    "First loss",
                    "First tie",
                    "Net turns",
                    "Net scripts",
                ],
                rows,
            ),
        )
    )


def exposure(episodes, catalog):
    """Check every displayed card against the conversation and service separately."""
    from collections import Counter

    from eval.eval_agent import eligible, preserves_bounds

    counts = Counter()
    for episode in episodes:
        wanted = {}
        for t, row in zip(episode.case["turns"], episode.rows, strict=True):
            if "filters" in t:
                wanted = dict(t["filters"])
            wanted.update(t.get("require", {}))
            bounds = t.get("protect", {})
            result = row["response"]
            live = result["agent"]["filters"]
            own_price = {
                k: v
                for k, v in live.items()
                if k in {"min_price", "max_price", "min_inclusive", "max_inclusive"}
            }
            cards = [catalog[str(p["id"])] for p in result["products"]]
            counts["replies"] += 1
            counts["empty"] += not cards
            counts["budget"] += bool(bounds)
            if bounds:
                matches = all(
                    live.get(k, True if k.endswith("_inclusive") else None) == v for k, v in bounds.items()
                )
                counts["different"] += not matches
                counts["loosened"] += not preserves_bounds(live, bounds)
            counts["stock"] += bool(wanted.get("in_stock"))
            counts["outside"] += any(not eligible(p, bounds) for p in cards)
            counts["unavailable"] += bool(wanted.get("in_stock")) and any(
                p["inventory_status"] != "in_stock" for p in cards
            )
            counts["wrong_type"] += bool(wanted.get("subcategories")) and any(
                p["subcategory"] not in wanted["subcategories"] for p in cards
            )
            counts["executor"] += any(
                not eligible(p, own_price) or (live.get("in_stock") and p["inventory_status"] != "in_stock")
                for p in cards
            )
    return counts


def card_audit(**samples):
    catalog = {str(p["id"]): p for p in load_catalog()}
    rows = []
    for label, group in samples.items():
        for arm in (PREVIOUS, LATEST):
            data = exposure(group[arm], catalog)
            rows.append(
                [
                    label,
                    arm,
                    data["replies"],
                    data["empty"],
                    f"{data['different']}/{data['budget']}" if data["budget"] else "—",
                    f"{data['loosened']}/{data['budget']}" if data["budget"] else "—",
                    f"{data['outside']}/{data['budget']}" if data["budget"] else "—",
                    f"{data['unavailable']}/{data['stock']}" if data["stock"] else "—",
                    data["wrong_type"],
                    data["executor"],
                ]
            )
    return "\n\n".join(
        (
            "## What did the shopper actually see?",
            "For each reply we looked up every displayed product ID in the catalog. A wrong limit can still return affordable items, so the filter scores and these display counts answer different questions. Bound differs counts changes to the requested amount or its inclusivity, including stricter limits. Missing or looser counts the subset that could admit a price outside the requested range. Over budget counts replies that actually contain such a product. The fractions use all requests subject to that constraint. Empty replies display no violations and can still fail the task. A dash marks a sample without that requirement.",
            table(
                [
                    "Sample",
                    "Service",
                    "Replies",
                    "No cards",
                    "Bound differs",
                    "Missing or looser",
                    "Over budget",
                    "Unavailable",
                    "Wrong category",
                    "Against service filters",
                ],
                rows,
            ),
            "Wrong category counts replies containing a product outside the requested category. The last column tests only price and stock against the service’s own chosen filters. An error there would mean a product violated a filter the service had actually applied. The samples overlap and have separate denominators.",
        )
    )


def completion_chart(meta, runs):
    from scripts.inspect_navigation import changes
    from scripts.plot_planner import BLUE, GREEN, SLATE, render

    return render(
        (
            ("All conversations", lambda e: True),
            (
                "Edited on return",
                lambda e: any("Changed filters" in tags for _, tags in changes(e.case["turns"])),
            ),
            ("23–31 turns", lambda e: len(e.rows) >= 23),
        ),
        (
            ("Clauses", runs["clauses"], BLUE),
            ("Evidence", runs[PREVIOUS], BLUE),
            ("Full update", runs[LATEST], GREEN),
            ("Previous weights", runs[CONTROL], SLATE),
            ("Local rules", runs["rules"], SLATE),
        ),
        f"{meta['episodes']} conversations   ·   {meta['turns']} requests   ·   English, Chinese and bilingual scripts",
        "Controls on the same conversations",
        "Edited on return means a shopper revised a previously saved search. Groups overlap.",
    )


def report(meta, runs, development, matched, purpose, context, stay, priced, source):
    header = [
        "Service",
        "Complete",
        "5–8",
        "10–15",
        "23–31",
        "Correct turns",
        "Qwen calls",
        "Fallbacks",
        "Over budget",
    ]
    current = runs[LATEST]
    selected = {k: runs[k] for k in CONTROLS}
    orders = meta["named_transfers"]
    split = meta["transfer_split"]
    return (
        "\n\n".join(
            (
                "# Who owns the budget after a change of category?",
                (
                    f"The [service and scorer](protocol.json) were frozen at {meta['frozen']}. "
                    f"The [conversations](../../inventory_tasks.jsonl) were sealed at {meta['sealed']}, before recording. "
                    f"The test contains {meta['episodes']} conversations, {meta['turns']} requests and {meta['categories']} catalog categories. "
                    "Each length band has six English, six Chinese and four bilingual conversations. "
                    "A conversation passes only when every turn has the expected tools, state, selections and constraints. "
                    "Each service follows its own history, including errors. Only one previous exchange is kept as raw text."
                ),
                table(header, [journeys.summary(k, r) for k, r in runs.items()]),
                (
                    "The rules baseline uses the local planner. Clauses and evidence are earlier Qwen releases. "
                    "Old-weights runs the current service with the exact evidence checkpoint. "
                    f"Terms-only adds [price and stock predictions](../../inventory_examples.py) trained on {meta['training']['permissions']:,} generated requests. "
                    "The model predicts the recipient and whether to use that category’s own earlier price or borrow a limit. It separately predicts the price operator and any stock change. The executor supplies the amount from a matching record or an explicit price. "
                    f"The full service also uses [page and card predictions](../../card_examples.py) trained on {meta['training']['displays']:,} requests. "
                    "The model proposes the reading of a reference, the operation and the positions. "
                    "The executor checks the actual page before using a proposed position. "
                    f"The checkpoint retains all {meta['training']['previous_arrays']} earlier arrays unchanged. "
                    "The classifiers share a single pass through frozen Qwen3-0.6B for each model decision. The last column counts replies displaying any product outside the requested price interval."
                ),
                "![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)",
                (
                    "The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. "
                    "It also inspects the filters and the original and most recent choice criteria saved before each return. "
                    "The [64-turn audit](histories.md) checks whether the saved filters and both criteria survive all 58 intervening turns. "
                    "The [original 245 requests](original/scores.md) are a separate regression check."
                ),
                "## Paired conversation outcomes",
                table(
                    [
                        "Full update compared with",
                        "Gained",
                        "Lost",
                        "Both pass",
                        "Both fail",
                        "Two-sided sign test",
                    ],
                    [[k, *paired(r, current)] for k, r in runs.items() if k != LATEST],
                ),
                (
                    "The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. "
                    "The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation."
                ),
                table(
                    ["Service", "English", "Chinese", "Bilingual"],
                    [
                        [
                            k,
                            *[
                                fraction([e for e in r if e.case["language"] == lang])
                                for lang in chat.LANGUAGES
                            ],
                        ]
                        for k, r in selected.items()
                    ],
                ),
                model_effects(
                    runs,
                    Purpose=purpose,
                    Context=context,
                    Priced=priced,
                    Stay=stay,
                    Source=source,
                    Long=matched,
                ),
                "## Switching categories and borrowing a budget",
                switches(selected),
                (
                    f"The wording checks include {meta['prior_messages']:,} distinct prior messages and a second check that masks "
                    "category names and amounts. The scripts have distinct category sequences. "
                    f"The {meta['transfer_pairs']['new']} named pairs avoid the {meta['transfer_pairs']['earlier']} previously detected pairs in both directions. "
                    f"{orders['Target first']} transfers name the target first and {orders['Source first']} name the budget owner first. "
                    f"One name falls outside the {len(split['sampled_categories'])} categories sampled by the reference classifier on {split['one']} requests. "
                    f"Both names fall outside on {split['both']}. All 74 catalog categories appear in the earlier description training set. This tests new instructions, combinations and histories within that catalog. Qwen may have seen the words during pretraining."
                ),
                journeys.transfer_table(selected),
                journeys.transfer_table(runs, split=True),
                "## Returning after a detour",
                journeys.gap_table(selected),
                (
                    "A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. "
                    "Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests."
                ),
                journeys.operations(selected),
                card_audit(
                    Main=runs,
                    Long=matched,
                    Source=source,
                    Purpose=purpose,
                    Context=context,
                    Priced=priced,
                    Stay=stay,
                ),
                "## First failures on the new scripts",
                mistakes(current),
                history_pairs.report(matched, tasks=MATCHED),
                discourse.visible_changes(matched),
                condition_probe.report(source, tasks=PROBES["source"]),
                purpose_probe.report(purpose, LATEST, tasks=PROBES["purpose"]),
                implicit_returns.report(purpose, context, LATEST, tasks=PROBES["context"]),
                implicit_returns.priced_report(priced, tasks=PROBES["priced"]),
                implicit_returns.stay_report(stay, tasks=PROBES["stay"]),
                "## Development replay",
                (
                    "The [preceding 48 conversations](../evidence/README.md) informed development. "
                    "They appear only in this development table and are excluded from all new scores. The first row uses the original recording. "
                    "The other rows are new runs on those same older scripts."
                ),
                table(header, [journeys.summary(k, r) for k, r in development.items()]),
                (
                    "Run `make eval-inventory` for a new recording outside the archive, or `make verify-inventory` to rescore the saved replies. "
                    "Use `python -m eval.inventory --inspect ID` to see individual steps."
                ),
            )
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ("freeze", "seal", "verify", "replicas"):
        group.add_argument("--" + name, action="store_true")
    group.add_argument("--run", type=Path)
    group.add_argument("--inspect", metavar="ID")
    parser.add_argument("--version", choices=VERSIONS, default=LATEST)
    args = parser.parse_args()
    if args.run and (args.run.exists() or args.run.resolve().is_relative_to(ARCHIVE.parent)):
        parser.error("Choose an unused path outside eval/results")
    meta = release(args)
    if not meta:
        return
    folder = args.run or ARCHIVE

    def evaluate(name, tasks, versions, manifest):
        directory = folder / name
        if args.run:
            print("Sample", name or "main", flush=True)
            chat.record(
                directory,
                versions,
                tasks,
                service,
                capture_categories=name in {"purpose", "context", "priced"},
            )
        return chat.grade(directory, manifest, versions=versions, tasks=tasks)

    runs = evaluate("", TASKS, VERSIONS, meta)
    groups = {
        k: evaluate(
            k, path, CONTROLS if k in {"matched", "source"} else DESCRIPTION_CONTROLS, {**meta, **meta[k]}
        )
        for k, path in PROBES.items()
    }
    if args.inspect:
        for sample, run in {"": runs, **groups}.items():
            for e in run.get(args.version, ()):
                if e.case["id"] == args.inspect:
                    if sample in {"purpose", "context", "priced"}:
                        for step, row in zip(e.case["turns"], e.rows, strict=True):
                            print(step["say"], "proposed", row["article"], "passed", row["passed"])
                            print("Expected", step.get("require", {}), step["filters"])
                            print("Active", row["response"]["agent"]["filters"])
                    else:
                        inspect(e)
                    return
        parser.error("Unknown conversation for this service")
    prior = chat.protocol(PREVIOUS)
    development = chat.grade(evidence.ARCHIVE, prior, versions=(PREVIOUS,), tasks=evidence.TASKS)
    development.update(
        evaluate("development", evidence.TASKS, UPDATES, {**meta, "task_sha256": prior["task_sha256"]})
    )
    text = report(meta, runs, development, **groups)
    dest = folder / "README.md"
    chart = folder / "completion.svg"
    svg = completion_chart(meta, runs)
    if args.run:
        dest.write_text(text)
        chart.write_text(svg)
    elif dest.read_text() != text or chart.read_text() != svg:
        raise ValueError("Report differs from the saved responses")
    if args.replicas:
        for name, source in (
            ("", TASKS),
            ("matched", MATCHED),
            ("context", PROBES["context"]),
            ("source", PROBES["source"]),
        ):
            chat.replicas(folder / name, source, LATEST)
    else:
        print(text)


if __name__ == "__main__":
    main()
