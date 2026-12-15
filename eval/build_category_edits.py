"""Fresh, deterministic color and price edits with no benchmark or training photos."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from backend.prepare_kaggle_catalog import normalize_label, title_or_none

from .augment_ltr import training_photos
from .build_queries import BENCHMARK, CATALOG, ROOT, split_subcategories, stable_id
from .build_unseen import UNSEEN, pixel_digest
from .dataset import load_queries

EDITS = Path(__file__).with_name("category_edits.jsonl")
AUDIT = EDITS.with_name("clarification_edits.jsonl")
PER_ARTICLE = 20
AUDIT_PER_ARTICLE = 30


def generate(products, dataset, *, audit=False):
    """Sample by ID hash only. An image contributes exactly one edit."""
    groups = defaultdict(list)
    for p in products:
        groups[p["subcategory"]].append(p)
    test = split_subcategories(groups)
    catalog = {p["id"]: p for p in products}
    dev = [q for q in load_queries(BENCHMARK) if q["split"] == "dev"]
    # Regenerate the auxiliary training list even on a checkout without a fitted model.
    used = load_queries(UNSEEN) + training_photos(catalog, dev, dataset)
    if audit:
        used += load_queries(EDITS)
    ids = set(catalog) | {q["external_image_id"] for q in used}
    pixels = {pixel_digest(dataset / p["image_path"]) for p in products}
    pixels.update(q["pixels_sha256"] for q in used)
    choices = defaultdict(list)
    with (dataset / "styles.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["id"].isdigit() and row["id"] not in ids:
                choices[normalize_label(row["articleType"])].append(row)
    for sub, group in sorted(groups.items()):
        if audit and sub not in test:
            continue
        prices = sorted(p["price"] for p in group)
        seen = 0
        prefix = "clarification-photo:" if audit else "category-photo:"
        for row in sorted(choices[sub], key=lambda r: stable_id(prefix + r["id"])):
            pid = row["id"]
            path = dataset / "images" / f"{pid}.jpg"
            if pid in ids or not path.is_file():
                continue
            digest = pixel_digest(path)
            if digest in pixels:
                continue
            if seen % 2 == 0:
                colors = {p["color"] for p in group} - {title_or_none(row["baseColour"]), "Na", "Multi"}
                if not colors:
                    continue
                color = min(colors, key=lambda c: stable_id("category-color:" + pid + c))
                edit = {"color": color}
                text = (
                    "Can you find this style in {color}?",
                    "Something like this but in {color}.",
                    "Do you have a {color} version of this?",
                )[(seen // 2) % 3].format(color=color.lower())
            else:
                quantile = (4, 3, 2)[(seen // 2) % 3]
                price = prices[len(prices) // quantile]
                edit = {"max_price": price}
                text = (
                    "Find a similar alternative for at most ${price:g}.",
                    "Something like this for at most ${price:g} please.",
                    "Same style, at most ${price:g}.",
                )[(seen // 2) % 3].format(price=price)
            if audit:
                # New wording and photos. Keep the edit family and held-out types fixed.
                templates = (
                    ("This look in {color}, please.", "Can I get this in {color}?", "Try {color} instead.")
                    if "color" in edit
                    else (
                        "A similar style up to ${max_price:g}.",
                        "My budget is ${max_price:g}.",
                        "Show me an alternative for at most ${max_price:g}.",
                    )
                )
                text = templates[(seen // 2) % len(templates)].format(**edit)
            ids.add(pid)
            pixels.add(digest)
            seen += 1
            yield {
                "id": f"{sub}.{'audit' if audit else 'photo'}-{seen:02}",
                "split": "test" if sub in test else "dev",
                "external_image_id": pid,
                "pixels_sha256": digest,
                "query": text,
                "constraints": {"subcategory": sub, **edit},
            }
            if seen == (AUDIT_PER_ARTICLE if audit else PER_ARTICLE):
                break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "dataset")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--audit", action="store_true", help="Sample additional clarification test photos")
    args = parser.parse_args()
    target = AUDIT if args.audit else EDITS
    rows = list(generate(json.loads(CATALOG.read_text(encoding="utf-8")), args.dataset, audit=args.audit))
    content = "".join(json.dumps(q, separators=(",", ":")) + "\n" for q in rows)
    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            parser.error("Fresh image selection, pixels or judgments changed")
    else:
        target.write_text(content, encoding="utf-8")
    print(dict(Counter(q["split"] for q in rows)), hashlib.sha256(content.encode()).hexdigest())


if __name__ == "__main__":
    main()
