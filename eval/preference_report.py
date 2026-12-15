"""Score fixed permutations against regenerated held-out tastes without any fitted model."""

from __future__ import annotations

import hashlib
import math
from collections import defaultdict
from statistics import mean

import numpy as np

from backend import taste

from .build_queries import BENCHMARK, CATALOG
from .feedback_cases import BLOCKS, SCENARIOS, cases, partitions, shuffled
from .metrics import evaluate_query
from .personalization_metrics import SEED, TREES, interval, load_rows

POLICIES = (*taste.POLICIES, "shuffled")
NAMES = {
    "off": "A · Guarded LambdaMART",
    "legacy": "B · Legacy additive score",
    "profile": "C · Independent heuristic",
    "learned": "D · Learned history",
    "session": "E · + session",
    "decay": "F · + time decay",
    "negative": "G · + dislikes",
    "visual": "H · + CLIP centroids",
    "shuffled": "Selected · shuffled history",
}
DISCOUNTS = [1 / math.log2(i + 2) for i in range(5)]


def metrics(case, ranking):
    if sorted(ranking) != list(map(str, range(len(case.pool)))):
        raise ValueError("Predictions must be permutations of the unseen candidates")
    flags = [case.pool[int(i)] in case.positives for i in ranking]
    dcg = sum(d for positive, d in zip(flags, DISCOUNTS) if positive)
    ideal = sum(DISCOUNTS[: sum(flags)])
    wins = sum(flags[i] and not flags[j] for i in range(len(flags)) for j in range(i + 1, len(flags)))
    pairs = sum(flags) * (len(flags) - sum(flags))
    return (dcg / ideal, float(any(flags[:3])), wins / pairs, 1 - sum(flags[:3]) / 3, float(flags[0]))


def resolve(catalog, rows, articles, *, verify=True):
    expected = [(c, d) for article in articles for c, d in shuffled(list(cases(catalog, article)))]
    if len(rows) != len(expected):
        raise ValueError("Missing preference cases")
    scored = []
    for (case, donor), row in zip(expected, rows, strict=True):
        if (row["id"], row["step"], row["donor"]) != (case.shopper, case.step, donor.shopper) or set(
            row["ranking"]
        ) != set(POLICIES if verify else taste.POLICIES):
            raise ValueError("Preference split, donor or policies changed")
        scored.append((case, {p: metrics(case, r) for p, r in row["ranking"].items()}))
    return scored


def choose(scored):
    return max(taste.POLICIES, key=lambda p: mean(s[p][0] for c, s in scored if c.step == 2))


def best_policy(catalog, valid):
    return choose(resolve(catalog, valid, partitions(catalog)["valid"], verify=False))


def check(catalog, data):
    meta, *rows = data
    split = partitions(catalog)
    manifest = meta["manifest"]
    train = [c for article in split["train"] for c in cases(catalog, article) if c.step == 2]
    if (
        manifest["seed"] != SEED
        or manifest["trees"] != TREES
        or set(manifest["models"]) != set(taste.FEATURES)
        or manifest["signature"]["version"] != taste.VERSION
        or manifest["signature"]["catalog"] != hashlib.sha256(CATALOG.read_bytes()).hexdigest()
        or meta["benchmark"] != hashlib.sha256(BENCHMARK.read_bytes()).hexdigest()
        or split["train"] != manifest["train_articles"]
        or len(train) != manifest["groups"]
        or sum(len(c.pool) for c in train) != manifest["rows"]
    ):
        raise ValueError("Mismatched catalog, features or training counts")
    n = sum(1 for a in split["valid"] for _ in cases(catalog, a))
    dev = resolve(catalog, rows[:n], split["valid"])
    test = resolve(catalog, rows[n:], split["test"])
    selected = choose(dev)
    if selected != meta["selected"]:
        raise ValueError("Policy not selected on validation")
    lookup = {(r["id"], r["step"]): r["ranking"][selected] for r in rows}
    if any(r["ranking"]["shuffled"] != lookup[r["donor"], r["step"]] for r in rows):
        raise ValueError("Invalid swapped history")
    samples = meta["warm_us"]
    expected = sum(1 for c, _ in test if c.step == 2 and c.block == 0)
    if set(samples) != set(taste.POLICIES) or any(
        len(values) != expected or not all(isinstance(v, int) and v > 0 for v in values)
        for values in samples.values()
    ):
        raise ValueError("Invalid latency samples")
    return meta, dev, test


def control_table(catalog, rows):
    queries = {
        p["id"]: p
        for p in load_rows(BENCHMARK)
        if p["mode"] == "text" and p["split"] == "test" and p["relevance"]
    }
    articles = sorted({p["subcategory"] for p in catalog.values()})
    expected = [("held-out", q) for q in queries] + [("article", a) for a in articles]
    if [(r["source"], r["id"]) for r in rows] != expected:
        raise ValueError("Missing control queries")
    scores = defaultdict(list)
    changes = defaultdict(list)
    for r in rows:
        if r["cold"] != dict.fromkeys(taste.POLICIES[1:], r["off"]) or r["post"] != dict.fromkeys(
            taste.POLICIES[2:], r["off"]
        ):
            raise ValueError("Cold or flat profile changed ranking")
        a, b = r["off"], r["legacy"]
        for p in ("off", "legacy"):
            ids = r[p]
            if len(set(ids)) != len(ids) or len(ids) > 5 or any(i not in catalog for i in ids):
                raise ValueError("Invalid control items")
            if r["source"] == "held-out":
                scores[p].append(
                    evaluate_query(queries[r["id"]], [catalog[i] for i in ids], 0)["ndcg_at_5"]
                )
        changes[r["source"]].append((a[:1] != b[:1], a[:3] != b[:3], set(a[:3]) != set(b[:3])))
    lines = [
        "## Constant-score and cold-start controls",
        "",
        (
            "Add the same 0.08 legacy category bonus to every rule candidate. The candidate pool and rule order must stay identical. "
            "The frozen relevance model also consumes the shifted hybrid score in B. Compare with every independent preference policy and a blank profile."
        ),
        "",
        "| Query set | Queries | B changes top 1 | B changes ordered top 3 | B changes top 3 set | C–H changes | Blank changes |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for source, values in changes.items():
        one, three, membership = map(sum, zip(*values, strict=True))
        lines.append(f"| {source} | {len(values)} | {one} | {three} | {membership} | 0 | 0 |")
    lines += [
        "",
        (
            f"The original held-out relevance nDCG@5 is {mean(scores['off']):.4f} before and {mean(scores['legacy']):.4f} after the constant bonus. "
            "The original labels do not identify personal preferences."
        ),
        "",
    ]
    return lines


def report(catalog, checked):
    meta, valid, test = checked
    selected = meta["selected"]
    groups = partitions(catalog)
    final = [(c, s) for c, s in test if c.step == 2]
    lines = [
        "# Feedback and long-term memory · offline fashion ablation",
        "",
        (
            f"The frozen catalog contains {len(catalog):,} items. Split by article type into {len(groups['train'])} train, "
            f"{len(groups['valid'])} validation and {len(groups['test'])} test types. "
            f"Fit {len(taste.FEATURES)} preference rankers on {meta['manifest']['groups']:,} synthetic shoppers and {meta['manifest']['rows']:,} eligible products. "
            f"Choose **{selected}** on validation nDCG@5 before evaluating the {len(final):,} final test lists."
        ),
        "",
        "## Method",
        "",
        (
            f"Each article has {BLOCKS} seeded splits. Half of its products supply feedback. The remainder form a shared, previously unseen candidate set for eight simulated shoppers per split. "
            "A hidden value of color, brand, style, season, catalog gender field or simulated price band defines binary relevance. Require two matching and two contrasting examples in history, and both labels in the candidate set. "
            "Neither the hidden attribute nor the shopper ID enters the rankers. Metadata overlaps with the features, so these are controlled behavior tests with synthetic labels. They cannot establish demand or online lift."
        ),
        "",
        (
            "Stable shoppers provide two positive choices and one unrelated visual reference. Switch shoppers change tastes in the current conversation. Returning shoppers changed preferences in a prior conversation. Avoidance shoppers supply two explicit dislikes, with matching items graded zero. "
            "All strategies start from the same CLIP query and article. B adds a legacy profile bonus before the relevance model. C–H operate after the frozen ranker. Compute features on the same full slate as serving, then score only the unseen items. "
            "Shuffling swaps the chosen strategy’s histories within the same article, catalog split, scenario and feedback horizon. The donor stays the same across switch steps."
        ),
        "",
        "## Strategy comparison",
        "",
        "![Ranking quality and exposure to unwanted products](personalization.svg)",
        "",
        (
            "Metrics average over shoppers. Pair accuracy counts the fraction of positive–negative pairs in the correct order. Avoided@3 is the fraction of top-three slots matching the unwanted attribute on avoidance cases. Lower is better for that column. "
            f"Latency covers warm in-process text retrieval with cached text vectors on {len(meta['warm_us']['off'])} lists per policy. It excludes HTTP, profile I/O and model startup. The harness checks that the timed serving order matches replay."
        ),
        "",
        "| Policy | Valid nDCG@5 | Test nDCG@5 | Hit@3 | Pair accuracy | Avoided@3 ↓ | p50 ms | p95 ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for p in POLICIES:
        scores = [
            mean(s[p][0] for c, s in valid if c.step == 2),
            *(mean(s[p][i] for _, s in final) for i in range(3)),
            mean(s[p][3] for c, s in final if c.scenario == "avoid"),
        ]
        times = (
            "— | —"
            if p == "shuffled"
            else " | ".join(f"{x / 1000:.2f}" for x in np.percentile(meta["warm_us"][p], [50, 95]))
        )
        lines.append(f"| {NAMES[p]} | " + " | ".join(f"{x:.4f}" for x in scores) + f" | {times} |")
    lines += [
        "",
        "### By scenario and change of intent",
        "",
        (
            "The first four columns show nDCG@5 after all feedback. The remaining columns track the same switch shoppers before and after each new choice. "
            "Steps counts choices until the first relevant top item, with three assigned if it never appears in two choices."
        ),
        "",
        "| Policy | Stable | Switch | Return | Avoid | Top 1 at 0 | Top 1 at 1 | Top 1 at 2 | Steps ↓ |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for p in POLICIES:
        groupscores = [mean(s[p][0] for c, s in final if c.scenario == scope) for scope in SCENARIOS]
        steps = defaultdict(dict)
        for c, s in test:
            if c.scenario == "switch":
                steps[c.shopper][c.step] = s[p][4]
        groupscores.extend(mean(v[i] for v in steps.values()) for i in range(3))
        groupscores.append(mean(min([i for i, hit in v.items() if hit] or [3]) for v in steps.values()))
        lines.append(f"| {NAMES[p]} | " + " | ".join(f"{x:.4f}" for x in groupscores) + " |")
    lines += [
        "",
        "### Paired changes in test nDCG@5",
        "",
        "Percentile 95% intervals resample whole article types 2,000 times. Repeated shoppers and products within a type stay together. These intervals describe this simulation conditional on the fitted models.",
        "",
    ]
    for a, b in dict.fromkeys(
        [
            (selected, "off"),
            (selected, "legacy"),
            (selected, "profile"),
            (selected, "shuffled"),
            *zip(taste.POLICIES[1:], taste.POLICIES[:-1], strict=True),
        ]
    ):
        if a == b:
            continue
        differences = [s[a][0] - s[b][0] for c, s in final]
        lines.append(f"- {a} − {b} · {interval(differences, [c.article for c, s in final])}")
    lines += [
        "",
        *control_table(catalog, meta["controls"]),
        (
            "Reproduce with `make train-personalization eval-personalization` after training the base LTR model. "
            "Run `make verify-personalization` for offline replay. Each stored ranking encodes a permutation of the sorted eligible IDs. "
            "The independent [UCI retail test](retail.md) measures a different task with real transactions."
        ),
        "",
    ]
    return "\n".join(lines)
