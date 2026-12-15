"""Rebuild the retail tables without downloading orders or importing LightGBM."""

import math
from statistics import mean

from .personalization_metrics import SEED, TREES, interval
from .retail_benchmark import AUDIT, MODELS, POLICIES, TEST, TRAIN, VALID, K
from .retail_data import SHA256

DCG = [sum(1 / math.log2(i + 2) for i in range(K) if bits & (1 << i)) for bits in range(1 << K)]
NAMES = {
    "popular": "30-day popularity",
    "repeat": "Repeat count",
    "recent": "Decayed repeats",
    "knn": "Item–item cosine",
    "sampled": "Sampled · global + history",
    "global": "LambdaMART · global",
    "history": "+ purchase history",
    "decay": "+ recency",
    "neighbors": "+ basket neighbors",
    "shuffled": "Selected · shuffled history",
}


def metrics(row, policy):
    repeat, new = row["hits"][policy]
    mask = repeat | new
    total = row["total"]
    ideal = DCG[(1 << min(K, total)) - 1]
    return DCG[mask] / ideal, mask.bit_count() / total, float(bool(mask))


def subset(rows, scope):
    return [r for r in rows if scope == "all" or (r["orders"] > 0) == (scope == "warm")]


def summarize(rows, policy, scope):
    sample = subset(rows, scope)
    return tuple(map(mean, zip(*(metrics(r, policy) for r in sample), strict=True)))


def check(data):
    meta, *records = data
    if (
        meta["sha256"] != SHA256
        or meta["seed"] != SEED
        or meta["trees"] != TREES
        or tuple(f["month"] for f in meta["train"]) != TRAIN
        or meta["validation"]["month"] != VALID
        or meta["test"]["month"] != TEST
        or meta["audit"]["month"] != AUDIT
        or meta["selected"] not in MODELS
    ):
        raise ValueError("Wrong retail protocol")
    n = meta["validation"]["users"]
    m = n + meta["test"]["users"]
    if len(records) != m + meta["audit"]["users"] or not n:
        raise ValueError("Missing retail rows")
    for row in records:
        if (
            set(row["hits"]) != set(POLICIES) | {"discovery"}
            or not 0 <= row["repeat"] <= row["known"] <= row["total"]
            or row["total"] < 1
            or row["orders"] < 0
            or (row["orders"] == 0 and row["repeat"])
        ):
            raise ValueError("Invalid target or policy")
        for a, b in row["hits"].values():
            if not (
                0 <= a < 1 << K
                and 0 <= b < 1 << K
                and not a & b
                and a.bit_count() <= row["repeat"]
                and b.bit_count() <= row["known"] - row["repeat"]
            ):
                raise ValueError("Invalid hit positions")
        if not row["orders"] and row["hits"]["shuffled"] != row["hits"][meta["selected"]]:
            raise ValueError("Shuffled cold history")
        for original, mixed in zip(row["hits"][meta["selected"]], row["hits"]["discovery"], strict=True):
            mask = (1 << (K - 2 if row["orders"] else K)) - 1
            if original & mask != mixed & mask:
                raise ValueError("Discovery check modified protected positions")
    if meta["selected"] != max(MODELS, key=lambda p: summarize(records[:n], p, "warm")[0]):
        raise ValueError("Selection must use only validation")
    return meta, records[:n], records[n:m], records[m:]


def report(data):
    meta, valid, test, audit = check(data)
    warm = subset(test, "warm")
    cold = subset(test, "cold")
    src = meta["source"]
    selected = meta["selected"]
    lines = [
        "# Next-basket recommendation on UCI Online Retail",
        "",
        (
            "Source · Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
            "This report publishes derived aggregate metrics and anonymous hit positions. The underlying archive remains local."
        ),
        "",
        (
            f"Of {src['rows']:,} lines, {src['sale_rows']:,} pass the sale filter. They form {src['baskets']:,} baskets for {src['customers']:,} shoppers. "
            "Require numeric customer and invoice, positive quantity and unit price, and a five-digit stock code with up to two optional letters. "
            "Merge invoices within the same customer-minute and count each SKU once. Returns are excluded. These are purchases from a UK retailer with many wholesale buyers. They supply no fashion feedback or click labels."
        ),
        "",
        "## Temporal protocol",
        "",
        (
            "At midnight on the first day of each month, freeze the historical catalog and all features. Predict each active shopper’s first basket during that month. "
            "Include future-only items in the recall and ideal-DCG denominators. Compute binary nDCG and recall per shopper, then average. "
            "Warm shoppers have at least one earlier basket. The task is conditional on purchasing during the month."
        ),
        "",
        "| Month | Role | Earlier baskets | Available SKUs | Ranking groups |",
        "|---|---|---:|---:|---:|",
    ]
    for fold in [*meta["train"], meta["validation"], meta["test"], meta["audit"]]:
        role = {VALID: "Validation", TEST: "Test", AUDIT: "Audit · first 7 days"}.get(fold["month"], "Fit")
        lines.append(
            f"| {fold['month']} | {role} | {fold['baskets']:,} | {fold['catalog']:,} | {fold.get('groups', fold.get('users')):,} |"
        )
    lines += [
        "",
        (
            f"Each main training group ranks the full historical catalog. Skip groups with no known positive. The sampled diagnostic uses the same history features with known positives, previous purchases, the 64 most popular items and 192 random items. "
            f"Every evaluation ranks the full historical catalog. All LambdaMART models use {TREES} trees and seed {SEED}. "
            "No user or product identifier enters the features. Global features use historical frequency, age and price. History adds purchase counts, rates and price affinity. "
            "Recency adds the latest basket, time since last purchase and 30-day half-life counts. Neighbors adds historical basket cosine with a zero diagonal and shrinkage of 5. "
            "Ties use 30-day basket frequency, then SKU."
        ),
        "",
        (
            f"Select **{selected}** on validation warm nDCG@10. The negative control permutes histories among warm shoppers in the same prior basket-count stratum (1, 2, 3, 4 or 5+). "
            "The donor differs for every warm shopper. Cold inputs remain unchanged."
        ),
        "",
        "The initial sampled run underperformed the repeat baseline. September and November results were inspected before adding full-catalog training. The December 1–7 audit was reserved for the revised protocol. No parameters were fitted on these later months.",
        "",
        "## Held-out month",
        "",
        (
            f"The test covers {len(warm):,} returning and {len(cold):,} first-time shoppers. "
            f"{sum(r['total'] - r['known'] for r in test):,} of {sum(r['total'] for r in test):,} target items were unavailable at the cutoff."
        ),
        "",
        "| Policy | Valid warm nDCG@10 | Test warm nDCG@10 | Warm Recall@10 | Warm Hit@10 | Cold nDCG@10 | All nDCG@10 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in POLICIES:
        scores = (
            summarize(valid, policy, "warm")[0],
            *summarize(test, policy, "warm"),
            summarize(test, policy, "cold")[0],
            summarize(test, policy, "all")[0],
        )
        lines.append(f"| {NAMES[policy]} | " + " | ".join(f"{x:.4f}" for x in scores) + " |")
    lines += [
        "",
        "### Paired changes in test warm nDCG@10",
        "",
        "Percentile 95% intervals resample shoppers in pairs 2,000 times. These descriptive intervals condition on this month and the fitted models.",
        "",
    ]
    for a, b in dict.fromkeys(
        [
            (selected, "popular"),
            (selected, "repeat"),
            (selected, "shuffled"),
            ("history", "sampled"),
            ("history", "global"),
            ("decay", "history"),
            ("neighbors", "decay"),
        ]
    ):
        diff = [metrics(r, a)[0] - metrics(r, b)[0] for r in warm]
        lines.append(f"- {a} − {b} · {interval(diff, list(range(len(warm))))}")
    lines += [
        "",
        "### What changed for returning shoppers?",
        "",
        (
            "Recall uses the same top ten. Separate denominators count only shoppers with at least one corresponding target. "
            "The last column includes warm shoppers absent as training-group owners, even if their earlier baskets contributed to aggregate statistics."
        ),
        "",
        "| Policy | Repeat recall | First-purchase recall | nDCG@10 for shoppers absent from fit |",
        "|---|---:|---:|---:|",
    ]
    unseen = [r for r in warm if not r["fit"]]
    for p in POLICIES:
        repeat = mean(r["hits"][p][0].bit_count() / r["repeat"] for r in warm if r["repeat"])
        new = mean(
            r["hits"][p][1].bit_count() / (r["total"] - r["repeat"])
            for r in warm
            if r["total"] > r["repeat"]
        )
        lines.append(f"| {NAMES[p]} | {repeat:.4f} | {new:.4f} | {summarize(unseen, p, 'warm')[0]:.4f} |")
    lines += [
        "",
        (
            f"Repeat, first-purchase and absent-from-fit group sizes are {sum(bool(r['repeat']) for r in warm):,}, "
            f"{sum(r['total'] > r['repeat'] for r in warm):,} and {len(unseen):,}. These groups can overlap."
        ),
        "",
    ]
    check_rows = subset(audit, "warm")
    lines += [
        "## Forward audit · December 1–7",
        "",
        f"{len(check_rows):,} returning shoppers. Same training snapshots and validation-selected policy. Features advance to midnight on December 1. This short holiday window may differ from November.",
        "",
        "| Policy | Warm nDCG@10 | Warm Recall@10 | Warm Hit@10 |",
        "|---|---:|---:|---:|",
    ]
    for p in POLICIES:
        lines.append(
            f"| {NAMES[p]} | " + " | ".join(f"{x:.4f}" for x in summarize(audit, p, "warm")) + " |"
        )
    diff = [metrics(r, selected)[0] - metrics(r, "repeat")[0] for r in check_rows]
    lines += [
        "",
        f"Selected − repeat, paired nDCG@10 change · {interval(diff, list(range(len(check_rows))))}",
        "",
        "## Exploratory follow-up · two slots for discovery",
        "",
        "After inspecting the repeat and first-purchase split, keep the first eight results and fill the last two with the most popular unseen products from the previous 30 days. This post-hoc check uses returning November shoppers only. It does not affect selection or the forward audit.",
        "",
        "| Policy | nDCG@10 | Repeat recall | First-purchase recall |",
        "|---|---:|---:|---:|",
    ]
    for p in (selected, "discovery"):
        repeat = mean(r["hits"][p][0].bit_count() / r["repeat"] for r in warm if r["repeat"])
        new = mean(
            r["hits"][p][1].bit_count() / (r["total"] - r["repeat"])
            for r in warm
            if r["total"] > r["repeat"]
        )
        lines.append(f"| {p} | {summarize(warm, p, 'warm')[0]:.4f} | {repeat:.4f} | {new:.4f} |")
    lines += [
        "",
        (
            "Run `make download-retail eval-retail` to recompute. `make verify-personalization` rebuilds this table from anonymous bit masks. "
            "The evaluation cannot establish click-through, conversion, causal lift or a benefit to the fashion agent."
        ),
        "",
    ]
    return "\n".join(lines)
