"""Compare candidate selection, exact optimization and local repairs on identical inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from unittest.mock import patch

from backend import taste
from backend.bundle_agent import rank_article
from backend.config import get_settings
from backend.retrieval import retrieve_products

from .build_queries import CATALOG
from .bundle_cases import cases, digest
from .bundle_methods import POLICIES, ids, run
from .personalization_metrics import SEED, dump_rows, load_rows, publish

REPEATS = 3
AUDIT = (11, 14)


def policies(case):
    # F and G are identical until there is a prior selection.
    return [p for p in POLICIES if case.keep or p != "stable"]


def collect(catalog):
    from .bundle_milp import audit

    orders = {
        a: rank_article(a, retrieve_products, catalog)
        for a in sorted({p["subcategory"] for p in catalog.values()})
    }
    manifest = {"orders": orders, "inputs": digest(), "ranker": taste.signature(), "repeats": REPEATS}
    yield manifest
    for case in cases(orders, catalog):
        row = {"case": case.key, "predictions": {}, "us": {}}
        if case.phase == "initial" and int(case.key.split(".")[1]) in AUDIT:
            row["milp"] = audit(case.plan, case.pools)
        methods = policies(case)
        rng = random.Random(f"{SEED}:timing:{case.key}")
        times = {p: [] for p in methods}
        for trial in range(REPEATS):
            rng.shuffle(methods)
            for policy in methods:
                start = perf_counter_ns()
                result = run(policy, case.plan, case.pools, case.keep)
                times[policy].append(perf_counter_ns() - start)
                chosen = ids(result)
                if row["predictions"].setdefault(policy, chosen) != chosen:
                    raise ValueError("Non-reproducible bundle decision")
        row["us"] = {p: round(median(t) / 1000, 3) for p, t in times.items()}
        yield row


def replay(rows, catalog, *, check_algorithms=True):
    from .bundle_plot import plot
    from .bundle_report import evaluate, render

    manifest = rows[0]
    if (
        manifest["inputs"] != digest()
        or manifest["repeats"] != REPEATS
        or manifest["ranker"]["catalog"] != hashlib.sha256(CATALOG.read_bytes()).hexdigest()
    ):
        raise ValueError("Catalog or bundle inputs changed")
    records = []
    for case, row in zip(cases(manifest["orders"], catalog), rows[1:], strict=True):
        methods = policies(case)
        if (
            row["case"] != case.key
            or set(row["predictions"]) != set(methods)
            or set(row["us"]) != set(methods)
        ):
            raise ValueError("Unpaired or missing bundle observations")
        audited = case.phase == "initial" and int(case.key.split(".")[1]) in AUDIT
        if ("milp" in row) != audited:
            raise ValueError("Missing MILP reference")
        if check_algorithms:
            for name, chosen in row["predictions"].items():
                if ids(run(name, case.plan, case.pools, case.keep)) != tuple(chosen):
                    raise ValueError(f"Changed selection for {case.key} / {name}")
        records.extend(evaluate(case, row))
    return render(records, manifest["orders"], catalog), plot(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = args.dir / "bundles.jsonl"
    catalog = {str(p["id"]): p for p in json.loads(CATALOG.read_text())}
    settings = get_settings()
    with (
        patch.object(settings, "local_ranker", "ltr-guarded"),
        patch.object(settings, "use_mock_openai", True),
        patch.object(settings, "personalization_policy", "profile"),
    ):
        if not args.verify:
            dump_rows(path, list(collect(catalog)))
        report, chart = replay(load_rows(path), catalog, check_algorithms=args.verify)
    publish(path.with_suffix(".md"), report, verify=args.verify)
    publish(path.with_suffix(".svg"), chart, verify=args.verify)


if __name__ == "__main__":
    main()
