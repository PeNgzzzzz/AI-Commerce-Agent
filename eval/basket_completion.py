"""One observed item, hidden basket remainder. No customer, invoice or product IDs in the trace."""

from __future__ import annotations

import argparse
from pathlib import Path
from statistics import mean

import numpy as np

from .personalization_metrics import SEED, dump_rows, interval, load_rows, publish
from .retail_benchmark import AUDIT, TEST, VALID, K, Snapshot
from .retail_data import SHA256, load_baskets
from .retail_report import DCG

MONTHS = (VALID, TEST, AUDIT)
GRID = (0.25, 0.5, 0.75)
BLENDS = range(3, 3 + len(GRID))
SHUFFLED = BLENDS.stop
NAMES = (
    "Popular",
    "Repeat",
    "Current item",
    *(f"Item weight {w}" for w in GRID),
    "Shuffled item",
    *(f"Shuffled weight {w}" for w in GRID),
)


def ranked_scores(signal, popular):
    # Zero evidence does not create an artificial boost for a popular item.
    order = popular[np.argsort(-signal[popular], kind="stable")]
    scores = np.zeros(len(order))
    scores[order] = 10 / (10 + np.arange(len(order)))
    return scores * (signal > 0)


def rank(snapshot, user, anchor, donor):
    """Only the observed SKU and pre-cutoff counts reach ranking."""
    popular = snapshot.popular
    history = [pid for _, ids in snapshot.past.get(user, ()) for pid in ids]
    repeats = np.bincount(history, minlength=len(popular))
    r = ranked_scores(repeats, popular)

    def affinity(token):
        if token is None:
            return np.zeros(len(popular))
        return ranked_scores(snapshot.similarity[token], popular)

    def top(values):
        order = popular[np.argsort(-values[popular], kind="stable")]
        return order[order != anchor][:K] if anchor is not None else order[:K]

    a = affinity(anchor)
    unrelated = affinity(donor)
    return [
        top(np.zeros(len(popular))),
        top(r),
        top(a),
        *(top(w * a + (1 - w) * r) for w in GRID),
        top(unrelated),
        *(top(w * unrelated + (1 - w) * r) for w in GRID),
    ]


def sample(snapshot):
    """Do not condition on the held-out SKU being available to the ranker."""
    rng = np.random.default_rng(SEED)
    queries = []
    for u in snapshot.users:
        items = sorted(snapshot.target[u].items)
        if len(items) < 2:
            continue
        anchor = snapshot.ids.get(items.pop(int(rng.integers(len(items)))))
        known = {snapshot.ids[pid] for pid in items if pid in snapshot.ids}
        queries.append((u, anchor, len(items), known))
    # A permutation without self-pairs supplies an unrelated observed item.
    sequence = rng.permutation(len(queries)).tolist()
    donor = {u: queries[v][1] for u, v in zip(sequence, sequence[1:] + sequence[:1], strict=True)}
    rows = []
    for i, (u, anchor, count, known) in enumerate(queries):
        masks = []
        for order in rank(snapshot, u, anchor, donor[i]):
            if len(set(order)) != K or anchor in set(order):
                raise ValueError("Ineligible item in basket completion")
            masks.append(sum(1 << j for j, pid in enumerate(order) if pid in known))
        rows.append([int(u in snapshot.past), int(anchor is not None), count, len(known), masks])
    return rows


def score(row, i):
    mask = row[4][i]
    ideal = (1 << min(K, row[2])) - 1
    return DCG[mask] / DCG[ideal], mask.bit_count() / row[2], float(mask > 0)


def evaluate(rows, i):
    return tuple(map(mean, zip(*(score(row, i) for row in rows), strict=True)))


def render(data):
    meta, *sections = data
    if meta != {"source": SHA256, "seed": SEED, "policies": list(NAMES)} or len(sections) != 3:
        raise ValueError("Unexpected completion protocol")
    for month, section in zip(MONTHS, sections, strict=True):
        if section["month"] != month or not section["cases"] or section["count"] != len(section["cases"]):
            raise ValueError("Missing month or incomplete sample")
        for warm, known, total, available, masks in section["cases"]:
            if (
                warm not in (0, 1)
                or known not in (0, 1)
                or not 0 <= available <= total
                or total < 1
                or len(masks) != len(NAMES)
                or any(type(m) is not int or not 0 <= m < 2**K or m.bit_count() > available for m in masks)
                or (not warm and masks[0] != masks[1])
                or (not known and masks[0] != masks[2])
            ):
                raise ValueError("Invalid hit positions or fallback")
    valid, test, audit = [s["cases"] for s in sections]
    best = max(BLENDS, key=lambda i: evaluate(valid, i)[0])
    control = SHUFFLED + 1 + (best - BLENDS.start)
    lines = [
        "# Basket completion · UCI Online Retail",
        "",
        (
            "How well can the other items in a purchase be predicted after revealing one SKU? "
            "This is an offline co-purchase task. It has no fashion labels, total budgets or actual browsing events."
        ),
        "",
        (
            "For each shopper use the first basket of each evaluation window if it contains at least two distinct SKUs. "
            "Reveal one uniformly sampled SKU. Hide all others, including previously unseen targets. Rank the entire "
            "pre-cutoff catalog except the revealed item. No future transaction enters any feature."
        ),
        "",
        (
            f"September selects **{NAMES[best]}** by nDCG@10 across {len(valid):,} eligible shoppers. "
            "Keep that weight in November and December 1–7. Refresh features as of the start of each month."
        ),
        "",
        "| Policy | September nDCG | November nDCG | Recall@10 | Hit@10 | December nDCG |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for i, name in enumerate(NAMES):
        if i > SHUFFLED and i != control:
            continue
        v, _, _ = evaluate(valid, i)
        n, r, h = evaluate(test, i)
        d, _, _ = evaluate(audit, i)
        lines.append(f"| {name} | {v:.4f} | {n:.4f} | {r:.4f} | {h:.4f} | {d:.4f} |")
    lines.extend(
        [
            "",
            "## Does the observed item help?",
            "",
            "Paired nDCG@10 changes and 95% intervals use 2,000 bootstrap samples of shoppers within each window.",
            "",
        ]
    )
    for name, rows in (("November", test), ("December 1–7", audit)):
        cold = sum(1 - r[0] for r in rows)
        lines.append(f"### {name} · {len(rows):,} shoppers, {cold} without history")
        lines.append("")
        for a, b in ((2, 0), (2, SHUFFLED), (best, 1), (best, 2), (best, control)):
            delta = [score(row, a)[0] - score(row, b)[0] for row in rows]
            lines.append(f"- {NAMES[a]} − {NAMES[b]} · {interval(delta, range(len(rows)))}")
        lines.append("")
    lines.extend(
        [
            "## Protocol",
            "",
            (
                "- Use the [same snapshots and cleaning](retail.md) as the next-basket experiment. Popularity counts baskets "
                "in the last 30 days. Repeat counts previous baskets from the shopper. Current item uses historical "
                "SKU co-occurrence cosine with the denominator increased by five."
            ),
            (
                "- Convert positive repeat and similarity scores separately to 10 / (10 + zero-based rank). Blend the "
                "two by the stated item weight. Break ties by recent popularity and then SKU. An unknown observed SKU "
                "has no item signal. The shuffled control substitutes another shopper’s revealed item within the same "
                "window while still excluding the actual revealed item from recommendations."
            ),
            (
                "- Each [observation](basket-completion.jsonl) stores history and anchor-availability flags, hidden counts "
                "and ten-bit hit masks. Verification rescores the masks. Fresh inference requires the original archive."
            ),
            (
                "- Source · Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning "
                "Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Results are derived from historical "
                "baskets and cannot establish fashion compatibility, conversion or causal effects."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = args.dir / "basket-completion.jsonl"
    if not args.verify:
        baskets, _ = load_baskets()
        data = [{"source": SHA256, "seed": SEED, "policies": list(NAMES)}]
        for month in MONTHS:
            rows = sample(Snapshot(baskets, month))
            data.append({"month": month, "cases": rows, "count": len(rows)})
        dump_rows(path, data)
    publish(path.with_suffix(".md"), render(load_rows(path)), verify=args.verify)


if __name__ == "__main__":
    main()
