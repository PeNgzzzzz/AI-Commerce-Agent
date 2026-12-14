"""Build deterministic metadata-based relevance judgments without importing the ranker."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "backend/data/catalog/products.json"
BENCHMARK = ROOT / "eval/benchmark.jsonl"
LEGACY = ROOT / "eval/queries.jsonl"
VERSION = "catalog-v1"

# Hand-written, category-level probes. They deliberately avoid the article name.
PARAPHRASES = {
    "backpacks": "I need to carry my books on both shoulders between classes.",
    "wallets": "Something compact to hold my cards and banknotes in my pocket.",
    "sunglasses": "What could shield my eyes from the glare when driving?",
    "watches": "I'd like a timepiece I can wear on my wrist.",
    "earrings": "I'm looking for a pair of studs for pierced ears.",
    "belts": "Something with a buckle to keep my trousers up.",
    "gloves": "What can I put on my hands to keep my fingers warm?",
    "scarves": "Something soft to wrap around my neck on cold mornings.",
    "jeans": "A pair of classic denim pants for weekends.",
    "track_pants": "I'm looking for joggers to warm up in before practice.",
    "tshirts": "A short sleeve crew neck tee for casual weekends.",
    "shorts": "I need above-the-knee bottoms to exercise in during summer.",
    "skirts": "I'm after a pleated midi bottom to wear with a blouse.",
    "jackets": "A lightweight outer layer with a zip for cool evenings.",
    "formal_shoes": "What footwear goes well with a business suit at the office?",
    "sports_shoes": "A pair of trainers for my first 5K.",
    "heels": "I want a pair of stilettos to go with an evening gown.",
    "flip_flops": "Beach footwear with a strap between the toes.",
    "socks": "A pair of ankle length hosiery to wear inside my sneakers.",
    "duffel_bag": "Something roomy to carry my gym kit by the handles.",
    "ties": "A silk necktie to go with a white office shirt.",
    "ring": "A small band to wear on one finger.",
    "laptop_bag": "I need a padded case to carry my notebook computer to work.",
    "bath_robe": "A wrap to put on after a shower.",
}


def stable_id(value: str) -> str:
    return hashlib.sha256(f"{VERSION}:{value}".encode()).hexdigest()


def matches_constraints(product: dict, conditions: dict) -> bool:
    """Gold conditions. The retrieval pipeline receives only the raw text/image."""
    return (
        ("subcategory" not in conditions or product["subcategory"] == conditions["subcategory"])
        and ("color" not in conditions or product["color"] == conditions["color"])
        and product.get("color") != conditions.get("excluded_color", "")
        and product.get("brand") != conditions.get("excluded_brand", "")
        and ("max_price" not in conditions or product["price"] <= conditions["max_price"])
        and (
            "inventory_status" not in conditions
            or product["inventory_status"] == conditions["inventory_status"]
        )
    )


def split_subcategories(groups: dict[str, list[dict]]) -> set[str]:
    """Hold out roughly 30% per broad category, keeping known development cases out."""
    legacy = [json.loads(line) for line in LEGACY.read_text().splitlines() if line.strip()]
    seen = {sub for q in legacy for sub in q.get("expected_subcategories", [])}
    categories = defaultdict(list)
    for sub, products in groups.items():
        categories[products[0]["category"]].append(sub)
    test = set()
    for names in categories.values():
        unseen = sorted(set(names) - seen, key=stable_id)
        test.update(unseen[: round(len(names) * 0.30)])
    return test


def build_queries(catalog: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for product in catalog:
        groups[product["subcategory"]].append(product)
    held_out = split_subcategories(groups)
    rows = []

    def add(task: str, text: str = "", *, image=None, filters=None, prefer=None):
        conditions = {"subcategory": sub, **(filters or {})}
        mode = ("multimodal" if text else "image") if image else "text"
        row = {
            "id": f"{sub}.{task}",
            "split": split,
            "mode": mode,
            "task": task,
            "expected_categories": [group[0]["category"]],
            "expected_subcategories": [sub],
        }
        if text:
            row["query"] = text
        if image:
            row["image_product_id"] = image["id"]
        if task == "exact":
            # This diagnostic alone permits the reference product as the answer.
            row["relevance"] = {image["id"]: 1}
        else:
            candidates = [p for p in group if p["id"] != row.get("image_product_id")]
            relevant = [p for p in candidates if matches_constraints(p, conditions)]
            row["relevance"] = {p["id"]: 1 + int(bool(prefer and prefer(p))) for p in relevant}
            if filters:
                row["constraints"] = conditions
                # Same article type, wrong attribute. Use all such hard negatives.
                row["negative_product_ids"] = [p["id"] for p in candidates if p not in relevant]
            if task == "no-match":
                row["expect_empty"] = True
                if relevant:
                    raise ValueError(f"Unexpected positive for {row['id']}")
            elif not relevant:
                raise ValueError(f"No positives for {row['id']}")
        rows.append(row)

    for position, sub in enumerate(sorted(groups)):
        group = sorted(groups[sub], key=lambda p: stable_id(p["id"]))
        if len(group) < 4:
            raise ValueError(f"Need at least four products per subcategory: {sub}")
        split = "test" if sub in held_out else "dev"
        article = {"tshirts": "t-shirts"}.get(sub, sub.replace("_", " "))
        popular_color = Counter(p["color"] for p in group).most_common(1)[0][0]
        usage = Counter(p["source"]["usage"] for p in group).most_common(1)[0][0]
        purpose = {
            "Casual": "weekend wear",
            "Sports": "training",
            "Formal": "the office",
            "Ethnic": "a celebration",
            "Smart Casual": "a dinner out",
            "Party": "a party",
            "Travel": "travel",
        }.get(usage, usage.lower())
        if sub in PARAPHRASES:
            add("paraphrase", PARAPHRASES[sub])
        add(
            "style",
            f"Can you suggest {article} for {purpose}?",
            prefer=lambda p, usage=usage: p["source"]["usage"] == usage,
        )
        color = popular_color.lower()
        add(
            "color",
            (
                f"Show me {color} {article}.",
                f"I'd like {article} in {color}.",
                f"Do you carry {article} in {color}?",
            )[position % 3],
            filters={"color": popular_color},
        )

        prices = sorted(p["price"] for p in group)
        budget = prices[len(group) // 3]
        add(
            "budget",
            (
                f"I need {article} for under ${budget + 1:g}.",
                f"I'm shopping for {article}, my budget is at most ${budget:g}.",
                f"Show me {article} up to ${budget:g}.",
            )[position % 3],
            filters={"max_price": budget},
        )
        brand, count = Counter(p["brand"] for p in group).most_common(1)[0]
        if count < len(group) and position % 2 == 0:
            add("exclude", f"I want {article}, excluding {brand}.", filters={"excluded_brand": brand})
        elif any(p["color"] != popular_color for p in group):
            add(
                "exclude",
                f"Find {article}, but not {popular_color.lower()}.",
                filters={"excluded_color": popular_color},
            )

        if position % 3 == 0:
            ceiling = prices[0] - 1
            add("no-match", f"Any {article} up to ${ceiling:g}?", filters={"max_price": ceiling})
        elif any(p["inventory_status"] == "in_stock" for p in group):
            add("stock", f"Only {article} currently in stock.", filters={"inventory_status": "in_stock"})

        add("exact", image=group[0])
        ref = group[1]
        add(
            "similar",
            image=ref,
            prefer=lambda p, ref=ref: p["color"] == ref["color"] and p["gender"] == ref["gender"],
        )
        target = next((p for p in group if p["color"] != popular_color), None)
        if target:
            add(
                "change-color",
                (
                    f"Something like this but in {color}.",
                    f"Do you have a {color} version of this?",
                    f"Same style, different color. Try {color}.",
                )[position % 3],
                image=target,
                filters={"color": popular_color},
            )
        expensive = max(group, key=lambda p: p["price"])
        add(
            "change-budget",
            f"Find a similar alternative for at most ${budget:g}.",
            image=expensive,
            filters={"max_price": budget},
        )

    # Targeted dev probes for cross-article activity conflicts and intent shifts.
    probes = [
        ("shorts", "black shorts for running", "Black"),
        ("shorts", "black shorts for basketball", "Black"),
        ("jackets", "a black jacket for hiking", "Black"),
        ("backpacks", "a black backpack for hiking", "Black"),
        ("track_pants", "grey track pants for jogging", "Grey"),
        ("sports_shoes", "find something like this but better for running", None),
        ("sports_shoes", "find something like this but better for basketball", None),
    ]
    for i, (sub, text, color) in enumerate(probes):
        group = sorted(groups[sub], key=lambda p: stable_id(p["id"]))
        split = "dev"
        source = (
            group[-1]
            if color
            else min(groups["formal_shoes" if i == 5 else "sandals"], key=lambda p: p["id"])
        )
        add(f"activity-{i}", text, image=source, filters={"color": color} if color else None)
    return rows


def render(catalog_path: Path) -> str:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    return "".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in build_queries(catalog)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG)
    parser.add_argument("--output", type=Path, default=BENCHMARK)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = render(args.catalog)
    if args.check:
        if not args.output.exists() or content != args.output.read_text(encoding="utf-8"):
            parser.error("Benchmark differs from the catalog or generator. Regenerate and review the change.")
    else:
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_text(content, encoding="utf-8")
    print(
        f"{len(content.splitlines())} queries · {args.output.name} · sha256={hashlib.sha256(content.encode()).hexdigest()}"
    )


if __name__ == "__main__":
    main()
