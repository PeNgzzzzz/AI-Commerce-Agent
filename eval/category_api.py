"""Run the paired article policies through the public upload and follow-up APIs."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import agent_photos as photos
from .category_benchmark import inputs
from .category_report import load_suite, paired
from .dataset import load_queries
from .eval_retrieval import save

POLICIES = ("legacy", "adaptive")


def collect(queries, policy):
    for i, row in enumerate(photos.collect(queries, category_policy=policy), 1):
        if i % 100 == 0:
            print(f"{policy} {i}/{len(queries) * len(photos.RANKERS)} ranker/photo pairs", flush=True)
        yield row


def validate(rows, catalog, queries):
    metrics = photos.score(rows, catalog, queries)
    for (ranker, variant), values in metrics.items():
        if (
            values["route"] != values["n"]
            or values["violations"]
            or (variant == "follow" and values["same"] != values["n"])
        ):
            raise ValueError(f"Inspect {ranker} {variant} routing, filters or ordered results")
    return metrics


def api_report(folder, catalog, fresh, known):
    queries = {**fresh, **known}
    header, *records = load_queries(folder / "category-test.jsonl")
    if any(header.get(k) != v for k, v in inputs("test").items()):
        raise ValueError("Run the paired test ablation on the same edits first")
    paired(records, list(fresh.values()), catalog)
    offline = {row["id"]: row["results"] for row in records}
    old = photos.read_records(photos.RESULTS / "agent-photos.jsonl", known)
    lines = [
        "# Photo category consistency through FastAPI",
        "",
        (
            "Every variant uses a new session and the actual JPEG upload. Both policies use the same local "
            "planner, CLIP indexes and ranker. The historical regression sample is reported separately."
        ),
        "",
    ]
    runs = {}
    for policy in POLICIES:
        rows = photos.read_records(folder / f"category-api-{policy}.jsonl", queries)
        runs[policy] = rows
        for row in rows:
            if row["id"] in fresh:
                arm = {
                    ("rules", "legacy"): "rules",
                    ("rules", "adaptive"): "rules+EGR",
                    ("ltr-guarded", "legacy"): "legacy",
                    ("ltr-guarded", "adaptive"): "EGR",
                }[row["ranker"], policy]
                if row["joint"]["ids"] != offline[row["id"]][arm]:
                    raise ValueError(f"{row['id']}: API and offline {arm} cards differ")

    for title, subset in [("Out-of-index test photos", fresh), ("Earlier photo regressions", known)]:
        lines.extend(
            [
                f"## {title}",
                "",
                "| Ranker | Edit | Cases | Hit@1 | Hit@3 | Wins / losses | All relevant | Wrong type / cards |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        before, after = [[r for r in runs[name] if r["id"] in subset] for name in POLICIES]
        base = validate(before, catalog, subset)
        validate(after, catalog, subset)
        current = photos.score(after, catalog, subset, baseline=before)
        for key, b in current.items():
            a = base[key]
            ranker, variant = key
            lines.append(
                f"| {ranker} | {variant} | {b['n']} | {a['first']} → {b['first']} | {a['hit']} → {b['hit']} | "
                f"{b['gained']} / {b['lost']} | {a['strict']} → {b['strict']} | "
                f"{a['other']}/{a['cards']} → {b['other']}/{b['cards']} |"
            )
        lines.append("")
    previous = [r for r in runs["legacy"] if r["id"] in known]
    unchanged = sum(a == b for a, b in zip(previous, old, strict=True))
    lines += [
        "### Earlier follow-ups by photo source",
        "",
        (
            f"On {unchanged}/{len(old)} ranker and photo pairs, the legacy rerun exactly reproduced all "
            "stored tool names, visual flags and ordered cards from the earlier planner comparison."
        ),
        "",
        "| Ranker | Source | Cases | Hit@3 | All relevant | Wrong type / cards |",
        "|---|---|---:|---:|---:|---:|",
    ]
    groups = [
        photos.followup_groups([r for r in runs[name] if r["id"] in known], catalog, known)
        for name in POLICIES
    ]
    for ranker in photos.RANKERS:
        for source in ("catalog", "out of index"):
            a, b = [group[source][ranker, "follow"] for group in groups]
            lines.append(
                f"| {ranker} | {source} | {b['n']} | {a['hit']} → {b['hit']} | "
                f"{a['strict']} → {b['strict']} | {a['other']}/{a['cards']} → {b['other']}/{b['cards']} |"
            )
    lines += [
        "",
        (
            "Legacy → adaptive. Joint sends the photo and edit together. Follow repeats the same words after a "
            "bare upload. Short sends a minimal color or price edit. Explicit refers back to the uploaded photo "
            "on price edits only. These variants reuse photos and must not be added as independent observations."
        ),
        "",
        (
            "All runs retained the visual reference, took the expected route and returned no explicit color or "
            "budget violations. Joint and follow returned identical ordered IDs on both policies and both rankers. "
            "Joint results on the new test photos also matched the direct retrieval ablation."
        ),
        "",
        (
            f"The earlier suite contains {sum('image_product_id' in q for q in known.values())} catalog photos. "
            "An unambiguous exact CLIP match can anchor their type. The new suite excludes catalog photos. "
            "Prices are simulated and relevance comes from catalog metadata."
        ),
        "",
        (
            "[Legacy responses](category-api-legacy.jsonl) · [Adaptive responses](category-api-adaptive.jsonl) · "
            "[Ablation](category-test.md)"
        ),
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    catalog, edits = load_suite("test")
    fresh = {q["id"]: q for q in edits}
    _, known = photos.cases()
    queries = {**fresh, **known}
    if not args.verify:
        for policy in POLICIES:
            photos.write_records(
                args.dir / f"category-api-{policy}.jsonl", queries, collect(queries, policy)
            )
    content = api_report(args.dir, catalog, fresh, known)
    path = args.dir / "category-api.md"
    if args.verify:
        if path.read_text(encoding="utf-8") != content:
            parser.error("Saved API results differ from the recomputed report")
        print(f"Verified both policies for {len(queries)} photo edits on both rankers")
    else:
        save(path, content)
        print(content)


if __name__ == "__main__":
    main()
