"""Offline validation, paired metrics and article-cluster intervals for visual edits."""

from __future__ import annotations

import json
import math
from collections import defaultdict

import numpy as np

from .build_category_edits import AUDIT, EDITS
from .build_queries import BENCHMARK, CATALOG, matches_constraints
from .build_unseen import UNSEEN
from .dataset import load_queries, validate_queries

# Arms that differ only in the final ordering must share the same ordered pool.
ARMS = {
    "legacy": "legacy",
    "none": "none",
    "E": "E",
    "G": "G",
    "R": "none",
    "EG": "EG",
    "ER": "E",
    "GR": "G",
    "EGR": "EG",
    "first": "first",
    "rules": "legacy",
    "rules+EGR": "EG",
}
DISCOUNTS = [1 / math.log2(i + 2) for i in range(3)]
SIGNALS = {
    "nearest": "Nearest image",
    "consensus": "Unanimous nearest three",
    "images": "Image centroid",
    "descriptions": "Description centroid",
    "ridge": "Ridge",
    "centroids": "Both centroids",
    "ridge_images": "Ridge + image centroid",
    "ridge_descriptions": "Ridge + description centroid",
}


def load_suite(split):
    products = json.loads(CATALOG.read_text(encoding="utf-8"))
    catalog = {p["id"]: p for p in products}
    if len(products) != len(catalog):
        raise ValueError("Duplicate catalog ID")
    prior = load_queries(BENCHMARK) + load_queries(UNSEEN)
    if split == "masked":
        validate_queries(prior, catalog)
        return catalog, [
            q
            for q in prior
            if q["split"] == "test" and q["mode"] == "multimodal" and "image_product_id" in q
        ]
    pixels = {q["pixels_sha256"] for q in prior if "pixels_sha256" in q}
    edits = load_queries(EDITS)
    audit = load_queries(AUDIT) if split == "audit" else []
    if audit:
        expected = {q["constraints"]["subcategory"] for q in edits if q["split"] == "test"}
        if any(q["split"] != "test" or q["constraints"]["subcategory"] not in expected for q in audit):
            raise ValueError("Clarification audit must use held-out article types")
        edits.extend(audit)
    for q in edits:
        conditions = q["constraints"]
        if (
            set(conditions) not in ({"subcategory", "color"}, {"subcategory", "max_price"})
            or q["pixels_sha256"] in pixels
        ):
            raise ValueError(f"{q['id']}: invalid edit or repeated image pixels")
        pixels.add(q["pixels_sha256"])
        q.update(
            mode="multimodal",
            expected_subcategories=[conditions["subcategory"]],
            relevance={p["id"]: 1 for p in products if matches_constraints(p, conditions)},
        )
    validate_queries(prior + edits, catalog)
    selected = audit or [q for q in edits if q["split"] == split]
    if not selected:
        raise ValueError(f"Empty split {split}")
    return catalog, selected


def score(ids, valid, pool):
    hits = [pid in valid for pid in ids]
    slots = min(3, len(valid))
    return {
        "pool": int(bool(valid.intersection(pool))),
        "first": int(bool(ids) and hits[0]),
        "hit": int(any(hits)),
        "strict": int(bool(ids) and all(hits)),
        "correct": sum(hits),
        "slots": slots,
        "wrong": len(ids) - sum(hits),
        "cards": len(ids),
        "empty": int(not ids),
        "ndcg": sum(w for h, w in zip(hits, DISCOUNTS) if h) / sum(DISCOUNTS[:slots]),
    }


def validate_row(row, query, catalog, positions, articles):
    name = query["id"]
    valid = set(query["relevance"])
    explicit = {k: v for k, v in query["constraints"].items() if k != "subcategory"}
    pred = row["prediction"]
    top, allowed = pred["top"], pred["allowed"]
    if (
        not 0 < pred["confidence"] <= 1
        or not 1 <= len(top) <= 3
        or len(set(top)) != len(top)
        or set(top + allowed + [pred[key] for key in SIGNALS if key != "consensus"]) - articles
        or (pred["consensus"] is not None and pred["consensus"] != pred["nearest"])
        or (allowed and top[0] not in allowed)
        or allowed != sorted(set(allowed))
        or (pred["exact"] and pred["confidence"] != 1)
    ):
        raise ValueError(f"{name}: invalid visual prediction")
    if set(row["us"]) != {"legacy", "EGR"} or not all(
        math.isfinite(x) and x > 0 for x in row["us"].values()
    ):
        raise ValueError(f"{name}: invalid timings")
    if set(row["results"]) != set(ARMS) or set(row["pools"]) != set(ARMS.values()):
        raise ValueError(f"{name}: unpaired ablation")
    pools = {}
    for group, indices in row["pools"].items():
        if (
            len(indices) > 50
            or len(set(indices)) != len(indices)
            or any(type(i) is not int or not 0 <= i < len(positions) for i in indices)
        ):
            raise ValueError(f"{name}: invalid candidate indices")
        pool = {positions[i] for i in indices}
        if query.get("image_product_id") in pool:
            raise ValueError(f"{name}: reference leaked into the candidate pool")
        if any(not matches_constraints(catalog[i], explicit) for i in pool):
            raise ValueError(f"{name}: explicit constraints violated")
        if group in ("G", "EG") and allowed and any(catalog[i]["subcategory"] not in allowed for i in pool):
            raise ValueError(f"{name}: confidence gate violated")
        if group == "first" and any(catalog[i]["subcategory"] != top[0] for i in pool):
            raise ValueError(f"{name}: first-article gate violated")
        pools[group] = pool
    scores = {}
    for arm, group in ARMS.items():
        ids = row["results"][arm]
        pool = pools[group]
        if len(ids) != min(3, len(pool)) or len(set(ids)) != len(ids) or set(ids) - pool:
            raise ValueError(f"{name}: invalid {arm} ranking")
        scores[arm] = score(ids, valid, pool)
    return scores


def paired(records, queries, catalog):
    if [row["id"] for row in records] != [q["id"] for q in queries]:
        raise ValueError("Expected every edit exactly once in suite order")
    articles = {p["subcategory"] for p in catalog.values()}
    positions = list(catalog)
    return [
        validate_row(row, q, catalog, positions, articles) for row, q in zip(records, queries, strict=True)
    ]


def totals(rows, arm):
    return {k: sum(r[arm][k] for r in rows) for k in rows[0][arm]}


def fraction(a, b):
    return f"{a}/{b} ({a / b:.1%})" if b else "—"


def table_row(label, rows, arm):
    t = totals(rows, arm)
    n = len(rows)
    return (
        f"| {label} | {n} | {t['pool']} | {t['first']} | {t['hit']} | {t['strict']} | "
        f"{fraction(t['wrong'], t['cards'])} | {fraction(t['correct'], t['slots'])} | "
        f"{t['empty']} | {t['ndcg'] / n:.4f} |"
    )


TABLE = [
    "| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]


def intervals(rows, queries, before, after):
    """Resample whole article types. Keep both policies and all edits of a type together."""
    groups = defaultdict(list)
    for row, q in zip(rows, queries, strict=True):
        groups[q["constraints"]["subcategory"]].append(row)
    grouped = list(groups.values())
    draws = np.random.default_rng(2026).integers(len(grouped), size=(10000, len(grouped)))

    def rates(arm):
        counts = []
        for group in grouped:
            t = totals(group, arm)
            counts.append(
                [t["hit"], t["strict"], t["wrong"], t["cards"], t["correct"], t["slots"], len(group)]
            )
        sums = np.asarray(counts)[draws].sum(axis=1)
        hit, strict, wrong, cards, correct, slots, n = sums.T
        return np.column_stack([hit / n, strict / n, wrong / cards, correct / slots])

    return np.quantile((rates(after) - rates(before)) * 100, [0.025, 0.975], axis=0).T


def compare(rows, queries, before, after):
    win = sum(r[after]["hit"] > r[before]["hit"] for r in rows)
    loss = sum(r[after]["hit"] < r[before]["hit"] for r in rows)
    a, b = totals(rows, before), totals(rows, after)
    deltas = [
        (win - loss) / len(rows),
        (b["strict"] - a["strict"]) / len(rows),
        b["wrong"] / b["cards"] - a["wrong"] / a["cards"],
        b["correct"] / b["slots"] - a["correct"] / a["slots"],
    ]
    cells = [
        f"{delta * 100:+.1f} [{lo:+.1f}, {hi:+.1f}]"
        for delta, (lo, hi) in zip(deltas, intervals(rows, queries, before, after), strict=True)
    ]
    return f"| {before} → {after} | {win} / {loss} | " + " | ".join(cells) + " |"


def audit(rows, records, queries, catalog):
    groups = defaultdict(list)
    losses = []
    filtered = different_cards = different_types = 0
    for row, raw, q in zip(rows, records, queries, strict=True):
        article = q["constraints"]["subcategory"]
        groups[article].append(row)
        if row["legacy"]["hit"] and not row["EGR"]["hit"]:
            losses.append(q["id"])
        allowed = raw["prediction"]["allowed"]
        filtered += int(bool(allowed) and article not in allowed)
        a, b = raw["results"]["EGR"], raw["results"]["rules+EGR"]
        different_cards += a != b
        different_types += [catalog[i]["subcategory"] for i in a] != [catalog[i]["subcategory"] for i in b]
    counts = totals(rows, "EGR")
    lines = [
        "## Failure analysis",
        "",
        (
            f"Of {len(rows) - counts['hit']} missed edits, {len(rows) - counts['pool']} lacked a relevant "
            f"candidate, including {filtered} where the gate excluded the correct article. "
            f"The other {counts['pool'] - counts['hit']} had a relevant candidate below rank three."
        ),
        "",
        "Edits that lost a legacy hit include " + ", ".join(losses) + "."
        if losses
        else "No legacy hits were lost.",
        "",
        (
            f"Switching from rules to LambdaMART underneath EGR changed the ordered IDs on {different_cards} "
            f"edits and the ordered article types on {different_types}. Binary labels cannot distinguish "
            "two eligible items of the same type."
        ),
        "",
        "### Results by article",
        "",
        "Each cell compares legacy → EGR.",
        "",
        "| Article | Edits | Hit@3 | All relevant | Wrong / returned |",
        "|---|---:|---:|---:|---:|",
    ]
    for article, group in sorted(groups.items()):
        a, b = totals(group, "legacy"), totals(group, "EGR")
        lines.append(
            f"| {article} | {len(group)} | {a['hit']} → {b['hit']} | {a['strict']} → {b['strict']} | "
            f"{a['wrong']}/{a['cards']} → {b['wrong']}/{b['cards']} |"
        )
    return lines


def report(header, records, queries, catalog, method_path):
    rows = paired(records, queries, catalog)
    n = len(rows)
    split = header["split"]
    articles = [q["constraints"]["subcategory"] for q in queries]
    groups = len(set(articles))
    title, summary = {
        "test": (
            "held-out test",
            f"{n} out-of-index photos across {groups} article types. The policy was selected on development photos.",
        ),
        "dev": (
            "development",
            f"{n} out-of-index photos across {groups} article types. Used for policy selection.",
        ),
        "masked": (
            "catalog regression",
            (
                f"{n} earlier edits across {groups} article types. Each source product was excluded from "
                "prediction, expansion, ranking features and results. This is a regression check on known cases."
            ),
        ),
    }[split]
    lines = [
        "# Photo-edit ablation · " + title,
        "",
        summary,
        "",
        (
            "The first ten rows use the same guarded LambdaMART model. Legacy uses three-neighbor consensus. "
            "None removes that heuristic. E adds eligible neighbors, G limits the pool to a confidence set, "
            "and R adjusts ordering using article support. First forces the top prediction with E and R enabled. "
            "Rules uses the original rule-based ranker."
        ),
        "",
        *TABLE,
        *(table_row(arm, rows, arm) for arm in ARMS),
        "",
        (
            "Pool hit and both Hit columns count edits with at least one relevant item. All relevant requires "
            "a nonempty list with every card correct. Available slots sum min(3, eligible products) per edit. "
            "Binary nDCG uses the same ideal list. Relevance requires the photo article and the explicit edit. "
            "Every candidate passed the explicit color or budget check."
        ),
        "",
        "## Paired differences",
        "",
        (
            "Changes in percentage points with 95% percentile intervals from 10,000 paired resamples "
            f"of {groups} whole article types (seed 2026). A lower wrong-type share is better. "
            "Each comparison against a partial policy adds one component to that policy."
        ),
        "",
        "| Change | Hit@3 wins / losses | Hit@3 | All relevant | Wrong share | Correct slots |",
        "|---|---:|---:|---:|---:|---:|",
        *(compare(rows, queries, arm, "EGR") for arm in ("legacy", "GR", "ER", "EG")),
        "",
        "## By edit",
        "",
        *TABLE,
    ]
    for label, field in [("Color", "color"), ("Budget", "max_price")]:
        subset = [row for row, q in zip(rows, queries, strict=True) if field in q["constraints"]]
        for arm in ("legacy", "EGR"):
            lines.append(table_row(f"{label} · {arm}", subset, arm))
    p = [r["prediction"] for r in records]
    pairs = list(zip(p, articles, strict=True))
    lines += [
        "",
        "## Article prediction before ranking",
        "",
        "| Signal | Coverage | Correct when applied |",
        "|---|---:|---:|",
    ]
    for key, label in SIGNALS.items():
        used = [(d, a) for d, a in pairs if d[key] is not None]
        lines.append(
            f"| {label} | {len(used)}/{n} | {fraction(sum(d[key] == a for d, a in used), len(used))} |"
        )
    for k in (1, 3):
        correct = sum(a in d["top"][:k] for d, a in pairs)
        lines.append(f"| Fused top {k} | {n}/{n} | {fraction(correct, n)} |")
    confident = [(d, a) for d, a in pairs if d["confidence"] >= 0.8]
    correct = sum(d["top"][0] == a for d, a in confident)
    lines.append(
        f"| Fused top 1 at ≥0.8 confidence | {len(confident)}/{n} | {fraction(correct, len(confident))} |"
    )
    for label, size in [("Gate kept one type", 1), ("Gate kept multiple types", 2)]:
        used = [(d, a) for d, a in pairs if min(2, len(d["allowed"])) == size]
        correct = sum(a in d["allowed"] for d, a in used)
        lines.append(f"| {label} | {len(used)}/{n} | {fraction(correct, len(used))} |")
    lines += [
        "",
        (
            f"Exact image anchors {sum(d['exact'] for d in p)}/{n}. "
            f"The confidence gate stayed open on {sum(not d['allowed'] for d in p)} edits. "
            "The last two rows use explicit filters to determine which types are feasible."
        ),
        "",
        *audit(rows, records, queries, catalog),
        "",
        "## Local retrieval timing",
        "",
        (
            "One warm call per edit and policy in rotating order, with an existing photo vector and cached "
            "text vector. Times include candidate generation and ranking. They exclude CLIP encoding and HTTP."
        ),
        "",
        "| Policy | p50 ms | p95 ms |",
        "|---|---:|---:|",
    ]
    for arm in ("legacy", "EGR"):
        median, p95 = np.percentile([r["us"][arm] for r in records], (50, 95)) / 1000
        lines.append(f"| {arm} | {median:.2f} | {p95:.2f} |")
    lines += [
        "",
        "## Reproduction",
        "",
        f"- [Ordered cards and pools](category-{split}.jsonl) · [Method]({method_path})",
        f"- CLIP {header['clip']} with {header['engine']}, LightGBM {header['versions']['lightgbm']}",
        f"- Model SHA-256 `{header['ranker_sha256']}`",
        f"- Photo fixture SHA-256 `{header['edits_sha256']}`",
        "",
        (
            "The catalog contains labeled examples of all types. Tuning and test queries target disjoint types. "
            "Judgments use catalog metadata and simulated prices. They do not assess subjective style or sales."
        ),
    ]
    return "\n".join(lines) + "\n"
