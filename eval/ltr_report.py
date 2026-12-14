"""Markdown summaries for the grouped development run and the paired test."""

from __future__ import annotations

import os

from .build_queries import ROOT


def methodology(path):
    return os.path.relpath(ROOT / "docs/learning-to-rank.md", path.parent)


def fmt(value):
    return "—" if value is None else f"{value:.4f}"


def row(*values):
    return "| " + " | ".join(map(str, values)) + " |"


def dev_report(doc, path):
    model = doc["model"]
    lines = [
        "# LambdaMART development results",
        "",
        (
            f"{model['dev_queries']} development queries · {len(doc['folds'])} folds by article type · "
            f"{model['extra_queries']} additional training photos · LightGBM {model['lightgbm']}"
        ),
        "",
        (
            "Each original development query was scored by a model trained outside its fold. "
            "The same folds were used to select hyperparameters. These scores are for model selection."
        ),
        "",
        "## Feature and data ablations",
        "",
        "| Run | Leaves | Trees | Hit@3 | nDCG@5 | Text nDCG | Image nDCG | Image + text nDCG | Image Hit@3 | Exact@1 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, run in doc["runs"].items():
        summary = run["summary"]
        modes = summary["by_mode"]
        lines.append(
            row(
                name,
                run.get("num_leaves", "—"),
                run.get("rounds", "—"),
                fmt(summary["strict_hit_at_3"]),
                fmt(summary["ndcg_at_5"]),
                *(fmt(modes[m]["ndcg_at_5"]) for m in ("text", "image", "multimodal")),
                fmt(modes["image"]["strict_hit_at_3"]),
                fmt(summary["exact_hit_at_1"]),
            )
        )
    lines.extend(
        [
            "",
            (
                "Signals uses retrieval scores, rule rank and channel flags. Cosines adds four CLIP similarities. "
                "Full adds token overlap and catalog neighborhood statistics. Augmented uses all features and extra "
                "training photos. Guarded applies the serving policy to the selected model."
            ),
            "",
            (
                f"Of {model['dev_queries']} original queries, {model['diagnostics']} were diagnostics and "
                f"{model['informative_queries']} supplied a ranking preference. An additional "
                f"{model['extra_informative']} photo queries supplied preferences. All original ranked queries, "
                "including empty or constant-grade pools, count in validation."
            ),
            "",
            "## Cross-validation",
            "",
            "| Fold | Held-out article types | Validation queries | Original train groups | Augmented train groups | Augmented rows |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for f in doc["folds"]:
        lines.append(
            row(
                f["fold"] + 1,
                len(f["valid_articles"]),
                f["valid_queries"],
                f["base_training_groups"],
                f["training_groups"],
                f["training_rows"],
            )
        )
    lines.extend(
        [
            "",
            (
                f"Selected **{model['recipe']}** with {model['params']['num_leaves']} leaves and {model['rounds']} "
                f"rounds. The refit used {model['training_groups']} groups and {model['training_rows']:,} candidate rows."
            ),
            "",
            "## Largest shares of total split gain",
            "",
            "| Feature | Gain share |",
            "|---|---:|",
        ]
    )
    for name, gain in sorted(model["gain_share"].items(), key=lambda x: -x[1])[:10]:
        lines.append(row(f"`{name}`", f"{gain:.2%}"))
    lines.extend(
        [
            "",
            f"Gain describes this model fit. Correlated features can share signal. See [methodology]({methodology(path)}).",
            "",
            f"- Development labels SHA-256 `{model['dev_sha256']}`",
            f"- Extra training data SHA-256 `{model['extra_sha256']}`",
            f"- Model SHA-256 `{model['model_sha256']}`",
        ]
    )
    return "\n".join(lines)


def test_report(doc, path):
    meta = doc["metadata"]
    model = meta["model"]
    overall = doc["slices"]["all"]
    lines = [
        "# Held-out LambdaMART comparison",
        "",
        (
            f"{meta['queries']} test queries · {meta['platform']} · {meta['engine']} · "
            f"{meta['clip_model']} · {model['signature']['candidate_pool']} candidates maximum"
        ),
        "",
        (
            "All runs used the same ordered candidate pools. The evaluator rejected changes in membership, "
            "rule order or repeated predictions. Exact and no-match cases have separate denominators."
        ),
        "",
        "## Aggregate scores",
        "",
        "| Ordering | Ranked | Hit@1 | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | No-match |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in overall["scores"].items():
        lines.append(
            row(
                name,
                s["denominators"]["ndcg_at_5"],
                *(
                    fmt(s[k])
                    for k in (
                        "strict_hit_at_1",
                        "strict_hit_at_3",
                        "strict_mrr",
                        "recall_at_k",
                        "ndcg_at_5",
                        "constraint_satisfaction_at_3",
                        "exact_hit_at_1",
                        "no_match_accuracy",
                    )
                ),
            )
        )
    lines.extend(
        [
            "",
            (
                "Votes sorts by weighted neighbor agreement on article type, preserving rule order for ties. "
                "LTR uses the fitted LambdaMART scores. Guarded uses the same model with an image top-three "
                "boundary, exact-image protection and a rule fallback for activity shifts."
            ),
            "",
            "## Results by input",
            "",
            "| Slice | Ranked | Ordering | Hit@3 | nDCG@5 | Recall@20 | Satisfied@3 | Pool ceiling |",
            "|---|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for group in (
        "catalog text",
        "catalog image",
        "catalog multimodal",
        "external image",
        "external multimodal",
    ):
        for name, s in doc["slices"][group]["scores"].items():
            n = s["denominators"]["strict_hit_at_3"]
            lines.append(
                row(
                    group,
                    n,
                    name,
                    f"{round(s['strict_hit_at_3'] * n)}/{n}",
                    *(
                        fmt(s[k])
                        for k in (
                            "ndcg_at_5",
                            "recall_at_k",
                            "constraint_satisfaction_at_3",
                            "candidate_ndcg_ceiling_at_5",
                        )
                    ),
                )
            )
    lines.extend(
        [
            "",
            "## Paired nDCG@5 differences",
            "",
            (
                "The interval uses 2,000 paired bootstrap draws over whole article types. "
                "Gained and lost counts refer to Hit@3."
            ),
            "",
            "| Slice | Comparison | Queries | Wins / ties / losses | Δ nDCG@5 | 95% interval | Hits gained / lost |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for key in ("all", "text", "image", "multimodal"):
        stats = doc["slices"][key]
        changes = {f"rules → {k}": v for k, v in stats["changes"].items()}
        changes["votes → ltr"] = stats["ltr_vs_votes"]
        for label, change in changes.items():
            lo, hi = change["bootstrap_95"]
            lines.append(
                row(
                    key,
                    label,
                    change["pairs"],
                    f"{change['wins']} / {change['ties']} / {change['losses']}",
                    f"{change['ndcg_at_5_delta']:+.4f}",
                    f"[{lo:.4f}, {hi:.4f}]",
                    f"{len(change['gained_hits'])} / {len(change['lost_hits'])}",
                )
            )
    lines.extend(
        [
            "",
            "## Paired Hit@3 differences",
            "",
            "| Comparison | Δ Hit@3 | 95% interval |",
            "|---|---:|---:|",
        ]
    )
    for name, change in overall["changes"].items():
        lo, hi = change["hit_at_3_bootstrap_95"]
        lines.append(row(f"rules → {name}", f"{change['hit_at_3_delta']:+.4f}", f"[{lo:.4f}, {hi:.4f}]"))
    lines.extend(
        [
            "",
            "## Warm retrieval latency",
            "",
            (
                f"Each query ran {meta['repeats']} times per ordering, rotating the execution order. "
                "Percentiles use the median milliseconds per query and include diagnostic cases."
            ),
            "",
            "| Mode | Ordering | P50 ms | P95 ms |",
            "|---|---|---:|---:|",
        ]
    )
    for mode in ("text", "image", "multimodal"):
        for name, s in doc["slices"][mode]["scores"].items():
            lines.append(row(mode, name, f"{s['p50_latency_ms']:.2f}", f"{s['p95_latency_ms']:.2f}"))
    versions = ", ".join(f"{k} {v}" for k, v in meta["packages"].items())
    lines.extend(
        [
            "",
            f"See [methodology and limitations]({methodology(path)}).",
            "",
            f"- Versions · {versions} · OMP_NUM_THREADS={meta['threads']}",
            f"- Catalog SHA-256 `{meta['catalog_sha256']}`",
            *(f"- {name} SHA-256 `{digest}`" for name, digest in meta["suite_sha256"].items()),
            f"- Model SHA-256 `{model['model_sha256']}`",
            f"- Ordered candidate pools SHA-256 `{meta['pools_sha256']}`",
            f"- Python source SHA-256 `{meta['code_sha256']}`",
        ]
    )
    return "\n".join(lines)
