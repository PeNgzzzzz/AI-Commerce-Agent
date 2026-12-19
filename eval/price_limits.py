"""Exercise bilingual price ceilings through /chat at empty, boundary and populated prices."""

import argparse
import hashlib
import json
from pathlib import Path

from backend.config import get_settings
from backend.embeddings import load_catalog

from .build_queries import CATALOG
from .eval_agent import Expected, agent_client, eligible, send_turn
from .planner_benchmark import compact, planner_digest

PHRASES = {
    "黑色背包，{}，要现货。": (
        "不超过{}美元",
        "{}美元以内",
        "预算{}美元",
        "最多{}美元",
        "别超过{}美元",
        "不要超过{}美元",
        "不能超过{}美元",
        "不得超过{}美元",
        "不高于{}美元",
        "预算上限是{}美元",
    ),
    "Black backpacks in stock, {}.": (
        "at most ${}",
        "no more than ${}",
        "up to ${}",
        "${} or less",
        "nothing over ${}",
        "not over ${}",
        "no higher than ${}",
        "I can't spend more than ${}",
        "my limit is ${}",
        "I can spend a maximum of ${}",
    ),
}


CAPS = (70, 74, 80)


def cases(catalog):
    for cap in CAPS:
        slots = {
            "subcategories": ["backpacks"],
            "colors": ["black"],
            "in_stock": True,
            "max_price": cap,
            "max_inclusive": True,
        }
        count = sum(eligible(product, slots) for product in catalog.values())
        for prompt, variants in PHRASES.items():
            for variant in variants:
                yield (
                    {
                        "say": prompt.format(variant.format(cap)),
                        "tools": "search_products",
                        "filters": slots,
                        "empty": not count,
                        "pending": None if count else "relax_budget",
                    },
                    min(3, count),
                )


def score(case, count, reply, catalog):
    result = Expected().score(case, reply, catalog)
    cap = case["filters"]["max_price"]
    return {
        "message": case["say"],
        "cap": cap,
        "pass": all(result["checks"].values()) and len(result["ids"]) == count,
        "reversed": result["filters"].get("min_price") == cap,
        "missing": not {"min_price", "max_price"}.intersection(result["filters"]),
        "over_budget": any(p["price"] > cap for p in reply["products"]),
    }


def check(profile, output=None):
    catalog = {str(p["id"]): p for p in load_catalog()}
    observations = []
    with agent_client(profile) as client:
        for i, (case, count) in enumerate(cases(catalog)):
            reply = send_turn(client, f"limit-{i}", case, Expected())
            if output:
                observations.append({"say": case["say"], "response": compact(reply)})
            yield score(case, count, reply, catalog)
    if output:
        meta = {
            "profile": profile,
            "catalog": hashlib.sha256(CATALOG.read_bytes()).hexdigest(),
            "planner_sha256": planner_digest(),
        }
        if profile == "ltr-guarded":
            ranker = get_settings().ltr_model_dir / "model.txt"
            meta["ranker_sha256"] = hashlib.sha256(ranker.read_bytes()).hexdigest()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in [meta, *observations]),
            encoding="utf-8",
        )


def replay(path):
    meta, *observations = map(json.loads, path.read_text(encoding="utf-8").splitlines())
    if meta["catalog"] != hashlib.sha256(CATALOG.read_bytes()).hexdigest():
        raise ValueError("Price check catalog changed")
    catalog = {str(p["id"]): p for p in load_catalog()}
    rows = []
    for (case, count), row in zip(cases(catalog), observations, strict=True):
        if row["say"] != case["say"]:
            raise ValueError("Price check prompt changed")
        rows.append(score(case, count, row["response"], catalog))
    return meta, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("lexical", "rules", "ltr-guarded"), default="lexical")
    parser.add_argument("--output", type=Path, help="Save public responses for offline scoring")
    args = parser.parse_args()
    rows = list(check(args.profile, args.output))
    for cap in CAPS:
        group = [row for row in rows if row["cap"] == cap]
        print(
            f"USD {cap} ({len(group)} queries)",
            {key: sum(row[key] for row in group) for key in ("pass", "reversed", "missing", "over_budget")},
        )
    failures = [row["message"] for row in rows if not row["pass"]]
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
