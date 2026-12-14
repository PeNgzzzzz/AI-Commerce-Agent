"""Select out-of-index query photos from Kaggle without using retrieval scores."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from PIL import Image

from backend.prepare_kaggle_catalog import (
    normalize_gender,
    normalize_label,
    title_or_none,
)

from .build_queries import CATALOG, ROOT, split_subcategories, stable_id

UNSEEN = ROOT / "eval/unseen.jsonl"


def pixel_digest(path: Path) -> str:
    with Image.open(path) as image:
        return hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()


def generate(catalog: list[dict], dataset: Path) -> list[dict]:
    groups = defaultdict(list)
    sources = defaultdict(list)
    indexed = {p["id"] for p in catalog}
    fingerprints = set()
    for p in catalog:
        groups[p["subcategory"]].append(p)
        fingerprints.add(pixel_digest(dataset / p["image_path"]))
    test = split_subcategories(groups)
    with (dataset / "styles.csv").open(encoding="utf-8", newline="") as handle:
        for raw in csv.DictReader(handle):
            if raw["id"].isdigit() and raw["id"] not in indexed:
                sources[normalize_label(raw["articleType"])].append(raw)
    cases = []
    for sub, group in sorted(groups.items()):
        samples = []
        for raw in sorted(sources[sub], key=lambda r: stable_id(r["id"])):
            image = dataset / "images" / (raw["id"] + ".jpg")
            if not image.is_file():
                continue
            digest = pixel_digest(image)
            if digest in fingerprints:
                continue
            fingerprints.add(digest)
            samples.append((raw, digest))
            if len(samples) == 2:
                break
        if len(samples) != 2:
            raise ValueError(
                f"Not enough distinct external photos for {sub}. Check the full Kaggle download."
            )
        for i, (raw, digest) in enumerate(samples):
            color = title_or_none(raw["baseColour"])
            gender = normalize_gender(raw["gender"])
            task = "unseen-color" if i else "unseen-similar"
            row = {
                "id": f"{sub}.{task}",
                "split": "test" if sub in test else "dev",
                "mode": "multimodal" if i else "image",
                "task": task,
                "external_image_id": raw["id"],
                "pixels_sha256": digest,
                "expected_categories": [group[0]["category"]],
                "expected_subcategories": [sub],
            }
            if i:
                choices = sorted({p["color"] for p in group} - {color, "Na"}, key=stable_id)
                target = choices[0]
                row["query"] = f"Can you find a {target.lower()} one like this?"
                row["constraints"] = {"subcategory": sub, "color": target}
                row["relevance"] = {p["id"]: 1 for p in group if p["color"] == target}
                row["negative_product_ids"] = [p["id"] for p in group if p["color"] != target]
            else:
                row["relevance"] = {
                    p["id"]: 1 + int(p["color"] == color and p["gender"] == gender) for p in group
                }
            cases.append(row)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "dataset")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = generate(json.loads(CATALOG.read_text(encoding="utf-8")), args.dataset)
    content = "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows)
    if args.check:
        if not UNSEEN.exists() or UNSEEN.read_text(encoding="utf-8") != content:
            parser.error("External query selection differs from the saved suite")
    else:
        UNSEEN.write_text(content, encoding="utf-8")
    print(f"{len(rows)} distinct out-of-index photos verified against all catalog pixels")


if __name__ == "__main__":
    main()
